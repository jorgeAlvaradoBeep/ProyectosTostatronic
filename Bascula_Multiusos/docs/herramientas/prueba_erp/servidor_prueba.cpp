/*
 * ============================================================
 *  PRUEBA DEL WEBSOCKET PARA ERP, EN LA COMPUTADORA
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Compila el MISMO erp.cpp del firmware contra sockets de Windows
 *  (carpeta falsos/) y una bascula de mentiras cuyo peso se cambia por
 *  un segundo puerto, "de control". Asi probar_erp.py puede conectarle
 *  clientes de verdad y revisar el protocolo completo sin tener la
 *  bascula en la mesa.
 *
 *      servidor_prueba <puerto>     WebSocket en <puerto>, control en <puerto>+1
 *
 *  Ordenes del puerto de control (una por linea; cada una responde
 *  una linea):
 *      peso <bruto_g> <estable 0|1>
 *      celda <0|1>      cal <0|1>      sobre <0|1>
 *      piezas <n> <unitario_g> <nombre>      |      piezas no
 *      clientes         -> cuantos ERP hay conectados
 *      soltar           -> erp::soltarClientes() (lo que pasa al recibir firmware)
 *      detener / arrancar
 *      salir
 * ============================================================
 */

#include "config.h"
#include "bascula.h"
#include "contador.h"
#include "erp.h"
#include <WiFi.h>
#include <string>

uint16_t puertoDePrueba = 0;

// ------------------ la bascula de mentiras ------------------

static Peso   pesoFalso;
static Conteo conteoFalso;

static void recalcular() {
  pesoFalso.brutoRealG = pesoFalso.brutoG;
  pesoFalso.netoG      = pesoFalso.brutoG - pesoFalso.taraG;
  if (pesoFalso.netoG < 0) pesoFalso.netoG = 0;
  pesoFalso.conTara    = pesoFalso.taraG > 0;
}

namespace bascula {
Peso peso() { return pesoFalso; }
bool tarar() {
  if (!pesoFalso.estable) return false;
  pesoFalso.taraG = pesoFalso.brutoG;
  recalcular();
  return true;
}
bool cero() {
  if (!pesoFalso.estable) return false;
  pesoFalso.brutoG = 0;
  pesoFalso.taraG  = 0;
  recalcular();
  return true;
}
}  // namespace bascula

namespace contador {
Conteo contar(const Peso& p) {
  Conteo c = conteoFalso;
  if (c.activo) {
    c.exacto = p.netoG / c.unitarioG;
    c.piezas = (int32_t)lroundf(c.exacto);
  }
  return c;
}
}  // namespace contador

// ------------------ puerto de control ------------------

static SOCKET escuchaControl = INVALID_SOCKET, control = INVALID_SOCKET;
static std::string lineaControl;
static bool salir = false;

static std::string ejecutar(const std::string& linea) {
  char  cmd[32] = "", nombre[64] = "";
  float a = 0, b = 0;
  int   n = sscanf(linea.c_str(), "%31s %f %f %63[^\n]", cmd, &a, &b, nombre);
  std::string c = cmd;

  if (c == "peso" && n >= 3)  { pesoFalso.brutoG = a; pesoFalso.estable = b != 0; pesoFalso.progresoEstable = b != 0 ? 1 : 0.3f; recalcular(); return "ok"; }
  if (c == "celda" && n >= 2) { pesoFalso.hayCelda = a != 0;   return "ok"; }
  if (c == "cal" && n >= 2)   { pesoFalso.calibrada = a != 0;  return "ok"; }
  if (c == "sobre" && n >= 2) { pesoFalso.sobrecarga = a != 0; return "ok"; }
  if (c == "piezas") {
    conteoFalso = Conteo();
    if (n >= 3) {
      conteoFalso.activo    = true;
      conteoFalso.unitarioG = b;
      strlcpy(conteoFalso.nombre, nombre, sizeof(conteoFalso.nombre));
    }
    return "ok";
  }
  if (c == "clientes") return std::to_string(erp::clientes());
  if (c == "soltar")   { erp::soltarClientes(); return "ok"; }
  if (c == "detener")  { erp::detener();        return "ok"; }
  if (c == "arrancar") { erp::arrancar();       return "ok"; }
  if (c == "salir")    { salir = true;          return "ok"; }
  return "?";
}

static void atenderControl() {
  if (control == INVALID_SOCKET) {
    control = accept(escuchaControl, nullptr, nullptr);
    if (control == INVALID_SOCKET) return;
    u_long si = 1;
    ioctlsocket(control, FIONBIO, &si);
  }
  char buf[256];
  int  r = recv(control, buf, sizeof(buf), 0);
  if (r == 0 || (r < 0 && WSAGetLastError() != WSAEWOULDBLOCK)) { closesocket(control); control = INVALID_SOCKET; return; }
  for (int i = 0; i < r; i++) {
    if (buf[i] != '\n') { lineaControl += buf[i]; continue; }
    std::string respuesta = ejecutar(lineaControl) + "\n";
    lineaControl.clear();
    ::send(control, respuesta.c_str(), (int)respuesta.size(), 0);
  }
}

int main(int argc, char** argv) {
  puertoDePrueba = (uint16_t)(argc > 1 ? atoi(argv[1]) : 8181);

  pesoFalso.hayCelda   = true;
  pesoFalso.calibrada  = true;
  pesoFalso.estable    = true;
  pesoFalso.divisionG  = 0.1f;
  pesoFalso.capacidadG = 1000;
  recalcular();

  erp::arrancar();   // abre el puerto (y arranca Winsock)

  escuchaControl = socket(AF_INET, SOCK_STREAM, 0);
  sockaddr_in a{};
  a.sin_family      = AF_INET;
  a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
  a.sin_port        = htons(puertoDePrueba + 1);
  if (bind(escuchaControl, (sockaddr*)&a, sizeof(a)) != 0 || listen(escuchaControl, 1) != 0) { printf("No se pudo abrir el control\n"); return 2; }
  u_long si = 1;
  ioctlsocket(escuchaControl, FIONBIO, &si);

  printf("LISTO %u\n", puertoDePrueba);
  fflush(stdout);

  while (!salir) {       // lo mismo que loop() en la bascula
    erp::atender();
    atenderControl();
    Sleep(2);
  }
  erp::detener();
  return 0;
}
