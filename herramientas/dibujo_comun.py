"""Lo común para dibujar placas perforadas en SVG.

Cada dibujo tiene la cara de arriba (componentes) y la de abajo (soldaduras),
en espejo. Los agujeros se nombran por columna (número) y fila (letra), que no
cambian al dar la vuelta a la placa. Cada red va de un color y sin cruces.
"""

NAR, ROJO, NEGRO = "#f07f13", "#d62728", "#1a1a1a"
PLACA, COBRE = "#ecdcb4", "#c98a4b"
ORO = "#e8c34a"


class Lienzo:
    def __init__(self, cols, filas, x0, ancho, alto, paso=30):
        self.P = paso
        self.cols = cols
        self.letras = "ABCDEFGHIJKL"[:filas]
        self.x0 = x0
        self.W, self.H = ancho, alto
        self.out = []
        self._letras = []

    def a(self, s):
        self.out.append(s)

    def xy(self, c, f, espejo, y0):
        x = self.x0 + ((self.cols - c) if espejo else (c - 1)) * self.P
        return x, y0 + self.letras.index(f) * self.P

    def borde_izq(self):
        return self.x0 - 25

    def borde_der(self):
        return self.x0 + (self.cols - 1) * self.P + 25

    def abajo(self, y0):
        """La y del borde inferior de la placa."""
        return y0 + (len(self.letras) - 1) * self.P + 25

    def texto(self, x, y, t, size=14, anchor="start", peso="normal", color="#222"):
        t = t.replace("&", "&amp;").replace("<", "&lt;")
        self.a(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{peso}" fill="{color}">{t}</text>')

    def caja(self, x, y, t, size=12, anchor="middle", color="#444"):
        """Texto con un fondo del color de la placa, para que no lo tapen los agujeros."""
        ancho = 0.58 * size * len(t)
        x1 = x - ancho / 2 if anchor == "middle" else (x - ancho if anchor == "end" else x)
        self.a(f'<rect x="{x1 - 4}" y="{y - size}" width="{ancho + 8}" height="{size + 6}" rx="3" fill="{PLACA}" opacity="0.95"/>')
        self.texto(x, y, t, size, anchor, color=color)

    def placa(self, espejo, y0, titulo, subtitulo):
        self.texto(self.W / 2, y0 - 100, titulo, 20, "middle", "bold")
        self.texto(self.W / 2, y0 - 78, subtitulo, 14, "middle", color="#555")
        x1, y1 = self.x0 - 25, y0 - 25
        self.a(f'<rect x="{x1}" y="{y1}" width="{(self.cols - 1) * self.P + 50}" height="{(len(self.letras) - 1) * self.P + 50}" rx="6" fill="{PLACA}" stroke="#a88f5a" stroke-width="2"/>')
        for c in range(1, self.cols + 1):
            x, _ = self.xy(c, "A", espejo, y0)
            self.texto(x, y1 - 6, str(c), 11, "middle", color="#666")
        for f in self.letras:
            _, y = self.xy(1, f, espejo, y0)
            lado = self.x0 - 15 if not espejo else self.x0 + (self.cols - 1) * self.P + 15
            self._letras.append((lado, y, f))
        for c in range(1, self.cols + 1):
            for f in self.letras:
                x, y = self.xy(c, f, espejo, y0)
                if espejo:
                    self.a(f'<circle cx="{x}" cy="{y}" r="9" fill="{COBRE}" opacity="0.55"/>')
                self.a(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#5a4a2a"/>')

    def pista(self, puntos, color, espejo, y0, ancho=9):
        for (c1, f1), (c2, f2) in zip(puntos, puntos[1:]):
            x1, y1 = self.xy(c1, f1, espejo, y0)
            x2, y2 = self.xy(c2, f2, espejo, y0)
            self.a(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{ancho}" stroke-linecap="round"/>')

    def soldadura(self, c, f, espejo, y0, color):
        x, y = self.xy(c, f, espejo, y0)
        self.a(f'<circle cx="{x}" cy="{y}" r="8" fill="#d9d9d9" stroke="{color}" stroke-width="3"/>')

    def etiqueta(self, c, f, espejo, y0, lineas, color, lado):
        """Texto fuera de la placa con una línea de puntos hasta el agujero. lado: 'izq' o 'der'."""
        x, y = self.xy(c, f, espejo, y0)
        borde = self.borde_izq() if lado == "izq" else self.borde_der()
        tx = borde - 22 if lado == "izq" else borde + 22
        self.a(f'<line x1="{x}" y1="{y}" x2="{tx + (8 if lado == "izq" else -8)}" y2="{y}" stroke="{color}" stroke-width="1.5" stroke-dasharray="4 3"/>')
        anchor = "end" if lado == "izq" else "start"
        for i, (t, peso) in enumerate(lineas):
            self.texto(tx, y + 5 + i * 17, t, 14, anchor, peso, color if i == 0 else "#444")

    def pin_macho(self, c, f, y0):
        xx, yy = self.xy(c, f, False, y0)
        self.a(f'<rect x="{xx - 8}" y="{yy - 8}" width="16" height="16" fill="#222"/>')
        self.a(f'<rect x="{xx - 3}" y="{yy - 3}" width="6" height="6" fill="{ORO}"/>')

    def tira_macho(self, c, filas, y0):
        """Tira de pines macho en una columna, por la cara de arriba."""
        x, ya = self.xy(c, filas[0], False, y0)
        _, yb = self.xy(c, filas[-1], False, y0)
        self.a(f'<rect x="{x - 13}" y="{ya - 14}" width="26" height="{yb - ya + 28}" rx="3" fill="#222"/>')
        for f in filas:
            xx, yy = self.xy(c, f, False, y0)
            self.a(f'<rect x="{xx - 3}" y="{yy - 3}" width="6" height="6" fill="{ORO}"/>')

    def pintar_letras(self):
        """Las letras de las filas, al final, para que queden encima de todo."""
        for lx, ly, f in self._letras:
            self.a(f'<rect x="{lx - 7}" y="{ly - 8}" width="14" height="15" rx="2" fill="{PLACA}"/>')
            self.texto(lx, ly + 4, f, 11, "middle", "bold", "#7a6a45")

    def leyenda(self, y, titulo, redes, nota):
        self.texto(60, y, titulo, 15, "start", "bold")
        for i, (color, t) in enumerate(redes):
            self.a(f'<rect x="60" y="{y + 16 + i * 26}" width="34" height="10" rx="3" fill="{color}"/>')
            self.texto(106, y + 26 + i * 26, t, 14)
        self.texto(60, y + 26 + len(redes) * 26 + 6, nota, 13, color="#555")

    def guardar(self, ruta):
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}" font-family="DejaVu Sans, Arial, sans-serif">',
               f'<rect width="{self.W}" height="{self.H}" fill="white"/>'] + self.out + ["</svg>"]
        with open(ruta, "w") as f:
            f.write("\n".join(svg) + "\n")
