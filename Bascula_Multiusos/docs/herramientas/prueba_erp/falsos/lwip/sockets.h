// lwip/sockets.h FALSO: los sockets de Windows hacen de lwIP.
#pragma once
#include <winsock2.h>
#define MSG_DONTWAIT 0    // los sockets de la prueba ya son no bloqueantes

// erp.cpp manda con un 'const void*', como en lwIP; Winsock pide 'const char*'.
inline int send(int fd, const void* datos, size_t n, int banderas) {
  return ::send((SOCKET)fd, (const char*)datos, (int)n, banderas);
}
