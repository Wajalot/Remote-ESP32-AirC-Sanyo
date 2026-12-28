"""Lo común de los programas del ADALM2000 (libm2k).

Al abrirlo se apagan siempre sus salidas: el generador (W1, W2) y las fuentes
de ±5 V (V+, V−). Así ningún cable del mazo lleva tensión sin que lo pidamos.
"""

import sys

import libm2k
import numpy as np

FRECUENCIA_MUESTREO = 100_000  # lecturas por segundo del osciloscopio
CANAL_1 = 0


def abrir():
    ctx = libm2k.m2kOpen()
    if ctx is None:
        print("No encuentro el ADALM2000.")
        print("  · ¿Está enchufado por USB? Tiene que haber una luz encendida.")
        print("  · ¿Está Scopy abierto? Ciérralo: los dos no pueden usarlo a la vez.")
        sys.exit(1)
    apagar_salidas(ctx)
    return ctx


def apagar_salidas(ctx):
    salida = ctx.getAnalogOut()
    salida.stop()
    for canal in (0, 1):
        salida.enableChannel(canal, False)
    fuentes = ctx.getPowerSupply()
    fuentes.enableChannel(0, False)
    fuentes.enableChannel(1, False)


def cerrar(ctx):
    try:
        apagar_salidas(ctx)
    finally:
        libm2k.contextClose(ctx)


def preparar_canal_1(ctx, rango, frecuencia=FRECUENCIA_MUESTREO):
    """Canal 1 (cables naranja y naranja con raya blanca), sin disparo."""
    entrada = ctx.getAnalogIn()
    entrada.enableChannel(CANAL_1, True)
    entrada.enableChannel(1, False)
    entrada.setSampleRate(frecuencia)
    entrada.setRange(libm2k.ANALOG_IN_CHANNEL_1, rango)
    entrada.getTrigger().setAnalogMode(CANAL_1, libm2k.ALWAYS)
    entrada.getSamples(1000)  # la primera captura se tira
    return entrada


def capturar(entrada, segundos):
    """Lecturas tomadas desde ahora mismo.

    El ADALM2000 adquiere sin parar y guarda en una cola; sin vaciarla,
    getSamples devuelve lecturas de antes (se vio el 28/12/2026: cada medida
    salía con el valor de la anterior). stopAcquisition vacía la cola.
    """
    entrada.stopAcquisition()
    n = int(entrada.getSampleRate() * segundos)
    return np.asarray(entrada.getSamples(n)[CANAL_1])


def resumen(muestras):
    return {
        "media": float(np.mean(muestras)),
        "minimo": float(np.min(muestras)),
        "maximo": float(np.max(muestras)),
        "ruido": float(np.std(muestras)),
    }


def coma(valor, decimales=3):
    """Un número con coma decimal, como se escribe en español."""
    return f"{valor:.{decimales}f}".replace(".", ",")
