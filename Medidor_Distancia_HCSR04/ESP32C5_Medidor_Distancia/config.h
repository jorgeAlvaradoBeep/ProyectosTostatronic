/*
 * ============================================================
 *  CONFIGURACION - lo unico que cambia de una placa a otra
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  PLACA DE ESTE SKETCH: ESP32-C5 DevKit (ESP32-C5-DevKitC-1)
 *  En el IDE: Herramientas > Placa > "ESP32C5 Dev Module"
 *
 *  ------------------------------------------------------------
 *  CONEXION DEL HC-SR04
 *  ------------------------------------------------------------
 *    HC-SR04 VCC  -> 5V del DevKit        (el sensor es de 5 V)
 *    HC-SR04 GND  -> GND
 *    HC-SR04 TRIG -> GPIO 4               (directo)
 *    HC-SR04 ECHO -> GPIO 5               (CON DIVISOR, ver abajo)
 *
 *  GPIO 4 y 5 estan juntos en el conector J3. Se evitan:
 *  2, 3, 7, 25, 26, 27 y 28 (arranque; 27 es ademas el LED RGB),
 *  11 y 12 (monitor serie TX/RX), 13 y 14 (USB) y 15 (PSRAM).
 *
 *  OJO CON ECHO: el HC-SR04 responde con un pulso de 5 V y los
 *  pines de esta placa son de 3.3 V. Se baja con dos resistencias:
 *
 *      ECHO ---[ 1 kohm ]---+--- GPIO 5
 *                           |
 *                        [ 2 kohm ]
 *                           |
 *                          GND
 *
 *      5 V x 2k / (1k + 2k) = 3.3 V
 *
 *  TRIG va directo: la placa saca 3.3 V y el sensor lo toma
 *  como un "1" sin problema.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

// ---------------- placa ----------------
#define NOMBRE_PLACA "ESP32-C5 DevKit"

// ---------------- sensor ultrasonico ----------------
const uint8_t PIN_TRIG = 4;
const uint8_t PIN_ECHO = 5;

// El HC-SR04 mide de 2 cm a 4 m. Lo que quede fuera se reporta
// como "fuera de rango".
const float DISTANCIA_MIN_CM = 2.0f;
const float DISTANCIA_MAX_CM = 400.0f;

// Tope de espera del eco. 4 m de ida y 4 m de vuelta tardan unos
// 23 ms; con 25 ms sobra y loop() nunca se queda atorado.
const uint32_t ESPERA_ECO_US = 25000;

// Cada cuanto se mide y se manda la distancia al navegador.
// El sensor necesita al menos 60 ms entre un disparo y el otro
// para que el eco anterior ya se haya apagado.
const uint32_t PERIODO_MEDICION_MS = 100;   // 10 lecturas por segundo

// Velocidad del sonido a 20 grados C: 343 m/s = 0.0343 cm por microsegundo.
const float CM_POR_MICROSEGUNDO = 0.0343f;

// ---------------- WiFi ----------------
// Red abierta que levanta la placa cuando todavia no conoce tu WiFi.
#define RED_AP_SSID      "Tostatronic-Medidor"
// Ya conectada a tu WiFi se encuentra en http://medidor.local
#define RED_NOMBRE_MDNS  "medidor"

const uint32_t RED_ESPERA_MS            = 20000;    // tope para enlazarse al router
const uint32_t RED_REINTENTO_MS         = 180000;   // portal sin nadie: reintenta la red guardada
const uint32_t RED_CIERRE_PORTAL_MS     = 8000;     // desde que el telefono vio la IP
const uint32_t RED_CIERRE_PORTAL_MAX_MS = 30000;    // aunque nunca la haya visto

// Potencia del radio en dBm. En una DevKit va bien alta; las placas
// "Super Mini" traen la antena justa y conectan mejor con menos.
const int8_t RED_POTENCIA_DBM = 15;

// ---------------- WebSocket ----------------
const uint16_t PUERTO_WEB       = 80;
const uint16_t PUERTO_WEBSOCKET = 81;
const uint8_t  MAX_NAVEGADORES  = 4;   // paginas abiertas al mismo tiempo
