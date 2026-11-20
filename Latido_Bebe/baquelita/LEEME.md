# Proyecto 7: Latido, baquelita v1 (ESP32-C3 Super Mini + TP4056 + MAX98357A)

PCB de **una cara, sin puentes**, para el proyecto `ProyectosTostatronic/Latido_Bebe` (el ultrasonido en una
pantalla redonda con su sonido). Lleva montado todo menos el holder de la 18650: la ESP32-C3 Super Mini, el
cargador TP4056 tipo C, el amplificador MAX98357A, una bornera de 2 tornillos para la batería y el divisor que
mide la pila. **La ESP32 y el amplificador van enchufados en headers hembra**, para poder cambiarlos; el TP4056
va soldado directo. Diseñada el 2026-11-19
en `pcb/diseno.py`; también está en EasyEDA Std (sección "EasyEDA") por si se manda a fabricar.

![Montaje](pcb/montaje.png)

> **Estado:** diseñada y con el G-code validado, **todavía sin fresar**. Antes de fresar haz la revisión de la
> plantilla 1:1 (más abajo): las posiciones de los pads del TP4056 salieron de la foto de la ficha, no de un vernier.

## La placa

- **30.7 × 65.4 mm**, todo el cobre abajo, 2 barrenos M3. Va en la tapa de la carcasa de Latido, con los
  módulos hacia el frente; el USB-C del TP4056 sale por la ventana grande del costado.
- Pistas de 0.8 mm (señal) y 1.0 mm (batería y alimentación). La separación más chica entre redes es **0.55 mm**.
- Pads de 1.9 mm con barreno de 1.0 (tiras de pines y resistencias), 2.4 con barreno de 1.2 (TP4056) y 3.0 con
  barreno de 1.3 (bornera; sale con la broca de 1.2).
- No pasa cobre por debajo de la antena de la Super Mini (queda del lado izquierdo, visto por los componentes).
- Los pads cuadrados marcan: **5V** de la ESP32, **VIN** del amplificador, **GND** de la pantalla y **BAT+**.

| Ref. | Qué es | Cómo va |
|---|---|---|
| U1 | ESP32-C3 Super Mini (2 × 8, 15.24 mm entre filas) | en 2 headers hembra de 1 × 8, USB hacia la derecha |
| U2 | TP4056 tipo C con protección (26.2 × 17.6 mm) | **soldado directo** sobre 6 pines macho sueltos, USB hacia la derecha |
| U3 | MAX98357A (17.8 × 19.4 mm) | en un header hembra de 1 × 7, con su bornera de la bocina hacia arriba (hacia el TP4056) |
| J1 | Bornera 5.0 mm de 2 tornillos, batería | boca hacia abajo. **BAT− a la izquierda, BAT+ (pad cuadrado) a la derecha** |
| J2 | Tira macho de 7 pines, pantalla GC9A01 | de izquierda a derecha: **RST CS DC SDA SCL VCC GND**, para cables Dupont |
| SW | Tira macho de 3 pines **sin el pin de en medio** (5.08 mm), switch | no tiene polaridad. El lugar del pin de en medio no lleva barreno: por ahí pasa GND |
| R1, R2 | 100 kΩ, acostadas (7.62 mm) | divisor de la batería al GPIO 0 |

"Izquierda" y "derecha" son viendo la placa por el lado de los componentes, con la fila de la pantalla arriba.
La ESP32 y el amplificador llevan soldada su tira macho y entran en su header hembra: quedan **11 mm sobre la
placa** (8.5 del header + 2.5 del plástico de la tira). El TP4056 queda a **2.5 mm** (el plástico de sus pines).
La carcasa está hecha para esas alturas: por eso las dos ventanas de los USB no están a la misma profundidad.

### Conexiones

| Red | Puntos |
|---|---|
| BAT+ | J1 (+) · TP4056 B+ y OUT+ · SW · R1 |
| BAT− | J1 (−) · TP4056 B− |
| VSYS | SW · ESP32 5V · MAX98357A Vin |
| GND | TP4056 OUT− · ESP32 GND · MAX98357A GND · pantalla GND · R2 |
| 3V3 | ESP32 3V3 · pantalla VCC |
| Pantalla | SCL = GPIO 6 · SDA = GPIO 7 · DC = GPIO 8 · CS = GPIO 10 · RST = GPIO 20 |
| Audio (I2S) | LRC = GPIO 1 · BCLK = GPIO 3 · DIN = GPIO 4 |
| Batería | GPIO 0 = punto medio de R1 (a BAT+) y R2 (a GND) |

