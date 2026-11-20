"""easyeda_js.py - genera ../easyeda/latido_inyectar.js a partir de diseno.py (mismo metodo que el Proyecto 1).

El .js se ejecuta en la pestana de EasyEDA Std con un PCB nuevo abierto (en mm y con un contorno cualquiera en la
capa BoardOutline): pegandolo en la consola (F12) o con la extension de Chrome. Lee el contorno para fijar el
origen, borra lo que haya y mete huellas, pistas, barrenos M3, serigrafia y reglas DRC.
Placa de UNA cara: pistas en BottomLayer (2), pads pasantes multicapa (11), serigrafia en TopSilk (3).
Vista desde arriba (componentes), Y de EasyEDA hacia abajo.
"""
import json, os
import diseno as D

U = 0.254                                   # 1 unidad de EasyEDA Std = 10 mil


def u(v):
    return round(v / U, 4)


def ex(x):
    return u(x - D.X0)


def ey(y):
    return u(D.Y1 - y)


PARTES = {
    'U1': ('ESP32-C3 Super Mini', '2 headers hembra 1x8 paso 2.54, filas a 15.24 mm', 'ESP32-C3'),
    'U2': ('TP4056 tipo C', 'Modulo soldado directo sobre 6 pines (medidas del BTTP4056TC)', 'TP4056'),
    'U3': ('MAX98357A', 'Header hembra 1x7 paso 2.54', 'MAX98357A'),
    'J1': ('BAT 18650', 'Bornera 2 tornillos paso 5.0', 'BAT'),
    'J2': ('GC9A01', 'Tira macho 1x7 paso 2.54', 'LCD'),
    'SW': ('Switch', 'Tira macho 1x3 sin el pin central (5.08 mm)', 'SW'),
    'R1': ('100k', 'Resistencia axial 7.62 mm', 'R1'),
    'R2': ('100k', 'Resistencia axial 7.62 mm', 'R2'),
}
CONTORNO = {'U1': 'ESP32-C3', 'U2': 'TP4056', 'U3': 'MAX98357A', 'J1': 'BAT'}


def rect(r):
    a, b, c, d = r
    return [(ex(a), ey(b)), (ex(c), ey(b)), (ex(c), ey(d)), (ex(a), ey(d)), (ex(a), ey(b))]


def recorta(r):                              # la serigrafia no sale de la placa
    return (max(r[0], D.X0 + 0.3), max(r[1], D.Y0 + 0.3), min(r[2], D.X1 - 0.3), min(r[3], D.Y1 - 0.3))


parts = []
for ref, (valor, tipo, nombre) in PARTES.items():
    pads, labels = [], []
    for p in D.pads:
        r, pin = p['id'].split('.')
        if r != ref:
            continue
        pads.append(dict(num=pin, net=p['net'] if not p['net'].startswith('ancla') else '', x=ex(p['x']), y=ey(p['y']),
                         w=u(p['d']), h=u(p['d']), hr=u(p['h'] / 2), sq=p['forma'] == 'R', smd=False, np=False))
        t = pin.replace('IO', '')
        if ref == 'U1':
            arriba = p['y'] > D.C3_YB + 1
            labels.append((t, ex(p['x']) - 1.6, ey(p['y']) + (9.5 if arriba else -5.5), 0))
        elif ref == 'J2':
            labels.append((t, ex(p['x']) + 1.7, ey(p['y']) + 4.5, 270))
        elif ref == 'U3':
            labels.append((t, ex(p['x']) + 1.7, ey(p['y']) - 5, 90))
        elif ref == 'U2':
            izq = p['x'] < 40
            labels.append((t, ex(p['x']) + (6 if izq else -17), ey(p['y']) + 1.8, 0))
        elif ref == 'J1':
            labels.append(('BAT' + t, ex(p['x']) - 7, ey(p['y']) + 12, 0))
        elif ref == 'SW':
            labels.append(('SW', ex(p['x']) + 6, ey(p['y']) + 1.8, 0))
    silk = [rect(recorta(D.MODULOS[CONTORNO[ref]]))] if ref in CONTORNO else []
    if ref in ('R1', 'R2'):
        y = D.R1_Y if ref == 'R1' else D.R2_Y
        silk = [rect((D.R_XI + 1.6, y - 1.1, D.R_XN - 1.6, y + 1.1))]
        labels.append((ref + ' 100k', ex(D.R_XI + 2.0), ey(y) + 1.5, 0))
    if ref in CONTORNO and ref != 'J1':
        a, b, c, d = D.MODULOS[CONTORNO[ref]]
        labels.append((nombre, ex((a + c) / 2) - 16, ey((b + d) / 2) + (10 if ref == 'U3' else 2), 0))
    parts.append(dict(ref=ref, value=valor, tipo=tipo, pads=pads, silk=silk, labels=labels))
for k, (x, y) in enumerate(D.M3, 1):
    parts.append(dict(ref=f'H{k}', value='M3', tipo='Barreno M3 3.2 mm', silk=[], labels=[],
                      pads=[dict(num='1', net='', x=ex(x), y=ey(y), w=u(3.2), h=u(3.2), hr=u(1.6), sq=False, smd=False, np=True)]))

data = dict(W=u(D.X1 - D.X0), H=u(D.Y1 - D.Y0), parts=parts,
            tracks=[dict(net=t['net'], layer='2', w=u(t['w']), pts=[(ex(x), ey(y)) for x, y in t['pts']]) for t in D.tracks])

