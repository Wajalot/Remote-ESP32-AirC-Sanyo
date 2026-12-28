# Investigación y hallazgos (8 y 9 de diciembre de 2026)

Todo lo averiguado antes de crear el proyecto: qué equipo es, qué opciones había, qué dice el manual y qué se ha
medido. Las fotos están en `../media/` y las páginas del manual en `../manual/paginas/`.

## 1. El punto de partida

- Climatizador de conductos Sanyo: la unidad interior está en el falso techo del baño y la exterior en la azotea.
- Se maneja solo con un mando de pared Sanyo **RCS-SH80AG**, unido por **dos cables**. No tiene receptor de IR.
- Objetivo: manejarlo desde Home Assistant. Con encender y apagar ya basta; lo ideal es también modo, temperatura y
  ventilador.

## 2. Opciones que se valoraron

| Camino | Qué controla | Dificultad | Coste | Decisión |
|---|---|---|---|---|
| Relé o ESP32 en el conector **T10** de la placa interior | Encender y apagar, y leer si está en marcha | Baja (hay que abrir la unidad del techo) | 10–20 € | **Plan B** |
| **Pasarela Intesis** (HMS) en el bus | Todo | Baja | Cientos de € (precio sin comprobar) | Descartada de momento |
| **ESP32 propio en el bus R1/R2** | Todo | Alta: descifrar el protocolo desde cero | ~10 € y mucho tiempo | **Elegida, por aprender** |

- **Los dos cables del mando no son un interruptor:** son un bus digital que lleva alimentación y datos. Un relé
  WiFi metido ahí no sirve.
- **Intesis:**
  - Tiene pasarelas para Panasonic ECOi/PACi, por WiFi o Modbus RTU, que van al mismo bus que el mando de pared.
  - Para Sanyo remiten a una lista de compatibilidad aparte, que no se pudo consultar.
  - Avisan de que algunos mandos consumen tanto que el bus no da para mando y pasarela a la vez.