Libres: GPIO 2, 5, 9 (BOOT) y 21. `SD` y `GAIN` del amplificador quedan sin conectar (9 dB, mezcla mono).

**Firmware:** estos pines son el reparto `PLACA_BAQUELITA 1` de `Latido_Bebe/Latido_Bebe/config.h`. Son distintos
a los del primer prototipo cableado a mano.

En el TP4056, **OUT+ y B+ son el mismo punto** (la protección corta por el negativo), y aquí van unidos. Si
quieres confirmarlo en tu módulo, mide continuidad entre esos dos pads antes de soldarlo.

## Antes de fresar: la plantilla 1:1

`pcb/plantilla_1a1.pdf` es la placa a tamaño real en hoja carta. Imprímela **al 100 %** (su regla debe medir
100 mm) y presenta los módulos sobre la vista de componentes:

1. **TP4056**: sus 6 barrenos deben caer sobre los 6 pads y la boca del USB sobre el borde derecho del
   rectángulo gris. Es la única medida que no está confirmada con vernier.
2. **ESP32-C3** y **MAX98357A**: las tiras de pines sobre sus filas.
3. **Bornera**: sus 2 patas sobre J1.

Si el TP4056 no coincide, mide con vernier y cambia `TP_XF`, `TP_XU`, `TP_DOUT` y `TP_DB` al inicio de
`pcb/diseno.py`; luego repite "Cómo se generó". Lo que usé:

| Medida del TP4056 | Valor |
|---|---|
| Entre los pads del fondo (OUT+ … OUT−) y los de junto al USB (IN+ / IN−), a lo largo | 21.65 mm |
| De los pads IN+ / IN− a la boca del conector USB | 2.85 mm |
| Entre OUT+ y OUT− (y entre IN+ e IN−) | 14.4 mm |
| Entre B+ y B− | 7.6 mm |

## Fresado (`cnc/`)

![Vista del G-code](cnc/LATIDO_vista.png)

Origen **X0 Y0 = esquina inferior izquierda vista desde el cobre** (la placa va en espejo); **Z0 = cobre**.
En cada cambio de herramienta se vuelve a tocar Z0 en **X17 Y52** (cobre libre debajo de la ESP32, a 5.8 mm del
corte más cercano). El contorno pasa 0.5 mm por fuera de la placa: deja al menos 2 mm de baquelita de cada lado.
Barrenos y contorno bajan a −1.8 mm: baquelita de sacrificio debajo.

| Orden | Archivo | Herramienta | Qué hace |
|---|---|---|---|
| 1 | `LATIDO_1_aislamiento.nc` | V-bit 0.3 (0.2 efectivo) | 44 anillos, 0.1 mm, 2 pasadas cada 0.15, F150 (~15 min) |
| 2 | `LATIDO_2_barrenos_1_0mm.nc` | broca 1.0 | 38: tiras de pines, pantalla, switch, resistencias y las guías de los 2 M3 |
| 2 | `LATIDO_2_barrenos_1_2mm.nc` | broca 1.2 | 8: los 6 del TP4056 y los 2 de la bornera |
| 3 | `LATIDO_3_contorno.nc` | fresa recta 1.0 | agranda los M3 a 3.2 mm y corta el contorno por fuera (6 pasadas de 0.3) |

- Los barrenos salen despacio (`G1 Z1 F30`) y viajan a Z5, como en el Proyecto 5.
- **No hay versión de "marcar y quebrar" con la V-bit.** La placa entra justa en la tapa (0.5 mm del holder y
  0.5 mm de la pared) y hay cobre a 0.8 mm de la orilla. Si no tienes la fresa de 1.0, corta por fuera y lija hasta
  **30.7 × 65.4 mm** (no más de 31.0 × 65.8).
- `cnc/LATIDO_reporte.txt` es el reporte de la app. Su único aviso son los 2 M3 sin pad (esperado).

## Armado

