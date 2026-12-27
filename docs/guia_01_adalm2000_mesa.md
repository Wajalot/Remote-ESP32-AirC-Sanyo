# Guía 1 · El ADALM2000 en la mesa

**Para qué:** antes de acercar el ADALM2000 al bus del aire, comprobamos en la mesa que mide bien y montamos el
«montaje de medida» que luego irá al bus. **En esta guía no se toca el aire acondicionado.**

**Cuánto se tarda:** una hora, sin prisa. Son dos pasos:

- **Paso A:** el ADALM2000 se mide a sí mismo (unos 20 minutos).
- **Paso B:** la Kiprim hace de bus y el ADALM2000 la mide (unos 30 minutos).

**La regla de oro:** un solo cambio cada vez, y se comprueba antes de seguir. Los ✅ te dicen qué tienes que ver. Si
algo no sale como dice la guía, para y me lo cuentas.

---

## 0. Lo que necesitas

| ✓ | Qué | Para qué |
|---|---|---|
| ☐ | ADALM2000, su cable USB y su mazo de cables de colores | Es el osciloscopio |
| ☐ | El PC con este proyecto abierto en VS Code | Para lanzar los programas |
| ☐ | Una protoboard | Para unir los cables sin soldar |
| ☐ | Una resistencia de **33 kΩ** | Protege el bus (ver 1.3). Si no tienes, vale una de 22 a 47 kΩ: dime cuál |
| ☐ | La Kiprim DC310S y sus dos cables con pinza de cocodrilo (rojo y negro) | Hace de bus en el paso B |
| ☐ | 2 cables dupont macho-macho | Para enganchar las pinzas de la Kiprim a la protoboard |
| ☐ | El polímetro SZ02 con sus puntas | Para comparar con lo que mide el ADALM2000 |
| ☐ | El comprobador LCR-MF9 | Para comprobar la resistencia |
| ☐ | Cinta aislante y tijeras | Para tapar las puntas de los cables que no se usan |

---

## 1. Conoce las piezas (cinco minutos de lectura)

### 1.1 La protoboard

Es una placa llena de agujeros. Por dentro, algunos agujeros están unidos con tiras de metal.

```
              a   b   c   d   e       f   g   h   i   j
   fila 10    o   o   o   o   o       o   o   o   o   o
   fila 11    o   o   o   o   o       o   o   o   o   o
              └───────┬───────┘       └───────┬───────┘
         estos 5 están unidos        estos 5 están unidos,
               entre sí              pero NO con los de la izquierda
```

- Las **filas** llevan número (1, 2, 3…) y las **columnas**, letra (a, b, c, d, e y, al otro lado del canal del
  centro, f, g, h, i, j).
- **Los cinco agujeros de una fila, de la «a» a la «e», están unidos por dentro.** Lo que pinches en la misma fila
  queda conectado, como si lo ataras.
- El canal del centro separa: la «a» de la fila 10 no está unida con la «f» de la fila 10.
- Las tiras largas de los bordes (marcadas + y −) no se usan en esta guía.

**En resumen: dos cables en la misma fila están conectados; en filas distintas, separados.** En esta guía solo se usa
el lado izquierdo (columnas «a» a «e»).

### 1.2 Los cables del ADALM2000

El mazo tiene **dos conectores**: uno pequeño de 10 pines (el analógico) y otro grande de 20 pines (el digital).
**El grande no se usa: desenchúfalo del ADALM2000.** Así sus cables no pueden tocar nada. Si tu mazo tiene un solo
conector de 30 pines, no pasa nada: tapa con cinta las puntas de todos los cables que no salen en la tabla de abajo.

Los 10 cables del conector pequeño:

