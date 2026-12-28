#!/usr/bin/env python3
"""Guía 2: captura lo que pasa por el bus R1/R2 y lo resume.

Escucha el bus con el canal 1 del ADALM2000, a través del adaptador de medida
(33 kΩ en serie), y aplica la corrección de herramientas/calibracion_m2k.json.
Luego cuenta lo que ve:
  · los niveles de tensión en los que pasa el tiempo el bus;
  · las bajadas, juntas en ráfagas, y si dentro de ellas hay una portadora;
  · las tramas: cuánto duran y cada cuánto se repiten.
Guarda las lecturas (.npz) y una gráfica (.png) para mirarlas con calma.

Solo escucha: el ADALM2000 no saca nada por ningún cable (sus salidas se apagan
al arrancar) y del bus toma unos 16 µA.

Uso:  python3 herramientas/m2k_bus.py --nombre reposo
      python3 herramientas/m2k_bus.py --nombre encender --pulsar
            (cuenta atrás y graba: pulsa el botón del mando cuando diga ¡YA!)
      python3 herramientas/m2k_bus.py --analizar CAPTURA.npz
            (vuelve a analizar una captura guardada, sin el ADALM2000)
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

CALIBRACION = Path(__file__).with_name("calibracion_m2k.json")
CARPETA_NEXTCLOUD = Path.home() / "nc.ibarra.eu/Trabajo/Proyectos/Remote-ESP32-AirC-Sanyo"
CARPETA_REPO = Path(__file__).resolve().parent.parent / "capturas"
MAX_LECTURAS = 4_000_000  # el ADALM2000 no da más de una vez (6 millones fallan)
LIMITE_SEGURO_V = 22.0
HISTERESIS_V = 0.3
HUECO_RAFAGA_S = 100e-6  # bajadas separadas por menos de esto son una ráfaga (la portadora)

# Colores de la gráfica: una sola traza, textos y rejilla discretos
TRAZA, TEXTO, TEXTO_2, REJILLA = "#257de0", "#191919", "#666666", "#e3e3e3"


def coma(valor, decimales=2):
    return f"{valor:.{decimales}f}".replace(".", ",")


# ---------------------------------------------------------------- captura

def cargar_calibracion():
    if not CALIBRACION.exists():
        print("OJO: no encuentro herramientas/calibracion_m2k.json (lo crea el paso B de la guía 1).")
        print("     Las tensiones saldrán sin corregir, un 3 % bajas.\n")
        return 1.0, 0.0, None
    datos = json.loads(CALIBRACION.read_text())
    return datos["factor"], datos["desplazamiento"], datos.get("fecha")


def carpeta_capturas():
    if os.environ.get("CAPTURAS_BUS"):
        carpeta = Path(os.environ["CAPTURAS_BUS"])
    elif CARPETA_NEXTCLOUD.is_dir():
        carpeta = CARPETA_NEXTCLOUD / "capturas"
    else:
        carpeta = CARPETA_REPO
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def comprobar_antes(v):
    """Una mirada de 0,1 s antes de grabar. Devuelve False si no merece la pena grabar."""
    mediana = float(np.median(v))
    if np.max(np.abs(v)) > LIMITE_SEGURO_V:
        print(f"\n¡ALTO! El ADALM2000 ve más de {coma(LIMITE_SEGURO_V, 0)} V ({coma(mediana)} V).")
        print("El bus del aire no llega a eso. Corta la corriente y revisa qué está conectado.")
        return False
    if mediana < -5:
        print(f"\nPOLARIDAD AL REVÉS: el bus se ve en negativo ({coma(mediana)} V).")
        print("Corta el aire en el cuadro y da la vuelta al conector de la pared en J1:")
        print("el cable blanco va en el + . NO conectes el mando así.")
        return False
    if abs(mediana) < 2:
        print(f"\nNo hay tensión ({coma(mediana)} V).")
        print("  · ¿Tiene corriente el aire (o la Kiprim, la salida encendida)?")
        print("  · ¿Están los dupont de J3 en BUS+ y BUS− del adaptador?")
        print("  · ¿Están el naranja, el naranja con raya y el negro del ADALM2000 en la tira del adaptador?")
        return False
    print(f"El bus está a {coma(mediana)} V: polaridad correcta.")
    return True


def grabar(args):
    import libm2k
    from m2k_comun import abrir, capturar, cerrar, preparar_canal_1

    if args.segundos * args.frecuencia > MAX_LECTURAS:
        print(f"Demasiadas lecturas: el ADALM2000 da como mucho {MAX_LECTURAS // 1_000_000} millones seguidas.")
        print(f"A {args.frecuencia:,} lecturas por segundo, eso son {coma(MAX_LECTURAS / args.frecuencia, 1)} s.".replace(",", "."))
        print("Para grabar más tiempo, baja la frecuencia: con --frecuencia 100000 caben 40 s.")
        sys.exit(1)
    factor, desplazamiento, fecha = cargar_calibracion()

    ctx = abrir()
    try:
        print("ADALM2000 encontrado. Sus salidas están apagadas. Calibrando (tarda unos segundos)...")
        ctx.calibrateADC()
        entrada = preparar_canal_1(ctx, libm2k.PLUS_MINUS_25V, args.frecuencia)
        if not comprobar_antes(factor * capturar(entrada, 0.1) + desplazamiento):
            print("No se ha grabado nada.")
            sys.exit(3)
        if args.pulsar:
            print("\nEn 3 segundos empieza a grabar. Cuando salga ¡YA!, pulsa el botón UNA vez.")
            for n in (3, 2, 1):
                print(f"  {n}...", flush=True)
                time.sleep(1)
            print(f"  ¡YA! (grabando {coma(args.segundos, 1)} s)", flush=True)
        else:
            print(f"Grabando {coma(args.segundos, 1)} s...", flush=True)
        inicio = datetime.now()
        crudo = capturar(entrada, args.segundos)
    finally:
        cerrar(ctx)
    print("Hecho. Salidas apagadas.\n")

    v = factor * crudo + desplazamiento
    ruta = carpeta_capturas() / f"{inicio:%Y%m%d-%H%M%S}_{args.nombre}.npz"
    np.savez_compressed(ruta, tension_mV=np.round(v * 1000).astype(np.int16),
                        frecuencia=args.frecuencia, inicio=inicio.isoformat(timespec="seconds"),
                        nombre=args.nombre, factor=factor, desplazamiento=desplazamiento,
                        fecha_calibracion=str(fecha))
    if fecha:
        print(f"Corrección aplicada: real = {coma(factor, 4)} × lectura + {coma(desplazamiento, 3)} V "
              f"(calibrado el {datetime.fromisoformat(fecha):%d/%m/%Y})")
    return ruta, v, args.frecuencia, args.nombre, inicio


def cargar(ruta):
    d = np.load(ruta)
    v = d["tension_mV"].astype(float) / 1000
    return v, float(d["frecuencia"]), str(d["nombre"]), datetime.fromisoformat(str(d["inicio"]))


# ---------------------------------------------------------------- análisis

def niveles(v, fs, paso=0.05, minimo=0.001, ventana=0.5, meseta=0.25, quieto_s=5e-6):
    """Las tensiones en las que el bus se queda quieto.

    Se buscan picos en el histograma: al menos el 0,1 % de las lecturas, el más
    alto a ±0,5 V y destacado (3 veces la mediana de esa ventana; así no salen
    las rampas lentas). Y se queda con los que son mesetas de verdad: la mayoría
    de sus lecturas están en tramos de 5 µs o más dentro de ±0,25 V. Un flanco
    solo pasa por esas tensiones, no se queda: así no salen los flancos.
    De cada nivel se da la media, el ruido y qué parte del tiempo pasa ahí.
    """
    bordes = np.arange(np.floor(v.min() / paso) * paso - ventana, v.max() + ventana + paso, paso)
    h, bordes = np.histogram(v, bordes)
    centros = (bordes[:-1] + bordes[1:]) / 2
    k = round(ventana / paso)
    seguidas = max(3, round(quieto_s * fs))
    res = []
    for i in np.flatnonzero(h >= minimo * len(v)):
        zona = h[max(0, i - k): i + k + 1]
        if h[i] < zona.max() or h[i] < 3 * np.median(zona):
            continue
        if res and abs(centros[i] - res[-1]["pico"]) < ventana:  # dos bins iguales seguidos: uno basta
            continue
        cerca = np.abs(v - centros[i]) <= meseta
        cambios = np.flatnonzero(np.diff(np.r_[0, cerca.astype(np.int8), 0]))
        largos = np.diff(cambios)[::2]
        quietas = largos[largos >= seguidas].sum()
        if quietas < minimo * len(v) or quietas < 0.5 * largos.sum():
            continue
        dentro = v[cerca]
        res.append({"pico": float(centros[i]), "tension": float(dentro.mean()),
                    "fraccion": len(dentro) / len(v), "ruido": float(dentro.std())})
    return sorted(res, key=lambda n: -n["tension"])


def tramos_bajos(v, umbral, histeresis):
    """Pares [inicio, fin) de los tramos por debajo del umbral, con histéresis."""
    estado = np.full(len(v), -1, dtype=np.int8)
    estado[v > umbral + histeresis] = 1
    estado[v < umbral - histeresis] = 0
    definido = estado >= 0
    if not definido.any():
        return np.empty((0, 2), dtype=np.int64)
    idx = np.where(definido, np.arange(len(v)), -1)
    np.maximum.accumulate(idx, out=idx)
    idx[idx < 0] = np.argmax(definido)
    alto = estado[idx] == 1
    cambio = np.diff(alto.astype(np.int8))
    inicios = np.flatnonzero(cambio == -1) + 1
    finales = np.flatnonzero(cambio == 1) + 1
    if not alto[0]:
        inicios = np.r_[0, inicios]
    if not alto[-1]:
        finales = np.r_[finales, len(v)]
    return np.column_stack([inicios, finales])


def juntar(tramos, hueco):
    """Junta los tramos separados por menos de «hueco» lecturas. Devuelve los grupos y cuántos tramos tiene cada uno."""
    if len(tramos) == 0:
        return tramos, np.empty(0, dtype=np.int64)
    corte = np.flatnonzero(tramos[1:, 0] - tramos[:-1, 1] >= hueco)
    grupos = np.column_stack([np.r_[tramos[0, 0], tramos[corte + 1, 0]],
                              np.r_[tramos[corte, 1], tramos[-1, 1]]])
    return grupos, np.diff(np.r_[0, corte + 1, len(tramos)])


def analizar(v, fs, hueco_trama_s):
    a = {"fs": fs, "n": len(v)}
    a["niveles"] = nv = niveles(v, fs)
    reposo = max(nv, key=lambda n: n["fraccion"])
    a["reposo"] = reposo
    inferiores = [n for n in nv if n["tension"] < reposo["tension"] - 1.0]
    if inferiores:
        a["bajo"] = max(inferiores, key=lambda n: n["fraccion"])
        a["umbral"] = (reposo["tension"] + a["bajo"]["tension"]) / 2
    else:
        a["bajo"] = None
        a["umbral"] = reposo["tension"] - 2.0
    a["pulsos"] = pulsos = tramos_bajos(v, a["umbral"], HISTERESIS_V)
    a["rafagas"], por_rafaga = juntar(pulsos, max(1, round(HUECO_RAFAGA_S * fs)))
    a["tramas"], _ = juntar(a["rafagas"], max(1, round(hueco_trama_s * fs)))

    # Portadora: en las ráfagas con 3 pulsos o más, el tiempo entre el primero y el último
    a["portadora"] = None
    if len(pulsos):
        inicio_grupo = np.r_[0, np.cumsum(por_rafaga)[:-1]]
        con_portadora = por_rafaga >= 3
        if con_portadora.any():
            primeros = pulsos[inicio_grupo[con_portadora], 0]
            ultimos = pulsos[inicio_grupo[con_portadora] + por_rafaga[con_portadora] - 1, 0]
            periodo = (ultimos - primeros) / (por_rafaga[con_portadora] - 1) / fs
            ancho = np.median((pulsos[:, 1] - pulsos[:, 0])[np.repeat(con_portadora, por_rafaga)]) / fs
            a["portadora"] = {"frecuencia": float(np.median(1 / periodo)), "ancho_bajo": float(ancho),
                              "rafagas": int(con_portadora.sum())}

    # La primera trama entera: que no empiece ni acabe pegada a los bordes de la captura
    a["trama_elegida"] = None
    hueco = hueco_trama_s * fs
    for i, (ini, fin) in enumerate(a["tramas"]):
        if ini >= hueco and fin <= len(v) - hueco:
            a["trama_elegida"] = i
            break
    if a["trama_elegida"] is None and len(a["tramas"]):
        a["trama_elegida"] = 0
    return a


def ms(lecturas, fs):
    return lecturas / fs * 1000


def informe(a, hueco_trama_s):
    fs = a["fs"]
    print("Niveles de tensión (donde se queda quieto el bus, y qué parte del tiempo):")
    for n in a["niveles"]:
        marca = "  ← reposo" if n is a["reposo"] else ("  ← bajo" if n is a["bajo"] else "")
        print(f"  {coma(n['tension']):>7} V  {coma(100 * n['fraccion'], 1):>6} %{marca}")
    print(f"Ruido en reposo: {coma(1000 * a['reposo']['ruido'], 0)} mV")
    if a["reposo"]["tension"] < 0:
        print("OJO: el reposo sale en negativo. ¿Polaridad al revés?")

    pulsos, rafagas, tramas = a["pulsos"], a["rafagas"], a["tramas"]
    print(f"\nBajadas por debajo de {coma(a['umbral'])} V: {len(pulsos)}")
    if not len(pulsos):
        print("  El bus no se ha movido en toda la captura.")
        return
    print(f"  · Juntas en ráfagas (huecos de menos de {coma(HUECO_RAFAGA_S * 1000, 1)} ms): {len(rafagas)}")
    p = a["portadora"]
    if p:
        print(f"  · Portadora dentro de las ráfagas: {coma(p['frecuencia'] / 1000, 1)} kHz "
              f"(cada pulso, {coma(p['ancho_bajo'] * 1e6, 0)} µs abajo; vista en {p['rafagas']} ráfagas)")
    else:
        print("  · Sin portadora: cada ráfaga es una sola bajada")
    d = ms(rafagas[:, 1] - rafagas[:, 0], fs)
    print(f"  · Ráfagas: la más corta dura {coma(np.percentile(d, 5))} ms (el 5 % más corto), "
          f"la mediana {coma(np.median(d))} ms y la más larga {coma(d.max())} ms")
    if len(rafagas) >= 2:
        silencios = np.round(ms(rafagas[1:, 0] - rafagas[:-1, 1], fs) * 2) / 2
        valores, veces = np.unique(silencios, return_counts=True)
        mayores = [f"{coma(x, 1)} (×{n})" for x, n in zip(valores[::-1][:6], veces[::-1][:6])]
        print(f"  · Silencios más largos entre ráfagas, en ms: {' · '.join(mayores)}")

    print(f"\nTramas (separadas por más de {coma(hueco_trama_s * 1000, 0)} ms): {len(tramas)}")
    if len(tramas) >= 2:
        periodo = ms(np.diff(tramas[:, 0]), fs)
        print(f"  · Una cada {coma(np.median(periodo), 1)} ms (de {coma(periodo.min(), 1)} a {coma(periodo.max(), 1)})")
    dur = ms(tramas[:, 1] - tramas[:, 0], fs)
    print(f"  · Duran de {coma(dur.min(), 1)} a {coma(dur.max(), 1)} ms")

    i = a["trama_elegida"]
    ini, fin = tramas[i]
    dentro = rafagas[(rafagas[:, 0] >= ini) & (rafagas[:, 1] <= fin)]
    trozos = []
    for k, (r0, r1) in enumerate(dentro):
        trozos.append(f"b {coma(ms(r1 - r0, fs))}")
        if k + 1 < len(dentro):
            trozos.append(f"a {coma(ms(dentro[k + 1, 0] - r1, fs))}")
    print(f"\nTrama n.º {i + 1}, empieza a {coma(ms(ini, fs), 1)} ms. Duraciones en ms (b = bajo, a = alto):")
    for k in range(0, min(len(trozos), 80), 10):
        print("  " + " · ".join(trozos[k:k + 10]))
    if len(trozos) > 80:
        print(f"  ... y {len(trozos) - 80} más. Si la trama es demasiado larga, prueba otro --hueco-trama.")


# ---------------------------------------------------------------- gráfica

def envolvente(t, v, puntos=3000):
    """Para dibujar millones de lecturas: el mínimo y el máximo de cada trocito."""
    if len(v) <= 2 * puntos:
        return t, v, v
    n = len(v) // puntos
    vv = v[: n * puntos].reshape(puntos, n)
    return t[: n * puntos: n], vv.min(axis=1), vv.max(axis=1)


def dibujar(v, a, ruta, titulo):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    fs = a["fs"]
    t = np.arange(len(v)) / fs
    con_coma = FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",").replace("-", "−"))
    ventanas = [("Toda la captura", 0, len(v), 1, "tiempo (s)", 0)]
    if a["trama_elegida"] is not None:
        ini, fin = a["tramas"][a["trama_elegida"]]
        margen = round(0.002 * fs)
        ventanas.append((f"Trama n.º {a['trama_elegida'] + 1}", max(0, ini - margen),
                         min(len(v), fin + margen, ini + round(0.3 * fs)), 1000, "tiempo (ms)", 0))
        r0, r1 = a["rafagas"][(a["rafagas"][:, 0] >= ini)][0]
        ventanas.append(("Su primera ráfaga, de cerca", max(0, r0 - round(50e-6 * fs)),
                         min(len(v), r1 + round(50e-6 * fs), r0 + round(1e-3 * fs)), 1e6,
                         "tiempo desde que empieza la ráfaga (µs)", r0))
    else:
        ventanas.append(("Los primeros 20 ms", 0, min(len(v), round(0.02 * fs)), 1000, "tiempo (ms)", 0))
        ventanas.append(("Los primeros 500 µs", 0, min(len(v), round(500e-6 * fs)), 1e6, "tiempo (µs)", 0))

    abajo = min(0.0, float(v.min())) - 1
    arriba = max(0.0, float(v.max())) + 1
    fig, ejes = plt.subplots(3, 1, figsize=(11, 9), dpi=110)
    fig.suptitle(titulo, color=TEXTO, fontsize=13, x=0.06, ha="left")
    for eje, (nombre, i0, i1, escala, rotulo_x, origen) in zip(ejes, ventanas):
        tt, mn, mx = envolvente((t[i0:i1] - origen / fs) * escala, v[i0:i1])
        if mn is mx:
            eje.plot(tt, mn, color=TRAZA, lw=1.5)
        else:
            eje.fill_between(tt, mn, mx, color=TRAZA, lw=0.8, step="mid")
        eje.axhline(a["umbral"], color=TEXTO_2, lw=1, ls=(0, (4, 3)))
        eje.set_ylim(abajo, arriba)
        eje.set_xlim(tt[0], tt[-1])
        eje.set_title(nombre, color=TEXTO, fontsize=11, loc="left")
        eje.set_xlabel(rotulo_x, color=TEXTO_2)
        eje.set_ylabel("tensión (V)", color=TEXTO_2)
        eje.grid(color=REJILLA, lw=0.8)
        eje.set_axisbelow(True)
        for lado in ("top", "right"):
            eje.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            eje.spines[lado].set_color(REJILLA)
        eje.tick_params(colors=TEXTO_2)
        eje.xaxis.set_major_formatter(con_coma)
        eje.yaxis.set_major_formatter(con_coma)
    ejes[0].annotate(f"umbral {coma(a['umbral'], 1)} V", xy=(1, a["umbral"]), xycoords=("axes fraction", "data"),
                     xytext=(-4, 4), textcoords="offset points", ha="right", va="bottom", color=TEXTO_2, fontsize=9)
    fig.tight_layout()
    fig.savefig(ruta, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- principal

def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--nombre", default="captura", help="una palabra que diga qué se graba: reposo, encender...")
    parser.add_argument("--segundos", type=float, default=3.0, help="cuánto se graba (3 por defecto)")
    parser.add_argument("--frecuencia", type=int, default=1_000_000, choices=[100_000, 1_000_000, 10_000_000],
                        help="lecturas por segundo (1000000 por defecto)")
    parser.add_argument("--pulsar", action="store_true", help="cuenta atrás para pulsar un botón del mando al grabar")
    parser.add_argument("--hueco-trama", type=float, default=40, metavar="MS",
                        help="silencio que separa dos tramas, en ms (40 por defecto)")
    parser.add_argument("--analizar", metavar="CAPTURA.npz", help="analiza una captura guardada, sin el ADALM2000")
    args = parser.parse_args()
    hueco_trama_s = args.hueco_trama / 1000

    if args.analizar:
        ruta = Path(args.analizar)
        v, fs, nombre, inicio = cargar(ruta)
    else:
        if not args.nombre.replace("_", "").replace("-", "").isalnum():
            parser.error("el nombre, una palabra sin espacios (vale _ y -)")
        ruta, v, fs, nombre, inicio = grabar(args)

    titulo = (f"Captura «{nombre}» · {inicio:%d/%m/%Y %H:%M:%S} · "
              f"{coma(len(v) / fs, 1)} s a {coma(fs / 1e6, 1)} millones de lecturas por segundo")
    print(f"=== {titulo} ===\n")
    a = analizar(v, fs, hueco_trama_s)
    informe(a, hueco_trama_s)
    png = ruta.with_suffix(".png")
    dibujar(v, a, png, titulo)
    print(f"\nGuardado:\n  {ruta}\n  {png}")


if __name__ == "__main__":
    main()
