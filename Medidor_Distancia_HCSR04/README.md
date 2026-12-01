# Medidor de distancia — HC-SR04 + ESP32 (o Arduino UNO)

Proyecto demostrativo de **Tostatronic** — Ing. Jorge Alvarado.
Episodio 1 de la serie **«El que no enseña no vende»**.

Mide la distancia con el sensor ultrasónico **HC-SR04** y la muestra **en vivo en el
navegador** de tu teléfono o tu compu. La placa abre un **portal cautivo** para que elijas
tu WiFi (no se escribe ninguna clave en el código) y manda cada lectura por **WebSocket**,
10 veces por segundo.

La versión para **Arduino UNO** mide exactamente igual, pero como el UNO no tiene WiFi,
la distancia sale por el **Monitor Serie**.

---

## 1. ¿Cuál sketch abro?

Hay **un sketch por placa**, porque los pines no son los mismos. La lógica es idéntica.

| Tu placa | Abre este sketch | Placa en el IDE | TRIG | ECHO |
|---|---|---|---|---|
| **ESP32 DevKit** (WROOM-32, DevKit V1) — *la del video* | `ESP32_Medidor_Distancia/` | *ESP32 Dev Module* | GPIO 5 | GPIO 18 (con divisor) |
| **ESP32-C3 SuperMini** | `ESP32C3_SuperMini_Medidor_Distancia/` | *Nologo ESP32C3 Super Mini* (ya trae *USB CDC On Boot: Enabled*) | GPIO 3 | GPIO 4 (con divisor) |
| **ESP32-C5-DevKitC-1** | `ESP32C5_Medidor_Distancia/` | *ESP32C5 Dev Module* | GPIO 4 | GPIO 5 (con divisor) |
| **ESP32-C5 SuperMini** | `ESP32C5_SuperMini_Medidor_Distancia/` | *ESP32C5 Dev Module* + **USB CDC On Boot: Enabled** | GPIO 4 | GPIO 5 (con divisor) |
| **ESP32-C6-DevKitC-1** | `ESP32C6_Medidor_Distancia/` | *ESP32C6 Dev Module* | GPIO 2 | GPIO 3 (con divisor) |
| **ESP32-C6 SuperMini** | `ESP32C6_SuperMini_Medidor_Distancia/` | *ESP32C6 Dev Module* + **USB CDC On Boot: Enabled** | GPIO 2 | GPIO 3 (con divisor) |
| **Arduino UNO** (sin WiFi) | `UNO_Medidor_Distancia/` | *Arduino Uno* | D9 | D10 (directo) |

Si eliges la placa equivocada en el Arduino IDE, el sketch **no compila**: cada uno
verifica el chip con un `#error` que te dice cuál abrir.

> **USB CDC On Boot en la C5 y la C6 SuperMini:** estas placas no traen convertidor
> USB-serie; su USB-C va directo al chip. Sin *Herramientas → USB CDC On Boot → Enabled*
> el sketch funciona igual, pero el Monitor Serie no muestra nada.

Las versiones ESP32 no necesitan librerías extra: todo viene con el paquete **esp32 de
Espressif (versión 3.x)**. La del UNO tampoco usa librerías.

---

## 2. Materiales

| Cant. | Componente |
|---|---|
| 1 | Sensor ultrasónico **HC-SR04** |
| 1 | Una de las placas de la tabla de arriba |
| 1 | Resistencia de **1 kΩ** ¼ W (no se usa con el UNO) |
| 1 | Resistencia de **2 kΩ** ¼ W (no se usa con el UNO) |
| — | Protoboard y cables Dupont |
| 1 | Cable USB para programar y alimentar la placa |

---

## 3. Conexión

En todas las placas ESP32 el cableado es el mismo; solo cambian los pines:

- **VCC** del sensor al **5V** de la placa (el HC-SR04 es de 5 V).
- **GND** a **GND**: tierra común.
- **Trig** directo al GPIO de TRIG.
- **Echo** al GPIO de ECHO **a través del divisor**:

```
ECHO ---[ 1 kΩ ]---+--- GPIO de ECHO
                   |
                [ 2 kΩ ]
                   |
                  GND
```

