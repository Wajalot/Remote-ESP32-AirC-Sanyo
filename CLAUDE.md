# Remote-ESP32-AirC-Sanyo

Controlar desde Home Assistant, con un ESP32, el climatizador Sanyo de conductos de casa. No tiene IR: el ESP32 se
engancha al bus de 2 hilos (R1/R2) del mando de pared y entra como **mando secundario**. Es un proyecto de
aprendizaje, sin prisa. Diseño, investigación y fuentes: [README.md](README.md) y [docs/hallazgos.md](docs/hallazgos.md).

Proyecto nuevo de Joseba, dado de alta en Flujo Proyectos el 09/12/2026. Esta instancia es la de su carpeta
(`~/Proyectos/Remote-ESP32-AirC-Sanyo`) y escribe en Flujo solo en este proyecto.

## Contexto

- Propietario: Joseba. Se trabaja en español.
- Es maker y autodidacta en electrónica (se doctoró en química cuántica). Explica la electrónica con claridad, sin dar
  nada por sabido, y dile directamente si está ampliando el alcance sin necesidad.
- **El equipo:**
  - Unidad interior **Sanyo SPW-UR364GH56**, de conductos, en el falso techo del baño. Fabricada el 20-7-2004, número
    de serie 0048248. La exterior está en la azotea y su modelo **no se ha mirado**.
  - Mando de pared **Sanyo RCS-SH80AG**, de 2 hilos. Ni el mando ni la placa se fabrican ya (Sanyo es hoy Panasonic).
  - Placa de la interior: por el esquema, la unidad lleva motor de ventilador de alterna, así que la placa sería la
    CR-UXRP71B-B. Es una deducción: nadie ha visto la placa.
- **Manual de servicio:** [manual/SM830161_Sanyo_manual-servicio.pdf](manual/SM830161_Sanyo_manual-servicio.pdf).
  Las páginas clave están en `manual/paginas/`, con el número de página del PDF en el nombre del fichero.
  **El PDF no va a git** (está en `.gitignore`): el repositorio es público y el manual tiene copyright de Sanyo.
  Hay una copia en Nextcloud: `~/nc.ibarra.eu/Trabajo/Proyectos/Remote-ESP32-AirC-Sanyo/manual/`. Las páginas en
  PNG sí están en el repositorio.
- **Herramientas de Joseba:**
  - Analizador lógico, un clon de Saleae de 24 MHz y 8 canales. PulseView y el firmware `fx2lafw` están instalados,
    pero aún no se han probado con el analizador.
  - Fuente de laboratorio Kiprim.
  - Polímetro ANENG SZ02.
  - Placas (fotos del 9/12/2026; tiene más, y pantallas):
    - **YD-ESP32-S3** de VCC-GND (ESP32-S3-N16R8, dos USB-C: «COM» con chip USB-serie y «USB» nativo). Es la de la
      sonda. En PlatformIO, `esp32-s3-devkitc-1`. Los GPIO35 a 37 los usa la PSRAM.
    - **ESP32 DevKit V1** (ESP-WROOM-32, CP2102, micro-USB), la clásica de 30 pines.
    - **Ideaspark ESP32** (ESP-WROOM-32, CH340) con pantalla TFT y conector de batería. La pantalla ocupa pines.
  - PlatformIO instalado (`pio`); ESPHome, no.
  - **ADALM2000** (desde el 17/12/2026): osciloscopio USB de 2 canales diferenciales, 12 bits, 100 MS/s y **±25 V**,
    con generador y 16 E/S digitales. Responde en Debian 13 con libm2k 0.9 de Python (firmware v0.27, 27/12/2026).
    Scopy v2.2.1 está en `~/Apps/Scopy` (AppImage). Su GND va a la tierra del PC por el USB (sin comprobar). Sus E/S digitales son de
    3,3 V: nunca al bus. Autoprueba superada el 28/12/2026; en el rango de ±25 V lee unos −0,07 V de desfase en
    0 y en negativo.
  - Detalles y precauciones de cada instrumento, y qué componentes hay: la orden `inventario`.

## El bus R1/R2: lo que sabemos

- **Conexiones:**
  - En el mando, conector «RCU TMNL» de 2 pines: el cable blanco va a R1 (1) y el negro a R2 (2).
  - En la interior, R1/R2 están en la regleta de bornas de la unidad (8 posiciones, página 190 del PDF), que llegan
    a los pines 1 y 3 del conector RC (azul) de la placa. **En esa misma regleta están la alimentación de 230 V
    y la tierra, y U1/U2, que van a la exterior:** se trabaja ahí solo con el aire desconectado en el cuadro.
  - El bus es el mismo en la pared que en el techo: para el plan principal no hace falta subir a la unidad.
