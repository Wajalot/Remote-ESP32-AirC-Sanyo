"""Genera el dibujo de la placa perforada del adaptador de medida.

Uso:  python3 herramientas/dibujo_adaptador.py docs/adaptador_medida.svg

Rejilla de 14 columnas (1-14) y 8 filas (A-H), paso de 2,54 mm.
Arriba, la cara de los componentes; abajo, la de las soldaduras, en espejo.
"""
import sys

P = 30
COLS, FILAS = 14, 8
LETRAS = "ABCDEFGH"
NAR, ROJO, NEGRO = "#f07f13", "#d62728", "#1a1a1a"
PLACA, COBRE = "#ecdcb4", "#c98a4b"

X0 = 250
Y_ARRIBA, Y_ABAJO = 120, 520
W, H = 1010, 1000

out = []
LETRAS_PENDIENTES = []
def a(s): out.append(s)

def xy(c, f, espejo, y0):
    x = X0 + ((COLS - c) if espejo else (c - 1)) * P
    return x, y0 + LETRAS.index(f) * P

def texto(x, y, t, size=14, anchor="start", peso="normal", color="#222"):
    t = t.replace("&", "&amp;").replace("<", "&lt;")
    a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{peso}" fill="{color}">{t}</text>')

def caja(x, y, t, size=12, anchor="middle", color="#444"):
    ancho = 0.58 * size * len(t)
    x1 = x - ancho / 2 if anchor == "middle" else (x - ancho if anchor == "end" else x)
    a(f'<rect x="{x1 - 4}" y="{y - size}" width="{ancho + 8}" height="{size + 6}" rx="3" fill="{PLACA}" opacity="0.95"/>')
    texto(x, y, t, size, anchor, color=color)