### ¿Por qué el divisor?

El HC-SR04 contesta por **Echo con un pulso de 5 V**, y los pines de las ESP32 son de
**3.3 V**. Las dos resistencias bajan ese pulso:

**5 V × 2 kΩ / (1 kΩ + 2 kΩ) = 3.3 V**

El GPIO se conecta al **punto de en medio** (el nodo entre las dos resistencias), no al
pin Echo. **Trig va directo**: la ESP32 saca 3.3 V y el sensor los toma como un «1».

### ¿Y en el UNO?

El UNO trabaja a **5 V**, igual que el sensor: **Echo va directo a D10**, sin divisor.

---

### ESP32 DevKit (la del video)

![Conexión del HC-SR04 a un ESP32 DevKit V1 de 30 pines](docs/conexion-esp32.png)

| HC-SR04 | ESP32 DevKit | Nota |
|---|---|---|
| VCC | **VIN** (5 V) | 5 V del USB |
| GND | GND | tierra común |
| Trig | **GPIO 5** (D5) | directo |
| Echo | **GPIO 18** (D18) | con divisor 1 kΩ / 2 kΩ |

### ESP32-C3 SuperMini

![Conexión del HC-SR04 a una ESP32-C3 SuperMini](docs/conexion-esp32c3-supermini.png)

| HC-SR04 | ESP32-C3 SuperMini | Nota |
|---|---|---|
| VCC | **5V** | 5 V del USB-C |
| GND | GND | tierra común |
| Trig | **GPIO 3** | directo |
| Echo | **GPIO 4** | con divisor 1 kΩ / 2 kΩ |

GPIO 3 y 4 quedan del mismo lado que 5V, GND y 3V3. Se evitan 2, 8 y 9 (arranque; el 8
es el LED y el 9 el botón BOOT) y 20 y 21 (RX/TX).

### ESP32-C5-DevKitC-1

![Conexión del HC-SR04 a una ESP32-C5-DevKitC-1](docs/conexion-esp32c5.png)

| HC-SR04 | ESP32-C5-DevKitC-1 | Nota |
|---|---|---|
| VCC | **5V** (J1, pin 14) | 5 V del USB |
| GND | G (J3, pin 12) | tierra común |
| Trig | **GPIO 4** (J3, pin 8) | directo |
| Echo | **GPIO 5** (J3, pin 9) | con divisor 1 kΩ / 2 kΩ |

GPIO 4 y 5 están juntos en el conector J3. Se evitan los pines de arranque (2, 3, 7, 25
a 28; el 27 es además el LED RGB), 11 y 12 (TX/RX), 13 y 14 (USB) y 15 (PSRAM).

### ESP32-C5 SuperMini

![Conexión del HC-SR04 a una ESP32-C5 SuperMini (dibujo esquemático)](docs/conexion-esp32c5-supermini.png)

| HC-SR04 | ESP32-C5 SuperMini | Nota |
|---|---|---|
| VCC | **5V** | 5 V del USB-C |
| GND | GND | tierra común |
| Trig | **GPIO 4** | directo |
| Echo | **GPIO 5** | con divisor 1 kΩ / 2 kΩ |

> Esta placa se dibuja **de forma esquemática**: no encontramos un pinout confiable de su
> orden físico. Busca en la serigrafía de tu placa los rótulos **5V**, **GND**, **4** y **5**.

### ESP32-C6-DevKitC-1

![Conexión del HC-SR04 a una ESP32-C6-DevKitC-1](docs/conexion-esp32c6.png)

| HC-SR04 | ESP32-C6-DevKitC-1 | Nota |
|---|---|---|
| VCC | **5V** (J1, pin 14) | 5 V del USB |
| GND | G (J1, pin 15) | tierra común |
| Trig | **GPIO 2** (J1, pin 12) | directo |
| Echo | **GPIO 3** (J1, pin 13) | con divisor 1 kΩ / 2 kΩ |

