# Servo SG90 por WiFi con ESP32 (WebSocket)

Mueve un servomotor **SG90** desde el navegador del celular. El ESP32 sirve una
página web con el dibujo del servo visto desde arriba, un control deslizante de
0 a 180°, botones de 0 / 90 / 180 y un campo para escribir el ángulo. La
comunicación va por **WebSocket**, así que el servo real se mueve casi al
instante y, si abres la página en varios celulares, todos quedan sincronizados.

## Materiales

- ESP32 DevKit V1
- Servomotor SG90
- Fuente de 5 V para el servo (recomendada) y cables

## Conexión

| SG90 | Va a |
|---|---|
| Café | GND (une la tierra de la fuente con la del ESP32) |
| Rojo | 5 V (VIN con USB o, mejor, una fuente externa de 5 V) |
| Naranja | GPIO 13 |

## Cómo usarlo

1. En el Arduino IDE instala las librerías **ESP32Servo** (Kevin Harrington) y
   **WebSockets** (Markus Sattler / Links2004).
2. Abre `servo_web_esp32/servo_web_esp32.ino` y selecciona la placa
   «DOIT ESP32 DEVKIT V1».
3. Escribe tu red en `WIFI_SSID` y `WIFI_PASS` (2.4 GHz). Si los dejas vacíos o
   no conecta, el ESP32 crea su propia red «Tostabot-Servo» (clave:
   `tostatronic`).
4. Carga el sketch, abre el Monitor Serie a 115200 y entra desde el celular a la
   dirección IP que aparece.

## ¿Cuántos celulares a la vez?

- WebSocket: 5 de fábrica (`WEBSOCKETS_SERVER_CLIENT_MAX`, dentro de la
  librería).
- Red propia del ESP32: `MAX_CELULARES_AP`, 4 de fábrica y máximo 10.
- En la práctica, unos 10 celulares.

## Cambiar la página

Edita `web/index.html` y ejecuta `python3 web/generar_pagina.py` para regenerar
`servo_web_esp32/pagina.h`. Si abres `index.html` directamente en el navegador,
entra en «Modo demo» (sin ESP32).

---

**Desarrollado por Tostatronic** (Ing. Jorge Alvarado)
