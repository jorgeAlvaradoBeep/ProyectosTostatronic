// mbedtls/base64.h FALSO: solo codificar.
#pragma once
#include <stddef.h>
inline int mbedtls_base64_encode(unsigned char* dst, size_t dlen, size_t* olen, const unsigned char* src, size_t slen) {
  static const char T[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  size_t n = 4 * ((slen + 2) / 3);
  *olen = n;
  if (dlen < n + 1) return -1;
  size_t j = 0;
  for (size_t i = 0; i < slen; i += 3) {
    unsigned v = src[i] << 16;
    if (i + 1 < slen) v |= src[i + 1] << 8;
    if (i + 2 < slen) v |= src[i + 2];
    dst[j++] = T[(v >> 18) & 63];
    dst[j++] = T[(v >> 12) & 63];
    dst[j++] = (i + 1 < slen) ? T[(v >> 6) & 63] : '=';
    dst[j++] = (i + 2 < slen) ? T[v & 63] : '=';
  }
  dst[j] = 0;
  return 0;
}
