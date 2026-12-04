# Proyectos Tostatronic

Proyectos demostrativos de **Tostatronic** — Ing. Jorge Alvarado.

Código, diagramas y material de apoyo para aprender electrónica con los
productos de [tostatronic.com](https://www.tostatronic.com). Todo es libre:
úsalo, modifícalo y compártelo.

## Códigos de ejemplo de los productos

En este repositorio se irán subiendo **códigos de ejemplo de los productos de
Tostatronic**. Cada producto que se muestra en los videos tiene aquí su proyecto
con:

- el **código listo para cargar**, documentado desde el propio código (los
  comentarios explican qué hace cada parte y por qué);
- su **diagrama de conexión**, además del README con materiales y paso a paso.

### Serie «El que no enseña no vende»

Los proyectos de esta serie se entregan para **varias placas**: Arduino UNO,
ESP32 DevKit, ESP32-C3 SuperMini, ESP32-C5 y C5 SuperMini, ESP32-C6 y C6
SuperMini. Hay **una carpeta de sketch por placa**, porque los pines cambian;
la lógica es la misma.

Para elegir la correcta:

1. Busca el nombre de tu placa en la carpeta del proyecto: el prefijo lo dice
   (`UNO_…`, `ESP32_…`, `ESP32C3_SuperMini_…`, `ESP32C5_…`,
   `ESP32C5_SuperMini_…`, `ESP32C6_…`, `ESP32C6_SuperMini_…`).
2. Abre en el Arduino IDE el `.ino` de esa carpeta y selecciona la placa que
   indica la tabla «¿Cuál sketch abro?» del README del proyecto.
3. En el Medidor de distancia, si eliges la placa equivocada, el sketch no
   compila y te dice cuál abrir.

## Proyectos

| Proyecto | Qué es | Placa |
|---|---|---|
| [Recorrido_LEDs_595](Recorrido_LEDs_595/) | 8 LEDs con solo 3 pines usando el registro de desplazamiento 74HC595 | ESP32 · ESP32-S3 |
| [ESP32_WROVER_CAM](ESP32_WROVER_CAM/) | Cámara WiFi con portal cautivo: sin claves en el código, video en vivo en el navegador | ESP32-WROVER-CAM |
| [Bascula_Multiusos](Bascula_Multiusos/) | Báscula con celda de carga + HX711, pantalla redonda GC9A01, contador de piezas y calorías *(en desarrollo)* | ESP32-C6 · ESP32-C5 |
| [Timer_LM555](Timer_LM555/) | Oscilador astable con LM555, con y sin potenciómetro | — (sin microcontrolador) |
| [Contador_74LS48](Contador_74LS48/) | Contador 0–9: display de cátodo común manejado con 4 GPIO y el decodificador 74LS48 | ESP32 · ESP32-S3 |
| [Display_7_Segmentos](Display_7_Segmentos/) | Cátodo común vs ánodo común: diferencia, cómo identificarlo y con qué usarlo | — |
| [ESP32_CAM_MOSFET_Gestos](ESP32_CAM_MOSFET_Gestos/) | Pulgar arriba / puño cerrado frente a la cámara: Python (MediaPipe) enciende un LED de 12 V con 74LS07 + IRFZ44N | ESP32-WROVER-CAM |
| [Latido_Bebe](Latido_Bebe/) | El ultrasonido en una pantalla redonda GC9A01 con el sonido del corazón (MAX98357A + bocina), batería 18650 y página web para subir el video desde el celular; incluye carcasa 3D | ESP32-C3 Super Mini |
| [Medidor_Distancia_HCSR04](Medidor_Distancia_HCSR04/) | Medidor de distancia con HC-SR04: portal cautivo para elegir el WiFi y distancia en vivo en el navegador por WebSocket (versión UNO por Monitor Serie) — serie «El que no enseña no vende» | ESP32 · C3/C5/C6 (DevKit y SuperMini) · UNO |
| [Servo_SG90_WebSocket](Servo_SG90_WebSocket/) | Servo SG90 controlado desde el celular: página web servida por el ESP32 y WebSocket en tiempo real, sincronizado en varios celulares | ESP32 DevKit V1 |

Cada carpeta tiene su propio README con conexiones, lista de materiales y
explicación.

---

**Desarrollado por Tostatronic** — Ing. Jorge Alvarado
[tostatronic.com](https://www.tostatronic.com) · Guadalajara, Jalisco
