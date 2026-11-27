// mbedtls/sha1.h FALSO: SHA-1 de un solo golpe.
#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>
inline int mbedtls_sha1(const unsigned char* entrada, size_t largo, unsigned char salida[20]) {
  uint32_t h[5] = { 0x67452301, 0xEFCDAB89, 0x98BADCFE, 0x10325476, 0xC3D2E1F0 };
  auto rot = [](uint32_t v, int n) { return (v << n) | (v >> (32 - n)); };
  size_t total = ((largo + 8) / 64 + 1) * 64;
  unsigned char* m = new unsigned char[total];
  memset(m, 0, total);
  memcpy(m, entrada, largo);
  m[largo] = 0x80;
  uint64_t bits = (uint64_t)largo * 8;
  for (int i = 0; i < 8; i++) m[total - 1 - i] = (unsigned char)(bits >> (8 * i));
  for (size_t b = 0; b < total; b += 64) {
    uint32_t w[80];
    for (int i = 0; i < 16; i++) w[i] = (m[b + 4 * i] << 24) | (m[b + 4 * i + 1] << 16) | (m[b + 4 * i + 2] << 8) | m[b + 4 * i + 3];
    for (int i = 16; i < 80; i++) w[i] = rot(w[i - 3] ^ w[i - 8] ^ w[i - 14] ^ w[i - 16], 1);
    uint32_t a = h[0], bb = h[1], c = h[2], d = h[3], e = h[4];
    for (int i = 0; i < 80; i++) {
      uint32_t f, k;
      if (i < 20)      { f = (bb & c) | (~bb & d);          k = 0x5A827999; }
      else if (i < 40) { f = bb ^ c ^ d;                    k = 0x6ED9EBA1; }
      else if (i < 60) { f = (bb & c) | (bb & d) | (c & d); k = 0x8F1BBCDC; }
      else             { f = bb ^ c ^ d;                    k = 0xCA62C1D6; }
      uint32_t t = rot(a, 5) + f + e + k + w[i];
      e = d; d = c; c = rot(bb, 30); bb = a; a = t;
    }
    h[0] += a; h[1] += bb; h[2] += c; h[3] += d; h[4] += e;
  }
  delete[] m;
  for (int i = 0; i < 5; i++) for (int j = 0; j < 4; j++) salida[4 * i + j] = (unsigned char)(h[i] >> (24 - 8 * j));
  return 0;
}
