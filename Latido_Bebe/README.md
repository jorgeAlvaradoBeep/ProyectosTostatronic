# Latido — el ultrasonido en una pantalla redonda, con su sonido

Proyecto de **Tostatronic** — Ing. Jorge Alvarado.

Un aparatito de 59 × 96 × 49 mm que reproduce en bucle el video del ultrasonido en una
pantalla redonda, con el sonido del corazón del bebé. Funciona con una batería 18650
recargable y el video se sube **desde el celular**, sin cables ni programas: la ESP32
crea su propia red WiFi y sirve una página que recorta y convierte el video ahí mismo.

![Vistas de la carcasa](carcasa/Vista_Carcasa.png)

> **Estado (19 nov 2026):** en el primer prototipo, cableado a mano, la pantalla funcionó
> bien y la bocina no sonó. Desde entonces:
> - el firmware 1.1.0 trae una **prueba de bocina** (sección 5) y compila para los dos repartos
>   de pines (ESP32 core 3.3.11, 58 %); **falta probarlo en la placa**;
> - la electrónica pasó a una **baquelita** de una cara con los módulos en headers hembra
>   (sección 2), diseñada, con G-code validado y también en EasyEDA, **todavía sin fresar**;
> - la **carcasa** se rehízo para esa baquelita (8 mm más profunda) y **no se ha impreso**:
>   hay que reimprimir frente y tapa; los puentes son los mismos.

---

## 1. Materiales