| Color | Nombre | Qué es | ¿Se usa? |
|---|---|---|---|
| 🟠 Naranja | 1+ | La entrada del osciloscopio que mide | **Sí** |
| 🟠⚪ Naranja con raya blanca | 1− | La otra pata de esa entrada | **Sí** |
| ⚫ Negro (hay dos) | GND | La masa: el «cero» del que se miden las tensiones | **Sí, uno** |
| 🟡 Amarillo | W1 | Una salida del generador | Solo en el paso A |
| 🔵 Azul y 🔵⚪ azul con raya blanca | 2+ y 2− | El segundo canal del osciloscopio | No |
| 🔴 Rojo | V+ | Una fuente de +5 V | No |
| ⚪ Blanco | V− | Una fuente de −5 V | No |
| 🟡⚪ Amarillo con raya blanca | W2 | El segundo generador | No |

> ⚠️ **La Kiprim (y más adelante el bus) solo puede tocar el naranja, a través de la resistencia, y el negro con el
> naranja con raya blanca.** Nunca el amarillo, el rojo, el blanco ni el amarillo con raya blanca: son salidas del
> ADALM2000, y 16 V las romperían. Los programas, al arrancar, apagan siempre esas salidas, pero eso no las protege
> de una tensión que les llegue de fuera.

