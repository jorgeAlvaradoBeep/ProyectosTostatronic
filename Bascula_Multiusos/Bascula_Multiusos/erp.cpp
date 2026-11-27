/*
 * ============================================================
 *  ERP - implementacion del servidor WebSocket
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *  El protocolo que ve el ERP esta documentado en
 *  docs/ERP_WEBSOCKET.md: si cambias un mensaje aqui, cambialo alla.
 */

#include "erp.h"
#include "config.h"
#include "bascula.h"
#include "contador.h"
#include "ws_trama.h"
#include <WiFi.h>
#include <ArduinoJson.h>
#include <lwip/sockets.h>
#include <stdarg.h>
#include "mbedtls/sha1.h"
#include "mbedtls/base64.h"

namespace {

// Un mensaje del ERP es una orden corta. Uno mas largo que esto se rechaza.
const size_t MAX_MENSAJE = 240;
const size_t TAM_BUFER   = MAX_MENSAJE + 8;    // ws::tamanoBufer(MAX_MENSAJE)
const size_t TAM_SALIDA  = 420;                // el mensaje mas largo que manda la bascula
const size_t MAX_SALUDO  = 4096;               // tope de las cabeceras HTTP del saludo

enum Fase : uint8_t {
  LIBRE,
  SALUDO,     // conectado, todavia mandando las cabeceras HTTP
  ABIERTO,    // ya es un WebSocket
  CERRANDO,   // ya se le mando el cierre: se le da un momento para que corte
};

struct Cliente {
  NetworkClient c;
  Fase     fase = LIBRE;
  uint8_t  buf[TAM_BUFER];     // en el saludo, la linea en curso; despues, las tramas que llegan
  size_t   n = 0;

  // ---- saludo ----
  bool     primeraLinea = true;
  bool     esGet        = false;
  bool     pideWs       = false;
  bool     lineaLarga   = false;   // la linea no cupo: se ignora (no es una de las que importan)
  uint16_t bytesSaludo  = 0;
  char     clave[48]    = "";

  // ---- abierto ----
  uint32_t rxMs   = 0;             // lo ultimo que se le recibio (cualquier trama)
  uint32_t pingMs = 0;             // el ultimo ping que se le mando
  bool     flujo  = true;          // recibe el peso en vivo

  // ---- captura pendiente: "dame el peso cuando se asiente" ----
  bool     capPendiente = false;
  char     capId[40]    = "";      // el id que mando el ERP, ya como JSON ("abc" o 123)
  uint32_t capHastaMs   = 0;
  float    capMinimoG   = 0;
};

NetworkServer servidorWs(ERP_PUERTO);
Cliente  cliente[ERP_MAX_CLIENTES];
bool     corriendo     = false;
char     idBascula[24] = "";

uint32_t ultimoTickMs  = 0;
uint32_t ultimoEnvioMs = 0;
char     pesoEnviado[TAM_SALIDA] = "";
bool     eraEstable    = false;

// ------------------ armar JSON ------------------

/* Texto que se arma por partes sin pasarse nunca del bufer. Si algo no
 * cupo, 'ok' queda en false y el mensaje no se manda (mejor nada que un
 * JSON cortado). */
struct Texto {
  char   d[TAM_SALIDA];
  size_t n  = 0;
  bool   ok = true;