| Pieza | En tostatronic.com |
|---|---|
| ESP32-C3 Super Mini (tipo C), con sus tiras de pines soldadas | [BTESP32C3SM](https://www.tostatronic.com/?s=BTESP32C3SM&post_type=product) |
| Pantalla redonda GC9A01 de 1.28" (7 pines, sin BLK) | [BTTFTRLJGC9A01](https://www.tostatronic.com/product/pantalla-tft-lcd-circular-gc9a01-de-1-28-pulgadas/) |
| Amplificador I2S MAX98357A, con su tira de 7 y su bornera | [BTMAX98357](https://www.tostatronic.com/product/amplificador-i2s-max98357a-3w-esp32/) |
| Bocina 8 Ω 0.5 W de 40 mm | [BTBOC8O2P](https://www.tostatronic.com/product/bocinas-de-8-ohms-2/) |
| Cargador TP4056 tipo C **con protección** | [BTTP4056TC](https://www.tostatronic.com/product/tp4056-tipo-c/) |
| Holder 18650 de 1 pila para soldar | [Porta pilas 18650](https://www.tostatronic.com/product/porta-pilas-holder-para-bateria-18650-en-serie-p-soldar/) |
| Batería 18650 | — |
| Switch balancín On/Off 117S de 15 × 21 mm | [BTSW117S](https://www.tostatronic.com/product/switch-on-off-117s-1521mm-250vac-6a/) |
| Baquelita de una cara de al menos 35 × 70 mm | — |
| Bornera de 2 tornillos, paso 5.0 mm | — |
| Headers hembra de 2.54 mm: 2 de 1 × 8 (ESP32) y 1 de 1 × 7 (amplificador) | — |
| Tira macho de 2.54 mm: 7 pines (pantalla), 3 (switch) y 6 sueltos (TP4056) | — |
| 9 cables Dupont hembra-hembra (7 de la pantalla y 2 del switch) | — |
| 2 resistencias de 100 kΩ (medidor de batería) | — |
| 5 tornillos **M4 × 16** de cabeza cilíndrica o redonda, con **5 tuercas M4** hexagonales (7 mm entre caras, 3.2 de alto): 3 de la tapa y 2 de los puentes | — |
| Tornillos **M3 × 6**: 2 para la baquelita y 1 a 3 para el holder | — |

---

## 2. La baquelita

![Montaje de la baquelita](baquelita/montaje.png)

Placa de 30.7 × 65.4 mm, una cara, sin puentes. Lleva todo menos el holder: la batería
llega a la **bornera BAT** y de ahí va al TP4056. Los archivos para fresarla (G-code,
Gerber y el script del diseño) están en el repositorio **Proyectos CNC**, carpeta
`Proyecto 7 - 191126`; su `LEEME.md` trae el fresado y el armado paso a paso. Aquí quedan
copias de las vistas: [`baquelita/montaje.png`](baquelita/montaje.png),
[`baquelita/cobre.png`](baquelita/cobre.png) y la plantilla a tamaño real
[`baquelita/plantilla_1a1.pdf`](baquelita/plantilla_1a1.pdf) para presentar los módulos
antes de fresar.

La ESP32 y el amplificador van **enchufados en headers hembra** (quedan 11 mm sobre la placa),
así se pueden cambiar; el TP4056 va soldado directo sobre 6 pines. La misma placa está en EasyEDA Estándar (proyecto "Latido Baquelita v1")
por si se manda a fabricar.

| ESP32-C3 Super Mini | Va a | Nota |
|---|---|---|
| GPIO 6 | Pantalla **SCL** | |
| GPIO 7 | Pantalla **SDA** | |
| GPIO 8 | Pantalla **DC** | |
| GPIO 10 | Pantalla **CS** | |
| GPIO 20 | Pantalla **RST** | |
| 3V3 | Pantalla **VCC** | |
| GPIO 1 | Amplificador **LRC** | |
| GPIO 3 | Amplificador **BCLK** | |
| GPIO 4 | Amplificador **DIN** | |
| GPIO 0 | punto medio del divisor 100 k + 100 k | `BAT+ —[100k]—●—[100k]— GND` |
| 5V | switch (y Vin del amplificador) | |
| GND | GND de todo | |

La pantalla del kit trae 7 pines (`VCC GND SCL SDA DC CS RST`) y **no tiene BLK**: la luz de
fondo va siempre prendida y el brillo no se regula. `SD` y `GAIN` del amplificador se quedan
sin conectar. La bocina va a la bornera del amplificador.

A la placa llegan solo cables: 2 de la batería (bornera **BAT**), 2 Dupont del switch (pines
**SW**), 7 Dupont de la pantalla (tira de arriba, en este orden: **RST CS DC SDA SCL VCC GND**)
y 2 de la bocina (bornera del amplificador).

### Alimentación

```
18650 (holder) ──> bornera BAT ──> B+ / B−  TP4056  OUT+ ──[ switch ]──┬──> pin 5V de la ESP32-C3
                                                    OUT− ──────────────┼──> GND
                                                                       └──> Vin del MAX98357A
```

> ### ⚠️ Antes de conectar el USB de la ESP32
>
> El pin **5V** de la Super Mini está unido a su USB. Si conectas el USB de la ESP32 con el
> switch encendido, los 5 V del cable llegan directo a la batería, sin pasar por el cargador.
> **Apaga el switch (o saca la pila) siempre que programes la placa.** La batería se carga
> únicamente por el USB del TP4056 (la ventana de abajo; la de arriba es la de la ESP32).

### El primer prototipo, cableado a mano

Usa otros pines (`PLACA_BAQUELITA 0` en `config.h`): pantalla SCL 4, SDA 6, DC 5, CS 7,
RST 8; amplificador BCLK 20, LRC 21, DIN 10; batería en GPIO 0; botón opcional en GPIO 1.

---

## 3. Cargar el firmware

1. Arduino IDE con el core **esp32 de Espressif ≥ 3.3.0**.
2. Librerías: **GFX Library for Arduino** (moononournation) ≥ 1.6.5 y **JPEGDEC** (bitbank2).
3. En [`Latido_Bebe/config.h`](Latido_Bebe/config.h) deja `PLACA_BAQUELITA` en **1** para la
   baquelita o ponlo en **0** para el prototipo cableado a mano.
4. Abre `Latido_Bebe/Latido_Bebe.ino` y en *Herramientas*:

| Opción | Valor |
|---|---|
| Placa | ESP32C3 Dev Module |
| USB CDC On Boot | **Enabled** |
| Partition Scheme | No OTA (2MB APP/2MB SPIFFS) |

La partición real sale del `partitions.csv` que va junto al sketch: 1.4 MB de programa y
2.5 MB para el video. Con arduino-cli:

```
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc,PartitionScheme=no_ota Latido_Bebe
```

El USB de la ESP32 sale por la ventana de arriba del costado derecho. Apaga el switch antes
de conectarlo.

---

## 4. Uso

1. Enciende. La pantalla muestra un corazón latiendo con los datos del WiFi y la bocina da
   dos golpes ("lub-dub").
2. En el celular conéctate a la red **`Latido`**, clave **`corazon123`**
   (se cambian en `config.h`). Se abre sola la página; si no, entra a `http://192.168.4.1`.
3. Elige el video del ultrasonido, arrástralo para centrarlo dentro del círculo y escoge
   dónde empieza y cuánto dura. **Probar el tramo con sonido** te deja oírlo antes.
4. **Convertir y enviar**. El celular lo convierte (240 × 240, a 10, 12 o 15 cuadros por segundo,
   audio a 16 kHz) y lo guarda en la memoria de la ESP32. Empieza a reproducirse en bucle.
5. En la misma página están el **volumen**, **Probar la bocina**, pausar y borrar el video.

Para ahorrar batería el WiFi se apaga solo a los 3 minutos sin nadie conectado. Para
volver a entrar: apaga y prende el switch.

**Cuánto cabe:** unos 2.5 MB, es decir alrededor de 30–40 s con buena calidad. Si pides más,
la página baja la calidad de la imagen para que quepa. Lo ideal es un tramo de 10 a 20 s
que empiece y termine parecido, para que el bucle no se note.

A 3.2 V el aparato apaga pantalla y audio para cuidar la celda (el TP4056 con protección
la corta además a ~2.5 V).

---

## 5. Si la bocina no suena

El firmware manda dos golpes cortos a la bocina **al encender** y cada vez que tocas
**Probar la bocina** en la página. Esa prueba no usa el video ni el volumen guardado, así que
separa las dos causas posibles:

| Qué pasa | Dónde está la falla |
|---|---|
| Se oyen los golpes, pero el video sale mudo | En el video. Arriba de la página dice "sin sonido": el archivo se subió sin audio (el video no traía, o el navegador no lo pudo leer). Vuelve a convertirlo con **Incluir el sonido del latido** marcado y fíjate si al terminar avisa "se envía sin audio"; prueba con otro navegador o con el video en MP4. |
| No se oyen los golpes | En el amplificador, la bocina o sus conexiones (lista de abajo). |
| La página dice "El audio no arrancó" | El I2S no inició: revisa los pines en `config.h`. |

Si no se oyen los golpes, con el multímetro:

1. **Vin – GND del MAX98357A**: 3.7 a 4.2 V con batería (5 V con el USB). Si no hay, falta
   alimentación (el Vin sale después del switch).
2. **Bocina suelta**: entre sus dos terminales deben medirse ~8 Ω, y al tocarlas con una
   pila AA debe tronar. Luego revisa que sus cables estén apretados en la bornera.
3. **Pin SD del amplificador**: sin conectar debe medir 0.3 a 0.5 V contra GND. Si mide 0 V
   el amplificador está apagado: une SD con Vin.
4. **LRC, BCLK y DIN** en los pines que marca `config.h` para tu reparto, sin cruzarlos.

En el monitor serie (115200) salen las líneas `[audio] I2S a 16000 Hz (BCLK …, LRC …, DIN …)`
y `[audio] prueba de bocina: enviada` cuando el firmware sí está mandando la señal.

---

## 6. Carcasa

En [`carcasa/`](carcasa/). Piezas en PLA, sin soportes:

| Archivo | Cuántas | Cómo se imprime |
|---|---|---|
| `Latido_Frente.stl` | 1 | con la cara del frente sobre la cama |
| `Latido_Tapa.stl` | 1 | con la cara de afuera sobre la cama (ya viene volteada) |
| `Latido_Puente.stl` | **2** | acostado, con el bloque del tornillo hacia arriba |

**Respecto a la primera versión cambian el frente y la tapa** (la caja creció de 41 a 49 mm de
fondo para que quepan los módulos sobre sus headers, cambiaron las ventanas de los USB y el
switch se recorrió 3 mm); los puentes son los mismos. `carcasa/Simulacion_Ensamble.html` muestra
el armado paso a paso.

![Corte lateral](carcasa/Vista_Corte.png)

**Frente**

- La pantalla arriba y la bocina abajo, detrás de una rejilla en forma de corazón.
- Cada una se aprieta por atrás con un **puente**: la punta izquierda entra en una bolsa de la
  pared y del lado derecho lleva **un tornillo M4 × 16** con tuerca atrapada en el poste. Se mete primero la punta y luego se
  baja el bloque sobre su poste. Sobre la pantalla el puente deja 1 mm libre: ponle un pedacito
  de cinta de espuma para no presionar los componentes. Centra la pantalla en la ventana antes
  de apretar.
- La bocina entra en su anillo; el puente la mantiene asentada. Un cordón de silicón en la
  orilla sigue siendo buena idea: sella el frente, que es lo que le da cuerpo al sonido.
- **Switch** balancín 117S en la pared de arriba; entra a presión por fuera en un corte de
  19.4 × 13.2 mm.
- En el costado derecho hay dos ventanas de 12.6 × 7 mm: abajo la del **USB de carga** (TP4056), pegada
  a la tapa, y arriba, a la altura de la pantalla y más al frente, la del **USB de la ESP32**.

**Tapa**

- **Holder** parado a la izquierda, dentro de un marco ("casita") que lo abraza con 0.1 mm por
  lado, igual que en la báscula. Lleva tres pilotos M3 (uno al centro y los dos de la ficha):
  usa los que coincidan con tu holder. Las terminales caen en dos canales por donde salen los cables.
- **Baquelita** a la derecha, con el cobre hacia la tapa y los módulos hacia el frente. Su orilla
  de abajo entra primero bajo una uña; luego baja sobre dos postes y cuatro columnas y se fija con
  **2 tornillos M3 × 6**. Queda a 4.9 mm de la tapa: corta las puntas de las soldaduras a ~1.5 mm.
- Los cables del holder salen de sus canales por detrás de la baquelita, le dan la vuelta por la
  orilla de abajo y entran a la bornera BAT, que tiene la boca hacia abajo.
- La tapa cierra con 3 tornillos M4 × 16 que entran en tuercas atrapadas en los postes del frente.
- La tapa ya no lleva tuercas ni piezas sueltas (desaparecieron los rieles, el pedestal y la grapa).

### Pausas para las tuercas M4 (solo en el frente)

Las 5 tuercas quedan atrapadas dentro del plástico: hay que pausar la impresión, meterlas
planas hasta el fondo de su hexágono (7.4 mm entre caras, 3.6 de alto) y reanudar. La pausa va
**antes de la primera capa que tapa el hexágono**. Con capas de 0.20 mm, primera capa incluida:

| Pieza | Pausa antes de la capa | Altura | Tuercas |
|---|---|---|---|
| `Latido_Frente.stl` | 32 | 6.2 mm | 2, en los postes de los puentes (pared derecha) |
| `Latido_Frente.stl` | 194 | 38.6 mm | 3, en los postes de la tapa (esquinas) |

Con otro perfil o altura de capa, guíate por la altura y confirma en la vista previa del
laminador que esa capa es la que cierra el hexágono. Sin soportes dentro de los hexágonos.
`validacion_carcasa.json` trae estas mismas alturas.

Todo el interior es la caja acústica de la bocina: quedan unos 144 cm³ de aire. No lo rellenes
y, si quieres un sonido más redondo, pega un poco de guata detrás de la batería.

### Cambiar medidas

`python generar_carcasa.py` (requiere `numpy manifold3d trimesh matplotlib`) vuelve a generar
los STL, las vistas y `validacion_carcasa.json`, que revisa que ninguna pieza choque con otra.
Todas las medidas están al principio del script. Las de la baquelita (`PCB`, `PCB_M3`, `PCB_TP`…)
son las mismas del diseño de la placa: si cambias una, cambia la otra.

## 7. Mide antes de fresar e imprimir

El marco del holder 18650 (76.0 × 20.8 mm) y el corte del switch 117S salen de la carcasa de la
báscula, donde ya se probaron impresos; la pantalla y la bocina ya se probaron en el frente de la
primera versión, y esa parte no cambió. Falta confirmar:

| Medida | Valor usado | Dónde |
|---|---|---|
| Barrenos del TP4056 (posición de sus 6 pads y de la boca del USB) | de la foto de la ficha | plantilla 1:1; `TP_XF`, `TP_XU`, `TP_DOUT`, `TP_DB` en el diseño de la placa |
| Lo que quedan la ESP32 y el amplificador sobre la placa (header hembra + tira macho) | 11.0 mm | `MODULO_ALTO` en `generar_carcasa.py`: mueve la ventana del USB de la ESP32 |
| Lo que queda el TP4056 sobre la placa (plástico de sus pines) | 2.5 mm | `TP_ALTO`: mueve la ventana del USB de carga |
| Alto de la bornera de la batería | 10 mm | cabe hasta 15 mm |
| Alto del holder 18650 | 21.3 mm | `HOLDER` |

Si la imagen sale girada en la carcasa, cambia `TFT_ROTACION` en `config.h`.

---

**Desarrollado por Tostatronic** — Ing. Jorge Alvarado
[tostatronic.com](https://www.tostatronic.com) · Guadalajara, Jalisco