Los colores salen de la imagen oficial de Analog Devices
([adalm2000-pin-wires.png](https://media.githubusercontent.com/media/analogdevicesinc/system-level/main/docs/tools/m2k/images/adalm2000-pin-wires.png)).
Las puntas del mazo son macho: se pinchan directamente en la protoboard.

### 1.3 La resistencia de 33 kΩ

**Para qué sirve:** es como un grifo muy estrecho. Si algún día algo se cruza, por ella solo puede pasar un hilito de
corriente: con los 16,7 V del bus, medio miliamperio como mucho. Así el bus nunca se hunde por culpa nuestra, como
pasó el 9/12 con las puntas del polímetro.

**Lo que le cuesta a la medida:** casi nada. Al ADALM2000 le llega un 3 % menos de tensión, y el programa del paso B
mide cuánto exactamente y lo corrige.

**Cómo reconocerla** por las bandas de colores:

- Si tiene 4 bandas: naranja, naranja, naranja y dorada.
- Si tiene 5 bandas: naranja, naranja, negra, roja y marrón.

**Compruébala con el LCR-MF9:** pon sus patas en el zócalo y pulsa el botón. Tiene que marcar entre 31,3 y 34,7 kΩ.
Si no, no es la buena.

**Prepárala:** dobla las dos patas hacia abajo, en ángulo recto, de forma que las puntas queden a 4 agujeros de
distancia. Irá de la fila 10 a la fila 14.

### 1.4 ¿Y el PC enchufado a la red?

En la mesa da igual. La masa del ADALM2000 va a la tierra del enchufe por el USB, pero en este montaje nada más toca
esa tierra, así que no puede pasar corriente por ella. **En el bus real sí importará**, y por eso allí irá el portátil
a batería y desenchufado. Eso lo dirá la guía 2.

---

## 2. Paso A: el ADALM2000 se mide a sí mismo

**La idea:** su generador (el cable amarillo) saca unas tensiones conocidas, y su osciloscopio (el naranja) las mide.
Si lo que mide coincide con lo que saca, el aparato, el programa y los cables están bien.

**A1.** Si Scopy está abierto, ciérralo. Los programas y Scopy no pueden usar el ADALM2000 a la vez.

**A2.** Enchufa el ADALM2000 al PC con su cable USB.
✅ Se enciende su luz.

**A3.** Desenchufa del ADALM2000 el conector **grande** del mazo (el de 20 pines). Deja puesto el pequeño.

**A4.** Con cinta aislante, tapa la punta de estos cables, cada uno por separado: el azul, el azul con raya, el rojo,
el blanco, el amarillo con raya y **uno** de los dos negros.
✅ Quedan sin tapar solo cuatro: el naranja, el naranja con raya, un negro y el amarillo.

**A5.** Pincha el **naranja** en el agujero **a10** (columna a, fila 10).

**A6.** Pincha el **amarillo** en el **b10**.
✅ El naranja y el amarillo están en la fila 10, así que están unidos.

**A7.** Pincha el **negro** en el **a20**.

**A8.** Pincha el **naranja con raya blanca** en el **b20**.
✅ Los dos están en la fila 20, así que están unidos.

Así tiene que quedar:

```
              a          b          c    d    e
   fila 10  [naranja] [amarillo]    o    o    o     ← unidos: el generador entra en el osciloscopio
   fila 11    o          o          o    o    o
     ...                (filas 11 a 19 vacías)
   fila 19    o          o          o    o    o
   fila 20  [negro]   [nar/raya]    o    o    o     ← unidos: la otra pata del osciloscopio, a la masa
```

**A9.** Repasa:
✅ Las filas 11 a 19 están vacías y no hay nada más pinchado en la protoboard.

**A10.** Lanza el programa. Tienes dos maneras:

- Dime «paso A montado» y lo lanzo yo.
- O, en el terminal de VS Code, desde la carpeta del proyecto:

  ```
  python3 herramientas/m2k_autoprueba.py
  ```

**A11.** Tiene que salir algo así (los decimales cambiarán un poco):

```
ADALM2000 encontrado. Calibrando (tarda unos segundos)...
  Tensión fija de 3,00 V: mide 3,004 V  ->  BIEN
  Tensión fija de -3,00 V: mide -2,998 V  ->  BIEN
  Onda de 1000 Hz y 2 V de pico: mide 1000,0 Hz y 1,995 V de pico  ->  BIEN
Salidas apagadas.

TODO BIEN: el ADALM2000 mide lo que genera. Puedes pasar al paso B.
```

✅ Tres BIEN y «TODO BIEN». Si sale algún MAL, mira la tabla del apartado 4.

---

## 3. Paso B: la Kiprim hace de bus

**La idea:** la Kiprim, a 16,7 V, hace el papel del bus. Montamos el montaje de medida definitivo, con la resistencia,
y comparamos lo que mide el ADALM2000 con lo que marca el polímetro.

**B1.** Enciende la Kiprim con **la salida apagada (OFF)**. Pon **16,70 V** y el límite de corriente a **0,050 A**,
desde el panel o con KiBarra, como sueles.
✅ La pantalla dice 16,70 V y 0,050 A, y la salida está apagada.

**B2.** Saca el **amarillo** del b10 y tapa su punta con cinta aislante.
✅ En la fila 10 solo queda el naranja.

**B3.** Pon la **resistencia** de 33 kΩ con una pata en el **b10** y la otra en el **b14**.
✅ Una pata está en la fila 10, junto al naranja, y la otra en la fila 14.

**B4.** Pincha un cable dupont en el **e14** y otro en el **e20**. Sus otras puntas quedan al aire: ahí irán las
pinzas.

**B5.** Conecta los cables de la Kiprim a sus bornes: el rojo en el rojo (+) y el negro en el negro (−). Si tiene un
tercer borne, verde o con el símbolo de tierra, no se usa.

**B6.** Engancha la **pinza roja** a la punta del dupont del **e14**, y la **pinza negra** a la del **e20**.
✅ Las dos pinzas no se tocan entre sí ni tocan ningún otro cable.

Así tiene que quedar:

```
              a          b          c    d    e
   fila 10  [naranja] [resist. ┐]   o    o    o          ← entrada del osciloscopio (1+)
   fila 11    o       [   |    ]    o    o    o
   fila 12    o       [   |    ]    o    o    o          ← la resistencia de 33 kΩ, de b10 a b14
   fila 13    o       [   |    ]    o    o    o
   fila 14    o       [resist. ┘]   o    o  [dupont]──── pinza ROJA de la Kiprim (+)
     ...                (filas 15 a 19 vacías)
   fila 20  [negro]   [nar/raya]    o    o  [dupont]──── pinza NEGRA de la Kiprim (−)
```

**B7.** Repasa con el dedo, fila a fila:

- ✅ Fila 10: el naranja y una pata de la resistencia. Nada más.
- ✅ Fila 14: la otra pata de la resistencia y el dupont de la pinza roja. Nada más.
- ✅ Fila 20: el negro, el naranja con raya y el dupont de la pinza negra.
- ✅ El amarillo, tapado y fuera de la protoboard.
- ✅ La salida de la Kiprim, apagada.

**B8.** Prepara el polímetro: la rueda en **AUTO**, la punta negra en el agujero **COM** y la roja en el **V**.
**Nunca en el agujero A.**

**B9.** Lanza el programa. **Este lo lanzas tú**, porque te va haciendo preguntas. En el terminal de VS Code, desde la
carpeta del proyecto:

```
python3 herramientas/m2k_mesa.py
```

El programa te irá pidiendo esto, por orden:

1. Que compruebes que la salida de la Kiprim está apagada y pulses Intro. Entonces calibra el ADALM2000.
2. Que pongas la Kiprim a 16,70 V y enciendas la salida.
   - Toca con la punta roja del polímetro el metal del borne rojo de la Kiprim, y con la negra el del negro.
   - Escribe el número que marca (por ejemplo, 16,71) y pulsa Intro.
3. Lo mismo, a 8,00 V.
4. Que apagues la salida y pulses Intro.

Mientras la salida está encendida, mira la pantalla de la Kiprim:
✅ La corriente marca 0,000 A, o casi. El montaje gasta unos 16 µA, que no se ven. Si marca más, o si se enciende el
aviso de límite de corriente (CC), apaga la salida: algo está en corto.

**B10.** Al final sale una tabla como esta:

```
=== Resultado ===
 Polímetro   ADALM2000   Corregido
     0,00 V      0,002 V      0,002 V
    16,71 V     16,180 V     16,710 V
     8,01 V      7,756 V      8,010 V
     0,00 V      0,001 V      0,001 V

Factor de corrección: 1,0328 (con 33 kΩ se esperaba más o menos 1,033)
...
TODO BIEN: el montaje mide como el polímetro. Está listo para el bus.
```

✅ La columna «Corregido» coincide con el polímetro y sale «TODO BIEN». El factor se guarda solo en
`herramientas/calibracion_m2k.json`, para la guía 2.

**B11.** Para acabar: apaga la salida de la Kiprim y suelta las dos pinzas de los dupont.
**No desmontes la protoboard:** la resistencia y los cables naranja, naranja con raya y negro forman el montaje que
irá al bus. Guárdala tal cual.

---

## 4. Si algo va mal

| Lo que pasa | Qué hacer |
|---|---|
| «No encuentro el ADALM2000» | Mira que la luz esté encendida y que Scopy esté cerrado. Desenchufa el USB, espera 5 segundos y vuelve a enchufarlo |
| Paso A: todo mide casi 0 V | El amarillo y el naranja no están en la misma fila, o el negro y el naranja con raya no lo están |
| Paso A: mide valores raros o que bailan | Algún cable no está pinchado hasta el fondo. Empújalo |
| Paso B: «¡ALTO! El ADALM2000 ve más de 22 V» | Apaga la salida de la Kiprim. Mira que pusiste 16,70 V y no otra cosa |
| Paso B: con la salida encendida lee casi 0 | ¿Está la pinza roja en el dupont del e14? ¿Va la resistencia de la fila 10 a la 14? ¿Está la salida encendida de verdad? |
| Paso B: el factor sale lejos de 1,03 | La resistencia no es de 33 kΩ. Mídela con el LCR-MF9 y dime cuánto marca |
| La Kiprim marca corriente o se enciende CC | Algo está en corto. Apaga la salida y repasa el paso B7 |

En esta guía no puede pasarle nada al aire: no se toca. La Kiprim limita la corriente a 50 mA y la entrada del
ADALM2000 aguanta 25 V. Lo único que sí podría romperse es una salida del ADALM2000, si le llegara la Kiprim: por eso
el amarillo sale y se tapa en el paso B.

---

## 5. Después

Con los dos pasos en «TODO BIEN» viene la **guía 2: el bus real**. Se conecta este mismo montaje al mando de pared,
con el aire desconectado en el cuadro, y se captura lo que pasa por el bus en reposo y al pulsar botones.

Antes hace falta el **ladrón en Y** para el conector RCU TMNL del mando. Para hacerlo necesito saber la distancia entre
sus dos pines (mídela con una regla, o mándame una foto de cerca con una regla al lado).