- **Lo hecho por otros que más se parece:** [hugojm/panasonic-rd-bus](https://github.com/hugojm/panasonic-rd-bus), del
  [hilo de Home Assistant](https://community.home-assistant.io/t/panasonic-paci-commercial-unit-wired-controller-protocol-2-wire-bus-anyone-working-on-this/996275).
  - Un ESP32 con dos 2N2222 que lee y escribe encendido, modo, ventilador y temperatura.
  - **Probado en una sola máquina**, una Panasonic con mando CZ-RD514C, en noviembre de 2026.
  - Su autor dice que los mandos CZ-RTC usan otro protocolo. El RCS-SH80 parece el antecesor del CZ-RTC2 por el
    diseño (deducción mía, sin confirmar).
  - En el hilo hay quien midió hasta 31 V en otra unidad y quien avisa de que, si la tensión del bus tiene rizado,
    un divisor simple no basta.
- **P1P2MQTT no sirve aquí:** es para el bus P1/P2 de Daikin, que es de tipo HBS. El R1/R2 de Sanyo y Panasonic no
  lo es.
- Joseba asume que la máquina tiene 22 años: el proyecto le sirve para aprender, y como se usa poco espera que dure.

## 3. Lo que dicen las fotos (8/12/2026)

- **Etiqueta de la interior** (`media/fotos/etiqueta-interior-*.jpg` y `media/video/etiqueta-unidad-interior.mp4`):
  - Sanyo **SPW-UR364GH56**, de 220–240 V y 50 Hz.
  - Consume de 312 a 342 W en frío y de 300 a 330 W en calor: son los de la interior, sobre todo el ventilador.
  - 47 kg, número de serie 0048248, fabricada el **20-7-2004**.
- **Trasera del mando** (`media/fotos/mando-trasera-*.jpg`):
  - **«RCU TMNL»:** conector de 2 pines al que llegan el cable blanco y el negro. Es el bus.
  - **«RCU.ADR»:** puente con tres posiciones (Main / CK / Sub), puesto en **Main**.
  - **«TIMER TMNL»:** conector de 4 pines para el temporizador semanal opcional TM-SH80.
  - Termistor propio (el componente rojo junto a la rejilla). Con el código de servicio 32 el mando usa su propio
    sensor de temperatura en lugar del de la interior.
  - Interruptor de ON/OFF en el borde derecho de la placa, de función desconocida.
  - Pegatina con las funciones de servicio:
    - CL y la llave durante 4 s: temperaturas de los sensores.
    - SET y la llave durante 4 s: historial de averías.
- **Placa del mando, sin la pegatina (28/12/2026)** (`media/fotos/mando-placa-cn1.jpg` y `mando-cn1-dupont.jpg`):
  - El «RCU TMNL» es **CN1**: un JST de 2 pines a **2,5 mm** (tipo XH). Los dupont hembra encajan bien en sus pines.
  - **Pin 1 a la izquierda y pin 2 a la derecha**, con el mando boca abajo y el conector a la izquierda, como en
    las fotos. Según el manual, el 1 es R1 (blanco, +) y el 2 es R2 (negro, −).
  - Justo detrás de CN1 hay cuatro diodos, **D1 a D4**, con pinta de puente rectificador. Si lo son, el mando
    aguantaría la polaridad al revés. **Sin comprobar: no se cuenta con ello.**
  - **Q1 (marcado «C4027», en encapsulado DPAK) y R1 («331», 330 Ω, grande)**: con pinta de ser la etapa con la que
    el mando transmite, tirando del bus hacia abajo a través de 330 Ω. Sin comprobar; servirá para el transmisor.
  - También hay un zéner (ZD10), un transistor Q5, puntos de prueba TP1 a TP3, el microcontrolador IC1 (QFP), un
    cristal X1 y un integrado de 8 patas IC4.
- **La placa interior no se ha visto.** El conector T10 y su puente JP1 están sin confirmar en la placa real.

## 4. El manual de servicio SM830161

Fichero: `manual/SM830161_Sanyo_manual-servicio.pdf`, que viene de ManualsLib, 275 páginas. Lista la
**SPW-UR364GH56(A/B)** por su nombre.
- **Ojo:** las combinaciones que trae son de varias interiores con una exterior grande trifásica (SPW-C706VH8 o
  C906VH8). La parte de la interior es la nuestra; la de la exterior, solo si en la azotea hay ese modelo.

| Página del PDF | Qué hay | Fichero |
|---|---|---|
| 141 | Cable del mando: 0,75 mm², apantallado, hasta 500 m | `pdf141_cableado-especificaciones.png` |
| 142 | Esquema de conexión del mando: blanco al 1 y negro al 2 | `pdf142_esquema-conexion-mando-WHT-BLK.png` |
| 154 | Mando principal y secundario (2 como mucho) y su menú de ajustes | `pdf154_mando-principal-secundario.png` |
| 190 | Cableado de la UR-GH56: R1/R2 van al conector RC (azul), pines 1 y 3; dónde está el T10 | `pdf190_cableado-UR-GH56.png` |
| 191 | Esquema eléctrico de la UR-GH56 (la placa sale como una caja negra) | `pdf191_esquema-electrico-UR-GH56.png` |
| 214 | Conectores de la placa: T10, EXCT, DISP, CHK, JP1 | `pdf214_placa-interior-T10-JP1.png` |
| 215 | Dónde está cada conector en la placa | `pdf215_placa-interior-ubicacion-conectores.png` |

- **T10 (CN61, amarillo, 6 pines):**
  - Trae entrada de marcha/paro, entrada para bloquear el mando, salida de «en marcha» y salida de alarma.
  - El código de ajuste 2E del mando dice que se usa como «terminal HA según la norma JEMA» o con una placa de relés
    opcional.
  - **El orden de los pines no viene** (el manual remite a una «Remote Control Section» que no está en este PDF).
- **JP1:** viene en pulso (cada pulso enciende o apaga); si se corta el puente, pasa a estático.
- **EXCT (CN73, rojo, 2 pines):** pensado para limitar el consumo; con señal, la unidad sigue funcionando pero con el
  termostato desconectado.
- **Lo que el manual no trae:** la tensión del bus, el protocolo ni la velocidad.

## 5. Medidas del bus

En el conector RCU TMNL del mando, con la punta roja en el cable blanco y la negra en el negro. Polímetro ANENG SZ02.

| Fecha | Modo | Apagada | Encendida | Comentario |
|---|---|---|---|---|
| 9/12 (1.ª vez) | AUTO | 16,64 V DC | 16,64 V DC | |
| 9/12 (1.ª vez) | «AC» | 0L | 0 → **se cayó el bus** | Ver el incidente |
| 9/12 (2.ª vez) | AUTO | 16,72 V DC | 16,72 V DC | Repetida con cuidado, sin cortocircuitos |
| 9/12 (2.ª vez) | «DC» manual | 0L mV | 0L mV | Es el modo de milivoltios: se sale de escala |
| 9/12 (2.ª vez) | «AC» manual | 0,000 mV, 0 Hz | 0,000 mV, 0 Hz | El polímetro solo ve hasta ~1 kHz; **no ve los datos** |

- **Conclusión:** el bus está a **unos 16,7 V de continua en reposo**, sin depender de si la máquina funciona, y
  **R1 (blanco) es el positivo**.
- **Incidente (9/12, primera vez):** en la tercera medida, con la máquina encendida, el mando se apagó del todo y la unidad no
  respondió hasta quitar y dar la corriente desde el diferencial. **El diferencial no saltó.** Lo más probable, y es
  lo que concluye Joseba, es que las puntas juntaran sin querer los dos pines del conector. Al repetir con cuidado,
  no pasó.
- **Lección:** el bus da muy poca corriente y, si se hunde, no se recupera solo. De aquí salen las reglas de seguridad
  del CLAUDE.md.

## 6. ¿Es viable?

- **A favor:**
  - El bus está hecho para llevar dos mandos, así que el ESP32 puede entrar como secundario sin quitar el de pared.
  - Es un bus lento y robusto.
  - La tensión es parecida a la de la familia Panasonic, de la que ya hay un trabajo publicado.
  - El T10 asegura, pase lo que pase, encender y apagar sabiendo el estado.
- **En contra:**
  - Nadie ha publicado el protocolo.
  - Sin osciloscopio, los niveles de la señal hay que sacarlos con el ESP32.
  - La máquina tiene 22 años y ni el mando ni la placa tienen ya recambio de fábrica.
- **Se puede seguir.** La viabilidad se decide de verdad con las primeras capturas: si salen tramas limpias que
  cambian al pulsar botones, adelante.

## 7. Preguntas abiertas

- ¿Cuánto baja la tensión del bus cuando pasan datos? ¿Hay portadora?
- ¿Qué velocidad y qué formato tienen las tramas?
- ¿En qué orden están los pines del T10 y qué tensiones dan?
- ¿Qué lleva el conector TIMER TMNL de 4 pines?
- ¿Qué modelo es la exterior de la azotea?
- ¿Qué quedó en el historial de averías del mando tras el incidente (SET y la llave durante 4 s)?

## 8. Fuentes

- [hugojm/panasonic-rd-bus](https://github.com/hugojm/panasonic-rd-bus)
- [Hilo de Home Assistant sobre el bus de dos hilos de Panasonic](https://community.home-assistant.io/t/panasonic-paci-commercial-unit-wired-controller-protocol-2-wire-bus-anyone-working-on-this/996275)
- [Intesis: compatibilidades Panasonic (remite a la lista de Sanyo)](https://hms-networks.com/support/tech-support/kb-articles/11292215581842-Panasonic-Compatibilities)
- [Intesis INWMPPAN001R000 (ficha técnica)](https://media.hms-networks.com/image/upload/v1740255581/Documents/Generated_Datasheets/Production/en/hms-INWMPPAN001R000-en-Panasonic-ECOi-and-PACi-systems-to-Home-Automation-Interface.pdf)
- [T10 y JP1 en otro manual de Sanyo (CHX06052)](https://www.manualsdir.com/manuals/136232/sanyo-chx06052.html?page=168)
- [Conexión del temporizador semanal al conector de 4 pines del mando](https://www.manualsdir.com/manuals/136232/sanyo-chx06052.html?page=41)
- [Manual del RCS-SH80 y el TM-SH80](https://manualmachine.com/sanyo/tmsh80ug/522496-user-manual)
- [Arnold-n/P1P2MQTT](https://github.com/Arnold-n/P1P2MQTT) (Daikin; no sirve para este bus)
