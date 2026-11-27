// Arduino.h FALSO: lo minimo para compilar erp.cpp en la computadora.
// Desarrollado por Tostatronic - Ing. Jorge Alvarado
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <strings.h>
#include <cmath>
#include <cstdarg>
#include <chrono>

#define PROGMEM
#define constrain(v, lo, hi) ((v) < (lo) ? (lo) : ((v) > (hi) ? (hi) : (v)))

inline uint32_t millis() {
  static const auto inicio = std::chrono::steady_clock::now();
  return (uint32_t)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - inicio).count();
}

inline size_t strlcpy(char* destino, const char* origen, size_t tam) {
  size_t n = strlen(origen);
  if (tam) { size_t c = n < tam - 1 ? n : tam - 1; memcpy(destino, origen, c); destino[c] = 0; }
  return n;
}

struct EspFalso { uint64_t getEfuseMac() { return 0x0000C3B2A1443322ULL; } };   // -> "bascula-A1B2C3"
inline EspFalso ESP;
