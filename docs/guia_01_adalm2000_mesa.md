# Guía 1 · El ADALM2000 en la mesa

**Para qué:** antes de acercar el ADALM2000 al bus del aire, comprobamos en la mesa que mide bien y soldamos el
**adaptador de medida**, la placa que luego irá al bus. **En esta guía no se toca el aire acondicionado.**

**Cuánto se tarda:** una hora y media, sin prisa. Son tres partes:

- **Paso A:** el ADALM2000 se mide a sí mismo, sin placa (unos 15 minutos).
- **El adaptador:** soldar la placa perforada y comprobarla (unos 45 minutos).
- **Paso B:** la Kiprim hace de bus y el ADALM2000 la mide a través del adaptador (unos 30 minutos).

**La regla de oro:** un solo cambio cada vez, y se comprueba antes de seguir. Los ✅ te dicen qué tienes que ver. Si
algo no sale como dice la guía, para y me lo cuentas.

---

## 0. Lo que necesitas

| ✓ | Qué | Para qué |
|---|---|---|
| ☐ | ADALM2000, su cable USB y su mazo de cables de colores | Es el osciloscopio |
| ☐ | El PC con este proyecto abierto en VS Code | Para lanzar los programas |
| ☐ | 2 cables dupont **hembra-hembra** | Para el paso A (si no tienes, mira A4) |
| ☐ | Un trozo de placa perforada de islas, de 14 × 8 agujeros como mínimo | La base del adaptador |
| ☐ | **1 resistencia de 33 kΩ** | Protege el bus (ver 1.3) |
| ☐ | Un trozo de tira de pines **hembra** de 3 posiciones | Donde se enchufan los cables del ADALM2000 |
| ☐ | 2 pines **macho** sueltos, cortados de una tira | Donde se engancha la Kiprim (y luego, el bus) |
| ☐ | Unos 6 cm de cable fino negro (sirve el de silicona de 24 AWG) | Para unir la masa por detrás |
| ☐ | Soldador, estaño, alicate de corte y rotulador | Para montar el adaptador |
| ☐ | La Kiprim DC310S y sus dos cables con pinza de cocodrilo (rojo y negro) | Hace de bus en el paso B |
| ☐ | El polímetro SZ02 con sus puntas, y un cable dupont macho-macho | Para comprobar la placa y comparar medidas |
| ☐ | El comprobador LCR-MF9 | Para comprobar la resistencia |
| ☐ | Cinta aislante y tijeras | Para tapar las puntas de los cables que no se usan |

En total, **tres componentes**: la resistencia, el trozo de tira hembra y los dos pines macho. Más el cable negro.

---

## 1. Conoce las piezas (cinco minutos de lectura)

### 1.1 La placa perforada

Es una placa con agujeros en rejilla, a 2,54 mm. Por una cara (la de abajo) cada agujero tiene una **isla** de cobre
redonda, **suelta**: no está unida a ninguna otra. Las uniones las hacemos nosotros, por detrás, con estaño, con las
patas de los componentes o con cable.

> ⚠️ Si tu placa tiene **tiras** de cobre largas, que unen filas enteras, en lugar de islas redondas, dímelo antes de
> soldar: el dibujo es para placa de islas.

**El truco del espejo:** al dar la vuelta a la placa para soldar, lo que veías a la izquierda queda a la derecha, como
al girar la página de un libro. Por eso el dibujo trae las dos caras, y la guía nombra los agujeros por su **columna
(1 a 14) y su fila (A a H)**, que no cambian al darle la vuelta. **Marca con rotulador la esquina A1** en las dos
caras antes de empezar.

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
Las puntas del mazo son macho.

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

### 1.4 ¿Y el PC enchufado a la red?

En la mesa da igual. La masa del ADALM2000 va a la tierra del enchufe por el USB, pero en este montaje nada más toca
esa tierra, así que no puede pasar corriente por ella. **En el bus real sí importará**, y por eso allí irá el portátil
a batería y desenchufado. Eso lo dirá la guía 2.

