#!/usr/bin/env python3
# ============================================================
#  Prueba el WebSocket para ERP de la bascula
#  Desarrollado por Tostatronic - Ing. Jorge Alvarado
# ============================================================
#  Dos formas de usarlo:
#
#  1) En la computadora, SIN bascula (lo normal al cambiar erp.cpp):
#         python probar_erp.py --zig <ruta de zig o de un c++> [--lento]
#     Compila el erp.cpp del firmware con servidor_prueba.cpp, lo arranca
#     y le conecta clientes: saludo, peso en vivo, capturas, tara, cero,
#     errores de protocolo, clientes que se cuelgan... --lento agrega las
#     pruebas del ping (tardan 75 s).
#
#  2) Contra una bascula de verdad, en la red:
#         python probar_erp.py --bascula 192.168.1.50
#     Corre las pruebas que no necesitan mover el peso. No cambia nada
#     en la bascula (no manda tara ni cero).
#
#  No usa ninguna libreria de WebSocket: habla el protocolo a mano para
#  poder mandar tambien tramas mal hechas. Si hay Node.js 22 o mas nuevo,
#  al final conecta ademas su cliente WebSocket (uno "de verdad").
# ============================================================

import argparse, base64, hashlib, json, os, shutil, socket, struct, subprocess, sys, tempfile, threading, time

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
AQUI = os.path.dirname(os.path.abspath(__file__))
SKETCH = os.path.normpath(os.path.join(AQUI, "..", "..", "..", "Bascula_Multiusos"))


class Cerrado(Exception):
    pass


class WS:
    """Cliente WebSocket minimo, a mano."""

    def __init__(self, host, puerto):
        self.s = socket.create_connection((host, puerto), timeout=5)
        self.buf = b""
        self.pings = 0
        self.contestar_ping = True

    def _hasta(self, marca, espera=5):
        fin = time.time() + espera
        while marca not in self.buf:
            self.s.settimeout(max(0.01, fin - time.time()))
            try:
                d = self.s.recv(4096)
            except socket.timeout:
                raise TimeoutError("sin respuesta al saludo")
            if not d:
                raise Cerrado()
            self.buf += d
        i = self.buf.index(marca) + len(marca)
        cabeza, self.buf = self.buf[:i], self.buf[i:]
        return cabeza

    def saludar(self, extra="", nombres=("Upgrade", "Connection", "Sec-WebSocket-Key"), upgrade="websocket"):
        clave = base64.b64encode(os.urandom(16)).decode()
        pedido = (f"GET / HTTP/1.1\r\nHost: bascula\r\n{nombres[0]}: {upgrade}\r\n{nombres[1]}: Upgrade\r\n"
                  f"{nombres[2]}: {clave}\r\nSec-WebSocket-Version: 13\r\n{extra}\r\n")
        self.s.sendall(pedido.encode())
        cabeza = self._hasta(b"\r\n\r\n")
        assert cabeza.startswith(b"HTTP/1.1 101"), cabeza[:60]
        esperado = base64.b64encode(hashlib.sha1((clave + GUID).encode()).digest())
        assert b"Sec-WebSocket-Accept: " + esperado + b"\r\n" in cabeza, "Sec-WebSocket-Accept incorrecto"
        return self

    def enviar(self, contenido, opcode=1, fin=True, mascara=True, de_a=None):
        if isinstance(contenido, str):
            contenido = contenido.encode()
        b0 = (0x80 if fin else 0) | opcode
        n = len(contenido)
        if n < 126:
            cab = struct.pack("!BB", b0, (0x80 if mascara else 0) | n)
        else:
            cab = struct.pack("!BBH", b0, (0x80 if mascara else 0) | 126, n)
        if mascara:
            m = os.urandom(4)
            cab += m
            contenido = bytes(c ^ m[i & 3] for i, c in enumerate(contenido))
        datos = cab + contenido
        if de_a:
            for i in range(0, len(datos), de_a):
                self.s.sendall(datos[i:i + de_a])
                time.sleep(0.004)
        else:
            self.s.sendall(datos)

    def orden(self, **campos):
        self.enviar(json.dumps(campos))

    def trama(self, espera=3):
        """(opcode, contenido), o None si no llego nada en 'espera' segundos."""
        fin = time.time() + espera
        while True:
            if len(self.buf) >= 2:
                n, cab = self.buf[1] & 0x7F, 2
                assert not (self.buf[1] & 0x80), "el servidor no debe enmascarar"
                if n == 126 and len(self.buf) >= 4:
                    n, cab = struct.unpack("!H", self.buf[2:4])[0], 4
                if n < 126 or cab == 4:
                    if len(self.buf) >= cab + n:
                        opcode = self.buf[0] & 0x0F
                        assert self.buf[0] & 0x80, "trama del servidor sin FIN"
                        contenido, self.buf = self.buf[cab:cab + n], self.buf[cab + n:]
                        return opcode, contenido
            resto = fin - time.time()
            if resto <= 0:
                return None
            self.s.settimeout(resto)
            try:
                d = self.s.recv(4096)
            except socket.timeout:
                return None
            except OSError:
                raise Cerrado()
            if not d:
                raise Cerrado()
            self.buf += d

    def mensaje(self, espera=3):
        """El siguiente mensaje JSON; contesta los ping como un cliente normal."""
        fin = time.time() + espera
        while True:
            t = self.trama(max(0, fin - time.time()))
            if t is None:
                return None
            if t[0] == 9:
                self.pings += 1
                if self.contestar_ping:
                    self.enviar(t[1], opcode=10)
                continue
            if t[0] == 1:
                return json.loads(t[1].decode("utf-8"))
            if t[0] == 8:
                raise Cerrado(struct.unpack("!H", t[1][:2])[0] if len(t[1]) >= 2 else 0)

    def esperar(self, condicion, espera=3):
        """El primer mensaje que cumple; los demas se descartan."""
        fin = time.time() + espera
        while True:
            m = self.mensaje(max(0, fin - time.time()))
            if m is None:
                return None
            if condicion(m):
                return m

    def tipo(self, tipo, espera=3, **campos):
        return self.esperar(lambda m: m.get("tipo") == tipo and all(m.get(k) == v for k, v in campos.items()), espera)

    def cierre(self, espera=3):
        """Codigo con el que el servidor cierra (y verifica que despues corta)."""
        fin = time.time() + espera
        codigo = None
        try:
            while time.time() < fin:
                t = self.trama(max(0.01, fin - time.time()))
                if t is None:
                    break
                if t[0] == 8:
                    codigo = struct.unpack("!H", t[1][:2])[0] if len(t[1]) >= 2 else 0
        except Cerrado:
            return codigo if codigo is not None else -1    # -1: corto sin trama de cierre
        return None                                        # None: no cerro

    def cerrar(self):
        try:
            self.s.close()
        except OSError:
            pass