- **Tensión (medida el 9/12/2026):** de 16,64 a 16,72 V de continua en reposo, igual con la máquina encendida que
  apagada. **El blanco (R1) es el positivo.**
- **Cableado:** 0,75 mm² apantallado, hasta 500 m. Señal de un bus lento y robusto.
- **Mandos:** como mucho 2 por unidad, uno principal y otro secundario.
  - El mando tiene un puente «RCU.ADR» con tres posiciones (Main / CK / Sub). El de pared está en **Main**.
  - Menú de ajustes: CL y la llave inglesa durante 4 s. Ahí están el código Main/Sub, RCU.CK (tiene que quedar en
    Normal) y de qué sensor sale la temperatura de la habitación.
- **Lo que no sabemos:** cuánto baja la tensión cuando pasan datos (¿a 0 V o a unos 8 V, como en Panasonic?), la
  codificación, la velocidad y el formato de las tramas. **Nadie ha publicado el protocolo del RCS-SH80.**
- **Referencia cercana, que puede no ser el mismo protocolo:** [hugojm/panasonic-rd-bus](https://github.com/hugojm/panasonic-rd-bus),
  hecho con un Panasonic de mando CZ-RD514C.
  - Bus de unos 15 V. Un 0 es una bajada de tensión con una portadora de unos 19 kHz.
  - Bit de 2 ms, formato 8E1 (unos 495 baudios). La interior pregunta a los mandos cada unos 155 ms.
  - El ESP32 responde como segundo mando.
  - Su autor dice que los mandos CZ-RTC, los sucesores del RCS-SH80, usan otro protocolo.

## Reglas de seguridad (obligatorias)

- **El bus da muy poca corriente, y si se hunde no se recupera solo.** El 9 de diciembre, un cortocircuito
  accidental con las puntas del polímetro apagó el mando y dejó la unidad sin responder hasta que Joseba quitó y dio
  la corriente desde el diferencial.
  - Todo lo que se conecte al bus tiene que tener alta impedancia, con una resistencia en serie y consumo muy bajo
    (menos de 0,5 mA para escuchar), y no puede ser capaz de ponerlo en corto.
- **Nunca puntas a mano en el conector RCU TMNL.** Usa ganchos de pinza o un ladrón en Y.
- **Conecta y desconecta con el aire sin corriente** y luego dásela.
- **Nada toca el bus real sin pasar antes por la mesa.** La Kiprim simula el bus a 15–17 V, con el límite de
  corriente bajo (unos 50 mA).
- **El analizador lógico aguanta unos 5 V como mucho:** nunca va directo al bus.
- **Masa:** el GND del ESP32 o del analizador va al cable negro (R2). Lo que se conecte tiene que ir a batería y
  desenchufado, para no meter la tierra de casa en el bus. **Joseba no tiene portátil ni Raspberry Pi**, y el PC
  está en la otra punta de la casa: para el ADALM2000, la tablet Android (Lenovo Tab P12) con Scopy 1.4.1 por
  OTG, por probar en la mesa (28/12/2026). El ESP32, con una batería USB.
- **Polímetro SZ02:**
  - Mide tensión en voltios solo en AUTO. Los modos manuales «DC» y «AC» son de milivoltios.
  - Nunca la punta roja en el agujero «A».
  - En el bus no se usan resistencia, continuidad ni diodo.
- **No muevas el puente RCU.ADR del mando de pared.** En Sub y sin otro principal, lo más probable es que dé error.
- **No se transmite nada al bus hasta saber leerlo bien.** No hay mando de repuesto: un RCS-SH80 de segunda mano es
  demasiado caro (Joseba, 27/12/2026). Si sale uno barato, se compra, pero nada depende de eso. Para transmitir sin
  repuesto, las seis precauciones son obligatorias:
  1. El transmisor solo tira del bus hacia abajo, a través de una resistencia, como otro mando. Nunca mete tensión.
  2. Primero se transmite en la mesa, a la Kiprim, y se comprueba con el ADALM2000 que la señal es igual que la del
     mando.
  3. Al principio solo se mandan copias exactas de tramas capturadas del mando (encender, temperatura…). Nada de
     tramas desconocidas, y nunca códigos de servicio.
  4. Antes de transmitir, se apuntan todos los ajustes del mando (menú de CL y la llave inglesa).
  5. Si el bus se cuelga: quitar y dar la corriente en el cuadro, como el 9/12.
  6. La red de seguridad es el T10 (plan B): encender y apagar sin mando si el de pared se estropeara.

## Cómo se aborda

- **Niveles y forma de la señal:** con el ADALM2000, canal 1, en el rango de ±25 V.
  - El 1+ va al bus a través de **33 kΩ en serie**: si algo se cruza, no pasan más de 0,5 mA. Con la entrada de
    1 MΩ, el ADALM2000 lee un 2–3 % menos. `herramientas/m2k_mesa.py` mide la corrección contra el polímetro y la
    guarda en `herramientas/calibracion_m2k.json` (28/12/2026: real = 1,0208 × lectura + 0,081 V, a ±8 mV).
  - Con la salida de la Kiprim recién apagada no se mide: no descarga su salida y la lectura baja poco a poco.
  - En el bus solo van el naranja (1+, por la resistencia), el naranja con raya (1−) y un negro (GND). El conector
    digital, desenchufado, y las puntas que no se usan, tapadas. Nunca le llega tensión de fuera a W1, W2, V+ ni V−.
  - Los programas del ADALM2000 están en `herramientas/` (libm2k). Apagan sus salidas al arrancar. Scopy tiene que
    estar cerrado: los dos no pueden usarlo a la vez.
  - Las guías de montaje paso a paso, en `docs/guia_*.md`. El adaptador de medida es una placa perforada soldada
    (`docs/adaptador_medida.svg`, generado con `herramientas/dibujo_adaptador.py`): tira de 3 pines macho para el ADALM2000
    (las puntas de su mazo son hembra),
    la resistencia de 33 kΩ y dos pines macho, BUS+ y BUS−, separados 15 mm.
  - La sonda con el ADC del ESP32 (`sonda/`) quedó aparcada el 27/12/2026, al llegar el ADALM2000.
- **Entrada al ESP32 y al analizador:** un transistor NPN que conduce o no según la tensión, como en panasonic-rd-bus.
  Un divisor directo no basta si la señal baja de unos 15 V a unos 8 V y no a 0.
- **Firmware:** componente propio para ESPHome, integrado con el Home Assistant de Joseba.
- **Plan B para encender y apagar sabiendo el estado real:** el conector **T10** de la placa interior.
  - Es el CN61, amarillo, de 6 pines: el terminal domótico de la norma japonesa JEMA.
  - Trae entrada de marcha/paro, entrada para bloquear el mando, salida de «en marcha» y salida de alarma.
  - El puente JP1 viene en pulso; cortado, pasa a estático.
  - **El orden de los pines no está en el manual:** hay que medirlo antes de usarlo.
- **Plan C:** el conector «TIMER TMNL» de 4 pines del mando, para el temporizador semanal TM-SH80. No hay datos de él.

## Estado del proyecto: en Flujo Proyectos

El estado de este proyecto vive en **Flujo Proyectos** (`http://10.30.0.24:8005`), no en este fichero ni en la
memoria: las fases, lo hecho, lo pendiente y las ideas. Aquí se queda el cómo: el contexto técnico y las reglas que
cambian cómo se trabaja.

- **Su saludo** («Arrancamos», «Seguimos», «Aupa ahí» o parecido) abre la sesión de trabajo:
  `flujo sesion empieza`, y después `flujo estado`. También `flujo estado` siempre que pregunte dónde estamos.
- **Su despedida** («Cortamos» o parecido) la cierra: `flujo sesion acaba`. Lo demás de las horas lo hace solo un
  hook.
- **Las ideas y las decisiones que Joseba comenta sobre la marcha**: `flujo nota "..."`, para que no se pierdan.
- **Al cerrar cada bloque de trabajo, cuando hagas commit**:
  - `flujo registro "lo hecho, en una o dos frases" --siguiente "el siguiente paso"`;
  - pon al día las fases y las tareas que hayan cambiado (`flujo ayuda`).
- **Las horas estimadas de cada etapa las pones tú**, cuando planifiques con Joseba: `flujo fase ID --horas N`.
  Son una estimación orientativa y sin compromiso (el informe de planificación al cliente lo dice así): sé realista
  y honesto, y si no puedes estimar una etapa, déjala sin estimar. `--horas -` la quita. Se puede cambiar cuando
  sepas más.
- **Solo Joseba decide las prioridades y cierra el proyecto.** No lo intentes ni lo propongas por tu cuenta: la API
  lo rechaza.
- Si `flujo` falla (sin red, sin VPN o sin token), dilo en una línea y sigue con el trabajo. No es bloqueante.
