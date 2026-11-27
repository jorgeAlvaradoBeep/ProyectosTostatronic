/*
 * ============================================================
 *  CONFIGURACION - BASCULA MULTIUSOS
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 *  www.tostatronic.com
 * ============================================================
 *
 *  TODOS los pines y constantes del proyecto viven aqui. Ningun
 *  otro archivo lleva un numero de GPIO escrito.
 *
 *  1) Elige tu placa en "SELECCION DE PLACA".
 *  2) En el Arduino IDE elige la placa que corresponde:
 *
 *       PLACA_C6_DEVKIT   ESP32C6 Dev Module
 *       PLACA_C6_MINI     ESP32C6 Dev Module   + USB CDC On Boot: Enabled
 *       PLACA_C5_DEVKIT   ESP32C5 Dev Module
 *       PLACA_C5_MINI     ESP32C5 Dev Module   + USB CDC On Boot: Enabled
 *
 *     Partition Scheme (todas): Minimal SPIFFS (1.9MB APP with OTA)
 *
 *     Ese esquema parte la Flash en dos copias del programa: es lo
 *     que permite actualizar el firmware por WiFi. Con "Huge APP" la
 *     bascula funciona igual, pero sin actualizacion por WiFi.
 *
 *     Las mini no traen convertidor USB-serie: su USB-C va directo
 *     al chip. Sin "USB CDC On Boot: Enabled" el sketch funciona,
 *     pero el monitor serie no muestra nada.
 *
 *  ------------------------------------------------------------
 *  PINES QUE NO SE TOCAN
 *  ------------------------------------------------------------
 *  ESP32-C6   4, 5, 8, 9, 15 ... strapping (definen el arranque)
 *             12, 13 ........... USB (se pierde la programacion)
 *             16, 17 ........... UART0 (monitor serie)
 *             24 a 30 .......... Flash interna
 *
 *  ESP32-C5   NO coincide con el C6. Segun Espressif:
 *             26, 27, 28 ....... strapping de MODO DE ARRANQUE: prohibidos
 *             13, 14 ........... USB
 *             11, 12 ........... UART0 (monitor serie)
 *             16 a 22 .......... Flash
 *             15 ............... CS de la PSRAM: libre SOLO en chips sin
 *                                PSRAM (la mini, C5HF4). En el DevKit no.
 *             2, 3, 7, 25 ...... strapping "de bajo riesgo": solo eligen la
 *                                fuente del JTAG y el flanco de muestreo
 *                                SDIO. No afectan el arranque y aqui SI se
 *                                usan, porque al C5 no le sobran pines
 *                                (GPIO7 es, de hecho, el MOSI nativo de SPI2).
 * ============================================================
 */

#pragma once
#include <Arduino.h>

// ------------------ SELECCION DE PLACA ------------------

#define PLACA_C6_DEVKIT  1   // ESP32-C6-DevKitC-1
#define PLACA_C6_MINI    2   // ESP32-C6 Super Mini
#define PLACA_C5_DEVKIT  3   // ESP32-C5-DevKitC-1
#define PLACA_C5_MINI    4   // ESP32-C5 Mini (NiceMCU ESP32-C5_MINI_V1.0)

#ifndef PLACA
  #define PLACA  PLACA_C6_DEVKIT     // <<< cambia aqui tu placa
#endif

#define SIN_PIN  (-1)   // senal que no va a un GPIO (se cablea fija, ver abajo)

// ------------------ PINES POR PLACA ------------------

// ID_PLACA es el nombre con el que cada placa busca SU firmware en el
// servidor de actualizaciones (ver "ACTUALIZACION DESDE EL SERVIDOR"):
// asi un firmware de DevKit nunca se ofrece a una mini.

#if PLACA == PLACA_C6_DEVKIT
  #define NOMBRE_PLACA    "ESP32-C6 DevKit"
  #define ID_PLACA        "c6-devkit"
  #define PIN_TFT_SCK     18
  #define PIN_TFT_MOSI    19
  #define PIN_TFT_CS      20
  #define PIN_TFT_DC      21
  #define PIN_TFT_RST     22
  #define PIN_TFT_BL      23
  #define PIN_HX_DOUT      6
  #define PIN_HX_SCK       7
  #define PIN_TECLA_1      0   // MENU
  #define PIN_TECLA_2      1   // ARRIBA
  #define PIN_TECLA_3      2   // ABAJO
  #define PIN_TECLA_4      3   // OK