class Control:
    def __init__(self, puerto):
        self.s = socket.create_connection(("127.0.0.1", puerto), timeout=5)
        self.f = self.s.makefile("rw", newline="\n")

    def __call__(self, linea):
        self.f.write(linea + "\n")
        self.f.flush()
        return self.f.readline().strip()


# ------------------ las pruebas ------------------

class Pruebas:
    def __init__(self, host, puerto, control):
        self.host, self.puerto, self.c = host, puerto, control
        self.bien = self.mal = 0

    def nuevo(self, **kw):
        ws = WS(self.host, self.puerto).saludar(**kw)
        return ws

    def listo(self):
        """Cliente ya saludado y con el 'hola' y el primer 'peso' leidos."""
        ws = self.nuevo()
        assert ws.tipo("hola") and ws.tipo("peso")
        return ws

    def correr(self, nombre, funcion):
        try:
            funcion()
            self.bien += 1
            print(f"  ok     {nombre}")
        except Exception as e:      # noqa: una prueba que truena es una prueba que falla
            self.mal += 1
            print(f"  FALLA  {nombre}: {type(e).__name__} {e}")

    # ---- las que sirven tambien con una bascula de verdad ----

    def saludo(self):
        ws = self.nuevo()
        h = ws.mensaje()
        assert h["tipo"] == "hola" and h["dispositivo"] == "bascula" and h["protocolo"] == 1, h
        assert h["id"].startswith("bascula-") and h["version"] and h["div"] > 0 and h["cap"] > 0, h
        if self.c:
            assert h["id"] == "bascula-A1B2C3" and h["div"] == 0.1 and h["cap"] == 1000, h
        p = ws.mensaje()
        assert p["tipo"] == "peso" and {"g", "bruto", "tara", "estable", "estado", "div", "cap"} <= set(p), p
        ws.cerrar()

    def saludo_de_navegador(self):
        # Cabeceras largas (cookies, user-agent), nombres en minusculas y "WebSocket" con mayusculas.
        extra = "Cookie: " + "x" * 1500 + "\r\nUser-Agent: " + "y" * 400 + "\r\nOrigin: http://erp.local\r\n"
        ws = self.nuevo(extra=extra, nombres=("upgrade", "connection", "sec-websocket-key"), upgrade="WebSocket")
        assert ws.tipo("hola")
        ws.cerrar()

    def http_normal(self):
        s = socket.create_connection((self.host, self.puerto), timeout=5)
        s.sendall(b"GET / HTTP/1.1\r\nHost: bascula\r\n\r\n")
        d = b""
        while True:
            x = s.recv(4096)
            if not x:
                break
            d += x
        assert d.startswith(b"HTTP/1.1 426"), d[:60]
        cuerpo = d.split(b"\r\n\r\n", 1)[1]
        assert f"Content-Length: {len(cuerpo)}".encode() in d, "Content-Length no coincide con el cuerpo"

    def saludo_enorme(self):
        s = socket.create_connection((self.host, self.puerto), timeout=5)
        try:
            s.sendall(b"GET / HTTP/1.1\r\n" + b"X: " + b"z" * 6000 + b"\r\n")
            assert s.recv(100) == b"", "debio cortar"
        except (ConnectionError, OSError):
            pass    # corto de golpe: tambien vale

    def saludo_lento(self):
        s = socket.create_connection((self.host, self.puerto), timeout=10)
        t0 = time.time()
        try:
            assert s.recv(100) == b""
        except ConnectionError:
            pass
        assert 4 < time.time() - t0 < 8, f"corto a los {time.time() - t0:.1f} s"

    def leer_con_id(self):
        ws = self.listo()
        ws.orden(cmd="leer", id="abc-1")
        m = ws.tipo("lectura")
        assert m["id"] == "abc-1" and "g" in m, m
        ws.orden(cmd="leer", id=4821)
        m = ws.tipo("lectura")
        assert m["id"] == 4821, m
        ws.orden(cmd="leer")
        m = ws.tipo("lectura")
        assert "id" not in m, m
        ws.orden(cmd="leer", id='com"illas\\')
        m = ws.tipo("lectura")
        assert m["id"] == 'com"illas\\', m
        ws.cerrar()

    def info_y_ping(self):
        ws = self.listo()
        ws.orden(cmd="info")
        assert ws.tipo("hola")
        ws.orden(cmd="ping", id=7)
        assert ws.tipo("pong")["id"] == 7
        ws.enviar(b"hola?", opcode=9)                 # ping del protocolo
        fin = time.time() + 3
        while time.time() < fin:
            t = ws.trama(1)
            if t and t[0] == 10:
                assert t[1] == b"hola?"
                break
        else:
            raise AssertionError("sin pong")
        ws.cerrar()

    def errores_de_orden(self):
        ws = self.listo()
        ws.enviar("esto no es json")
        assert ws.tipo("error")["motivo"] == "json_invalido"
        ws.enviar("[1,2,3]")
        assert ws.tipo("error")["motivo"] == "json_invalido"
        ws.orden(cmd="bailar", id="x")
        m = ws.tipo("error")
        assert m["motivo"] == "cmd_desconocido" and m["id"] == "x", m
        ws.orden(cmd="leer")                          # y sigue viva
        assert ws.tipo("lectura")
        ws.cerrar()

    def tramas_partidas_y_pegadas(self):
        ws = self.listo()
        ws.enviar(json.dumps({"cmd": "leer", "id": "lenta"}), de_a=1)      # byte por byte
        assert ws.tipo("lectura", id="lenta")
        # dos ordenes en un solo envio
        m1, m2 = json.dumps({"cmd": "leer", "id": 1}).encode(), json.dumps({"cmd": "ping", "id": 2}).encode()
        def cruda(c):
            k = os.urandom(4)
            return struct.pack("!BB", 0x81, 0x80 | len(c)) + k + bytes(x ^ k[i & 3] for i, x in enumerate(c))
        ws.s.sendall(cruda(m1) + cruda(m2))
        assert ws.tipo("lectura", id=1) and ws.tipo("pong", id=2)
        # una orden de mas de 125 bytes usa el largo extendido
        ws.orden(cmd="leer", id="largo", relleno="r" * 150)
        assert ws.tipo("lectura", id="largo")
        ws.cerrar()

    def violaciones(self):
        casos = [
            ("mensaje de 300 bytes", lambda w: w.enviar("x" * 300), 1009),
            ("trama sin mascara", lambda w: w.enviar('{"cmd":"leer"}', mascara=False), 1002),
            ("binario", lambda w: w.enviar(b"\x01\x02", opcode=2), 1003),
            ("fragmentado", lambda w: w.enviar('{"cmd":', fin=False), 1003),
            ("opcode reservado", lambda w: w.enviar(b"", opcode=3), 1002),
            ("largo de 64 bits", lambda w: w.s.sendall(bytes([0x81, 0xFF]) + bytes(12)), 1009),
        ]
        for nombre, accion, esperado in casos:
            ws = self.listo()
            accion(ws)
            codigo = ws.cierre()
            assert codigo == esperado, f"{nombre}: cerro con {codigo}, esperaba {esperado}"
            ws.cerrar()

    def cierre_ordenado(self):
        ws = self.listo()
        ws.enviar(struct.pack("!H", 1000), opcode=8)
        assert ws.cierre() == 1000
        ws.cerrar()

    def captura_tal_cual(self):
        # Con lo que haya en el plato: debe contestar SIEMPRE, con ok true o con un motivo.
        ws = self.listo()
        ws.orden(cmd="capturar", id="real", espera_ms=1500)
        m = ws.tipo("captura", espera=4)
        assert m and m["id"] == "real" and (m["ok"] or m["motivo"] in ("inestable", "sin_celda", "sin_calibrar", "sobrecarga")), m
        ws.cerrar()

    def nodo(self):
        if not shutil.which("node"):
            print("         (sin Node.js: se omite)")
            return
        guion = """
const ws = new WebSocket(process.argv[1]);
const fin = setTimeout(() => { console.log('TIEMPO'); process.exit(1); }, 6000);
ws.onmessage = m => {
  const j = JSON.parse(m.data);
  if (j.tipo === 'hola') ws.send(JSON.stringify({cmd: 'capturar', id: 'node', espera_ms: 1000}));
  if (j.tipo === 'captura') { console.log(JSON.stringify(j)); clearTimeout(fin); ws.close(1000); }
};
ws.onclose = e => process.exit(e.code === 1000 ? 0 : 3);
ws.onerror = () => { console.log('ERROR'); process.exit(2); };
"""
        r = subprocess.run(["node", "-e", guion, f"ws://{self.host}:{self.puerto}/"], capture_output=True, text=True, timeout=15)
        assert r.returncode == 0, f"node salio con {r.returncode}: {r.stdout} {r.stderr[:200]}"
        assert json.loads(r.stdout.strip().splitlines()[-1])["id"] == "node"

    # ---- las que mueven el peso (solo con el servidor de prueba) ----

    def peso_en_vivo(self):
        c = self.c
        c("peso 0 1")
        ws = self.listo()
        c("peso 152.3 0")
        m = ws.esperar(lambda m: m["tipo"] == "peso" and m["g"] == 152.3)
        assert m and m["estable"] is False and m["estado"] == "ok" and m["bruto"] == 152.3 and m["tara"] == 0, m
        c("peso 152.3 1")
        m = ws.tipo("estable")
        assert m and m["g"] == 152.3 and m["estable"] is True, m
        # Sin cambios: un latido por segundo, no una rafaga.
        n, fin = 0, time.time() + 2.6
        while time.time() < fin:
            if ws.mensaje(max(0, fin - time.time())):
                n += 1
        assert 1 <= n <= 4, f"{n} mensajes en 2.6 s sin cambios"
        ws.cerrar()

    def estados(self):
        c = self.c
        c("peso 80 1")
        ws = self.listo()
        for orden, estado in (("cal 0", "sin_calibrar"), ("cal 1", "ok"), ("sobre 1", "sobrecarga"), ("sobre 0", "ok"),
                              ("celda 0", "sin_celda"), ("celda 1", "ok")):
            c(orden)
            m = ws.esperar(lambda m: m["tipo"] == "peso" and m["estado"] == estado)
            assert m, f"nunca llego estado {estado}"
            if estado != "ok":
                assert m["estable"] is False, m
            if estado == "sin_calibrar":
                assert m["g"] == 0, m
        c("cal 0")
        ws.orden(cmd="capturar", id=1)
        m = ws.tipo("captura")
        assert m["ok"] is False and m["motivo"] == "sin_calibrar", m
        ws.orden(cmd="tara", id=2)
        m = ws.tipo("respuesta")
        assert m["ok"] is False and m["motivo"] == "sin_calibrar" and m["cmd"] == "tara", m
        c("cal 1")
        ws.cerrar()

    def capturas(self):
        c = self.c
        c("peso 250.4 1")
        ws = self.listo()
        ws.orden(cmd="capturar", id="ya")
        m = ws.tipo("captura")
        assert m["ok"] is True and m["g"] == 250.4 and m["id"] == "ya" and m["estable"] is True, m

        # Moviendose: espera, y entrega cuando se asienta.
        c("peso 55.5 0")
        ws.orden(cmd="capturar", id="espera", espera_ms=4000)
        assert ws.tipo("captura", espera=0.7) is None, "entrego un peso que se estaba moviendo"
        c("peso 61.2 1")
        m = ws.tipo("captura")
        assert m["ok"] is True and m["g"] == 61.2 and m["id"] == "espera", m

        # Nunca se asienta: avisa al acabarse la espera.
        c("peso 10 0")
        t0 = time.time()
        ws.orden(cmd="capturar", id="nunca", espera_ms=600)
        m = ws.tipo("captura")
        assert m["ok"] is False and m["motivo"] == "inestable" and 0.5 < time.time() - t0 < 1.6, (m, time.time() - t0)

        # Plato vacio con minimo_g: no captura un cero.
        c("peso 0 1")
        ws.orden(cmd="capturar", id="vacio", espera_ms=500, minimo_g=5)
        m = ws.tipo("captura")
        assert m["ok"] is False and m["motivo"] == "sin_peso", m
        ws.orden(cmd="capturar", id="vacio2", espera_ms=3000, minimo_g=5)
        time.sleep(0.4)
        c("peso 12 1")
        m = ws.tipo("captura")
        assert m["ok"] is True and m["g"] == 12 and m["id"] == "vacio2", m

        # Una nueva reemplaza a la que estaba esperando.
        c("peso 10 0")
        ws.orden(cmd="capturar", id=1, espera_ms=5000)
        ws.orden(cmd="capturar", id=2, espera_ms=400)
        m = ws.tipo("captura")
        assert m["id"] == 1 and m["motivo"] == "reemplazada", m
        m = ws.tipo("captura")
        assert m["id"] == 2 and m["motivo"] == "inestable", m
        ws.cerrar()

    def tara_y_cero(self):
        c = self.c
        c("peso 120 1")
        ws = self.listo()
        ws.orden(cmd="tara", id="t")
        m = ws.tipo("respuesta")
        assert m == {"tipo": "respuesta", "cmd": "tara", "id": "t", "ok": True}, m
        ws.orden(cmd="leer")
        m = ws.tipo("lectura")
        assert m["g"] == 0 and m["tara"] == 120 and m["bruto"] == 120, m
        c("peso 150 1")
        m = ws.esperar(lambda m: m["tipo"] == "peso" and m["g"] == 30)
        assert m and m["bruto"] == 150, m
        c("peso 150 0")
        ws.orden(cmd="cero")
        m = ws.tipo("respuesta")
        assert m["ok"] is False and m["motivo"] == "inestable" and m["cmd"] == "cero", m
        c("peso 150 1")
        ws.orden(cmd="cero")
        assert ws.tipo("respuesta")["ok"] is True
        ws.orden(cmd="leer")
        m = ws.tipo("lectura")
        assert m["g"] == 0 and m["tara"] == 0 and m["bruto"] == 0, m
        ws.cerrar()

    def flujo(self):
        c = self.c
        c("peso 5 1")
        ws = self.listo()
        ws.orden(cmd="flujo", activo=False)
        assert ws.tipo("respuesta", cmd="flujo")["ok"] is True
        c("peso 70 0")
        assert ws.tipo("peso", espera=1.6) is None, "siguio mandando el peso con el flujo apagado"
        c("peso 70 1")
        assert ws.tipo("estable", espera=1.5)["g"] == 70          # el aviso de "se asento" si llega
        ws.orden(cmd="flujo", activo=True)
        assert ws.tipo("peso", espera=1.6)
        ws.cerrar()

    def piezas(self):
        c = self.c
        c("peso 100 1")
        c('piezas 1 2.5 Tornillo "M3"')
        ws = self.listo()
        ws.orden(cmd="leer")
        m = ws.tipo("lectura")
        assert m["piezas"] == 40 and m["unitario"] == 2.5 and m["pieza"] == 'Tornillo "M3"' and m["conteoConfiable"] is True, m
        c("piezas no")
        ws.orden(cmd="leer")
        assert "piezas" not in ws.tipo("lectura")
        ws.cerrar()

    def cupo(self):
        a = self.listo()
        time.sleep(0.3)
        b = self.listo()
        d = self.listo()
        for w in (b, d):                      # 'a' queda como la mas callada
            w.orden(cmd="ping")
            assert w.tipo("pong")
        assert self.c("clientes") == "3"
        e = self.listo()                      # la cuarta saca a la mas callada
        assert a.cierre() == 1001, "la conexion mas callada debio cerrarse con 1001"
        assert self.c("clientes") == "3"
        for w in (b, d, e):
            w.orden(cmd="leer")
            assert w.tipo("lectura")
            w.cerrar()
        time.sleep(0.3)
        assert self.c("clientes") == "0"

    def cliente_colgado(self):
        # Uno que deja de leer no detiene a los demas (ni a la bascula).
        colgado = self.nuevo()
        ws = self.listo()
        self.c("peso 1 1")
        t0 = time.time()
        for i in range(15):
            self.c(f"peso {i + 2} 1")
            ws.orden(cmd="leer", id=i)
            assert ws.tipo("lectura", id=i, espera=1.5), "se atoro con un cliente colgado"
        assert time.time() - t0 < 6
        colgado.cerrar()
        ws.cerrar()

    def soltar_y_reiniciar(self):
        ws = self.listo()
        assert self.c("soltar") == "ok"       # lo que pasa al empezar a recibir un firmware
        assert ws.cierre() == 1001
        ws = self.listo()                     # sigue aceptando
        assert self.c("detener") == "ok"      # WiFi apagado
        assert ws.cierre() == 1001
        try:
            WS(self.host, self.puerto)
            raise AssertionError("acepto una conexion con el servidor detenido")
        except OSError:
            pass
        assert self.c("arrancar") == "ok"
        self.listo().cerrar()

    def sin_fugas(self):
        # Cien conexiones seguidas, bien y mal cerradas: al final no queda ninguna ocupando lugar.
        for i in range(100):
            ws = WS(self.host, self.puerto)
            if i % 3 == 0:
                ws.cerrar()                   # ni saluda
                continue
            ws.saludar()
            if i % 3 == 1:
                ws.enviar(struct.pack("!H", 1000), opcode=8)
            ws.cerrar()
        time.sleep(0.5)
        assert self.c("clientes") == "0"
        self.listo().cerrar()

    def ping_y_corte(self):
        # Lento: un cliente que contesta el ping sigue; uno que no, se suelta a los 65 s.
        vivo, mudo = self.listo(), self.listo()
        mudo.contestar_ping = False
        resultado = {}

        def seguir(ws, nombre):
            t0 = time.time()
            try:
                while time.time() - t0 < 76:
                    ws.mensaje(1)
                resultado[nombre] = None
            except Cerrado:
                resultado[nombre] = time.time() - t0

        hilos = [threading.Thread(target=seguir, args=(w, n)) for w, n in ((vivo, "vivo"), (mudo, "mudo"))]
        [h.start() for h in hilos]
        [h.join() for h in hilos]
        assert vivo.pings >= 3 and resultado["vivo"] is None, f"el que contesta: {vivo.pings} pings, cerrado a {resultado['vivo']}"
        assert resultado["mudo"] and 60 < resultado["mudo"] < 72, f"el mudo se cerro a {resultado['mudo']}"
        vivo.cerrar()