---

## 2. Paso A: el ADALM2000 se mide a sí mismo

**La idea:** su generador (el cable amarillo) saca unas tensiones conocidas, y su osciloscopio (el naranja) las mide.
Si lo que mide coincide con lo que saca, el aparato, el programa y los cables están bien. Para esto no hace falta
placa: basta con unir dos parejas de cables.

**A1.** Si Scopy está abierto, ciérralo. Los programas y Scopy no pueden usar el ADALM2000 a la vez.

**A2.** Enchufa el ADALM2000 al PC con su cable USB.
✅ Se enciende su luz.

**A3.** Desenchufa del ADALM2000 el conector **grande** del mazo (el de 20 pines). Deja puesto el pequeño.

**A4.** Une las dos parejas con los dupont hembra-hembra:

- **Primer dupont:** en una punta, el **amarillo**; en la otra, el **naranja**.
- **Segundo dupont:** en una punta, el **negro**; en la otra, el **naranja con raya blanca**.

Si no tienes dupont hembra-hembra: corta de la tira hembra dos trozos de 2 posiciones y, por debajo, une con estaño
las dos patitas de cada trozo. Cada trozo hace de puente: en uno van amarillo y naranja, y en el otro, negro y naranja
con raya.

```
   amarillo (W1) ──[ dupont H-H ]── naranja (1+)                 ← el generador entra en el osciloscopio
   negro (GND)   ──[ dupont H-H ]── naranja con raya (1−)        ← la otra pata del osciloscopio, a la masa
```

**A5.** Con cinta aislante, tapa la punta de los cables que quedan sueltos, cada uno por separado: el azul, el azul con
raya, el rojo, el blanco, el amarillo con raya y el otro negro.
✅ No queda ninguna punta metálica al aire.

**A6.** Lanza el programa. Tienes dos maneras:

- Dime «paso A montado» y lo lanzo yo.
- O, en el terminal de VS Code, desde la carpeta del proyecto:

  ```
  python3 herramientas/m2k_autoprueba.py
  ```

**A7.** Tiene que salir algo así (los decimales cambiarán un poco):

```
ADALM2000 encontrado. Calibrando (tarda unos segundos)...
  Tensión fija de 3,00 V: mide 3,004 V  ->  BIEN
  Tensión fija de -3,00 V: mide -2,998 V  ->  BIEN
  Onda de 1000 Hz y 2 V de pico: mide 1000,0 Hz y 1,995 V de pico  ->  BIEN
Salidas apagadas.

TODO BIEN: el ADALM2000 mide lo que genera. Puedes pasar al paso B.
```

✅ Tres BIEN y «TODO BIEN». Si sale algún MAL, mira la tabla del apartado 5.

**A8.** Quita los dos dupont y tapa con cinta la punta del amarillo: en lo que sigue ya no se usa.

---

## 3. El adaptador de medida

Es una placa pequeña con tres cosas: una tira hembra donde se enchufan los cables del ADALM2000, la resistencia de
33 kΩ y dos pines macho donde se engancha la Kiprim, y más adelante el bus. El dibujo tiene las dos caras, con cada
unión de su color. No hay ningún cruce.

![Adaptador de medida: cara de arriba y cara de abajo](adaptador_medida.svg)

Las tres uniones, o «redes»:

- **Naranja:** del agujero **A2** (el 1+ de la tira hembra) a la pata izquierda de la resistencia, en el **A5**.
- **Roja:** de la pata derecha de la resistencia, en el **A9**, al pin **BUS+**, en el **A13**.
- **Negra:** **B2** y **C2** unidos (el 1− y el GND de la tira hembra), y un cable que baja hasta **G2** y va por la
  fila G hasta el pin **BUS−**, en el **G13**.

**S1.** Corta un trozo de placa de 14 × 8 agujeros como mínimo, o usa una esquina de una placa más grande. Marca con
rotulador la esquina **A1** por las dos caras.