  void poner(const char* formato, ...) __attribute__((format(printf, 2, 3))) {
    if (!ok) return;
    va_list args;
    va_start(args, formato);
    int r = vsnprintf(d + n, sizeof(d) - n, formato, args);
    va_end(args);
    if (r < 0 || (size_t)r >= sizeof(d) - n) ok = false;
    else n += r;
  }
};

// Copia 's' escapando lo que romperia un JSON. Como mucho 'maxLetras' de origen.
void escapar(const char* s, char* salida, size_t tam, size_t maxLetras) {
  size_t j = 0;
  for (size_t i = 0; s[i] && i < maxLetras && j + 3 < tam; i++) {
    uint8_t ch = (uint8_t)s[i];
    if (ch == '"' || ch == '\\') { salida[j++] = '\\'; salida[j++] = (char)ch; }
    else if (ch < 0x20)          { salida[j++] = ' '; }
    else                         { salida[j++] = (char)ch; }
  }
  salida[j] = 0;
}

/* El "id" que manda el ERP se regresa tal cual en la respuesta, para que
 * sepa a cual de sus ordenes corresponde: un texto vuelve como texto y un
 * entero como entero. Cualquier otra cosa (o nada) se omite. */
void idComoJson(JsonVariantConst v, char* salida, size_t tam) {
  salida[0] = 0;
  if (v.is<const char*>()) {
    char limpio[34];
    escapar(v.as<const char*>(), limpio, sizeof(limpio), 24);
    snprintf(salida, tam, "\"%s\"", limpio);
  } else if (v.is<long long>()) {
    snprintf(salida, tam, "%lld", v.as<long long>());
  }
}

const char* estadoDe(const Peso& p) {
  if (!p.hayCelda)  return "sin_celda";
  if (!p.calibrada) return "sin_calibrar";
  if (p.sobrecarga) return "sobrecarga";
  return "ok";
}

bool estaLista(const Peso& p) { return p.hayCelda && p.calibrada && !p.sobrecarga; }

// Mismo redondeo que la pantalla: a la division de la celda.
float redondear(float gramos, float divisionG) {
  if (divisionG <= 0) return gramos;
  float r = roundf(gramos / divisionG) * divisionG;
  return (fabsf(r) < divisionG / 2) ? 0.0f : r;    // nunca "-0.0"
}

/* Los campos del peso, comunes a "peso", "lectura", "estable" y "captura".
 * SIEMPRE en gramos, sin importar la unidad elegida en la pantalla. */
void ponerPeso(Texto& t, const Peso& p) {
  int   dec   = p.divisionG < 1 ? 1 : 0;
  bool  cal   = p.calibrada;
  float neto  = cal ? redondear(p.netoG,  p.divisionG) : 0;
  float bruto = cal ? redondear(p.brutoG, p.divisionG) : 0;
  float tara  = cal ? redondear(p.taraG,  p.divisionG) : 0;

  t.poner(",\"g\":%.*f,\"bruto\":%.*f,\"tara\":%.*f,\"estable\":%s,\"estado\":\"%s\",\"div\":%.1f,\"cap\":%.0f",
          dec, neto, dec, bruto, dec, tara, (p.estable && estaLista(p)) ? "true" : "false", estadoDe(p),
          p.divisionG, p.capacidadG);

  // Si la bascula esta contando piezas, el conteo viaja tambien.
  Conteo c = contador::contar(p);
  if (c.activo && estaLista(p)) {
    char nombre[2 * PIEZAS_LARGO_NOMBRE + 4];
    escapar(c.nombre, nombre, sizeof(nombre), PIEZAS_LARGO_NOMBRE);
    t.poner(",\"piezas\":%ld,\"unitario\":%.4f,\"pieza\":\"%s\",\"conteoConfiable\":%s",
            (long)c.piezas, c.unitarioG, nombre, (c.confiable && !c.ambiguo) ? "true" : "false");
  }
}

// ------------------ enviar ------------------

void soltar(Cliente& k) {
  if (k.fase != LIBRE) k.c.stop();
  k.fase         = LIBRE;
  k.n            = 0;
  k.capPendiente = false;
}

/* Escribe sin esperar. Si no sale completo (el ERP dejo de leer o la
 * conexion se cayo) se suelta al cliente: le toca reconectarse. Asi un
 * ERP colgado nunca detiene a loop(). */
bool enviarCrudo(Cliente& k, const void* datos, size_t n) {
  if (k.fase == LIBRE) return false;
  if (::send(k.c.fd(), datos, n, MSG_DONTWAIT) == (int)n) return true;
  soltar(k);
  return false;
}

bool enviarTrama(Cliente& k, uint8_t opcode, const void* datos, size_t n) {
  uint8_t trama[TAM_SALIDA + 4];
  size_t  m = ws::armarTrama(opcode, datos, n, trama, sizeof(trama));
  return m && enviarCrudo(k, trama, m);
}

bool enviarTexto(Cliente& k, const Texto& t) {
  return t.ok && k.fase == ABIERTO && enviarTrama(k, ws::OP_TEXTO, t.d, t.n);
}

/* Cierre con aviso: se manda la trama de cierre con su codigo y NO se corta
 * de inmediato. Cortar con datos del cliente aun sin leer hace que el TCP
 * mande un "reset" y el cliente pierda justo esa trama (se queda sin saber
 * por que lo cerraron). Por eso la conexion pasa a CERRANDO: se tira lo que
 * siga llegando hasta que el cliente corte, o ERP_CIERRE_MS a lo mucho. */
void cerrar(Cliente& k, uint16_t codigo) {
  if (k.fase != ABIERTO) { soltar(k); return; }
  uint8_t motivo[2] = { (uint8_t)(codigo >> 8), (uint8_t)(codigo & 0xFF) };
  if (!enviarTrama(k, ws::OP_CIERRE, motivo, sizeof(motivo))) return;   // ni eso salio: ya se solto
  k.fase         = CERRANDO;
  k.n            = 0;
  k.capPendiente = false;
  k.rxMs         = millis();
}

// ------------------ mensajes que manda la bascula ------------------

void ponerId(Texto& t, const char* id) {
  if (id && id[0]) t.poner(",\"id\":%s", id);
}

void enviarHola(Cliente& k) {
  Peso  p = bascula::peso();
  Texto t;
  t.poner("{\"tipo\":\"hola\",\"dispositivo\":\"bascula\",\"id\":\"%s\",\"version\":\"" PROYECTO_VERSION "\","
          "\"placa\":\"" ID_PLACA "\",\"protocolo\":%u,\"div\":%.1f,\"cap\":%.0f}",
          idBascula, (unsigned)ERP_PROTOCOLO, p.divisionG, p.capacidadG);
  enviarTexto(k, t);
}

void enviarPeso(Cliente& k, const char* tipo, const Peso& p, const char* id = nullptr) {
  Texto t;
  t.poner("{\"tipo\":\"%s\"", tipo);
  ponerId(t, id);
  ponerPeso(t, p);
  t.poner("}");
  enviarTexto(k, t);
}

void enviarRespuesta(Cliente& k, const char* cmd, const char* id, bool ok, const char* motivo = "") {
  Texto t;
  t.poner("{\"tipo\":\"respuesta\",\"cmd\":\"%s\"", cmd);
  ponerId(t, id);
  t.poner(",\"ok\":%s", ok ? "true" : "false");
  if (!ok) t.poner(",\"motivo\":\"%s\"", motivo);
  t.poner("}");
  enviarTexto(k, t);
}

void enviarError(Cliente& k, const char* motivo, const char* id = nullptr) {
  Texto t;
  t.poner("{\"tipo\":\"error\"");
  ponerId(t, id);
  t.poner(",\"motivo\":\"%s\"}", motivo);
  enviarTexto(k, t);
}

void terminarCaptura(Cliente& k, const Peso& p, bool ok, const char* motivo) {
  Texto t;
  t.poner("{\"tipo\":\"captura\"");
  ponerId(t, k.capId);
  t.poner(",\"ok\":%s", ok ? "true" : "false");
  if (!ok) t.poner(",\"motivo\":\"%s\"", motivo);
  ponerPeso(t, p);
  t.poner("}");
  k.capPendiente = false;
  enviarTexto(k, t);
}

/* Una captura se entrega en cuanto el peso esta asentado (y, si el ERP lo
 * pidio, por encima de su minimo). Si se acaba la espera, se responde que
 * no se pudo y por que. Nunca se entrega un peso que se esta moviendo. */
void revisarCaptura(Cliente& k, const Peso& p) {
  if (!estaLista(p)) { terminarCaptura(k, p, false, estadoDe(p)); return; }

  bool conPeso = redondear(p.netoG, p.divisionG) >= k.capMinimoG;
  if (p.estable && conPeso) { terminarCaptura(k, p, true, ""); return; }
  if ((int32_t)(millis() - k.capHastaMs) >= 0) terminarCaptura(k, p, false, p.estable ? "sin_peso" : "inestable");
}

// ------------------ ordenes del ERP ------------------

void orden(Cliente& k, char* texto, size_t n) {
  JsonDocument doc;
  if (deserializeJson(doc, texto, n) || !doc.is<JsonObject>()) { enviarError(k, "json_invalido"); return; }

  const char* cmd = doc["cmd"] | "";
  char id[40];
  idComoJson(doc["id"], id, sizeof(id));

  if (!strcmp(cmd, "leer")) {
    enviarPeso(k, "lectura", bascula::peso(), id);

  } else if (!strcmp(cmd, "capturar")) {
    // Una a la vez por conexion: si habia otra esperando, se le avisa que ya no va.
    if (k.capPendiente) terminarCaptura(k, bascula::peso(), false, "reemplazada");
    if (k.fase != ABIERTO) return;
    long  espera = doc["espera_ms"] | (long)ERP_CAPTURA_MS;
    float minimo = doc["minimo_g"]  | 0.0f;
    espera = constrain(espera, 0L, (long)ERP_CAPTURA_MAX_MS);
    k.capPendiente = true;
    k.capHastaMs   = millis() + (uint32_t)espera;
    k.capMinimoG   = (minimo > 0) ? minimo : 0;
    strlcpy(k.capId, id, sizeof(k.capId));
    revisarCaptura(k, bascula::peso());

  } else if (!strcmp(cmd, "tara") || !strcmp(cmd, "cero")) {
    bool        esTara = (cmd[0] == 't');
    const char* nombre = esTara ? "tara" : "cero";
    Peso        p      = bascula::peso();
    if (!p.hayCelda || !p.calibrada) { enviarRespuesta(k, nombre, id, false, estadoDe(p)); return; }
    // Igual que las teclas: solo con el peso quieto. Si responde "inestable", repite la orden.
    bool hecho = esTara ? bascula::tarar() : bascula::cero();
    enviarRespuesta(k, nombre, id, hecho, "inestable");

  } else if (!strcmp(cmd, "flujo")) {
    k.flujo = doc["activo"] | true;
    enviarRespuesta(k, "flujo", id, true);

  } else if (!strcmp(cmd, "info")) {
    enviarHola(k);

  } else if (!strcmp(cmd, "ping")) {
    Texto t;
    t.poner("{\"tipo\":\"pong\"");
    ponerId(t, id);
    t.poner("}");
    enviarTexto(k, t);

  } else {
    enviarError(k, "cmd_desconocido", id);
  }
}

// ------------------ saludo HTTP -> WebSocket ------------------

void aceptarSaludo(Cliente& k) {
  static const char GUID[] = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";   // fijo, lo define el RFC 6455
  char junto[sizeof(k.clave) + sizeof(GUID)];
  int  largo = snprintf(junto, sizeof(junto), "%s%s", k.clave, GUID);

  uint8_t       huella[20];
  unsigned char acepta[32];
  size_t        nAcepta = 0;
  mbedtls_sha1((const unsigned char*)junto, largo, huella);
  if (mbedtls_base64_encode(acepta, sizeof(acepta), &nAcepta, huella, sizeof(huella)) != 0) { soltar(k); return; }

  char respuesta[160];
  int  n = snprintf(respuesta, sizeof(respuesta),
                    "HTTP/1.1 101 Switching Protocols\r\n"
                    "Upgrade: websocket\r\n"
                    "Connection: Upgrade\r\n"
                    "Sec-WebSocket-Accept: %.*s\r\n\r\n", (int)nAcepta, (const char*)acepta);
  if (!enviarCrudo(k, respuesta, n)) return;

  k.fase   = ABIERTO;
  k.n      = 0;
  k.flujo  = true;
  k.rxMs   = k.pingMs = millis();
  k.capPendiente = false;

  enviarHola(k);
  if (k.fase == ABIERTO) enviarPeso(k, "peso", bascula::peso());
}

// Alguien abrio http://bascula:81 en el navegador, o no pidio un WebSocket.
void rechazarSaludo(Cliente& k) {
  static const char CUERPO[] =
    "Este puerto es el WebSocket de la bascula Tostatronic para ERP. Conectate con ws://, no con http://.\n";
  char respuesta[320];
  int  n = snprintf(respuesta, sizeof(respuesta),
                    "HTTP/1.1 426 Upgrade Required\r\n"
                    "Upgrade: websocket\r\n"
                    "Connection: close\r\n"
                    "Content-Type: text/plain; charset=utf-8\r\n"
                    "Content-Length: %u\r\n\r\n%s", (unsigned)(sizeof(CUERPO) - 1), CUERPO);
  enviarCrudo(k, respuesta, n);
  soltar(k);
}

void cabeceraSaludo(Cliente& k, char* linea) {
  char* dosPuntos = strchr(linea, ':');
  if (!dosPuntos) return;
  *dosPuntos = 0;
  char* valor = dosPuntos + 1;
  while (*valor == ' ' || *valor == '\t') valor++;
  size_t n = strlen(valor);
  while (n && (valor[n - 1] == ' ' || valor[n - 1] == '\t')) valor[--n] = 0;

  if (!strcasecmp(linea, "Upgrade"))                 k.pideWs = !strcasecmp(valor, "websocket");
  else if (!strcasecmp(linea, "Sec-WebSocket-Key")) { if (n && n < sizeof(k.clave)) strlcpy(k.clave, valor, sizeof(k.clave)); }
}

/* Las cabeceras se leen linea por linea, sin guardarlas completas: solo
 * importan dos (Upgrade y Sec-WebSocket-Key) y un navegador manda muchas. */
void byteDeSaludo(Cliente& k, uint8_t b) {
  if (++k.bytesSaludo > MAX_SALUDO) { soltar(k); return; }

  if (b != '\n') {
    if (k.n < TAM_BUFER - 1) k.buf[k.n++] = b;
    else k.lineaLarga = true;
    return;
  }

  size_t n = k.n;
  if (n && k.buf[n - 1] == '\r') n--;
  k.buf[n] = 0;
  char* linea = (char*)k.buf;
  bool  larga = k.lineaLarga;
  k.n          = 0;
  k.lineaLarga = false;

  if (k.primeraLinea) {
    k.primeraLinea = false;
    k.esGet        = !strncmp(linea, "GET ", 4);
  } else if (n == 0) {              // linea vacia: se acabaron las cabeceras
    if (k.esGet && k.pideWs && k.clave[0]) aceptarSaludo(k);
    else                                   rechazarSaludo(k);
  } else if (!larga) {
    cabeceraSaludo(k, linea);
  }
}

// ------------------ tramas que llegan ------------------

void procesarTramas(Cliente& k) {
  while (k.fase == ABIERTO) {
    ws::Trama t;
    ws::Resultado r = ws::leerTrama(k.buf, k.n, MAX_MENSAJE, t);
    if (r == ws::TRAMA_INCOMPLETA) return;
    if (r == ws::TRAMA_GRANDE)   { cerrar(k, ws::CIERRE_MUY_GRANDE); return; }
    if (r == ws::TRAMA_INVALIDA) { cerrar(k, ws::CIERRE_PROTOCOLO);  return; }

    // El contenido se copia aparte y la trama se saca del bufer ANTES de
    // atenderla: atenderla puede mandar, y mandar puede soltar al cliente.
    char   contenido[MAX_MENSAJE + 1];
    size_t n      = t.n;
    uint8_t opcode = t.opcode;
    bool   fin    = t.fin;
    memcpy(contenido, t.datos, n);
    contenido[n] = 0;
    k.n -= t.consumidos;
    memmove(k.buf, k.buf + t.consumidos, k.n);
    k.rxMs = millis();

    switch (opcode) {
      case ws::OP_TEXTO:
        if (!fin) { cerrar(k, ws::CIERRE_NO_ACEPTADO); return; }
        orden(k, contenido, n);
        break;
      case ws::OP_PING:
        enviarTrama(k, ws::OP_PONG, contenido, n);
        break;
      case ws::OP_PONG:
        break;                       // ya se anoto que sigue vivo
      case ws::OP_CIERRE: {
        // Se contesta con el mismo codigo y se cierra.
        enviarTrama(k, ws::OP_CIERRE, contenido, n >= 2 ? 2 : 0);
        soltar(k);
        return;
      }
      default:                       // binario o fragmentos
        cerrar(k, ws::CIERRE_NO_ACEPTADO);
        return;
    }
  }
}

// Lee lo que ya llego, sin esperar. Con tope por vuelta para no acaparar loop().
void leer(Cliente& k) {
  int tope = 600;
  while (k.fase != LIBRE && tope > 0 && k.c.available() > 0) {
    if (k.fase == SALUDO) {
      int b = k.c.read();
      if (b < 0) break;
      tope--;
      byteDeSaludo(k, (uint8_t)b);
    } else if (k.fase == CERRANDO) {
      uint8_t tirar[64];                 // ya nada de lo que mande importa
      int leidos = k.c.read(tirar, sizeof(tirar));
      if (leidos <= 0) break;
      tope -= leidos;
    } else {
      size_t libre = TAM_BUFER - k.n;
      if (!libre) { cerrar(k, ws::CIERRE_MUY_GRANDE); return; }   // no deberia pasar: leerTrama lo detecta antes
      int leidos = k.c.read(k.buf + k.n, libre);
      if (leidos <= 0) break;
      k.n  += leidos;
      tope -= leidos;
      procesarTramas(k);
    }
  }
}

// ------------------ clientes nuevos ------------------

void recibirNuevo() {
  NetworkClient nuevo = servidorWs.accept();
  if (!nuevo) return;

  uint32_t ahora = millis();
  Cliente* lugar = nullptr;
  for (Cliente& k : cliente) if (k.fase == LIBRE) { lugar = &k; break; }

  // Sin lugar: primero uno que ya se estaba cerrando; si no hay, se va el
  // que lleva mas tiempo callado. Un ERP que se reconecta sin haber cerrado
  // bien su conexion anterior recupera asi su lugar en vez de quedarse fuera.
  if (!lugar) {
    for (Cliente& k : cliente) if (k.fase == CERRANDO) { lugar = &k; break; }
  }
  if (!lugar) {
    lugar = &cliente[0];
    for (Cliente& k : cliente) if (ahora - k.rxMs > ahora - lugar->rxMs) lugar = &k;
    // Se le avisa por que, pero su lugar se ocupa ya: no se espera a que corte.
    uint8_t motivo[2] = { (uint8_t)(ws::CIERRE_SE_VA >> 8), (uint8_t)(ws::CIERRE_SE_VA & 0xFF) };
    if (lugar->fase == ABIERTO) enviarTrama(*lugar, ws::OP_CIERRE, motivo, sizeof(motivo));
  }
  soltar(*lugar);

  Cliente& k = *lugar;
  k.c            = nuevo;
  k.c.setNoDelay(true);
  k.fase         = SALUDO;
  k.n            = 0;
  k.primeraLinea = true;
  k.esGet = k.pideWs = k.lineaLarga = false;
  k.bytesSaludo  = 0;
  k.clave[0]     = 0;
  k.rxMs         = ahora;
  k.capPendiente = false;
}

}  // namespace

