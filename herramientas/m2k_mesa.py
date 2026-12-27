#!/usr/bin/env python3
"""Guía 1, paso B: la Kiprim hace de bus y el ADALM2000 la mide.

Es el mismo montaje que irá al bus de verdad: la tensión entra al canal 1 a
través de una resistencia en serie (33 kΩ). La resistencia y la entrada del
ADALM2000 (de 1 MΩ más o menos) forman un divisor, así que el ADALM2000 lee un
poco menos de lo que hay: alrededor de un 3 % menos con 33 kΩ. Este programa
compara lo que lee con lo que marca el polímetro y saca el factor de
corrección, que se guarda en herramientas/calibracion_m2k.json para las
capturas del bus.

El programa va diciendo qué hacer en cada momento. Empieza con la salida de la
Kiprim APAGADA.

Uso:  python3 herramientas/m2k_mesa.py [--resistencia 33000]
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import libm2k

from m2k_comun import abrir, capturar, cerrar, coma, preparar_canal_1, resumen

IMPEDANCIA_ENTRADA = 1_000_000  # ohmios, aproximada
LIMITE_SEGURO_V = 22.0  # el ADALM2000 aguanta 25 V; paramos antes
FICHERO = Path(__file__).with_name("calibracion_m2k.json")


def pregunta_numero(texto):
    while True:
        respuesta = input(texto).strip().replace(",", ".").rstrip("Vv").strip()
        try:
            return float(respuesta)
        except ValueError:
            print("  No lo entiendo. Escribe solo el número, por ejemplo 16,71")


def medir(entrada):
    r = resumen(capturar(entrada, 0.5))
    if max(abs(r["maximo"]), abs(r["minimo"])) > LIMITE_SEGURO_V:
        print(f"\n¡ALTO! El ADALM2000 ve más de {coma(LIMITE_SEGURO_V, 0)} V.")
        print("APAGA LA SALIDA DE LA KIPRIM y revisa la tensión que tiene puesta.")
        raise SystemExit(2)
    return r


def linea(r):
    return (f"media {coma(r['media'])} V · de {coma(r['minimo'])} a {coma(r['maximo'])} V"
            f" · ruido {coma(r['ruido'] * 1000, 1)} mV")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--resistencia", type=float, default=33000,
                        help="la resistencia en serie, en ohmios (33000 por defecto)")
    args = parser.parse_args()
    esperado = (IMPEDANCIA_ENTRADA + args.resistencia) / IMPEDANCIA_ENTRADA

    ctx = abrir()
    puntos = []
    try:
        print("ADALM2000 encontrado. Sus salidas están apagadas.\n")
        input("1) Comprueba que la salida de la Kiprim está APAGADA (OFF) y pulsa Intro... ")
        print("   Calibrando (tarda unos segundos)...")
        ctx.calibrateADC()
        entrada = preparar_canal_1(ctx, libm2k.PLUS_MINUS_25V)
        r = medir(entrada)
        print(f"   Con la salida apagada: {linea(r)}")
        puntos.append({"polimetro": 0.0, **r})

        for n, objetivo in ((2, 16.70), (3, 8.00)):
            print()
            print(f"{n}) Pon la Kiprim a {coma(objetivo, 2)} V, con el límite de corriente a 0,050 A,")
            print("   y enciende la salida (ON).")
            print("   Mide con el polímetro, en AUTO, en los bornes de la Kiprim: roja en el rojo y negra en el negro.")
            p = pregunta_numero("   ¿Qué marca el polímetro? Escribe el número y pulsa Intro: ")
            r = medir(entrada)
            print(f"   ADALM2000: {linea(r)}")
            puntos.append({"polimetro": p, **r})

        print()
        input("4) APAGA la salida de la Kiprim (OFF) y pulsa Intro... ")
        r = medir(entrada)
        print(f"   Con la salida apagada: {linea(r)}")
        puntos.append({"polimetro": 0.0, **r})
    finally:
        cerrar(ctx)

    con_tension = [p for p in puntos if p["polimetro"] > 1]
    factor = sum(p["polimetro"] * p["media"] for p in con_tension) / sum(p["media"] ** 2 for p in con_tension)
    desfase = max(abs(p["media"]) for p in puntos if p["polimetro"] == 0)
    ruido = max(p["ruido"] for p in puntos)

    print("\n=== Resultado ===")
    print(f"{'Polímetro':>10}  {'ADALM2000':>10}  {'Corregido':>10}")
    for p in puntos:
        print(f"{coma(p['polimetro'], 2):>9} V  {coma(p['media']):>9} V  {coma(p['media'] * factor):>9} V")
    print(f"\nFactor de corrección: {coma(factor, 4)} (con {coma(args.resistencia / 1000, 0)} kΩ se esperaba"
          f" más o menos {coma(esperado, 3)})")
    print(f"Con la salida apagada lee como mucho {coma(desfase * 1000, 0)} mV; ruido de hasta"
          f" {coma(ruido * 1000, 1)} mV.")

    avisos = []
    if not 0.95 * esperado < factor < 1.05 * esperado:
        avisos.append("el factor se aleja más de un 5 % de lo esperado: ¿es la resistencia la que toca?")
    if desfase > 0.1:
        avisos.append("con la salida apagada no lee casi 0: ¿está bien el cable negro?")
    if ruido > 0.05:
        avisos.append("hay mucho ruido: revisa que todo esté bien pinchado")

    FICHERO.write_text(json.dumps({
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "resistencia_serie_ohm": args.resistencia,
        "factor": factor,
        "puntos": puntos,
    }, indent=2, ensure_ascii=False) + "\n")
    print(f"Guardado en {FICHERO}")

    print()
    if avisos:
        print("OJO:")
        for a in avisos:
            print(f"  · {a}")
        return 1
    print("TODO BIEN: el montaje mide como el polímetro. Está listo para el bus.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nCortado. Las salidas del ADALM2000 quedan apagadas. Apaga también la salida de la Kiprim.")
        sys.exit(130)
