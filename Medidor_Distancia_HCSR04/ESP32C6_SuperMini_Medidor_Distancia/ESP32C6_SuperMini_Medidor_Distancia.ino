/*
 * ============================================================
 *  MEDIDOR DE DISTANCIA CON HC-SR04 - ESP32-C6 SuperMini
 *  Serie "El que no ensena no vende"
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Que hace:
 *    Mide la distancia con el sensor ultrasonico HC-SR04 y la
 *    muestra EN VIVO en el navegador de tu telefono o tu compu.
 *    La distancia viaja por WebSocket: la placa la "empuja" en
 *    cuanto la mide, sin que la pagina tenga que estar preguntando.
 *
 *  Como se usa (no se escribe ninguna clave en el codigo):
 *    1. Sube el sketch. La placa abre la red "Tostatronic-Medidor".
 *    2. Conectate a esa red con el telefono: se abre solo un portal.
 *    3. Elige tu WiFi y escribe la clave. La placa la guarda.
 *    4. Abre http://medidor.local (o la IP que te muestra el portal).
 *    Tambien puedes ver la distancia sin WiFi: conectado a la red
 *    de la placa, abre http://192.168.4.1/medidor
 *
 *  Placa: ESP32-C6 SuperMini (en el IDE: USB CDC On Boot: Enabled).
 *  Para otra placa abre el sketch que lleva su nombre: los pines
 *  cambian. La conexion completa esta en config.h.
 *
 *  Archivos:
 *    config.h   pines y ajustes (lo unico distinto entre placas)
 *    red.*      WiFi con portal cautivo
 *    web.*      paginas y WebSocket
 *    paginas.h  el HTML que ve el navegador
 *
 *  No necesita librerias extra: todo viene con el paquete
 *  "esp32" de Espressif (version 3.x).
 * ============================================================
 */

#if !defined(CONFIG_IDF_TARGET_ESP32C6)
#error "Este sketch es para el ESP32-C6 (ESP32C6 Dev Module). Para otra placa abre el sketch con su nombre."
#endif

#include "config.h"
#include "red.h"
#include "web.h"

uint32_t ultimaMedicionMs = 0;

/* Una lectura del sensor, en centimetros. Devuelve -1 si no hubo eco
 * (no hay nada enfrente, o esta mas lejos de lo que alcanza). */
float leerDistanciaCm() {
  // 1. Pulso de disparo: TRIG en alto durante 10 microsegundos.
  digitalWrite(PIN_TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);

  // 2. El sensor lanza el ultrasonido y pone ECHO en alto hasta que
  //    regresa el eco. Lo que dura ese pulso es el tiempo de ida y vuelta.
  uint32_t duracionUs = pulseIn(PIN_ECHO, HIGH, ESPERA_ECO_US);
  if (duracionUs == 0) return -1;

  // 3. Distancia = tiempo x velocidad del sonido, entre 2 porque el
  //    sonido fue y regreso.
  float cm = duracionUs * CM_POR_MICROSEGUNDO / 2.0f;
  if (cm < DISTANCIA_MIN_CM || cm > DISTANCIA_MAX_CM) return -1;
  return cm;
}

/* El HC-SR04 a veces da una lectura disparada. Se guardan las tres
 * ultimas y se entrega la de en medio: un brinco aislado no pasa. */
float filtrar(float nueva) {
  static float a = -1, b = -1, c = -1;
  a = b; b = c; c = nueva;
  if ((a <= b && b <= c) || (c <= b && b <= a)) return b;
  if ((b <= a && a <= c) || (c <= a && a <= b)) return a;
  return c;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  digitalWrite(PIN_TRIG, LOW);

  Serial.println();
  Serial.println("Medidor de distancia HC-SR04 - " NOMBRE_PLACA);
  Serial.println("Desarrollado por Tostatronic - Ing. Jorge Alvarado");

  red::iniciar();   // WiFi: se conecta a la red guardada o abre el portal
  web::iniciar();   // paginas y WebSocket
}

void loop() {
  red::atender();   // nada aqui bloquea: el WiFi se atiende "por debajo"
  web::atender();

  if (millis() - ultimaMedicionMs >= PERIODO_MEDICION_MS) {
    ultimaMedicionMs = millis();

    float cm = filtrar(leerDistanciaCm());
    web::enviarDistancia(cm);   // a todos los navegadores conectados

    if (cm < 0) Serial.println("Distancia: fuera de rango");
    else        Serial.printf("Distancia: %.1f cm\n", cm);
  }
}
