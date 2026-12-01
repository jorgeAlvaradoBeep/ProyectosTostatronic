/*
 * ============================================================
 *  RED - WiFi con portal cautivo, sin claves en el codigo
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Es el mismo portal de la Bascula Multiusos, en su version corta.
 *
 *  Como arranca:
 *
 *    1. NO hay red guardada -> abre la red "Tostatronic-Medidor".
 *       Te conectas con el telefono y se abre solo un portal que
 *       lista las redes; eliges la tuya y escribes la clave.
 *
 *    2. YA hay red guardada -> se enlaza a ella. Si no la
 *       encuentra (se fue la luz, cambio la clave), abre el
 *       portal y la reintenta cada 3 minutos mientras nadie lo
 *       este usando.
 *
 *  Conectada, la placa se encuentra por su IP o en
 *  http://medidor.local
 *
 *  Todo se atiende por sondeo desde loop() con red::atender():
 *  nada bloquea ni reinicia la placa, asi el sensor se sigue
 *  leyendo mientras el WiFi conecta, falla o cambia de red.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

enum EstadoRed : uint8_t {
  RED_PORTAL,       // red propia abierta, esperando a que elijan un WiFi
  RED_CONECTANDO,
  RED_CONECTADA,
};

struct InfoRed {
  EstadoRed estado        = RED_PORTAL;
  bool      portalAbierto = false;   // la red propia esta arriba
  bool      fallo         = false;   // el ultimo intento no logro conectar
  char      ssid[33]      = "";      // red a la que se conecta o esta conectada
  char      ip[16]        = "";
};

namespace red {

void iniciar();              // lee la red guardada y arranca el WiFi
void atender();              // llamar seguido desde loop()

InfoRed info();
void    olvidar();           // borra la red guardada y abre el portal

// ---- para web.cpp ----

// Prueba una red elegida en el portal. Si conecta, se guarda.
// Devuelve false si los datos no son validos o el portal no esta abierto.
bool probar(const char* ssid, const char* clave);

void actividad();            // alguien esta usando el portal: no reintentar aun
void ipVista();              // el telefono ya leyo la IP: el portal puede cerrarse
void olvidarEnBreve();       // olvidar(), pero dejando salir antes la respuesta HTTP

}  // namespace red