Los cuatro cables van al conector **J1**, en pines seguidos: 2, 3, 5V y G. Se evitan 4,
5, 8, 9 y 15 (arranque; el 8 es el LED RGB), 16 y 17 (TX/RX) y 12 y 13 (USB).

### ESP32-C6 SuperMini

![Conexión del HC-SR04 a una ESP32-C6 SuperMini](docs/conexion-esp32c6-supermini.png)

| HC-SR04 | ESP32-C6 SuperMini | Nota |
|---|---|---|
| VCC | **5V** | 5 V del USB-C |
| GND | GND | tierra común |
| Trig | **GPIO 2** | directo |
| Echo | **GPIO 3** | con divisor 1 kΩ / 2 kΩ |

GPIO 2 y 3 quedan juntos en el borde de TX/RX. Se evitan 4, 5, 8, 9 y 15 (arranque; el 8
es el LED RGB, el 9 el botón BOOT y el 15 el LED azul), 16 y 17 (TX/RX) y 12 y 13 (USB).

> **SuperMini: guíate por la serigrafía de tu placa.** No hay una SuperMini «oficial»:
> cada fabricante acomoda los pines a su manera. Los diagramas de la C3 y la C6 siguen el
> orden más común, pero lo que manda es el rótulo impreso junto a cada pin.

### Arduino UNO

![Conexión del HC-SR04 a un Arduino UNO R3, sin divisor](docs/conexion-uno.png)

| HC-SR04 | Arduino UNO | Nota |
|---|---|---|
| VCC | **5V** (tira POWER) | |
| GND | GND | tierra común |
| Trig | **D9** | directo |
| Echo | **D10** | **directo, sin divisor** |

---

## 4. Cómo se usa

### Versiones ESP32 (con WiFi)

1. Abre el sketch de tu placa (sección 1), elige la placa en *Herramientas → Placa* y súbelo.
2. La primera vez, la placa no conoce ningún WiFi y abre su propia red abierta:
   **`Tostatronic-Medidor`**.
3. Conéctate a esa red con el teléfono. El portal se abre solo; si no, abre
   `http://192.168.4.1` en el navegador.
4. Elige tu WiFi de la lista (puedes darle a *Buscar de nuevo*), escribe la clave
   (mínimo 8 caracteres) y toca **Conectar**. Puede tardar hasta 20 segundos.
5. Si conecta, el portal te muestra la **IP** de la placa y la dirección
   **`http://medidor.local`**. La clave se guarda en la placa: la próxima vez se conecta
   sola. El portal se cierra unos segundos después.
6. Regresa tu teléfono a tu WiFi y abre `http://medidor.local` o la IP. Si tu teléfono no
   encuentra `medidor.local`, usa la IP.

La página del medidor muestra la distancia en **cm** y en **metros**, una barra de 0 a
4 m, la **mínima** y la **máxima** (con un botón para reiniciarlas) y cuántas
**lecturas por segundo** están llegando. Arriba dice **EN VIVO** mientras el WebSocket
está conectado; si se corta, se reconecta solo. Pueden verla hasta **4 navegadores a la
vez**.

**Sin WiFi:** conectado a la red `Tostatronic-Medidor`, abre
**`http://192.168.4.1/medidor`** (o toca *Ver la distancia sin conectarlo al WiFi* al pie
del portal).

**Si la clave está mal** o la red no responde en 20 segundos, el portal sigue abierto y te
avisa para que lo intentes otra vez.

#### Cambiar o borrar el WiFi guardado

Abajo de la distancia, la página del medidor tiene una sección **WiFi** que dice a qué red
está conectada la placa y su IP, con el botón **Olvidar este WiFi**:

1. Abre el medidor desde tu WiFi (`http://medidor.local` o la IP) y toca
   **Olvidar este WiFi**.
2. La página pide confirmación ahí mismo: toca **Sí, olvidar** (o **Cancelar**).
3. La placa borra la red guardada y abre de nuevo su propia red `Tostatronic-Medidor`.
   La página te lo dice y deja de recibir la distancia (arriba dice **SIN WIFI**).
4. Conecta tu teléfono a `Tostatronic-Medidor` y elige otra red en el portal, como la
   primera vez. Si el portal no se abre solo, entra a `http://192.168.4.1`.

