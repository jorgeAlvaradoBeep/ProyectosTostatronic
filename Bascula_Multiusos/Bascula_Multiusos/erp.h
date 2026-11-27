/*
 * ============================================================
 *  ERP - el peso por WebSocket, para sistemas externos
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  La bascula es un SERVIDOR WebSocket en el puerto ERP_PUERTO (81):
 *
 *      ws://<ip de la bascula>:81/        ws://tostabascula.local:81/
 *
 *  Un ERP, un punto de venta o cualquier programa de la misma red se
 *  conecta ahi y recibe el peso en vivo, en JSON. Tambien puede pedir
 *  una CAPTURA: "dame el peso cuando se asiente", que es lo que se
 *  guarda en la base de datos al dar de alta el peso de un producto o
 *  de un componente. El protocolo completo, con ejemplos en C#, Python
 *  y JavaScript, esta en docs/ERP_WEBSOCKET.md.
 *
 *  Va en un puerto aparte del servidor web (80) para que ninguno de
 *  los dos estorbe al otro, y sin librerias externas: el protocolo
 *  (RFC 6455) esta en ws_trama.h y aqui.
 *
 *  Mismas reglas que el resto de la red (ver red.h y servidor_web.h):
 *
 *    - Se atiende desde loop() (lo llama web::atender). Nada bloquea:
 *      se lee lo que ya llego y se escribe sin esperar. Un cliente que
 *      deja de leer, o que no contesta el ping, se suelta; el ERP solo
 *      tiene que volver a conectarse.
 *    - La celda no se entera: se lee en su propia tarea.
 *    - Cualquiera en la red puede conectarse, igual que a la pagina.
 *      Por aqui solo se lee el peso y se piden tara y cero; calibrar y
 *      cambiar el firmware NO se pueden hacer por WebSocket.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

namespace erp {

void arrancar();     // al encender el WiFi (lo llama web::arrancar)
void detener();      // cierra a todos y deja de escuchar
void atender();      // llamar seguido desde loop()

// Cierra a los clientes pero sigue escuchando: antes de recibir un
// firmware, para que nada mas compita por el radio.
void soltarClientes();

uint8_t clientes();  // cuantos ERP estan conectados ahora

}  // namespace erp