**S2.** Corta de la tira hembra un trozo de **3 posiciones**. Las tiras hembra se cortan por el centro de una
posición, que se pierde: corta por la cuarta. Lima el corte si queda rebaba.

**S3.** Pon la tira hembra por la **cara de arriba**, en **A2, B2 y C2**. Dale la vuelta y suelda **solo la del
medio (B2)**. Mira que la tira esté recta y pegada a la placa; si no, calienta y recolócala. Después suelda **A2** y
**C2**.
✅ Tres soldaduras brillantes, en forma de volcán pequeño.

> ⚠️ **A2 y B2 no pueden quedar unidas por el estaño.** A2 es la entrada que mide y B2 es la masa. Mira el hueco
> entre las dos con buena luz.

**S4.** Une **B2 con C2** con una gota de estaño que cubra las dos islas.
✅ B2 y C2 unidas; A2 sigue separada.

**S5.** Corta de la tira macho **dos pines sueltos**. Mete cada uno por la cara de arriba, con la parte corta hacia
abajo: uno en **A13** (BUS+) y otro en **G13** (BUS−). Suéldalos por detrás. Escribe con rotulador, al lado, «+» y
«−».

**S6.** Comprueba la resistencia con el LCR-MF9 (entre 31,3 y 34,7 kΩ). Dobla sus patas en ángulo recto para que
entren en **A5** y **A9**, y métela por la cara de arriba, tumbada y pegada a la placa.

**S7.** Por detrás, **dobla la pata que sale por A5** y llévala, pegada a la placa, por encima de A4 y A3, hasta la
patita de la tira hembra en **A2**. Suéldala en **A5** y en **A2**, y corta lo que sobre.
✅ La pata hace de pista naranja, de A5 a A2.

**S8.** Por detrás, **dobla la pata que sale por A9** y llévala por encima de A10, A11 y A12 hasta el pin de
**A13**. Suéldala en **A9** y en **A13**, y corta lo que sobre.
✅ La pata hace de pista roja, de A9 a A13.

**S9.** El cable negro: pela 3 mm de cada punta. Suelda una punta en **C2**, sobre la soldadura que ya hay. Llévalo
por detrás, pegado a la placa, bajando por la columna 2 hasta G2 y luego por la fila G hasta **G13**, y suelda ahí la
otra punta, junto al pin.
✅ El cable negro va de C2 a G13 y no toca las pistas de la fila A.

**S10.** Compara la placa con el dibujo, cara por cara. Después, **comprueba con el polímetro**. La placa no está
conectada a nada, así que aquí sí se puede medir resistencia y continuidad. Pon el polímetro en el modo de
resistencia o continuidad. Para tocar un agujero de la tira hembra, mete en él la punta de un dupont macho y toca la
otra punta del dupont.

| Entre | Tiene que marcar | Si no |
|---|---|---|
| Pin **BUS+** (A13) y pin **BUS−** (G13) | **Nada** (OL, sin pitido) | ⚠️ Hay un corto: no sigas, busca estaño de más |
| Pin **BUS+** y agujero **1+** (A2) de la tira | Entre 31 y 35 kΩ | Revisa las soldaduras de A2, A5, A9 y A13 |
| Pin **BUS−** y agujero **GND** (C2) | Pitido, casi 0 Ω | Revisa el cable negro |
| Pin **BUS−** y agujero **1−** (B2) | Pitido, casi 0 Ω | Revisa la gota de B2 a C2 |
| Agujero **1+** (A2) y agujero **GND** (C2) | **Nada** (OL, sin pitido) | ⚠️ A2 está unida a la masa: mira el hueco entre A2 y B2 |

✅ Las cinco medidas salen como dice la tabla. El adaptador está listo.

---

## 4. Paso B: la Kiprim hace de bus

**La idea:** la Kiprim, a 16,7 V, hace el papel del bus. Se mide a través del adaptador y se compara lo que marca el
ADALM2000 con lo que marca el polímetro.

