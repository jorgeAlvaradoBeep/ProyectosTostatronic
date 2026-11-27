// WiFi.h FALSO: NetworkServer y NetworkClient del core de Arduino, sobre
// sockets de Windows y sin bloquear, que es como se portan en la ESP32.
// Desarrollado por Tostatronic - Ing. Jorge Alvarado
#pragma once
#include <winsock2.h>
#include <ws2tcpip.h>
#include <memory>
#include <cstdint>

extern uint16_t puertoDePrueba;   // si no es 0, el servidor escucha aqui y no en el 81

class NetworkClient {
  struct Zocalo {
    SOCKET s;
    explicit Zocalo(SOCKET z) : s(z) {}
    ~Zocalo() { if (s != INVALID_SOCKET) closesocket(s); }
  };
  std::shared_ptr<Zocalo> z;

 public:
  NetworkClient() {}
  explicit NetworkClient(SOCKET s) : z(std::make_shared<Zocalo>(s)) {}
  explicit operator bool() const { return z && z->s != INVALID_SOCKET; }
  int  fd() const { return z ? (int)z->s : -1; }
  void setNoDelay(bool) {}
  void stop() { z.reset(); }

  int available() {
    if (!*this) return 0;
    u_long n = 0;
    ioctlsocket(z->s, FIONREAD, &n);
    return (int)n;
  }
  int read(uint8_t* buf, size_t n) { return *this ? recv(z->s, (char*)buf, (int)n, 0) : -1; }
  int read() { uint8_t b; return read(&b, 1) == 1 ? b : -1; }

  bool connected() {
    if (!*this) return false;
    char c;
    int  r = recv(z->s, &c, 1, MSG_PEEK);
    if (r > 0) return true;
    if (r == 0) return false;                       // el otro lado cerro
    return WSAGetLastError() == WSAEWOULDBLOCK;     // abierto, sin datos
  }
};

class NetworkServer {
  uint16_t puerto;
  SOCKET   s = INVALID_SOCKET;

 public:
  explicit NetworkServer(uint16_t p, uint8_t = 4) : puerto(p) {}
  void setNoDelay(bool) {}

  void begin() {
    if (s != INVALID_SOCKET) return;
    WSADATA w;
    WSAStartup(MAKEWORD(2, 2), &w);
    s = socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in a{};
    a.sin_family      = AF_INET;
    a.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    a.sin_port        = htons(puertoDePrueba ? puertoDePrueba : puerto);
    if (bind(s, (sockaddr*)&a, sizeof(a)) != 0 || listen(s, 8) != 0) { printf("No se pudo abrir el puerto\n"); exit(2); }
    u_long si = 1;
    ioctlsocket(s, FIONBIO, &si);
  }

  NetworkClient accept() {
    if (s == INVALID_SOCKET) return NetworkClient();
    SOCKET c = ::accept(s, nullptr, nullptr);
    if (c == INVALID_SOCKET) return NetworkClient();
    u_long si = 1;
    ioctlsocket(c, FIONBIO, &si);
    return NetworkClient(c);
  }

  void end() {
    if (s != INVALID_SOCKET) closesocket(s);
    s = INVALID_SOCKET;
  }
};