Si abres el medidor conectado a la red de la placa (`http://192.168.4.1/medidor`), en
lugar del botón aparece el enlace **Elegir un WiFi**, que te lleva al portal.

Otras formas, que también funcionan:

- Si al encender **no logra conectarse** a la red guardada en 20 segundos (otro lugar,
  router apagado), abre de nuevo el portal `Tostatronic-Medidor` y ahí eliges otra red;
  la nueva reemplaza a la anterior. Mientras nadie use el portal, cada 3 minutos vuelve a
  intentar con la red guardada.
- El botón usa la dirección `/olvidar` (solo por **POST**); también se puede mandar a
  mano desde una compu en la misma red:

  ```
  curl -X POST http://medidor.local/olvidar
  ```

  Borra la red guardada y abre el portal.
- Para dejar la placa como nueva: en el IDE activa *Herramientas → Erase All Flash Before
  Sketch Upload → Enabled* y vuelve a subir el sketch.

#### Monitor Serie (115200 baudios)

Imprime lo que va pasando con la red (`[red] Portal abierto…`, `[red] Conectada a…`
con la IP) y cada lectura: `Distancia: 23.4 cm` o `Distancia: fuera de rango`.

### Versión Arduino UNO (sin WiFi)

1. Abre `UNO_Medidor_Distancia/`, elige *Herramientas → Placa → Arduino Uno* y súbelo.
2. Abre *Herramientas → Monitor Serie* a **115200 baudios**, o
   *Herramientas → Serial Plotter* (también a 115200) para verla como gráfica.

Cada lectura sale como `Distancia_cm:23.4`. Cuando no hay nada enfrente sale
`Fuera de rango - nada enfrente o demasiado lejos`, una línea sin números para que el
Serial Plotter la ignore y la gráfica no brinque a cero.

---

## 5. Cómo funciona

### Cómo mide el HC-SR04

1. La placa pone **Trig en alto 10 µs**. El sensor lanza una ráfaga de ultrasonido de
   **40 kHz**.
2. El sensor pone **Echo en alto** hasta que regresa el eco. Lo que dura ese pulso es el
   tiempo de **ida y vuelta**; el código lo mide con `pulseIn()` y espera como máximo
   25 ms (4 m de ida y 4 de vuelta tardan unos 23 ms), así el `loop()` nunca se atora.
3. Distancia = tiempo × velocidad del sonido ÷ 2:

```cpp
float cm = duracionUs * 0.0343f / 2.0f;   // 343 m/s a 20 °C = 0.0343 cm/µs
```

Se divide entre 2 porque el sonido fue y regresó. Lo que quede fuera de **2 cm a 4 m**
(el alcance del sensor) se reporta como «fuera de rango».

Se mide cada **100 ms** (10 lecturas por segundo): el sensor necesita al menos 60 ms
entre un disparo y otro para que el eco anterior ya se haya apagado.

### Filtro de mediana de 3

El HC-SR04 a veces da una lectura disparada. El código guarda las **tres últimas** y
entrega **la de en medio**: un brinco aislado nunca llega a la pantalla, y si la
distancia cambia de verdad, la mediana la sigue en dos lecturas.

### ¿Por qué WebSocket?

Con una página normal, el navegador tendría que estar preguntando «¿ya hay dato nuevo?»
una y otra vez. Con **WebSocket** la conexión se queda abierta y **la placa empuja** cada
distancia en cuanto la mide.

- La página vive en el puerto **80**; el WebSocket, en el puerto **81** de la misma placa.
- El saludo es el del estándar (RFC 6455): el navegador manda una clave, la placa la
  «firma» con SHA-1 + base64 y desde ahí cada distancia viaja como una trama de texto:
  `23.4`, o `-1` si está fuera de rango.
- Las páginas van guardadas en la memoria de programa y **no cargan nada de internet**:
  funcionan igual dentro del portal, donde no hay salida.

### El portal cautivo

- La placa levanta su propia red abierta (**AP**) en `192.168.4.1`, y al mismo tiempo su
  parte de estación (**STA**) escanea las redes y prueba la clave sin soltar al teléfono.
