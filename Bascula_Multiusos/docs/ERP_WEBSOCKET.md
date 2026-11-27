# Conectar la báscula a un ERP por WebSocket

**Báscula Multiusos — Tostatronic · Ing. Jorge Alvarado**

Desde la versión 1.0 la báscula entrega el peso por **WebSocket**, para que un ERP, un punto de
venta o cualquier programa lo lea y lo guarde en su base de datos (por ejemplo, el peso de un
componente o de un producto al darlo de alta).

```
ws://<IP de la báscula>:81/          ws://tostabascula.local:81/
```

La dirección exacta sale en la página de la báscula: **Ajustes → ERP (WebSocket)**, junto con
cuántos programas están conectados. La IP también está en la pantalla: **MENÚ → Conexión**.

- [Cómo funciona](#cómo-funciona)
- [Lo que manda la báscula](#lo-que-manda-la-báscula)
- [Lo que puede pedir el ERP](#lo-que-puede-pedir-el-erp)
- [Guardar el peso de un producto](#guardar-el-peso-de-un-producto-el-caso-típico)
- [Ejemplos: C#, Python, JavaScript](#ejemplos)
- [Reglas para que la conexión sea estable](#reglas-para-que-la-conexión-sea-estable)
- [Si el ERP es una página web con https](#si-el-erp-es-una-página-web-con-https)
- [Sin WebSocket: una sola lectura por HTTP](#sin-websocket-una-sola-lectura-por-http)
- [Probarlo](#probarlo)

---

## Cómo funciona

- La báscula es el **servidor**; el ERP es el cliente. El ERP y la báscula tienen que estar en
  la **misma red** (o el ERP conectado a la red propia de la báscula, `Tostatronic-Bascula`,
  donde la dirección es `ws://192.168.4.1:81/`).
- Los mensajes son **texto JSON**, en UTF-8, uno por mensaje.
- **Todos los pesos van en gramos**, sin importar la unidad elegida en la pantalla, y ya
  redondeados a la división de la celda (lo mismo que se ve en la báscula).
- No pide usuario ni contraseña: cualquiera en la red puede leer el peso y pedir tara o cero,
  igual que en la página de la báscula. Calibrar y cambiar el firmware **no** se puede por aquí.
- Hasta **3 conexiones** a la vez. Si llega una cuarta, se cierra la que lleve más tiempo
  callada (código 1001).
- Cada báscula se identifica con un `id` fijo (`bascula-A1B2C3`, sale de su dirección MAC): si
  hay varias en la red, el ERP sabe cuál es cuál.

## Lo que manda la báscula

### Al conectar: `hola`

```json
{"tipo":"hola","dispositivo":"bascula","id":"bascula-A1B2C3","version":"1.0",
 "placa":"c6-mini","protocolo":1,"div":0.1,"cap":1000}
```

| Campo | Qué es |
|---|---|
| `id` | Identificador único de esta báscula |
| `version` | Versión del firmware |
| `protocolo` | Versión de este protocolo. Solo cambia si un mensaje cambia de forma |
| `div` | División de la celda, en gramos: el paso mínimo del peso |
| `cap` | Capacidad de la celda, en gramos |

### El peso en vivo: `peso`

Se manda **cada vez que cambia** (como máximo 5 veces por segundo) y, aunque no cambie, **una
vez por segundo**: si pasan más de 3 segundos sin que llegue, la conexión se cayó.

```json
{"tipo":"peso","g":152.3,"bruto":187.3,"tara":35.0,"estable":true,"estado":"ok","div":0.1,"cap":1000}
```

| Campo | Qué es |
|---|---|
| `g` | **Peso neto en gramos** (bruto − tara). Es el que se ve en la pantalla. Nunca es negativo |
| `bruto` | Peso desde el cero, sin descontar la tara |
| `tara` | Tara en uso (0 si no hay) |
| `estable` | `true` cuando el peso ya se asentó. **Solo guarda pesos con `estable: true`** |
| `estado` | `"ok"`, o por qué no puede pesar: `"sin_celda"`, `"sin_calibrar"`, `"sobrecarga"` |

Si la báscula está **contando piezas**, el mensaje trae además:

```json
"piezas":40,"unitario":2.5000,"pieza":"Tornillo M3x10","conteoConfiable":true
```

`conteoConfiable` es `false` cuando una pieza pesa menos que la división, o cuando el conteo
quedó a medio camino entre dos enteros: revísalo a mano antes de guardarlo.

### Cuando el peso se asienta: `estable`

Un mensaje, una sola vez, cada que el peso pasa de moverse a estar quieto. Trae los mismos
campos que `peso`. Sirve para "guardar en cuanto pongan algo en el plato" sin estar comparando
mensajes. Llega aunque el peso en vivo esté apagado (ver `flujo`). También se manda cuando el
plato queda vacío y quieto: revisa que `g` sea mayor que cero.

```json
{"tipo":"estable","g":152.3,"bruto":152.3,"tara":0.0,"estable":true,"estado":"ok","div":0.1,"cap":1000}
```

## Lo que puede pedir el ERP

Cada orden es un JSON con `cmd`. Si le pones un `id` (texto de hasta 24 letras, o un número
entero), la respuesta lo trae de vuelta igual: así sabes a cuál de tus órdenes corresponde.
Una orden mide como máximo 240 bytes.

| Orden | Para qué | Respuesta |
|---|---|---|
| `{"cmd":"capturar"}` | **El peso ya asentado**, para guardarlo | `captura` |
| `{"cmd":"leer"}` | El peso de este instante, estable o no | `lectura` |
| `{"cmd":"tara"}` | Lo que hay en el plato pasa a ser la tara | `respuesta` |
| `{"cmd":"cero"}` | El plato actual pasa a ser el cero; quita la tara | `respuesta` |
| `{"cmd":"flujo","activo":false}` | Apaga (o enciende) el peso en vivo | `respuesta` |
| `{"cmd":"info"}` | Pide otra vez el `hola` | `hola` |
| `{"cmd":"ping"}` | Comprobar que la báscula contesta | `pong` |

### `capturar` — el peso para guardar

```json
{"cmd":"capturar","id":"prod-4821","espera_ms":8000,"minimo_g":1}
```

| Campo | Qué es | Si no se manda |
|---|---|---|
| `espera_ms` | Cuánto esperar a que el peso se asiente (máximo 30000) | 5000 |
| `minimo_g` | No captura mientras el peso neto sea menor a esto. **Úsalo** para no guardar un cero si aún no ponen nada | 0 |

La báscula responde **una vez**, en cuanto el peso está quieto (y por encima del mínimo), o
cuando se acaba la espera:

```json
{"tipo":"captura","id":"prod-4821","ok":true,"g":152.3,"bruto":152.3,"tara":0.0,"estable":true,"estado":"ok","div":0.1,"cap":1000}
```

```json
{"tipo":"captura","id":"prod-4821","ok":false,"motivo":"inestable","g":150.9, "...":"..."}
```

| `motivo` | Qué pasó |
|---|---|
| `inestable` | Se acabó la espera y el peso seguía moviéndose |
| `sin_peso` | Se acabó la espera y nunca hubo más de `minimo_g` en el plato |
| `sin_celda` · `sin_calibrar` · `sobrecarga` | La báscula no puede pesar (responde de inmediato) |
| `reemplazada` | Llegó otra `capturar` por la misma conexión antes de que esta terminara |

**Nunca entrega un peso que se está moviendo:** si `ok` es `true`, el peso estaba asentado.
Solo hay una captura pendiente por conexión.

### `tara` y `cero`

```json
{"tipo":"respuesta","cmd":"tara","id":7,"ok":true}
{"tipo":"respuesta","cmd":"tara","id":7,"ok":false,"motivo":"inestable"}
```

Igual que con las teclas, solo se toman con el peso quieto. Si responde `inestable`, repite la
orden en un momento.

### Errores

```json
{"tipo":"error","motivo":"json_invalido"}
{"tipo":"error","id":"x","motivo":"cmd_desconocido"}
```

## Guardar el peso de un producto (el caso típico)

1. El usuario abre en el ERP la ficha del producto y pulsa "Tomar peso".
2. El ERP manda `{"cmd":"capturar","id":"<clave del producto>","espera_ms":10000,"minimo_g":1}`.
3. El usuario pone el producto en la báscula.
4. Llega `{"tipo":"captura","id":"<clave del producto>","ok":true,"g":152.3,...}`.
5. El ERP guarda `g` (gramos) en su base de datos. Si `ok` es `false`, muestra el `motivo` y no
   guarda nada.

Con recipiente: pon el recipiente vacío, manda `{"cmd":"tara"}`, espera su `ok`, y después
captura: `g` ya viene sin el recipiente.

Para pesar muchos productos seguidos sin tocar el ERP, usa el mensaje `estable`: cada vez que
llegue uno con `g > 0`, ese es el peso del siguiente producto.

## Ejemplos

### C# (.NET, sin paquetes extra)

```csharp
using System.Net.WebSockets;
using System.Text;
using System.Text.Json;

// Devuelve los gramos, o null si no se pudo (y por qué en 'motivo').
static async Task<(double? gramos, string motivo)> CapturarPesoAsync(string ipBascula, string clave, CancellationToken ct)
{
    using var ws = new ClientWebSocket();
    await ws.ConnectAsync(new Uri($"ws://{ipBascula}:81/"), ct);

    var orden = JsonSerializer.Serialize(new { cmd = "capturar", id = clave, espera_ms = 10000, minimo_g = 1 });
    await ws.SendAsync(new ArraySegment<byte>(Encoding.UTF8.GetBytes(orden)), WebSocketMessageType.Text, true, ct);

    var buf = new byte[1024];
    while (ws.State == WebSocketState.Open)
    {
        var r = await ws.ReceiveAsync(new ArraySegment<byte>(buf), ct);
        if (r.MessageType == WebSocketMessageType.Close) break;

        using var j = JsonDocument.Parse(buf.AsMemory(0, r.Count));
        var m = j.RootElement;
        if (m.GetProperty("tipo").GetString() != "captura") continue;      // "hola", "peso"...

        bool ok = m.GetProperty("ok").GetBoolean();
        var resultado = ok ? (m.GetProperty("g").GetDouble(), "")
                           : ((double?)null, m.GetProperty("motivo").GetString()!);
        await ws.CloseAsync(WebSocketCloseStatus.NormalClosure, "", ct);
        return resultado;
    }
    return (null, "desconectada");
}
```

Para tener el peso en vivo en una ventana, deja la conexión abierta con un ciclo de
`ReceiveAsync` que nunca se detenga (ver las reglas de abajo) y vuelve a conectar si se corta.

### Python (`pip install websockets`)

```python
import asyncio, json, websockets

async def capturar(ip, clave):
    async with websockets.connect(f"ws://{ip}:81/") as ws:
        await ws.send(json.dumps({"cmd": "capturar", "id": clave, "espera_ms": 10000, "minimo_g": 1}))
        async for texto in ws:
            m = json.loads(texto)
            if m["tipo"] == "captura":
                return m["g"] if m["ok"] else None

print(asyncio.run(capturar("192.168.1.50", "prod-4821")))
```

### JavaScript (navegador o Node.js 22)

```js
function conectar(ip, alCambiar) {
  const ws = new WebSocket(`ws://${ip}:81/`);
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.tipo === 'peso') alCambiar(m);          // m.g, m.estable, m.estado
    if (m.tipo === 'captura') console.log(m.ok ? `Guardar ${m.g} g de ${m.id}` : `No se pudo: ${m.motivo}`);
  };
  ws.onclose = () => setTimeout(() => conectar(ip, alCambiar), 2000);   // reconecta siempre
  return ws;
}
const ws = conectar('192.168.1.50', m => document.title = m.g + ' g');
// ws.send(JSON.stringify({cmd: 'capturar', id: 'prod-4821', minimo_g: 1}));
```

## Reglas para que la conexión sea estable

1. **Reconecta siempre.** Si la conexión se cierra por lo que sea (se apagó la báscula, se cayó
   el WiFi, se actualizó el firmware), espera 2 segundos y vuelve a conectar. La báscula no
   guarda nada de la conexión anterior: una captura que estaba pendiente hay que pedirla otra
   vez.
2. **Nunca dejes de leer.** La báscula no espera a un cliente lento: si el ERP deja de leer y se
   le acumulan mensajes, lo desconecta para seguir pesando. Lee en un ciclo o hilo aparte.
3. **Contesta los ping.** La báscula manda un *ping* de WebSocket cada 20 segundos y desconecta
   al que pase 65 segundos sin contestar nada. Todas las librerías normales contestan solas
   mientras haya una lectura en curso (regla 2); no hay que programar nada.
4. **Detecta el silencio.** Con el peso en vivo encendido llega al menos un mensaje por segundo.
   Si pasan 3 segundos sin ninguno, da la conexión por caída y reconecta.
5. **Un mensaje, una orden.** Mensajes de texto completos, de hasta 240 bytes. La báscula cierra
   la conexión si recibe binario (código 1003), mensajes fragmentados (1003), más largos (1009)
   o tramas mal formadas (1002).
6. **Guarda solo lo asentado:** el resultado de `capturar` con `ok: true`, o mensajes con
   `estable: true`.
7. Si no necesitas el peso en vivo (solo capturas), mándale `{"cmd":"flujo","activo":false}` al
   conectar: menos tráfico en la red.

Códigos con los que la báscula cierra: **1001** se apaga el WiFi, llega un firmware nuevo o se
ocupó tu lugar · **1002** trama mal formada · **1003** binario o fragmentos · **1009** mensaje
demasiado largo.

## Si el ERP es una página web con https

Un navegador **no deja** que una página servida por `https://` abra un `ws://` (lo bloquea como
"contenido mixto"), y la báscula no habla `wss://`. Tres salidas:

- Que el peso lo lea la parte del ERP que corre en la computadora o en el servidor de la misma
  red (un servicio de Windows, la aplicación de escritorio, un script), no la página.
- Un pequeño programa local en la PC del mostrador que se conecte a la báscula y le pase el peso
  a la página (por `wss://localhost` con certificado, o escribiéndolo como si fuera teclado).
- Si la página del ERP se sirve por `http://` dentro de la red local, funciona directo.

Las aplicaciones de escritorio (WPF, WinForms, Electron) y los servidores no tienen esta
restricción.

## Sin WebSocket: una sola lectura por HTTP

Para un programa que no puede usar WebSocket, la página de la báscula ya publica el peso:

```
GET http://<IP de la báscula>/peso
```

```json
{"celda":true,"cal":true,"estable":true,"sobre":false,"conTara":false,"neto":152.30,"tara":0.00,"bruto":152.30,"div":0.1,"cap":1000, "...":"..."}
```

Aquí `neto` viene **sin redondear** a la división y no hay captura: pregunta varias veces y
guarda el valor cuando `estable` sea `true`. `POST /tara` y `POST /cero` hacen lo mismo que las
órdenes de arriba.

## Probarlo

- **Sin programar:** abre `docs/herramientas/probar_websocket.html` en el navegador (doble clic),
  escribe la IP de la báscula y conecta. Muestra el peso en vivo, tiene botones para cada orden y
  la bitácora de todo lo que va y viene.
- **Revisión automática de una báscula** (no le cambia nada):
  `python docs/herramientas/prueba_erp/probar_erp.py --bascula 192.168.1.50`
- **Sin báscula** (para quien modifique el firmware): el mismo script, sin `--bascula`, compila
  `erp.cpp` en la computadora y le corre las 24 pruebas del protocolo. Ver el encabezado del
  script.

---

Desarrollado por **Tostatronic** — Ing. Jorge Alvarado · tostatronic.com