#elif PLACA == PLACA_C6_MINI
  // La Super Mini solo tiene 10 pines "limpios" en el borde: se ahorran
  // dos cableando fijo   BL -> 3V3   y   RST de la pantalla -> 3V3
  // (esta placa no expone EN/RST; el reinicio de la pantalla se hace por
  // comando). Si algun dia falta un pin mas: CS de la pantalla a GND.
  //
  // Asignacion de la PCB v2 (una cara, sin puentes): cada GPIO va al pin
  // del conector que le queda enfrente, asi ninguna pista se cruza.
  //   Pantalla (J5: GND VCC SCL SDA RES DC CS) <- 20 19 18 14, lado derecho
  //   HX711 (DT, SCK) <- 1, 0          Teclado (J4: OK MEN ARR ABJ GND)
  //   OK=2  MENU=3  ARRIBA=6  ABAJO=7  <- lado izquierdo
  // La v1 (cableada a mano) usaba otros pines: no mezclar firmware y placa.
  #define NOMBRE_PLACA    "ESP32-C6 Mini"
  #define ID_PLACA        "c6-mini"
  #define PIN_TFT_SCK     20
  #define PIN_TFT_MOSI    19
  #define PIN_TFT_CS      14
  #define PIN_TFT_DC      18
  #define PIN_TFT_RST     SIN_PIN   // -> 3V3
  #define PIN_TFT_BL      SIN_PIN   // -> 3V3
  #define PIN_HX_DOUT      1
  #define PIN_HX_SCK       0
  #define PIN_TECLA_1      3   // MENU
  #define PIN_TECLA_2      6   // ARRIBA
  #define PIN_TECLA_3      7   // ABAJO
  #define PIN_TECLA_4      2   // OK

#elif PLACA == PLACA_C5_DEVKIT
  #define NOMBRE_PLACA    "ESP32-C5 DevKit"
  #define ID_PLACA        "c5-devkit"
  #define PIN_TFT_SCK      6
  #define PIN_TFT_MOSI     7   // strapping de bajo riesgo (MOSI nativo de SPI2)
  #define PIN_TFT_DC       8
  #define PIN_TFT_RST      9
  #define PIN_TFT_CS      10
  #define PIN_TFT_BL      25   // strapping de bajo riesgo
  #define PIN_HX_DOUT      4
  #define PIN_HX_SCK       5
  #define PIN_TECLA_1     23
  #define PIN_TECLA_2     24
  #define PIN_TECLA_3      2   // strapping de bajo riesgo
  #define PIN_TECLA_4      3   // strapping de bajo riesgo

#elif PLACA == PLACA_C5_MINI
  // La mini usa el C5HF4 (sin PSRAM): GPIO15 queda libre y alcanza para
  // los 12 pines, con brillo por PWM incluido. Variante de ahorro si
  // necesitas pines:  BL -> 3V3  y  RST de la pantalla -> pin RST de la placa.
  #define NOMBRE_PLACA    "ESP32-C5 Mini"
  #define ID_PLACA        "c5-mini"
  #define PIN_TFT_SCK      6
  #define PIN_TFT_MOSI     7   // strapping de bajo riesgo (MOSI nativo de SPI2)
  #define PIN_TFT_DC       8
  #define PIN_TFT_RST      9
  #define PIN_TFT_CS      10
  #define PIN_TFT_BL      15
  #define PIN_HX_DOUT      4
  #define PIN_HX_SCK       5
  #define PIN_TECLA_1      0
  #define PIN_TECLA_2      1
  #define PIN_TECLA_3      2   // strapping de bajo riesgo
  #define PIN_TECLA_4      3   // strapping de bajo riesgo

#else
  #error "PLACA no valida: usa PLACA_C6_DEVKIT, PLACA_C6_MINI, PLACA_C5_DEVKIT o PLACA_C5_MINI"
#endif

// Que la placa elegida aqui coincida con la elegida en el IDE: cablear
// con el mapa de un chip y compilar para el otro es dificil de depurar.
#if (PLACA == PLACA_C6_DEVKIT || PLACA == PLACA_C6_MINI) && !defined(CONFIG_IDF_TARGET_ESP32C6)
  #error "config.h dice ESP32-C6, pero en el IDE hay otra placa. Elige ESP32C6 Dev Module."