- Un **DNS comodín** contesta cualquier dominio con la IP de la placa. Los teléfonos, al
  conectarse, piden direcciones de prueba (como `generate_204` o `hotspot-detect.html`)
  para saber si hay internet; la placa las redirige al portal y por eso el teléfono lo
  abre solo.
- Si la conexión funciona, la red y la clave se guardan en la **NVS** (la memoria no
  volátil del ESP32, con `Preferences`). Se guardan **solo si conecta**: una clave mal
  escrita nunca reemplaza a la buena.
- Ya conectada, la placa se anuncia por **mDNS** como `medidor.local`.

En las **SuperMini** el radio va a **8 dBm** en lugar de 15: su antena viene mal
acoplada y a toda potencia el teléfono a veces ni ve la red.

---

## 6. Estructura de un sketch

```
ESP32_Medidor_Distancia/
├── ESP32_Medidor_Distancia.ino   ← medición, filtro y loop()
├── config.h                      ← pines y ajustes: LO ÚNICO QUE CAMBIA ENTRE PLACAS
├── red.h / red.cpp               ← WiFi con portal cautivo y NVS
├── web.h / web.cpp               ← páginas (puerto 80) y WebSocket (puerto 81)
└── paginas.h                     ← el HTML del portal y del medidor
```

> **Lo único que cambia entre placas es `config.h`** (pines, nombre de la placa y potencia
> del radio). `red.*`, `web.*` y `paginas.h` son idénticos en los seis sketches ESP32.
> El del UNO es un solo `.ino` con la misma medición y el mismo filtro.

Estructura del proyecto:

```
Medidor_Distancia_HCSR04/
├── README.md
├── ESP32_Medidor_Distancia/
├── ESP32C3_SuperMini_Medidor_Distancia/
├── ESP32C5_Medidor_Distancia/
├── ESP32C5_SuperMini_Medidor_Distancia/
├── ESP32C6_Medidor_Distancia/
├── ESP32C6_SuperMini_Medidor_Distancia/
├── UNO_Medidor_Distancia/
└── docs/                ← diagramas de conexión (SVG y PNG)
    └── herramientas/    ← generar_diagramas.py y rasterizar.mjs
```

---

## 7. Notas y problemas comunes

| Síntoma | Causa más probable |
|---|---|
| Siempre «fuera de rango» | Trig y Echo invertidos, o falta la tierra común |
| No mide, o mide mal, con VCC del sensor en **3V3** | El HC-SR04 es de **5 V**: VCC va al pin 5V (VIN en el DevKit), no al 3V3 |
| Mide bien, pero el GPIO quedó entre Echo y el 1 kΩ | Así le llegan **5 V** a un pin de 3.3 V: muévelo al **nodo** (entre 1 kΩ y 2 kΩ) |
| Olvidaste el divisor y Echo va directo a la ESP32 | Lo mismo: 5 V en un pin de 3.3 V. Puede «funcionar», pero castiga el GPIO; pon el divisor |
| Lecturas que brincan | Objeto a menos de 2 cm, o superficie blanda o inclinada que no regresa bien el eco |
| El teléfono no ve la red `Tostatronic-Medidor` (SuperMini) | Ya va a 8 dBm por eso; acerca el teléfono. Revisa que la placa esté alimentada por un buen cable USB |
| No sé cuál pin es cuál en mi SuperMini | El orden cambia según el fabricante: guíate por la serigrafía |
| El Monitor Serie no muestra nada (C5 / C6 SuperMini) | Falta *USB CDC On Boot: Enabled* |
| No abre `medidor.local` | Usa la IP que te mostró el portal (también sale en el Monitor Serie) |
| El portal dice que no pudo conectar | Clave mal escrita, o la red está lejos |

- **Con el UNO no hace falta el divisor:** sensor y placa trabajan a 5 V.
- **Tierra común siempre:** sin GND compartido, el pulso de Echo no tiene referencia.

---

**Desarrollado por Tostatronic** — Ing. Jorge Alvarado
