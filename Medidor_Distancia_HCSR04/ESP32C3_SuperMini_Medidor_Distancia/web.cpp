/*
 * ============================================================
 *  WEB - implementacion
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 */

#include "web.h"
#include "config.h"
#include "red.h"
#include "paginas.h"
#include <WiFi.h>
#include <WebServer.h>
#include "mbedtls/sha1.h"
#include "mbedtls/base64.h"

namespace {

WebServer  servidor(PUERTO_WEB);
WiFiServer servidorWs(PUERTO_WEBSOCKET);

// ============================================================
//  PAGINAS (HTTP)
// ============================================================

/* El mismo servidor atiende la red propia (portal) y tu WiFi. Se
 * distinguen por donde llego el navegador: si entro por la red de la
 * placa, esta configurando el WiFi. */
bool vienePorPortal() {
  return (WiFi.getMode() & WIFI_MODE_AP) && servidor.client().localIP() == WiFi.softAPIP();
}

/* El nombre de una red puede traer comillas o diagonales: se escapan
 * para que el JSON no se rompa. */
String escaparJson(const char* s) {
  String r;
  for (; *s; s++) {
    if (*s == '"' || *s == '\\') { r += '\\'; r += *s; }
    else if ((uint8_t)*s < 0x20) r += ' ';
    else r += *s;
  }
  return r;
}

const char* siNo(bool v) { return v ? "true" : "false"; }

void rutaRaiz() {
  servidor.sendHeader("Cache-Control", "no-store");
  if (vienePorPortal()) {
    red::actividad();
    servidor.send_P(200, "text/html", PAGINA_PORTAL);
  } else {
    servidor.send_P(200, "text/html", PAGINA_MEDIDOR);
  }
}

// El medidor tambien desde la red del portal: asi se puede usar desde el
// telefono aunque no haya un WiFi al cual conectar la placa.
void rutaMedidor() {
  if (vienePorPortal()) red::actividad();
  servidor.sendHeader("Cache-Control", "no-store");
  servidor.send_P(200, "text/html", PAGINA_MEDIDOR);
}

/* Escaneo asincrono: nunca bloquea. La pagina pregunta cada segundo
 * hasta que el estado sea "listo". */
void rutaRedes() {
  if (!vienePorPortal()) { servidor.send(404, "text/plain", "No existe"); return; }
  red::actividad();

  int16_t n = WiFi.scanComplete();
  if (n >= 0 && servidor.hasArg("nuevo")) {   // resultados viejos: fuera
    WiFi.scanDelete();
    n = WIFI_SCAN_FAILED;
  }
  if (n == WIFI_SCAN_FAILED && red::info().estado != RED_CONECTANDO) {
    WiFi.scanNetworks(true);
    n = WIFI_SCAN_RUNNING;
  }
  if (n < 0) {
    servidor.send(200, "application/json", "{\"estado\":\"escaneando\"}");
    return;
  }

  String json = "{\"estado\":\"listo\",\"redes\":[";
  for (int16_t i = 0; i < n; i++) {
    if (i) json += ',';
    json += "{\"ssid\":\"" + escaparJson(WiFi.SSID(i).c_str()) + "\"";
    json += ",\"rssi\":" + String(WiFi.RSSI(i));
    json += ",\"segura\":";
    json += siNo(WiFi.encryptionType(i) != WIFI_AUTH_OPEN);
    json += '}';
  }
  json += "]}";
  WiFi.scanDelete();
  servidor.send(200, "application/json", json);
}

void rutaConectar() {
  if (red::probar(servidor.arg("ssid").c_str(), servidor.arg("clave").c_str())) {
    servidor.send(200, "application/json", "{\"estado\":\"conectando\"}");
  } else {
    servidor.send(400, "application/json", "{\"error\":\"datos invalidos\"}");
  }
}

void rutaEstado() {
  static const char* const REDES[] = { "portal", "conectando", "conectada" };
  InfoRed r = red::info();

  if (vienePorPortal()) {
    red::actividad();
    if (r.estado == RED_CONECTADA) red::ipVista();   // el telefono ya leyo la IP
  }

  String json;
  json.reserve(260);
  json += "{\"placa\":\"" NOMBRE_PLACA "\",\"mdns\":\"" RED_NOMBRE_MDNS "\"";
  // desdePortal: la pagina del medidor lo usa para ofrecer "Olvidar este WiFi"
  // solo a quien entra por tu WiFi (y "Elegir un WiFi" a quien entra por la
  // red de la placa). ap: el nombre de esa red, para decir a cual conectarse.
  json += ",\"desdePortal\":";  json += siNo(vienePorPortal());
  json += ",\"ap\":\"" RED_AP_SSID "\"";
  json += ",\"red\":\"";  json += REDES[r.estado];  json += '"';
  json += ",\"fallo\":";  json += siNo(r.fallo);
  json += ",\"ssid\":\"" + escaparJson(r.ssid) + "\"";
  json += ",\"ip\":\"";   json += r.ip;             json += '"';
  json += ",\"navegadores\":" + String(web::navegadores());
  json += '}';
  servidor.sendHeader("Cache-Control", "no-store");
  servidor.send(200, "application/json", json);
}

void rutaOlvidar() {
  servidor.send(200, "text/plain", "ok");
  red::olvidarEnBreve();    // despues, para que la respuesta alcance a salir
}

/* Los telefonos, al conectarse a una red, piden direcciones de prueba
 * (generate_204, hotspot-detect.html, connecttest.txt) para saber si hay
 * internet. Se les manda al portal: asi detectan que existe y lo abren solos. */
void rutaDesconocida() {
  if (vienePorPortal()) {
    servidor.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/", true);
    servidor.send(302, "text/plain", "");
  } else {
    servidor.send(404, "text/plain", "No existe");
  }
}

// ============================================================
//  WEBSOCKET (puerto 81)
// ============================================================
//
//  1. El navegador abre una conexion y manda un saludo HTTP que
//     trae una clave (Sec-WebSocket-Key).
//  2. La placa contesta con esa clave "firmada" (SHA-1 + base64).
//     Con eso los dos saben que hablan WebSocket.
//  3. Desde ahi la conexion queda abierta y la placa manda cada
//     distancia en una "trama" de texto: 2 bytes de cabecera y
//     el texto. Nada mas.

struct Navegador {
  WiFiClient cliente;
  bool       saludado = false;   // ya se hizo el paso 2
  String     saludo;             // lo que va llegando del paso 1
  uint32_t   desdeMs  = 0;
};

Navegador navegador[MAX_NAVEGADORES];

void soltar(Navegador& n) {
  n.cliente.stop();
  n.saludado = false;
  n.saludo   = "";
}

// Paso 2: firma la clave del navegador y acepta la conexion.
bool responderSaludo(Navegador& n) {
  String minusculas = n.saludo;
  minusculas.toLowerCase();
  int inicio = minusculas.indexOf("sec-websocket-key:");
  if (inicio < 0) return false;
  inicio += 18;
  int fin = n.saludo.indexOf("\r\n", inicio);
  if (fin < 0) return false;
  String clave = n.saludo.substring(inicio, fin);
  clave.trim();

  // El texto fijo lo define el estandar de WebSocket (RFC 6455).
  String junto = clave + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";
  uint8_t huella[20];
  mbedtls_sha1((const unsigned char*)junto.c_str(), junto.length(), huella);

  unsigned char acepta[32];
  size_t largo = 0;
  if (mbedtls_base64_encode(acepta, sizeof(acepta), &largo, huella, sizeof(huella)) != 0) return false;

  n.cliente.print("HTTP/1.1 101 Switching Protocols\r\n"
                  "Upgrade: websocket\r\n"
                  "Connection: Upgrade\r\n"
                  "Sec-WebSocket-Accept: ");
  n.cliente.write(acepta, largo);
  n.cliente.print("\r\n\r\n");
  return true;
}

void atenderWebSocket() {
  // Navegador nuevo: se le busca un lugar libre.
  WiFiClient nuevo = servidorWs.accept();
  if (nuevo) {
    bool colocado = false;
    for (Navegador& n : navegador) {
      if (!n.cliente.connected()) {
        soltar(n);
        n.cliente = nuevo;
        n.cliente.setNoDelay(true);   // que cada lectura salga de inmediato
        n.desdeMs = millis();
        colocado  = true;
        break;
      }
    }
    if (!colocado) nuevo.stop();      // ya hay MAX_NAVEGADORES
  }

  for (Navegador& n : navegador) {
    if (!n.cliente) continue;
    if (!n.cliente.connected()) { soltar(n); continue; }

    if (!n.saludado) {
      // Paso 1: juntar el saludo hasta la linea en blanco que lo termina.
      while (n.cliente.available() && n.saludo.length() < 1024) n.saludo += (char)n.cliente.read();
      if (n.saludo.endsWith("\r\n\r\n")) {
        if (responderSaludo(n)) { n.saludado = true; n.saludo = ""; }
        else soltar(n);
      } else if (n.saludo.length() >= 1024 || millis() - n.desdeMs > 3000) {
        soltar(n);                    // no era un navegador, o se quedo a medias
      }
      continue;
    }

    // La pagina no manda nada; lo unico que puede llegar es el aviso de
    // cierre (primer byte 0x88) cuando cierran la pestana.
    if (n.cliente.available()) {
      uint8_t primero = n.cliente.read();
      while (n.cliente.available()) n.cliente.read();
      if ((primero & 0x0F) == 0x8) soltar(n);
    }
  }
}

// Paso 3: una trama de texto. 0x81 = "mensaje de texto completo";
// el segundo byte es el largo (vale para textos de hasta 125 bytes).
void enviarTexto(const char* texto) {
  size_t largo = strlen(texto);
  if (largo > 125) return;
  uint8_t trama[127];
  trama[0] = 0x81;
  trama[1] = (uint8_t)largo;
  memcpy(trama + 2, texto, largo);

  for (Navegador& n : navegador) {
    if (n.saludado && n.cliente.connected()) n.cliente.write(trama, largo + 2);
  }
}

}  // namespace

namespace web {

void iniciar() {
  servidor.on("/", rutaRaiz);
  servidor.on("/medidor", rutaMedidor);
  servidor.on("/redes", rutaRedes);
  servidor.on("/conectar", HTTP_POST, rutaConectar);
  servidor.on("/estado", rutaEstado);
  servidor.on("/olvidar", HTTP_POST, rutaOlvidar);
  servidor.onNotFound(rutaDesconocida);
  servidor.enableDelay(false);   // que handleClient() no duerma: loop() mide cada 100 ms
  servidor.begin();
  servidorWs.begin();
}

void atender() {
  servidor.handleClient();
  atenderWebSocket();
}

void enviarDistancia(float cm) {
  char texto[16];
  if (cm < 0) strlcpy(texto, "-1", sizeof(texto));        // fuera de rango
  else        snprintf(texto, sizeof(texto), "%.1f", cm);
  enviarTexto(texto);
}

uint8_t navegadores() {
  uint8_t cuantos = 0;
  for (Navegador& n : navegador) if (n.saludado && n.cliente.connected()) cuantos++;
  return cuantos;
}

}  // namespace web