#endif
#if (PLACA == PLACA_C5_DEVKIT || PLACA == PLACA_C5_MINI) && !defined(CONFIG_IDF_TARGET_ESP32C5)
  #error "config.h dice ESP32-C5, pero en el IDE hay otra placa. Elige ESP32C5 Dev Module."
#endif

// ------------------ PANTALLA GC9A01 ------------------

const uint16_t TFT_ANCHO        = 240;
const uint16_t TFT_ALTO         = 240;
const uint32_t TFT_FRECUENCIA   = 40000000;  // 40 MHz. Con cables largos baja a 20 MHz
const uint8_t  TFT_ROTACION     = 0;         // 0..3, segun como montes la pantalla
const bool     TFT_IPS          = true;      // los modulos GC9A01 redondos son IPS
const uint8_t  TFT_BRILLO       = 200;       // 0..255 (solo si BL va a un GPIO)

// ------------------ HX711 ------------------

// El modulo de fabrica viene a 10 muestras por segundo (pin RATE en bajo),
// medido asi en la placa real. Si le pones RATE en alto (80 SPS), cambia
// este valor: de aqui salen las ventanas del filtro y los tiempos de
// estabilidad.
const uint8_t  HX_MUESTRAS_POR_SEGUNDO = 10;

// Si DOUT no baja en este tiempo, la celda esta desconectada o el HX711
// sin alimentacion. Se avisa en pantalla en vez de colgar la bascula.
const uint16_t HX_ESPERA_MS = 300;

// ------------------ BASCULA ------------------

// Celdas soportadas y su "division": el paso minimo que muestra la
// pantalla. No es la resolucion del HX711 (que es mucho mas fina), sino
// lo que la celda sostiene sin que el ultimo digito baile.
struct Celda {
  uint8_t capacidadKg;
  float   divisionG;
};
const Celda CELDAS[] = {
  {  1, 0.1f },
  {  5, 0.5f },
  { 10, 1.0f },
  { 20, 1.0f },
};
const uint8_t NUM_CELDAS = sizeof(CELDAS) / sizeof(CELDAS[0]);

// Estabilidad: el peso se da por asentado cuando el valor filtrado pasa
// este tiempo sin salirse de una banda de +/- ESTABLE_BANDA_DIV divisiones.
const uint16_t ESTABLE_MS          = 1000;
const float    ESTABLE_BANDA_DIV   = 1.0f;
const int32_t  ESTABLE_BANDA_SIN_CAL = 300;   // en cuentas, antes de calibrar

// Cero al arrancar: si lo que hay en el plato difiere del cero calibrado
// en menos de este porcentaje de la capacidad, se toma como cero nuevo
// (corrige la deriva de un dia a otro). Si es mas, se asume que hay algo
// encima y se respeta el cero de la calibracion.
const float CERO_ARRANQUE_PORCIENTO = 10.0f;

// Seguimiento de cero: con el plato vacio y estable, derivas menores a
// media division se corrigen solas (como hacen las basculas comerciales).
const float SEGUIMIENTO_CERO_DIV = 0.5f;

// Tara y cero solo se toman con el peso estable. Si se piden mientras se
// mueve, se espera hasta este tiempo a que se asiente.
const uint16_t ESPERA_ESTABLE_MS = 4000;

// Retencion del ultimo digito: ya estable, el valor que se muestra solo
// cambia cuando el filtrado se aleja mas de esto (en divisiones). Sin esto,
// con el plato en reposo la pantalla baila entre -0.1, 0.0 y 0.1 cada vez
// que el ruido cruza el medio de una division.
const float HISTERESIS_DIV = 0.6f;

// ------------------ AFINAR RUIDO (MENU > Afinar ruido) ------------------
// Cada celda, cada mesa y cada fuente hacen un ruido distinto. Este
// asistente ESCUCHA la celda en reposo (plato vacio y con un objeto) y mide
// cuanto tarda en asentarse al poner y quitar algo. Con eso elige el tamano
// del filtro, la banda de estabilidad y el promedio largo (ver ruido.h).
const uint32_t AFINAR_ESCUCHA_MS      = 6000;   // cuanto se escucha cada vez
const uint32_t AFINAR_ASENTAR_MAX_MS  = 8000;   // si no se asento en esto, se sigue de todos modos
const float    AFINAR_ESCALON_DIV     = 20.0f;  // un objeto "cuenta" si mueve la lectura mas de esto
const float    RUIDO_SIGMA_OBJETIVO_DIV = 0.3f; // ruido que se busca a la salida del filtro, en divisiones
const float    RUIDO_PANTALLA_OBJETIVO_DIV = 0.15f;  // y en lo que se muestra, ya estable

