"""Genera el dibujo de la placa perforada del ladrón en Y.

Uso:  python3 herramientas/dibujo_ladron.py docs/ladron_en_y.svg

El ladrón pone el mando y el adaptador de medida en paralelo en el bus:
  J1 · PARED:  el conector JST del cable que sale de la pared;
  J2 · MANDO:  dos dupont hasta el conector CN1 (RCU TMNL) del mando;
  J3 · MEDIDA: dos dupont hasta los pines BUS+ y BUS− del adaptador.
Dos redes, + y −, cada una un hilo en forma de peine. Van por filas separadas
(A y F, a 12,7 mm), así que no hay cruces ni hilos desnudos cerca.
Rejilla de 13 columnas (1-13) y 6 filas (A-F), paso de 2,54 mm.
"""
import sys

from dibujo_comun import NEGRO, ROJO, Lienzo

L = Lienzo(cols=13, filas=6, x0=325, ancho=1010, alto=920)
Y_ARRIBA, Y_ABAJO = 120, 510
CABEZALES = ((2, "J1 · PARED"), (7, "J2 · MANDO"), (12, "J3 · MEDIDA"))

# ---------------- Cara de arriba ----------------
y0 = Y_ARRIBA
L.placa(False, y0, "1 · Cara de arriba: la de los pines",
        "Tres trozos de tira macho de 2 pines, de pie, en las columnas 2, 7 y 12. + arriba (fila C), − abajo (fila D).")
for c, nombre in CABEZALES:
    L.tira_macho(c, "CD", y0)
    x, yc = L.xy(c, "C", False, y0)
    _, yd = L.xy(c, "D", False, y0)
    # Lo que se escribe con rotulador: + encima de la tira y − debajo
    L.caja(x, L.xy(c, "B", False, y0)[1] + 2, "+", 17, color=ROJO)
    L.caja(x, L.xy(c, "E", False, y0)[1] + 8, "−", 17, color=NEGRO)
    L.caja(x, L.xy(c, "F", False, y0)[1] + 5, nombre, 13, color="#222")
L.etiqueta(2, "C", False, y0, [("+ · cable blanco de la pared", "bold")], ROJO, "izq")
L.etiqueta(2, "D", False, y0, [("− · cable negro de la pared", "bold")], NEGRO, "izq")
L.etiqueta(12, "C", False, y0, [("+ · al BUS+ del adaptador", "bold")], ROJO, "der")
L.etiqueta(12, "D", False, y0, [("− · al BUS− del adaptador", "bold")], NEGRO, "der")
xm, _ = L.xy(7, "F", False, y0)
L.texto(xm, L.abajo(y0) + 24, "J2: el + al pin 1 del CN1 del mando (dupont blanco) · el − al pin 2 (dupont naranja)",
        13, "middle", "bold", "#333")
L.texto(xm, L.abajo(y0) + 44, "El conector de la pared no tiene tope en una tira suelta: entra de las dos maneras. El blanco, siempre en el +.",
        12, "middle", color="#555")

# ---------------- Cara de abajo (espejo) ----------------
y0 = Y_ABAJO
L.placa(True, y0, "2 · Cara de abajo: la de las soldaduras (en espejo)",
        "Dale la vuelta como a una página: J1 queda a la derecha y J3 a la izquierda.")
# Red +: un hilo en U de J1 a J3 por la fila A, y un diente de J2 a la fila A
L.pista([(2, "C"), (2, "A"), (12, "A"), (12, "C")], ROJO, True, y0)
L.pista([(7, "C"), (7, "A")], ROJO, True, y0)
# Red −: lo mismo por la fila F
L.pista([(2, "D"), (2, "F"), (12, "F"), (12, "D")], NEGRO, True, y0)
L.pista([(7, "D"), (7, "F")], NEGRO, True, y0)
for c in (2, 7, 12):
    L.soldadura(c, "C", True, y0, ROJO)
    L.soldadura(c, "A", True, y0, ROJO)
    L.soldadura(c, "D", True, y0, NEGRO)
    L.soldadura(c, "F", True, y0, NEGRO)
L.etiqueta(2, "C", True, y0, [("J1 +", "bold")], ROJO, "der")
L.etiqueta(2, "D", True, y0, [("J1 −", "bold")], NEGRO, "der")
L.etiqueta(12, "C", True, y0, [("J3 +", "bold")], ROJO, "izq")
L.etiqueta(12, "D", True, y0, [("J3 −", "bold")], NEGRO, "izq")
x7, yc = L.xy(7, "C", True, y0)
L.caja(x7 + 40, yc + 20, "J2", 13, color="#222")
L.texto(x7, y0 - 50, "red +: hilo en U por la fila A, y un diente que sube desde J2", 12, "middle", "bold", ROJO)
L.texto(x7, L.abajo(y0) + 23, "red −: hilo en U por la fila F, y un diente que baja desde J2", 12, "middle", "bold", NEGRO)

L.pintar_letras()
L.leyenda(770, "Dos redes, cada una de un color. No se cruzan en ningún sitio.", [
    (ROJO, "Rojo · el + del bus: R1, el cable blanco. Une los tres pines de la fila C."),
    (NEGRO, "Negro · el − del bus: R2, el cable negro. Une los tres pines de la fila D.")],
    "Entre la red roja y la negra NUNCA puede haber continuidad. Círculos grises: soldaduras. Placa de unos 33 × 13 mm.")
L.guardar(sys.argv[1])
