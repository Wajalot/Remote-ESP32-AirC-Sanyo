#!/usr/bin/env python3
"""Guía 1, paso A: el ADALM2000 se mide a sí mismo.

Su generador (W1, cable amarillo) saca tensiones conocidas y su osciloscopio
(canal 1, cable naranja) las mide. Si lo medido coincide con lo generado, el
aparato, el programa y los cables están bien.

Montaje: amarillo y naranja en la misma fila de la protoboard; naranja con raya
blanca y negro en otra fila. Nada más conectado.

Uso:  python3 herramientas/m2k_autoprueba.py
"""

import sys
import time

import libm2k
import numpy as np

from m2k_comun import FRECUENCIA_MUESTREO, abrir, capturar, cerrar, coma, preparar_canal_1, resumen

FRECUENCIA_DAC = 750_000  # muestras por segundo del generador


def generar(salida, muestras):
    salida.setSampleRate(0, FRECUENCIA_DAC)
    salida.setCyclic(True)
    salida.enableChannel(0, True)
    salida.push(0, list(muestras))
    time.sleep(0.3)


def frecuencia(muestras):
    """Frecuencia por los cruces por cero de subida, con interpolación."""
    s = muestras - np.mean(muestras)
    i = np.where((s[:-1] < 0) & (s[1:] >= 0))[0]
    if len(i) < 3:
        return 0.0
    t = (i + (-s[i]) / (s[i + 1] - s[i])) / FRECUENCIA_MUESTREO
    return (len(t) - 1) / (t[-1] - t[0])


def main():
    ctx = abrir()
    resultados = []
    try:
        print("ADALM2000 encontrado. Calibrando (tarda unos segundos)...")
        ctx.calibrateADC()
        ctx.calibrateDAC()
        salida = ctx.getAnalogOut()

        # 1 y 2: tensiones fijas, en el rango de ±25 V (el que usaremos en el bus).
        entrada = preparar_canal_1(ctx, libm2k.PLUS_MINUS_25V)
        for objetivo in (3.0, -3.0):
            generar(salida, [objetivo] * 1024)
            r = resumen(capturar(entrada, 0.1))
            bien = abs(r["media"] - objetivo) < 0.10
            resultados.append(bien)
            print(f"  Tensión fija de {coma(objetivo, 2)} V: mide {coma(r['media'])} V  ->  {'BIEN' if bien else 'MAL'}")

        # 3: una onda de 1 kHz y 2 V de pico, en el rango fino de ±2,5 V.
        entrada = preparar_canal_1(ctx, libm2k.PLUS_MINUS_2_5V)
        periodo = FRECUENCIA_DAC // 1000
        generar(salida, 2.0 * np.sin(2 * np.pi * np.arange(periodo) / periodo))
        m = capturar(entrada, 0.1)
        pico = (np.percentile(m, 99.5) - np.percentile(m, 0.5)) / 2
        f = frecuencia(m)
        bien_pico = abs(pico - 2.0) < 0.08
        bien_f = abs(f - 1000) < 5
        resultados += [bien_pico, bien_f]
        print(f"  Onda de 1000 Hz y 2 V de pico: mide {coma(f, 1)} Hz y {coma(pico)} V de pico"
              f"  ->  {'BIEN' if bien_pico and bien_f else 'MAL'}")
    finally:
        cerrar(ctx)
        print("Salidas apagadas.")

    print()
    if all(resultados):
        print("TODO BIEN: el ADALM2000 mide lo que genera. Puedes pasar al paso B.")
        return 0
    print("ALGO NO CUADRA. Mira la tabla «Si algo va mal» de la guía.")
    print("Si todo mide casi 0 V: el amarillo y el naranja no están en la misma fila,")
    print("o el negro y el naranja con raya blanca no lo están.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