JS = r'''// latido_inyectar.js - Latido baquelita v1, una cara (generado por pcb/easyeda_js.py)
// Uso: abre en EasyEDA Std un PCB nuevo con un contorno en la capa BoardOutline y pega esto en la consola (F12).
(async () => {
const D = __DATA__;
const ex = (n, a) => new Promise(r => easyeda.extension.exec(api => r(api(n, a))));
const s = await ex('getSource', { type: 'json' });
const outline = Object.values(s.TRACK || {}).find(t => t.layerid == '10');
if (!outline) { console.error('No hay contorno (layer 10). Crea el PCB con un contorno primero.'); return 'sin contorno'; }
const OX = Math.min(...outline.pointArr.map(p => +p.x)), OY = Math.min(...outline.pointArr.map(p => +p.y));
const X = x => OX + x, Y = y => OY + y;
let n = 1000; const gid = () => 'gge' + (n++);
s.FOOTPRINT = {}; s.VIA = {}; s.TEXT = {}; s.HOLE = {}; s.PAD = {};
for (const k of Object.keys(s.TRACK)) if (s.TRACK[k].layerid != '10') delete s.TRACK[k];
for (const k of Object.keys(s.TRACK)) if (s.TRACK[k] !== outline) delete s.TRACK[k];
outline.pointArr = [{x:X(0),y:Y(0)},{x:X(D.W),y:Y(0)},{x:X(D.W),y:Y(D.H)},{x:X(0),y:Y(D.H)},{x:X(0),y:Y(0)}];
for (const p of D.parts) {
  const fid = gid(); const pads = {}; const texts = {}; const order = [];
  for (const q of p.pads) {
    const id = gid(); order.push(id);
    const pad = { gId: id, shape: q.sq ? 'RECT' : 'ELLIPSE', x: X(q.x), y: Y(q.y), width: q.w, height: q.h,
      layerid: '11', net: q.net, number: q.num, holeR: q.hr, rotation: 0, plated: q.np ? 'N' : 'Y', pointArr: [] };
    pad.holeCenter = { x: X(q.x), y: Y(q.y) };
    if (q.sq) { const a = q.w / 2, b = q.h / 2; pad.pointArr = [{x:X(q.x)-a,y:Y(q.y)-b},{x:X(q.x)+a,y:Y(q.y)-b},{x:X(q.x)+a,y:Y(q.y)+b},{x:X(q.x)-a,y:Y(q.y)+b}]; }
    pads[id] = pad;
  }
  const x0 = p.pads[0].x, y0 = p.pads[0].y;
  for (const [type, text] of [['P', p.ref], ['N', p.value]]) {
    const id = gid(); order.push(id);
    texts[id] = { gId: id, type, layerid: '3', text, x: X(x0), y: Y(y0) - 8, fontSize: 5, strokeWidth: 0.6, rotation: 0, display: 'none', pathStr: '' };
  }
  s.FOOTPRINT[fid] = { head: { x: X(x0), y: Y(y0), c_para: 'package`' + p.tipo + '`pre`' + p.ref + '`name`' + p.value + '`', rotation: '0', gId: fid,
    layerid: '1', importFlag: 0, utime: Date.now() }, itemOrder: order, TRACK: {}, TEXT: texts, PAD: pads };
  for (const pl of p.silk) { const id = gid(); s.TRACK[id] = { gId: id, layerid: '3', net: '', strokeWidth: 0.6, pointArr: pl.map(([x, y]) => ({ x: X(x), y: Y(y) })) }; }
  for (const [t, x, y, g] of p.labels) { if (!t) continue; const id = gid(); s.TEXT[id] = { gId: id, type: 'L', layerid: '3', text: t, x: X(x), y: Y(y), fontSize: 3.2, strokeWidth: 0.5, rotation: g || 0, pathStr: '' }; }
}
for (const t of D.tracks) { const id = gid(); s.TRACK[id] = { gId: id, layerid: t.layer, net: t.net, strokeWidth: t.w, pointArr: t.pts.map(([x, y]) => ({ x: X(x), y: Y(y) })) }; }
{ const id = gid(); s.TEXT[id] = { gId: id, type: 'L', layerid: '3', text: 'LATIDO v1', x: X(4), y: Y(22), fontSize: 4, strokeWidth: 0.6, rotation: 0, pathStr: '' }; }
// DRC: pista 0.8 mm, separacion 0.5 mm
s.DRCRULE = s.DRCRULE || {}; s.DRCRULE.Default = Object.assign(s.DRCRULE.Default || {}, { trackWidth: 3.1496, clearance: 1.9685 });
await ex('applySource', { source: s, createNew: false });
const s2 = await ex('getSource', { type: 'json' });
const r = 'Huellas: ' + Object.keys(s2.FOOTPRINT).length + '  Pistas: ' + Object.keys(s2.TRACK).length + '  Textos: ' + Object.keys(s2.TEXT || {}).length;
console.log(r); window.__latido = r; return r;
})();
'''.replace('__DATA__', json.dumps(data))
sal = os.path.join(D.AQUI, '..', 'easyeda')
os.makedirs(sal, exist_ok=True)
open(os.path.join(sal, 'latido_inyectar.js'), 'w', encoding='utf-8', newline='\n').write(JS)
print('easyeda/latido_inyectar.js:', len(JS), 'bytes;', len(parts), 'huellas,', len(data['tracks']), 'pistas')