**B1.** Enciende la Kiprim con **la salida apagada (OFF)**. Pon **16,70 V** y el límite de corriente a **0,050 A**,
desde el panel o con KiBarra, como sueles.
✅ La pantalla dice 16,70 V y 0,050 A, y la salida está apagada.

**B2.** Enchufa los cables del ADALM2000 en la tira hembra del adaptador:

- el **naranja** en **A2** (1+);
- el **naranja con raya blanca** en **B2** (1−);
- el **negro** en **C2** (GND).

✅ Son los tres agujeros de la tira, de arriba abajo: naranja, naranja con raya, negro. El amarillo sigue tapado.

**B3.** Conecta los cables de la Kiprim a sus bornes: el rojo en el rojo (+) y el negro en el negro (−). Si tiene un
tercer borne, verde o con el símbolo de tierra, no se usa.

**B4.** Engancha la **pinza roja** al pin **BUS+** (A13) y la **pinza negra** al pin **BUS−** (G13).
✅ Las dos pinzas no se tocan entre sí. Los pines están separados 15 mm justo para eso.

**B5.** Repasa:

- ✅ Naranja en A2, naranja con raya en B2, negro en C2.
- ✅ Pinza roja en BUS+, pinza negra en BUS−.
- ✅ El amarillo y los demás cables sueltos, tapados.
- ✅ La salida de la Kiprim, apagada.

**B6.** Prepara el polímetro para medir tensión: la rueda en **AUTO**, la punta negra en el agujero **COM** y la roja
en el **V**. **Nunca en el agujero A.**

**B7.** Lanza el programa. **Este lo lanzas tú**, porque te va haciendo preguntas. En el terminal de VS Code, desde la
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

**B8.** Al final sale una tabla como esta:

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

**B9.** Para acabar: apaga la salida de la Kiprim y suelta las dos pinzas. Guarda el adaptador: es el que irá al bus.

---

## 5. Si algo va mal

| Lo que pasa | Qué hacer |
|---|---|
| «No encuentro el ADALM2000» | Mira que la luz esté encendida y que Scopy esté cerrado. Desenchufa el USB, espera 5 segundos y vuelve a enchufarlo |
| Paso A: todo mide casi 0 V | El amarillo y el naranja no están en el mismo dupont, o el negro y el naranja con raya no lo están |
| Paso A: mide valores raros o que bailan | Alguna punta no está metida hasta el fondo en el dupont. Empújala |
| Paso B: «¡ALTO! El ADALM2000 ve más de 22 V» | Apaga la salida de la Kiprim. Mira que pusiste 16,70 V y no otra cosa |
| Paso B: con la salida encendida lee casi 0 | ¿Están las pinzas en los pines? ¿Está el naranja en A2? ¿Está la salida encendida de verdad? Repite las medidas de S10 |
| Paso B: el factor sale lejos de 1,03 | La resistencia no es de 33 kΩ. Mídela con el LCR-MF9 y dime cuánto marca |
| La Kiprim marca corriente o se enciende CC | Algo está en corto. Apaga la salida y repite las medidas de S10 |

En esta guía no puede pasarle nada al aire: no se toca. La Kiprim limita la corriente a 50 mA y la entrada del
ADALM2000 aguanta 25 V. Lo único que sí podría romperse es una salida del ADALM2000 si le llegara la Kiprim: por eso
el amarillo se tapa después del paso A.

---

## 6. Después

Con el paso A, el adaptador y el paso B en «TODO BIEN», viene la **guía 2: el bus real**. Se conecta el adaptador al
mando de pared, con el aire desconectado en el cuadro, y se captura lo que pasa por el bus en reposo y al pulsar
botones.

Antes hace falta el **ladrón en Y** para el conector RCU TMNL del mando, que acabará en los pines BUS+ y BUS− del
adaptador. Para hacerlo necesito saber la distancia entre los dos pines del conector (mídela con una regla, o mándame
una foto de cerca con una regla al lado).