namespace erp {

void arrancar() {
  if (!idBascula[0]) {
    // Los tres ultimos bytes de la MAC: distinguen a una bascula de otra en la misma red.
    uint64_t mac = ESP.getEfuseMac();
    snprintf(idBascula, sizeof(idBascula), "bascula-%02X%02X%02X",
             (unsigned)((mac >> 24) & 0xFF), (unsigned)((mac >> 32) & 0xFF), (unsigned)((mac >> 40) & 0xFF));
  }
  servidorWs.begin();
  servidorWs.setNoDelay(true);
  corriendo = true;
}

void soltarClientes() {
  for (Cliente& k : cliente) {
    if (k.fase == ABIERTO)     cerrar(k, ws::CIERRE_SE_VA);
    else if (k.fase == SALUDO) soltar(k);
  }
}

void detener() {
  if (!corriendo) return;
  soltarClientes();
  for (Cliente& k : cliente) soltar(k);   // se apaga el WiFi: no hay a quien esperar
  servidorWs.end();
  corriendo = false;
}

uint8_t clientes() {
  uint8_t n = 0;
  for (Cliente& k : cliente) if (k.fase == ABIERTO) n++;
  return n;
}

void atender() {
  if (!corriendo) return;
  recibirNuevo();

  for (Cliente& k : cliente) {
    if (k.fase == LIBRE) continue;
    leer(k);
    if (k.fase == LIBRE) continue;
    if (!k.c.connected() && k.c.available() <= 0) { soltar(k); continue; }

    // La hora se lee DESPUES de leer(): ahi se anota rxMs, y con una hora
    // tomada antes la resta saldria negativa (en uint32_t, enorme) y se
    // soltaria al cliente justo cuando acaba de mandar algo.
    uint32_t ahora   = millis();
    uint32_t callado = ahora - k.rxMs;
    if (k.fase == SALUDO) {
      if (callado > ERP_SALUDO_MS) soltar(k);              // conecto y nunca termino de saludar
    } else if (k.fase == CERRANDO) {
      if (callado > ERP_CIERRE_MS) soltar(k);              // ya se le dio tiempo de cortar
    } else if (callado > ERP_SIN_SENAL_MS) {
      soltar(k);                                           // no contesta ni el ping: se cayo
    } else if (ahora - k.pingMs >= ERP_PING_MS) {
      k.pingMs = ahora;
      enviarTrama(k, ws::OP_PING, nullptr, 0);
    }
  }

  uint32_t ahora = millis();
  if (ahora - ultimoTickMs < ERP_PESO_MS) return;
  ultimoTickMs = ahora;

  Peso p = bascula::peso();
  bool estable      = p.estable && estaLista(p);
  bool seAsento     = estable && !eraEstable;
  eraEstable        = estable;

  Texto t;
  t.poner("{\"tipo\":\"peso\"");
  ponerPeso(t, p);
  t.poner("}");
  if (!t.ok) return;

  // El peso se manda cuando cambia; y una vez por segundo aunque no, para
  // que el ERP sepa que la bascula sigue ahi.
  bool cambio = strcmp(t.d, pesoEnviado) != 0;
  bool toca   = cambio || ahora - ultimoEnvioMs >= 1000;

  for (Cliente& k : cliente) {
    if (k.fase != ABIERTO) continue;
    if (k.capPendiente) revisarCaptura(k, p);
    if (k.fase == ABIERTO && seAsento) enviarPeso(k, "estable", p);
    if (k.fase == ABIERTO && k.flujo && toca) enviarTexto(k, t);
  }
  if (toca) {
    strlcpy(pesoEnviado, t.d, sizeof(pesoEnviado));
    ultimoEnvioMs = ahora;
  }
}

}  // namespace erp
