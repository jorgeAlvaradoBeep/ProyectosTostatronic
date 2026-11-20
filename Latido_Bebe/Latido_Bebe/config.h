/*
 * ============================================================
 *  CONFIGURACION - LATIDO
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 *  www.tostatronic.com
 * ============================================================
 *
 *  Todos los pines y constantes del proyecto viven aqui.
 *
 *  Arduino IDE:
 *    Placa ............. ESP32C3 Dev Module
 *    USB CDC On Boot ... Enabled   (el monitor serie va por el USB; GPIO20 y 21 son pines normales)
 *    Partition Scheme .. No OTA (2MB APP/2MB SPIFFS)
 *                        La particion real sale de partitions.csv, que va junto
 *                        al sketch: 1.4 MB de programa y 2.5 MB para el video.
 *    Si cambias de particion despues de haber subido un video, el video se
 *    pierde (se vuelve a subir desde la pagina).
 *
 *  ------------------------------------------------------------
 *  ESP32-C3 SUPER MINI: PINES
 *  ------------------------------------------------------------
 *  Hay dos repartos de pines; se escoge con PLACA_BAQUELITA (abajo).
 *
 *    Baquelita v1 (PLACA_BAQUELITA 1)         Cableado a mano original (0)
 *                USB-C                                    USB-C
 *   -      5 [ ]     [ ] 5V  <- switch        DC      5 [ ]     [ ] 5V  <- switch
 *   SCL    6 [ ]     [ ] GND                  SDA     6 [ ]     [ ] GND
 *   SDA    7 [ ]     [ ] 3V3 -> pantalla      CS      7 [ ]     [ ] 3V3 -> pantalla
 *   DC     8 [ ]     [ ] 4   DIN              RST     8 [ ]     [ ] 4   SCL
 *   (BOOT) 9 [ ]     [ ] 3   BCLK             (BOOT)  9 [ ]     [ ] 3   -
 *   CS    10 [ ]     [ ] 2   -                DIN    10 [ ]     [ ] 2   -
 *   RST   20 [ ]     [ ] 1   LRC              BCLK   20 [ ]     [ ] 1   boton
 *   -     21 [ ]     [ ] 0   bateria          LRC    21 [ ]     [ ] 0   bateria
 *
 *  La pantalla del kit (VCC GND SCL SDA DC CS RST) no trae pin BLK: la luz de
 *  fondo va siempre prendida y el brillo no se puede regular.
 *
 *  GPIO2, 8 y 9 definen el arranque (strapping):
 *    2 .. no se usa.
 *    8 .. va a una entrada de la pantalla (DC o RST), que no lo jala: en el
 *         arranque queda en alto por la resistencia de la placa.
 *    9 .. es el boton BOOT de la placa; aqui hace lo mismo que el boton externo.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

#define SIN_PIN  (-1)

// 1 = baquelita v1 (Proyectos CNC / Proyecto 7).  0 = el primer prototipo, cableado a mano.
#ifndef PLACA_BAQUELITA
  #define PLACA_BAQUELITA  1
#endif

#if PLACA_BAQUELITA
  // ------------------ PANTALLA GC9A01 (SPI) ------------------
  #define PIN_TFT_SCK     6     // SCL  (pines nativos del SPI del C3)
  #define PIN_TFT_MOSI    7     // SDA
  #define PIN_TFT_DC      8     // DC
  #define PIN_TFT_CS      10    // CS
  #define PIN_TFT_RST     20    // RST
  // ------------------ AMPLIFICADOR MAX98357A (I2S) ------------------
  #define PIN_I2S_BCLK    3
  #define PIN_I2S_LRC     1
  #define PIN_I2S_DIN     4
  // ------------------ BOTON ------------------
  #define PIN_BOTON       SIN_PIN   // la baquelita no lo lleva; queda el BOOT de la placa
#else
  #define PIN_TFT_SCK     4
  #define PIN_TFT_MOSI    6
  #define PIN_TFT_DC      5
  #define PIN_TFT_CS      7
  #define PIN_TFT_RST     8
  #define PIN_I2S_BCLK    20
  #define PIN_I2S_LRC     21
  #define PIN_I2S_DIN     10
  #define PIN_BOTON       1
#endif

// La pantalla del kit no trae BLK. Si la tuya si, pon aqui el pin al que lo cablees
// (en la baquelita quedan libres los GPIO 5 y 21) y vuelve a aparecer el brillo en la pagina.
#define PIN_TFT_BL      SIN_PIN
#define TFT_FRECUENCIA  40000000UL   // con cables largos de protoboard, si ves basura baja a 27000000
#define TFT_ROTACION    0     // 0..3. Cambialo si la imagen sale girada en tu carcasa.

// ------------------ VOLUMEN ------------------
// La bocina es de 0.5 W. Con la bateria (3.7 a 4.2 V) el MAX98357A le puede meter
// casi 1 W, asi que el 100 % del volumen se queda en esta fraccion de la escala.
#define VOLUMEN_TOPE    0.70f
#define VOLUMEN_INICIAL 70    // 0..100, la primera vez

// Al encender suena un "lub-dub" corto junto con el corazon de la pantalla. Sirve de
// prueba: si no se oye, la falla esta en el amplificador, la bocina o su cableado
// (no en el video). 0 = arranca en silencio.
#define SONIDO_AL_ENCENDER  1

// ------------------ BOTON (opcional) ------------------
// Entre el pin y GND. Toque corto: pausa / sigue. Dejarlo presionado 1.5 s:
// prende o apaga el WiFi. El boton BOOT de la placa hace lo mismo.
#define PIN_BOTON_BOOT  9

// ------------------ BATERIA (opcional, recomendado) ------------------
// Divisor de dos resistencias de 100 k: BAT+ --[100k]--+--[100k]-- GND, el punto
// medio al pin. Si no lo cableas el firmware lo nota solo y no hace nada.
#define PIN_BATERIA         0
#define BATERIA_FACTOR      2.0f     // divisor 1:2
#define BATERIA_BAJA_MV     3350     // avisa
#define BATERIA_CORTE_MV    3200     // apaga pantalla y audio para cuidar la celda

// ------------------ WIFI ------------------
#define WIFI_NOMBRE     "Latido"
#define WIFI_CLAVE      "corazon123"     // minimo 8 caracteres; "" = red abierta
// Al encender, el WiFi queda prendido este tiempo. Si nadie se conecta se apaga
// solo para ahorrar bateria (sin video cargado se queda prendido).
#define WIFI_VENTANA_S  180

// ------------------ ARCHIVO ------------------
#define RUTA_VIDEO      "/latido.ltd"
#define VERSION_FW      "1.1.0"

// El monitor serie solo existe por USB: con "USB CDC On Boot" apagado, Serial
// usaria GPIO20/21, que aqui son de la pantalla o del amplificador.
#if ARDUINO_USB_CDC_ON_BOOT
  #define REGISTRO(...)  Serial.printf(__VA_ARGS__)
#else
  #define REGISTRO(...)  do {} while (0)
#endif
