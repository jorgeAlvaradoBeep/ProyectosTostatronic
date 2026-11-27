/*
  Termómetro LM35 + OLED SSD1306 — ESP32 DevKit
  Tostatronic — Ing. Jorge Alvarado

  Conexiones:
    LM35  VS   -> VIN (5 V)        (también funciona con 3V3)
    LM35  VOUT -> GPIO 34          (ADC1, solo entrada)
    LM35  GND  -> GND
    OLED  VCC  -> 3V3
    OLED  GND  -> GND
    OLED  SDA  -> GPIO 21
    OLED  SCL  -> GPIO 22

  El LM35 entrega 10 mV por cada °C (25 °C = 250 mV).
  Librerías: Adafruit SSD1306 y Adafruit GFX.
*/

#if !defined(CONFIG_IDF_TARGET_ESP32)
#error "Este sketch es para el ESP32 clásico (DevKit). Elige 'ESP32 Dev Module'."
#endif

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIN_LM35   = 34;
const int ANCHO      = 128;
const int ALTO       = 64;
const uint8_t DIR_OLED = 0x3C;   // si no enciende, prueba 0x3D
const int MUESTRAS   = 64;       // promedio para quitar ruido del ADC

Adafruit_SSD1306 pantalla(ANCHO, ALTO, &Wire, -1);

float leerTemperatura() {
  uint32_t suma = 0;
  for (int i = 0; i < MUESTRAS; i++) {
    suma += analogReadMilliVolts(PIN_LM35);   // milivolts ya calibrados
    delay(2);
  }
  float mV = suma / (float)MUESTRAS;
  return mV / 10.0;                           // 10 mV = 1 °C
}

void setup() {
  Serial.begin(115200);
  analogSetPinAttenuation(PIN_LM35, ADC_0db); // rango 0–~950 mV: hasta ~95 °C con más resolución

  Wire.begin(21, 22);
  if (!pantalla.begin(SSD1306_SWITCHCAPVCC, DIR_OLED)) {
    Serial.println("No se encontró la OLED. Revisa SDA/SCL y la dirección.");
    while (true) delay(1000);
  }
  pantalla.clearDisplay();
  pantalla.setTextColor(SSD1306_WHITE);
  pantalla.display();
}

void loop() {
  float t = leerTemperatura();
  Serial.printf("Temperatura: %.1f C\n", t);

  pantalla.clearDisplay();

  pantalla.setTextSize(1);
  pantalla.setCursor(28, 2);
  pantalla.print("TEMPERATURA");

  // Número grande centrado
  char texto[8];
  snprintf(texto, sizeof(texto), "%.1f", t);
  pantalla.setTextSize(3);
  int16_t x1, y1;
  uint16_t w, h;
  pantalla.getTextBounds(texto, 0, 0, &x1, &y1, &w, &h);
  int x = (ANCHO - (w + 16)) / 2;             // deja lugar para "°C"
  pantalla.setCursor(x, 26);
  pantalla.print(texto);

  // Símbolo de grado y la C
  int xg = x + w + 3;
  pantalla.drawCircle(xg + 2, 28, 2, SSD1306_WHITE);
  pantalla.setTextSize(2);
  pantalla.setCursor(xg + 6, 26);
  pantalla.print("C");

  pantalla.display();
  delay(500);
}