// ------------------ CALIBRACION (tres pesos) ------------------
// Se calibra con el plato vacio y TRES pesos conocidos: bajo, medio y alto.
// El factor (cuentas por gramo) sale de la recta de minimos cuadrados que
// pasa por el cero medido; los pesos grandes pesan mas en la cuenta porque
// son los de mejor senal. Con un solo peso, un error de la pesa de
// referencia se copia en todo el rango y nadie lo nota; con tres, el que
// no concuerda con los otros dos se delata y se pide repetirlo.
const uint8_t  CAL_PUNTOS = 3;
// Pesos que se proponen (porcentaje de la capacidad): 200, 500 y 1000 g
// en la celda de 1 kg. Se pueden cambiar con las teclas o en la pagina;
// la bascula recuerda los ultimos usados.
const float    CAL_PROPUESTA_PORCIENTO[CAL_PUNTOS] = { 20.0f, 50.0f, 100.0f };
// Cada peso debe ser mayor que el anterior, mover la lectura al menos
// CAL_CUENTAS_MINIMAS respecto al cero y al peso anterior, el primero
// pesar al menos CAL_PESO_MIN_PORCIENTO de la capacidad y el ultimo al
// menos CAL_PESO_ALTO_PORCIENTO (calibrar solo con pesos chicos
// multiplica el error en la parte alta del rango).
const int32_t  CAL_CUENTAS_MINIMAS     = 5000;
const float    CAL_PESO_MIN_PORCIENTO  = 5.0f;
const float    CAL_PESO_ALTO_PORCIENTO = 50.0f;
// Un peso "no concuerda" si, con el factor que marcan los otros, se desvia
// mas de este porcentaje de su valor o de estas divisiones (lo que sea
// mayor). Entonces no se guarda nada y se pide repetir ese peso.
const float    CAL_DESVIO_MAX_PORCIENTO = 1.0f;
const float    CAL_DESVIO_MAX_DIV       = 3.0f;

// ------------------ CONTADOR DE PIEZAS ------------------

// La muestra con la que se saca el peso de una pieza debe pesar al menos
// estas divisiones. La bascula se puede equivocar media division al pesar
// la muestra; con 50 divisiones ese error es del 1 %, y el conteo sale
// exacto hasta unas 50 piezas. Con muestras mas chicas se avisa y se
// sugiere cuantas piezas poner. Para contar cientos: muestras mas grandes.
const float CONTAR_MUESTRA_MIN_DIV = 50.0f;

// Si el conteo cae a menos de esto de la mitad entre dos enteros (por
// ejemplo 12.4 piezas), se avisa: puede ser 12 o 13.
const float CONTAR_AMBIGUO = 0.15f;

// ------------------ TECLADO 1x4 ------------------
// Comun del teclado a GND; cada tecla a su GPIO con INPUT_PULLUP.

const uint16_t TECLA_REBOTE_MS    = 25;
const uint16_t TECLA_LARGA_MS     = 600;
const uint16_t TECLA_REPETIR_MS   = 110;   // repeticion mientras sigue presionada

// ------------------ RED WiFi ------------------
// Sin claves escritas en el codigo: la red se elige desde el telefono, en
// el portal que abre la propia bascula, y se guarda en la NVS.

#define RED_AP_SSID      "Tostatronic-Bascula"   // red abierta del portal
#define RED_NOMBRE_MDNS  "tostabascula"          // http://tostabascula.local

const uint32_t RED_ESPERA_MS     = 20000;    // tope para enlazarse al router
const uint32_t RED_REINTENTO_MS  = 180000;   // portal sin nadie conectado: reintenta la red guardada

// Ya conectada, la red del portal sigue un momento mas para que el
// telefono alcance a leer la IP; luego se apaga sola.
const uint32_t RED_CIERRE_PORTAL_MS     = 8000;    // desde que el telefono vio la IP
const uint32_t RED_CIERRE_PORTAL_MAX_MS = 30000;   // aunque nunca la haya visto

// Potencia de transmision. De fabrica son 20 dBm; con 15 cada rafaga del
// radio jala menos corriente de los 3.3 V que comparte el HX711, y dentro
// de una casa alcanza de sobra. Si el router queda lejos, sube a 20.
const int8_t RED_POTENCIA_DBM = 15;

// ------------------ ACTUALIZACION POR WiFi ------------------