def placa(espejo, y0, titulo, subtitulo):
    texto(W / 2, y0 - 100, titulo, 20, "middle", "bold")
    texto(W / 2, y0 - 78, subtitulo, 14, "middle", color="#555")
    x1, y1 = X0 - 25, y0 - 25
    a(f'<rect x="{x1}" y="{y1}" width="{(COLS - 1) * P + 50}" height="{(FILAS - 1) * P + 50}" rx="6" fill="{PLACA}" stroke="#a88f5a" stroke-width="2"/>')
    for c in range(1, COLS + 1):
        x, _ = xy(c, "A", espejo, y0)
        texto(x, y1 - 6, str(c), 11, "middle", color="#666")
    for f in LETRAS:
        _, y = xy(1, f, espejo, y0)
        lado = X0 - 15 if not espejo else X0 + (COLS - 1) * P + 15
        LETRAS_PENDIENTES.append((lado, y, f))
    for c in range(1, COLS + 1):
        for f in LETRAS:
            x, y = xy(c, f, espejo, y0)
            if espejo:
                a(f'<circle cx="{x}" cy="{y}" r="9" fill="{COBRE}" opacity="0.55"/>')
            a(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#5a4a2a"/>')

def pista(puntos, color, espejo, y0, ancho=9):
    for (c1, f1), (c2, f2) in zip(puntos, puntos[1:]):
        x1, y1 = xy(c1, f1, espejo, y0)
        x2, y2 = xy(c2, f2, espejo, y0)
        a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{ancho}" stroke-linecap="round"/>')

def soldadura(c, f, espejo, y0, color):
    x, y = xy(c, f, espejo, y0)
    a(f'<circle cx="{x}" cy="{y}" r="8" fill="#d9d9d9" stroke="{color}" stroke-width="3"/>')

def etiqueta(c, f, espejo, y0, lineas, color, lado):
    """lado: 'izq' o 'der' respecto a la placa dibujada."""
    x, y = xy(c, f, espejo, y0)
    borde = X0 - 25 if lado == "izq" else X0 + (COLS - 1) * P + 25
    tx = borde - 22 if lado == "izq" else borde + 22
    a(f'<line x1="{x}" y1="{y}" x2="{tx + (8 if lado == "izq" else -8)}" y2="{y}" stroke="{color}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    anchor = "end" if lado == "izq" else "start"
    for i, (t, peso) in enumerate(lineas):
        texto(tx, y + 5 + i * 17, t, 14, anchor, peso, color if i == 0 else "#444")

# ---------------- Cara de arriba ----------------
y0 = Y_ARRIBA
placa(False, y0, "1 · Cara de arriba: la de los componentes", "Así la ves al montar. La tira de 3 pines, la resistencia y los dos pines sueltos van por este lado.")
# Tira de 3 pines macho en la columna 2, filas A-C (el mazo del ADALM2000 acaba en hembra)
x, ya = xy(2, "A", False, y0); _, yc = xy(2, "C", False, y0)
a(f'<rect x="{x - 13}" y="{ya - 14}" width="26" height="{yc - ya + 28}" rx="3" fill="#222"/>')
for f in "ABC":
    xx, yy = xy(2, f, False, y0)
    a(f'<rect x="{xx - 3}" y="{yy - 3}" width="6" height="6" fill="#e8c34a"/>')
etiqueta(2, "A", False, y0, [("1+  · cable naranja", "bold")], NAR, "izq")
etiqueta(2, "B", False, y0, [("1−  · naranja con raya", "bold")], NEGRO, "izq")
etiqueta(2, "C", False, y0, [("GND · cable negro", "bold")], NEGRO, "izq")
caja(xy(2, "C", False, y0)[0] + 50, yc + 50, "tira de 3 pines macho")
# Resistencia de A5 a A9
x5, y = xy(5, "A", False, y0); x9, _ = xy(9, "A", False, y0)
a(f'<line x1="{x5}" y1="{y}" x2="{x9}" y2="{y}" stroke="#888" stroke-width="3"/>')
a(f'<rect x="{x5 + 22}" y="{y - 11}" width="{x9 - x5 - 44}" height="22" rx="9" fill="#e9c89a" stroke="#9c7a4a"/>')
for i, col in enumerate(["#f07f13", "#f07f13", "#f07f13", "#c9a227"]):
    bx = x5 + 32 + i * 17 + (10 if i == 3 else 0)
    a(f'<rect x="{bx}" y="{y - 11}" width="6" height="22" fill="{col}"/>')
caja((x5 + x9) / 2, y + 50, "resistencia de 33 kΩ")
caja((x5 + x9) / 2, y + 66, "(naranja, naranja, naranja, dorada)", 11, color="#666")
# Pines macho en A13 y G13
for f, color, lineas in (("A", ROJO, [("BUS+", "bold"), ("Kiprim + · luego, bus R1 (blanco)", "normal")]),
                          ("G", NEGRO, [("BUS−", "bold"), ("Kiprim − · luego, bus R2 (negro)", "normal")])):
    xx, yy = xy(13, f, False, y0)
    a(f'<rect x="{xx - 8}" y="{yy - 8}" width="16" height="16" fill="#222"/>')
    a(f'<rect x="{xx - 3}" y="{yy - 3}" width="6" height="6" fill="#e8c34a"/>')
    etiqueta(13, f, False, y0, lineas, color, "der")
caja(xy(13, "D", False, y0)[0] - 75, xy(13, "D", False, y0)[1] + 20, "pines macho sueltos, a 6 filas", 11)

# ---------------- Cara de abajo (espejo) ----------------
y0 = Y_ABAJO
placa(True, y0, "2 · Cara de abajo: la de las soldaduras (en espejo)", "Dale la vuelta a la placa como a una página: lo que arriba estaba a la izquierda, ahora está a la derecha.")
pista([(2, "A"), (5, "A")], NAR, True, y0)
pista([(9, "A"), (13, "A")], ROJO, True, y0)
pista([(2, "B"), (2, "C"), (2, "G"), (13, "G")], NEGRO, True, y0)
for c, f, color in ((2, "A", NAR), (5, "A", NAR), (9, "A", ROJO), (13, "A", ROJO),
                    (2, "B", NEGRO), (2, "C", NEGRO), (2, "G", NEGRO), (13, "G", NEGRO)):
    soldadura(c, f, True, y0, color)
etiqueta(2, "A", True, y0, [("1+ (patita del pin)", "bold")], NAR, "der")
etiqueta(2, "B", True, y0, [("1−", "bold")], NEGRO, "der")
etiqueta(2, "C", True, y0, [("GND  · B2 y C2 unidas", "bold")], NEGRO, "der")
etiqueta(13, "A", True, y0, [("BUS+", "bold")], ROJO, "izq")
etiqueta(13, "G", True, y0, [("BUS−", "bold")], NEGRO, "izq")
xm, ym = xy(3.5, "A", True, y0)
texto(xm, ym - 47, "pata izquierda de la resistencia", 12, "middle", "bold", NAR)
xm, ym = xy(11, "A", True, y0)
texto(xm, ym - 47, "pata derecha de la resistencia", 12, "middle", "bold", ROJO)
xm, _ = xy(7.5, "H", True, y0)
texto(xm, y0 + 7 * P + 48, "hilo negro: de C2 baja a G2 y va por la fila G hasta G13", 12, "middle", "bold", NEGRO)

for lx, lyy, f in LETRAS_PENDIENTES:
    a(f'<rect x="{lx - 7}" y="{lyy - 8}" width="14" height="15" rx="2" fill="{PLACA}"/>')
    texto(lx, lyy + 4, f, 11, "middle", "bold", "#7a6a45")

# ---------------- Leyenda ----------------
ly = 860
texto(60, ly, "Las tres redes, cada una de un color. No se cruzan en ningún sitio.", 15, "start", "bold")
for i, (color, t) in enumerate([
        (NAR, "Naranja · entrada 1+ del ADALM2000. Está detrás de la resistencia: protegida."),
        (ROJO, "Rojo · BUS+. Es el lado del bus: entre esta red y la negra NUNCA puede haber continuidad."),
        (NEGRO, "Negro · masa: GND y 1− del ADALM2000, y BUS−.")]):
    a(f'<rect x="60" y="{ly + 16 + i * 26}" width="34" height="10" rx="3" fill="{color}"/>')
    texto(106, ly + 26 + i * 26, t, 14)
texto(60, ly + 110, "Círculos grises: puntos de soldadura. Rejilla de 2,54 mm (14 × 8 agujeros: unos 36 × 20 mm).", 13, color="#555")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="white"/>'] + out + ["</svg>"]
open(sys.argv[1], "w").write("\n".join(svg) + "\n")