def compilar(zig, arduinojson):
    salida = os.path.join(tempfile.gettempdir(), "prueba_erp_servidor.exe")
    orden = [zig] + (["c++"] if os.path.basename(zig).lower().startswith("zig") else []) + [
        "-std=c++17", "-O1", "-w", "-DCONFIG_IDF_TARGET_ESP32C6",
        "-I" + os.path.join(AQUI, "falsos"), "-I" + SKETCH, "-I" + arduinojson,
        os.path.join(AQUI, "servidor_prueba.cpp"), os.path.join(SKETCH, "erp.cpp"),
        "-lws2_32", "-o", salida]
    r = subprocess.run(orden, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit("No compilo el servidor de prueba.")
    return salida


def main():
    ap = argparse.ArgumentParser(description="Prueba el WebSocket para ERP de la bascula")
    ap.add_argument("--bascula", help="IP o nombre de una bascula real (puerto 81); sin esto, se prueba en la computadora")
    ap.add_argument("--puerto", type=int, default=0)
    ap.add_argument("--zig", default=os.environ.get("ZIG", "zig"), help="zig.exe (o un c++ compatible con gcc)")
    ap.add_argument("--arduinojson", default=os.environ.get("ARDUINOJSON", ""), help="carpeta src de la libreria ArduinoJson")
    ap.add_argument("--lento", action="store_true", help="agrega las pruebas del ping (75 s)")
    a = ap.parse_args()

    proceso = control = None
    if a.bascula:
        host, puerto = a.bascula, a.puerto or 81
        print(f"Probando la bascula en ws://{host}:{puerto}/")
    else:
        aj = a.arduinojson
        if not aj:
            for base in (os.path.expanduser("~/Documents/Arduino"), os.path.expanduser("~/OneDrive/Documents/Arduino"),
                         os.path.expanduser("~/OneDrive/Documentos/Arduino"), os.path.expanduser("~/Arduino")):
                if os.path.isdir(os.path.join(base, "libraries", "ArduinoJson", "src")):
                    aj = os.path.join(base, "libraries", "ArduinoJson", "src")
        if not aj:
            sys.exit("No encuentro ArduinoJson: pasa --arduinojson <carpeta src>.")
        exe = compilar(a.zig, aj)
        host, puerto = "127.0.0.1", a.puerto or 8181
        proceso = subprocess.Popen([exe, str(puerto)], stdout=subprocess.PIPE, text=True)
        assert proceso.stdout.readline().startswith("LISTO"), "el servidor de prueba no arranco"
        control = Control(puerto + 1)
        print(f"Servidor de prueba en ws://{host}:{puerto}/ (erp.cpp del firmware)")

    p = Pruebas(host, puerto, control)
    try:
        p.correr("saludo, hola y primer peso", p.saludo)
        p.correr("saludo con cabeceras de navegador", p.saludo_de_navegador)
        p.correr("http normal al puerto -> 426", p.http_normal)
        p.correr("leer, con id de texto y de numero", p.leer_con_id)
        p.correr("info, ping de la aplicacion y ping del protocolo", p.info_y_ping)
        p.correr("ordenes mal hechas", p.errores_de_orden)
        p.correr("tramas partidas, pegadas y largas", p.tramas_partidas_y_pegadas)
        p.correr("violaciones del protocolo -> cierre con su codigo", p.violaciones)
        p.correr("cierre ordenado", p.cierre_ordenado)
        p.correr("captura con lo que haya en el plato", p.captura_tal_cual)
        p.correr("cliente WebSocket de Node.js", p.nodo)
        if control:
            p.correr("peso en vivo, aviso de estable y latido", p.peso_en_vivo)
            p.correr("sin celda, sin calibrar, sobrecarga", p.estados)
            p.correr("capturas: ya, esperando, sin asentarse, minimo, reemplazo", p.capturas)
            p.correr("tara y cero", p.tara_y_cero)
            p.correr("flujo apagado y encendido", p.flujo)
            p.correr("conteo de piezas en el mensaje", p.piezas)
            p.correr("cuarta conexion saca a la mas callada", p.cupo)
            p.correr("un cliente colgado no detiene a los demas", p.cliente_colgado)
            p.correr("soltar clientes, detener y arrancar", p.soltar_y_reiniciar)
            p.correr("saludo enorme -> se corta", p.saludo_enorme)
            p.correr("saludo que nunca termina -> se corta a los 5 s", p.saludo_lento)
            p.correr("cien conexiones seguidas sin fugas", p.sin_fugas)
            if a.lento:
                p.correr("ping cada 20 s y corte a los 65 s sin respuesta", p.ping_y_corte)
    finally:
        if control:
            try:
                control("salir")
            except OSError:
                pass
        if proceso:
            try:
                proceso.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proceso.kill()

    print(f"\n{p.bien} bien, {p.mal} con falla")
    sys.exit(1 if p.mal else 0)


if __name__ == "__main__":
    main()