// La pagina solo acepta un firmware mientras la bascula lo permite: hay
// que abrir MENU > Conexion > Actualizar con las teclas. Asi nadie en la
// red puede cambiarle el programa sin estar frente a ella.
const uint32_t OTA_VENTANA_MS = 300000;      // 5 minutos

// Lo mismo para recalibrar desde la pagina web: tara, cero y conteo son
// libres, pero cambiar la calibracion pide abrir antes el permiso en
// MENU > Conexion > Calibrar web.
const uint32_t CAL_WEB_VENTANA_MS = 300000;  // 5 minutos

// Peso en vivo: cada cuanto se manda a los navegadores conectados, y
// cuantos se atienden a la vez (cada uno deja una conexion abierta).
const uint16_t WEB_PESO_MS      = 200;
const uint8_t  WEB_MAX_OYENTES  = 4;

// ------------------ ERP (WebSocket) ------------------
// La bascula es un servidor WebSocket: un ERP o punto de venta de la misma
// red se conecta a ws://<ip>:81/ y recibe el peso en vivo, o pide una
// captura del peso ya asentado para guardarlo (ver erp.h y
// docs/ERP_WEBSOCKET.md).
const uint16_t ERP_PUERTO         = 81;
const uint8_t  ERP_PROTOCOLO      = 1;       // sube si un mensaje cambia de forma
const uint8_t  ERP_MAX_CLIENTES   = 3;       // conexiones a la vez; una mas saca a la mas callada
const uint16_t ERP_PESO_MS        = 200;     // cada cuanto se revisa si hay peso nuevo que mandar
const uint32_t ERP_PING_MS        = 20000;   // ping a cada cliente, para saber que sigue ahi
const uint32_t ERP_SIN_SENAL_MS   = 65000;   // sin contestar nada en este tiempo: se suelta
const uint32_t ERP_SALUDO_MS      = 5000;    // tope para terminar el saludo HTTP
const uint32_t ERP_CIERRE_MS      = 1000;    // tras mandar el cierre, lo que se espera a que el cliente corte
const uint32_t ERP_CAPTURA_MS     = 5000;    // espera de una captura si el ERP no dice otra
const uint32_t ERP_CAPTURA_MAX_MS = 30000;   // lo mas que puede pedir

// Un firmware recien llegado se da por bueno hasta que lleva este tiempo
// corriendo. Si se reinicia antes (no arranca, se cuelga), la placa vuelve
// sola al firmware anterior.
const uint32_t OTA_CONFIRMAR_MS = 10000;

// ------------------ ACTUALIZACION DESDE EL SERVIDOR ------------------
// Cada vez que arranca y se conecta al WiFi, la bascula consulta en el
// servidor de Tostatronic si hay un firmware mas nuevo para SU placa
// (ID_PLACA). Si lo hay, lo ofrece en la pantalla; solo se descarga e
// instala al presionar OK. Nunca se instala solo.
//
// En el servidor vive un archivo con la lista de versiones y, junto a el,
// los .bin (los genera docs/herramientas/publicar_firmware.sh):
//
//   versiones.json
//   {
//     "c6-mini": { "version": "0.5", "archivo": "Bascula_v0.5_C6-Mini.bin",
//                  "tamano": 1318912, "sha256": "...", "notas": "..." },
//     ...
//   }
//
// Lo descargado se comprueba contra el SHA-256 anunciado y, ademas, el
// chip verifica la imagen antes de activarla. Si no arranca, regresa solo
// al firmware anterior (OTA_CONFIRMAR_MS). Como se descarga por HTTP (sin
// cifrar), el SHA-256 es lo que garantiza que llego lo que se publico.

#define OTA_SERVIDOR_URL        "http://143.198.173.21/updates/bascula/"
#define OTA_ARCHIVO_VERSIONES   "versiones.json"

const uint32_t OTA_SERVIDOR_ESPERA_MS = 8000;    // tope para consultar la lista
const uint32_t OTA_DESCARGA_ESPERA_MS = 15000;   // sin datos este tiempo: se corto la descarga

// ------------------ ATRIBUCION ------------------

#define PROYECTO_NOMBRE   "Báscula Multiusos"
#define PROYECTO_VERSION  "1.0"
#define PROYECTO_AUTOR    "Tostatronic"
#define PROYECTO_ING      "Ing. Jorge Alvarado"
#define PROYECTO_WEB      "tostatronic.com"
