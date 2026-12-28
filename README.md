# Remote-ESP32-AirC-Sanyo

Manejar desde Home Assistant un climatizador Sanyo de conductos que solo tiene mando de cable. El ESP32 se engancha
al bus de 2 hilos del mando (R1/R2) como **mando secundario**, conviviendo con el de pared.

## El equipo

| | Modelo | Notas |
|---|---|---|
| Unidad interior | Sanyo **SPW-UR364GH56** | De conductos, en el falso techo del baño. Fabricada el 20-7-2004 |
| Mando de pared | Sanyo **RCS-SH80AG** | 2 hilos: blanco (R1, el positivo) y negro (R2). Sin IR |
| Unidad exterior | Sin mirar | En la azotea |
| Manual de servicio | Sanyo **SM830161** | [manual/](manual/) |

## Lo esencial del bus

- **16,7 V de continua en reposo**, con la máquina encendida o apagada. R1 (blanco) es el positivo.
- Admite **dos mandos por unidad**: uno principal y otro secundario, que se eligen con el puente RCU.ADR del mando.
- **Da muy poca corriente**: un cortocircuito lo tumba y la unidad no vuelve hasta quitar y dar la corriente.
- Protocolo: **sin publicar**. Hay que descifrarlo.

## Ficheros

- [CLAUDE.md](CLAUDE.md): contexto técnico y **reglas de seguridad**. Léelo antes de tocar el bus.
- [docs/hallazgos.md](docs/hallazgos.md): investigación completa, con opciones, manual, medidas, incidente y fuentes.
- [docs/guia_01_adalm2000_mesa.md](docs/guia_01_adalm2000_mesa.md): guía paso a paso para probar el ADALM2000 en la
  mesa y montar lo que medirá el bus.
- [herramientas/](herramientas/): programas de Python (libm2k) para el ADALM2000. `m2k_bus.py` graba el bus y
  resume lo que ve: niveles, portadora, ráfagas y tramas. Los `dibujo_*.py` generan los dibujos de las placas.
- [docs/ladron_en_y.svg](docs/ladron_en_y.svg): el ladrón en Y, que reparte el bus entre el mando y el
  adaptador de medida (la guía 2, por escribir).
- [sonda/](sonda/): programa de PlatformIO para medir los niveles con el ADC de un ESP32-S3. Aparcado: el
  ADALM2000 lo hace mejor.
- `manual/paginas/`: las páginas clave del manual de servicio en PNG. El PDF completo no está en el repositorio.
- `media/fotos/`: el mando por delante y por detrás, la etiqueta de la interior y el polímetro.
- `media/video/`: vídeo de la etiqueta de la unidad interior.

El estado del proyecto (fases, tareas, siguiente paso) está en **Flujo Proyectos**, no aquí.
