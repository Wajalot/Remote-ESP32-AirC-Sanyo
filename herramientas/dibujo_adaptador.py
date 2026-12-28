"""Genera el dibujo de la placa perforada del adaptador de medida.

Uso:  python3 herramientas/dibujo_adaptador.py docs/adaptador_medida.svg

Rejilla de 14 columnas (1-14) y 8 filas (A-H), paso de 2,54 mm.
Arriba, la cara de los componentes; abajo, la de las soldaduras, en espejo.
"""
import sys

from dibujo_comun import NAR, NEGRO, ROJO, Lienzo

L = Lienzo(cols=14, filas=8, x0=250, ancho=1010, alto=1000)
Y_ARRIBA, Y_ABAJO = 120, 520

# ---------------- Cara de arriba ----------------
y0 = Y_ARRIBA
L.placa(False, y0, "1 · Cara de arriba: la de los componentes", "Así la ves al montar. La tira de 3 pines, la resistencia y los dos pines sueltos van por este lado.")
# Tira de 3 pines macho en la columna 2, filas A-C (el mazo del ADALM2000 acaba en hembra)
L.tira_macho(2, "ABC", y0)
L.etiqueta(2, "A", False, y0, [("1+  · cable naranja", "bold")], NAR, "izq")
L.etiqueta(2, "B", False, y0, [("1−  · naranja con raya", "bold")], NEGRO, "izq")
L.etiqueta(2, "C", False, y0, [("GND · cable negro", "bold")], NEGRO, "izq")
L.caja(L.xy(2, "C", False, y0)[0] + 50, L.xy(2, "C", False, y0)[1] + 50, "tira de 3 pines macho")
# Resistencia de A5 a A9
x5, y = L.xy(5, "A", False, y0); x9, _ = L.xy(9, "A", False, y0)
L.a(f'<line x1="{x5}" y1="{y}" x2="{x9}" y2="{y}" stroke="#888" stroke-width="3"/>')
L.a(f'<rect x="{x5 + 22}" y="{y - 11}" width="{x9 - x5 - 44}" height="22" rx="9" fill="#e9c89a" stroke="#9c7a4a"/>')
for i, col in enumerate(["#f07f13", "#f07f13", "#f07f13", "#c9a227"]):
    bx = x5 + 32 + i * 17 + (10 if i == 3 else 0)
    L.a(f'<rect x="{bx}" y="{y - 11}" width="6" height="22" fill="{col}"/>')
L.caja((x5 + x9) / 2, y + 50, "resistencia de 33 kΩ")
L.caja((x5 + x9) / 2, y + 66, "(naranja, naranja, naranja, dorada)", 11, color="#666")
# Pines macho en A13 y G13
for f, color, lineas in (("A", ROJO, [("BUS+", "bold"), ("Kiprim + · luego, bus R1 (blanco)", "normal")]),
                          ("G", NEGRO, [("BUS−", "bold"), ("Kiprim − · luego, bus R2 (negro)", "normal")])):
    L.pin_macho(13, f, y0)
    L.etiqueta(13, f, False, y0, lineas, color, "der")
L.caja(L.xy(13, "D", False, y0)[0] - 75, L.xy(13, "D", False, y0)[1] + 20, "pines macho sueltos, a 6 filas", 11)

# ---------------- Cara de abajo (espejo) ----------------
y0 = Y_ABAJO
L.placa(True, y0, "2 · Cara de abajo: la de las soldaduras (en espejo)", "Dale la vuelta a la placa como a una página: lo que arriba estaba a la izquierda, ahora está a la derecha.")
L.pista([(2, "A"), (5, "A")], NAR, True, y0)
L.pista([(9, "A"), (13, "A")], ROJO, True, y0)
L.pista([(2, "B"), (2, "C"), (2, "G"), (13, "G")], NEGRO, True, y0)
for c, f, color in ((2, "A", NAR), (5, "A", NAR), (9, "A", ROJO), (13, "A", ROJO),
                    (2, "B", NEGRO), (2, "C", NEGRO), (2, "G", NEGRO), (13, "G", NEGRO)):
    L.soldadura(c, f, True, y0, color)
L.etiqueta(2, "A", True, y0, [("1+ (patita del pin)", "bold")], NAR, "der")
L.etiqueta(2, "B", True, y0, [("1−", "bold")], NEGRO, "der")
L.etiqueta(2, "C", True, y0, [("GND  · B2 y C2 unidas", "bold")], NEGRO, "der")
L.etiqueta(13, "A", True, y0, [("BUS+", "bold")], ROJO, "izq")
L.etiqueta(13, "G", True, y0, [("BUS−", "bold")], NEGRO, "izq")
xm, ym = L.xy(3.5, "A", True, y0)
L.texto(xm, ym - 47, "pata izquierda de la resistencia", 12, "middle", "bold", NAR)
xm, ym = L.xy(11, "A", True, y0)
L.texto(xm, ym - 47, "pata derecha de la resistencia", 12, "middle", "bold", ROJO)
xm, _ = L.xy(7.5, "H", True, y0)
L.texto(xm, L.abajo(y0) + 23, "hilo negro: de C2 baja a G2 y va por la fila G hasta G13", 12, "middle", "bold", NEGRO)

L.pintar_letras()
L.leyenda(860, "Las tres redes, cada una de un color. No se cruzan en ningún sitio.", [
    (NAR, "Naranja · entrada 1+ del ADALM2000. Está detrás de la resistencia: protegida."),
    (ROJO, "Rojo · BUS+. Es el lado del bus: entre esta red y la negra NUNCA puede haber continuidad."),
    (NEGRO, "Negro · masa: GND y 1− del ADALM2000, y BUS−.")],
    "Círculos grises: puntos de soldadura. Rejilla de 2,54 mm (14 × 8 agujeros: unos 36 × 20 mm).")
L.guardar(sys.argv[1])
