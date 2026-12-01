/*
 * ============================================================
 *  WEB - paginas y WebSocket
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Dos servidores:
 *
 *    Puerto 80 (HTTP)  las paginas: el portal para elegir el WiFi
 *                      y el medidor con la distancia.
 *
 *    Puerto 81 (WebSocket)  la distancia en vivo. A diferencia de
 *                      HTTP, aqui la conexion se queda abierta y es
 *                      la PLACA la que manda cada lectura en cuanto
 *                      la tiene. Por eso se ve inmediato.
 *
 *  Direcciones:
 *    /          el portal si entras por la red de la placa;
 *               el medidor si entras por tu WiFi
 *    /medidor   el medidor, siempre (sirve aun sin WiFi)
 *    /redes     lista de redes WiFi (JSON, la usa el portal)
 *    /conectar  recibe la red y la clave elegidas
 *    /estado    como va la conexion (JSON)
 *    /olvidar   borra el WiFi guardado
 * ============================================================
 */

#pragma once
#include <Arduino.h>

namespace web {

void iniciar();
void atender();                    // llamar seguido desde loop()

// Manda la distancia a todos los navegadores conectados.
// cm < 0 significa "fuera de rango".
void enviarDistancia(float cm);

uint8_t navegadores();             // cuantos estan viendo la distancia

}  // namespace web
