/*
 * ============================================================
 *  TRAMAS DE WEBSOCKET (RFC 6455) - leer y armar
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Solo la parte del protocolo que no depende del WiFi: como se parte
 *  un mensaje en bytes y como se vuelve a leer. No incluye nada de
 *  Arduino a proposito: asi se prueba en la PC
 *  (docs/herramientas/prueba_erp/probar_erp.py) sin tener la bascula.
 *
 *  Lo que la bascula acepta de un cliente:
 *    - mensajes de texto completos (sin fragmentar) de hasta el
 *      tamano que se le indique a leerTrama();
 *    - ping, pong y cierre.
 *  Todo lo demas (binario, fragmentos, extensiones) se rechaza: los
 *  mensajes del ERP son ordenes cortas en JSON.
 * ============================================================
 */

#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

namespace ws {

enum Opcode : uint8_t {
  OP_CONTINUA = 0x0,
  OP_TEXTO    = 0x1,
  OP_BINARIO  = 0x2,
  OP_CIERRE   = 0x8,
  OP_PING     = 0x9,
  OP_PONG     = 0xA,
};

// Codigos de cierre que usa la bascula.
const uint16_t CIERRE_NORMAL      = 1000;
const uint16_t CIERRE_SE_VA       = 1001;   // la bascula apaga el WiFi o se reinicia
const uint16_t CIERRE_PROTOCOLO   = 1002;
const uint16_t CIERRE_NO_ACEPTADO = 1003;   // binario o mensaje fragmentado
const uint16_t CIERRE_MUY_GRANDE  = 1009;

enum Resultado : uint8_t {
  TRAMA_INCOMPLETA,   // faltan bytes: seguir leyendo
  TRAMA_LISTA,
  TRAMA_INVALIDA,     // rompe el protocolo: cerrar
  TRAMA_GRANDE,       // no cabe: cerrar
};

struct Trama {
  uint8_t  opcode     = 0;
  bool     fin        = false;    // false: es un fragmento
  uint8_t* datos      = nullptr;  // dentro del mismo bufer, ya sin mascara
  size_t   n          = 0;
  size_t   consumidos = 0;        // bytes del bufer que ocupo la trama completa
};

// Lo mas que puede medir una trama de cliente con 'maxDatos' de contenido:
// 2 de cabecera + 2 de largo extendido + 4 de mascara.
inline size_t tamanoBufer(size_t maxDatos) { return maxDatos + 8; }

/* Busca una trama completa al inicio de buf[0..n). Si la hay, le quita la
 * mascara ahi mismo y la describe en 't'. Las tramas de un cliente SIEMPRE
 * vienen enmascaradas; una sin mascara es un error de protocolo. */
inline Resultado leerTrama(uint8_t* buf, size_t n, size_t maxDatos, Trama& t) {
  if (n < 2) return TRAMA_INCOMPLETA;
  if (buf[0] & 0x70) return TRAMA_INVALIDA;        // bits reservados: no se negocio ninguna extension
  if (!(buf[1] & 0x80)) return TRAMA_INVALIDA;     // sin mascara

  uint8_t opcode  = buf[0] & 0x0F;
  bool    fin     = buf[0] & 0x80;
  size_t  largo   = buf[1] & 0x7F;
  size_t  cabecera = 2;

  switch (opcode) {
    case OP_CONTINUA: case OP_TEXTO: case OP_BINARIO: break;
    case OP_CIERRE: case OP_PING: case OP_PONG:
      // Las de control son cortas y nunca se fragmentan.
      if (largo > 125 || !fin) return TRAMA_INVALIDA;
      break;
    default: return TRAMA_INVALIDA;
  }

  if (largo == 127) return TRAMA_GRANDE;           // largo de 64 bits: jamas cabria
  if (largo == 126) {
    if (n < 4) return TRAMA_INCOMPLETA;
    largo    = ((size_t)buf[2] << 8) | buf[3];
    cabecera = 4;
  }
  if (largo > maxDatos) return TRAMA_GRANDE;
  if (n < cabecera + 4 + largo) return TRAMA_INCOMPLETA;

  const uint8_t* mascara = buf + cabecera;
  uint8_t*       datos   = buf + cabecera + 4;
  for (size_t i = 0; i < largo; i++) datos[i] ^= mascara[i & 3];

  t.opcode     = opcode;
  t.fin        = fin;
  t.datos      = datos;
  t.n          = largo;
  t.consumidos = cabecera + 4 + largo;
  return TRAMA_LISTA;
}

/* Arma una trama de servidor (sin mascara, completa) en 'salida'. Devuelve
 * cuantos bytes ocupo, o 0 si no cabe. Hasta 65535 bytes de contenido. */
inline size_t armarTrama(uint8_t opcode, const void* datos, size_t n, uint8_t* salida, size_t tam) {
  size_t cabecera = (n < 126) ? 2 : 4;
  if (n > 0xFFFF || cabecera + n > tam) return 0;
  salida[0] = 0x80 | (opcode & 0x0F);
  if (n < 126) {
    salida[1] = (uint8_t)n;
  } else {
    salida[1] = 126;
    salida[2] = (uint8_t)(n >> 8);
    salida[3] = (uint8_t)(n & 0xFF);
  }
  if (n) memcpy(salida + cabecera, datos, n);
  return cabecera + n;
}

}  // namespace ws
