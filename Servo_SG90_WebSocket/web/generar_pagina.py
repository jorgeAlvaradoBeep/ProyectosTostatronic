#!/usr/bin/env python3
"""Convierte web/index.html en servo_web_esp32/pagina.h (edita el HTML, no el .h)."""
from pathlib import Path

aqui = Path(__file__).resolve().parent
html = (aqui / "index.html").read_text(encoding="utf-8")
assert ")rawliteral" not in html
salida = aqui.parent / "servo_web_esp32" / "pagina.h"
salida.write_text(
    "// Generado por web/generar_pagina.py — no editar a mano.\n"
    "#pragma once\n#include <pgmspace.h>\n\n"
    'const char PAGINA[] PROGMEM = R"rawliteral(' + html + ')rawliteral";\n',
    encoding="utf-8",
)
print(f"{salida} ({len(html.encode())} bytes)")
