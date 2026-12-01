/*
 * ============================================================
 *  MEDIDOR DE DISTANCIA CON HC-SR04 - Arduino UNO
 *  Serie "El que no ensena no vende"
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Que hace:
 *    Mide la distancia con el sensor ultrasonico HC-SR04 y la
 *    manda por el Monitor Serie, 10 veces por segundo.
 *
 *  Por que esta version no tiene pagina web:
 *    El Arduino UNO no tiene WiFi. Las versiones ESP32 levantan un
 *    portal para elegir tu red y muestran la distancia en el
 *    navegador por WebSocket; aqui no hay radio, asi que no hay
 *    portal ni WebSocket. La medicion es EXACTAMENTE la misma.
 *
 *  Como se usa:
 *    1. En el IDE: Herramientas > Placa > "Arduino Uno". Sube el sketch.
 *    2. Abre Herramientas > Monitor Serie a 115200 baudios, o
 *       Herramientas > Serial Plotter (tambien a 115200) para ver
 *       la distancia como grafica.
 *
 *  Formato de salida (sirve para los dos):
 *    Distancia_cm:23.4                  <- una lectura valida
 *    Fuera de rango - nada enfrente o demasiado lejos
 *  La linea de "fuera de rango" no lleva numeros: el Serial Plotter
 *  la ignora y la grafica no brinca a cero.
 *
 *  ------------------------------------------------------------
 *  CONEXION DEL HC-SR04
 *  ------------------------------------------------------------
 *    HC-SR04 VCC  -> 5V del UNO
 *    HC-SR04 GND  -> GND
 *    HC-SR04 TRIG -> pin 9    (directo)
 *    HC-SR04 ECHO -> pin 10   (DIRECTO, sin divisor)
 *
 *  Aqui ECHO va directo: el UNO trabaja a 5 V, igual que el
 *  sensor. (En las placas ESP32 si lleva divisor de 1k y 2k,
 *  porque sus pines son de 3.3 V.)
 *
 *  No necesita librerias extra.
 * ============================================================
 */

#if !defined(ARDUINO_AVR_UNO)
#error "Este sketch es para el Arduino UNO. Para otra placa abre el sketch con su nombre."
#endif

// ---------------- placa ----------------
#define NOMBRE_PLACA "Arduino UNO"

const unsigned long BAUDIOS = 115200;

// ---------------- sensor ultrasonico ----------------
const uint8_t PIN_TRIG = 9;
const uint8_t PIN_ECHO = 10;

// El HC-SR04 mide de 2 cm a 4 m. Lo que quede fuera se reporta
// como "fuera de rango".
const float DISTANCIA_MIN_CM = 2.0f;
const float DISTANCIA_MAX_CM = 400.0f;

// Tope de espera del eco. 4 m de ida y 4 m de vuelta tardan unos
// 23 ms; con 25 ms sobra y loop() nunca se queda atorado.
const uint32_t ESPERA_ECO_US = 25000;

// Cada cuanto se mide y se manda la distancia.
// El sensor necesita al menos 60 ms entre un disparo y el otro
// para que el eco anterior ya se haya apagado.
const uint32_t PERIODO_MEDICION_MS = 100;   // 10 lecturas por segundo

// Velocidad del sonido a 20 grados C: 343 m/s = 0.0343 cm por microsegundo.
const float CM_POR_MICROSEGUNDO = 0.0343f;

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
  Serial.begin(BAUDIOS);
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  digitalWrite(PIN_TRIG, LOW);

  // Sin numeros sueltos: asi el Serial Plotter tampoco grafica estas lineas.
  Serial.println();
  Serial.println(F("Medidor de distancia HC-SR04 - " NOMBRE_PLACA));
  Serial.println(F("Desarrollado por Tostatronic - Ing. Jorge Alvarado"));
}

void loop() {
  if (millis() - ultimaMedicionMs >= PERIODO_MEDICION_MS) {
    ultimaMedicionMs = millis();

    float cm = filtrar(leerDistanciaCm());

    if (cm < 0) {
      Serial.println(F("Fuera de rango - nada enfrente o demasiado lejos"));
    } else {
      Serial.print(F("Distancia_cm:"));
      Serial.println(cm, 1);
    }
  }
}