1. **Revisa el cobre** con el multímetro antes de soldar nada: que no haya continuidad entre pistas vecinas, sobre
   todo BAT+ / BAT− / GND (las tres columnas del borde) y VSYS / GND (las dos pistas de la orilla de abajo).
2. **R1 y R2** (100 kΩ), acostadas.
3. **Headers hembra**: para que queden derechos, enchufa cada header en la tira macho de su módulo, presenta el
   conjunto en la placa y suelda así. ESP32-C3: 2 de 1 × 8. MAX98357A: 1 de 1 × 7.
4. **TP4056**, soldado directo: mete 6 pines macho sueltos (corta una tira) con el lado largo hacia la baquelita,
   pon el módulo encima con el plástico de los pines como calza, suelda por arriba los 6 pads del módulo y luego
   los 6 de la baquelita. Los dos de junto al USB solo lo sujetan (no llevan pista).
5. **MAX98357A**: su bornera de la bocina va soldada en el módulo, por el lado de los componentes.
6. **J2** (tira macho de 7) y **SW** (tira de 3 con el pin de en medio retirado antes de soldar).
7. **Bornera J1**, con la boca hacia la orilla de abajo (la de SW).
8. Corta las puntas de las soldaduras a ~1.5 mm: la placa queda a 4.9 mm de la tapa.
9. Enchufa la ESP32 (USB hacia el mismo lado que el del TP4056) y el amplificador. Cables Dupont hembra-hembra: 7 a la pantalla (el orden de
   J2 no es el de la pantalla: sigue las etiquetas) y 2 al switch.

Prueba en la mesa antes de atornillarla: batería a J1, puentea los pads SW y mide 3.7–4.2 V entre VIN y GND del
amplificador. Al encender deben oírse dos golpes ("lub-dub") en la bocina.

## EasyEDA

Está en EasyEDA **Estándar**, proyecto **"Latido Baquelita v1"**, documento **`PCB_Latido_v1`** (2026-11-19): las
mismas huellas, pistas (capa inferior), barrenos M3 y serigrafía arriba con los nombres de cada pin. Para pedirla
fabricada: *Fabricación → Generar Gerber*. El proyecto no tiene esquemático (su `Sheet_1` está vacía): la placa se
metió directo, así que EasyEDA no puede comparar contra un esquema; las redes sí van nombradas en pads y pistas.

Si cambias `diseno.py`, `python easyeda_js.py` vuelve a escribir `easyeda/latido_inyectar.js`; con el PCB abierto
en EasyEDA se pega en la consola (F12) y reemplaza todo el contenido del documento.

## Cómo se generó (para volver a hacerlo)

| Archivo | Qué es |
|---|---|
| `pcb/diseno.py` | Posiciones, pistas y DRC (separaciones exactas con shapely y conectividad de cada red) |
| `pcb/salidas.py` | `gerber/` (GBL, GTL solo pads, GKO, DRL), `montaje.png`, `cobre.png` y `plantilla_1a1.pdf` |
| `pcb/easyeda_js.py` | Escribe `easyeda/latido_inyectar.js`, que mete la placa en un PCB de EasyEDA Std |
| `pcb/terminar_gcode.py` | Renombra a `LATIDO_*`, pone el toque de Z0, la salida lenta de los barrenos y el agrandado de los M3 |
| `pcb/vista_gcode.py` | Dibuja `cnc/LATIDO_vista.png` y revisa que el toque de Z0 quede lejos de los cortes |
| `pcb/validar_gcode.py` | Lee los `.nc` como la app (mismo `StripComments`); debe decir OK en los 4 |

```bash
cd pcb
python diseno.py                     # debe terminar en "DRC OK"
cd ..
dotnet run --project <CNC-Software-By-Tostatronic>/src/Tostatronic.Cnc.Cli -- \
    gerber gerber --salida cnc --cara inferior --girar no --recorrido 100x140
cd pcb
python terminar_gcode.py
python vista_gcode.py
python validar_gcode.py
```

Las coordenadas de `diseno.py` son las interiores de la carcasa (`Latido_Bebe/carcasa/generar_carcasa.py`, donde
la placa es `PCB`, `PCB_M3`, `PCB_TP`…). Si mueves algo en la placa, cámbialo también allá y vuelve a generar la
tapa: su validación revisa que nada choque.
