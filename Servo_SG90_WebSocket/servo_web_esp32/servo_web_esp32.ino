/*
  Servo IoT con ESP32 DevKit V1 — Tostatronic
  Página web con vista superior del SG90 + WebSocket en tiempo real.

  Conexiones:
    SG90 café   -> GND (une la tierra de la fuente con la del ESP32)
    SG90 rojo   -> 5 V (VIN con USB, o mejor una fuente externa de 5 V)
    SG90 naranja-> GPIO 13

  Librerías (Gestor de librerías):
    - ESP32Servo   (Kevin Harrington / madhephaestus)
    - WebSockets   (Markus Sattler / Links2004)

  Uso:
    1. Pon tu red en WIFI_SSID / WIFI_PASS. Si la dejas vacía o no conecta,
       el ESP32 crea su propia red «Tostabot-Servo» (clave: tostatronic).
    2. Abre el monitor serie a 115200 y entra a la IP que aparece.
    3. Abre la página en varios celulares: todos se mueven sincronizados.

  ¿Cuántos celulares a la vez?
    - WebSocket: 5 de fábrica (WEBSOCKETS_SERVER_CLIENT_MAX en WebSocketsServer.h
      de la librería). Para subirlo, cambia ese número EN LA LIBRERÍA (un #define
      en este sketch no basta, porque la librería se compila aparte).
    - Red propia (sin router): MAX_CELULARES_AP, 4 de fábrica, máximo 10.
    - Techo de la pila de red (lwIP): 16 conexiones TCP en total. El servidor web
      y el WebSocket ya usan 2 fijas y cada carga de página usa otra, así que
      lo realista es unos 10 celulares.

  Desarrollado por Tostatronic (Ing. Jorge Alvarado)
*/
#include <WiFi.h>
#include <WebServer.h>
#include <WebSocketsServer.h>
#include <ESP32Servo.h>
#include "pagina.h"

// ---------- Configuración ----------
const char* WIFI_SSID = "TU_RED";                      // tu red (2.4 GHz)
const char* WIFI_PASS = "TU_CONTRASEÑA";
const char* AP_SSID   = "Tostabot-Servo";
const char* AP_PASS   = "tostatronic";
const int   MAX_CELULARES_AP = 4;        // celulares en la red propia (1–10)

const int   PIN_SERVO  = 13;
const int   PULSO_MIN  = 500;            // µs en 0°
const int   PULSO_MAX  = 2400;           // µs en 180°
const float VELOCIDAD  = 300.0;          // °/s; igual que en la página
const bool  INVERTIR   = false;          // true si tu servo gira al revés que el dibujo

WebServer        server(80);
WebSocketsServer ws(81);
Servo            servo;

int   objetivo = 90;                     // siempre arranca en 90°
float actual   = 90.0;
int   ultimoPulso = -1;

// ---------- Servo ----------
void escribirServo(float angulo) {
  if (INVERTIR) angulo = 180.0 - angulo;
  int pulso = PULSO_MIN + (int)(angulo * (PULSO_MAX - PULSO_MIN) / 180.0 + 0.5);
  if (pulso != ultimoPulso) {
    servo.writeMicroseconds(pulso);
    ultimoPulso = pulso;
  }
}

// Misma regla de movimiento que la animación de la página.
void moverServo() {
  static uint32_t tPrev = micros();
  uint32_t ahora = micros();
  float dt = (ahora - tPrev) / 1e6;
  if (dt < 0.005) return;                // cada 5 ms
  tPrev = ahora;
  if (dt > 0.05) dt = 0.05;

  float dist = objetivo - actual;
  if (fabs(dist) < 0.01) return;
  float v = VELOCIDAD * min(1.0f, 0.2f + fabs(dist) / 20.0f);
  float paso = v * dt;
  actual = (fabs(dist) <= paso) ? objetivo : actual + (dist > 0 ? paso : -paso);
  escribirServo(actual);
}

// ---------- WebSocket ----------
void avisarALosDemas(uint8_t origen) {
  String msg = "t" + String(objetivo);
  for (uint8_t n = 0; n < WEBSOCKETS_SERVER_CLIENT_MAX; n++) {
    if (n != origen && ws.clientIsConnected(n)) ws.sendTXT(n, msg);
  }
}

void eventoWs(uint8_t num, WStype_t tipo, uint8_t* datos, size_t largo) {
  switch (tipo) {
    case WStype_CONNECTED: {
      String msg = "t" + String(objetivo);
      ws.sendTXT(num, msg);              // el celular nuevo se sincroniza
      Serial.printf("[WS] Cliente %u conectado\n", num);
      break;
    }
    case WStype_DISCONNECTED:
      Serial.printf("[WS] Cliente %u desconectado\n", num);
      break;
    case WStype_TEXT: {
      if (largo < 2) return;
      char buf[24];
      size_t n = min(largo, sizeof(buf) - 1);
      memcpy(buf, datos, n); buf[n] = '\0';

      if (buf[0] == 'a') {               // a78 -> mover a 78°
        int a = constrain(atoi(buf + 1), 0, 180);
        if (a != objetivo) {
          objetivo = a;
          avisarALosDemas(num);
        }
      } else if (buf[0] == 'p') {        // ping -> eco para medir latencia
        buf[0] = 'P';
        ws.sendTXT(num, buf);
      }
      break;
    }
    default: break;
  }
}

// ---------- WiFi ----------
void iniciarWiFi() {
  if (strlen(WIFI_SSID) > 0) {
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    Serial.print("Conectando a "); Serial.print(WIFI_SSID);
    for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) { delay(250); Serial.print('.'); }
    Serial.println();
    if (WiFi.status() == WL_CONNECTED) {
      WiFi.setSleep(false);              // sin ahorro de energía: menos latencia
      Serial.print("Listo. Abre http://"); Serial.println(WiFi.localIP());
      return;
    }
    Serial.println("No se pudo conectar; creo mi propia red.");
  }
  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS, 1, 0, MAX_CELULARES_AP);
  Serial.printf("Red: %s  Clave: %s\n", AP_SSID, AP_PASS);
  Serial.print("Abre http://"); Serial.println(WiFi.softAPIP());
}

void setup() {
  Serial.begin(115200);
  delay(200);

  ESP32PWM::allocateTimer(0);
  servo.setPeriodHertz(50);
  servo.attach(PIN_SERVO, PULSO_MIN, PULSO_MAX);
  escribirServo(actual);                 // 90° al encender

  iniciarWiFi();

  server.on("/", []() { server.send_P(200, "text/html", PAGINA); });
  server.onNotFound([]() { server.sendHeader("Location", "/"); server.send(302); });
  server.begin();

  ws.begin();
  ws.onEvent(eventoWs);
}

void loop() {
  server.handleClient();
  ws.loop();
  moverServo();
}
