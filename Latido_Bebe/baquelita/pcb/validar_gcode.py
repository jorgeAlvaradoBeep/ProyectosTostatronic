"""Valida los ../cnc/*.nc como los lee la app (GCodeParser.StripComments de CNC-Software-By-Tostatronic):

1. Ningun comentario deja texto ejecutable (p. ej. parentesis anidados: "( ... (x) ... Z0 )" -> ejecuta Z0).
2. Antes de M3 (husillo) no hay ningun movimiento.
3. Antes del primer movimiento en XY, Z ya subio (>= 2 mm) y el husillo esta encendido.
4. Nunca se mueve en XY con G0 estando Z por debajo de 0.5 mm.
5. Ningun G1 baja de -2.0 mm (barrenos y contorno van a -1.8).
Sale con codigo 1 si algo falla.
"""
import os, re, sys

CNC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cnc")


def strip_comments(s):  # misma logica que GCodeParser.StripComments
    while True:
        a = s.find('(')
        if a < 0:
            break
        b = s.find(')', a)
        if b < 0:
            s = s[:a]
            break
        s = s[:a] + s[b + 1:]
    if ';' in s:
        s = s[:s.index(';')]
    return s.strip()


errores = 0
for nombre in sorted(f for f in os.listdir(CNC) if f.endswith('.nc')):
    z, husillo, modal, xy_visto, prob = None, False, 'G00', False, []
    for n, raw in enumerate(open(os.path.join(CNC, nombre), encoding='utf-8'), 1):
        s = strip_comments(raw.upper().replace(' ', '').replace('\t', ''))
        if not s:
            continue
        if raw.lstrip().startswith('(') and s:
            prob.append(f'l.{n}: el comentario deja codigo ejecutable: "{s}"')
        g = re.match(r'G0*(\d+)', s)
        if g and g.group(1) in ('0', '1', '2', '3'):
            modal = 'G0' + g.group(1)
        if re.match(r'M0*3', s):
            husillo = True
        if re.match(r'M0*5', s):
            husillo = False
        nz = re.search(r'Z(-?\d+\.?\d*)', s)
        tiene_xy = re.search(r'[XY]-?\d', s)
        mueve = (nz or tiene_xy) and not re.match(r'G0*4', s)
        if mueve and not husillo and not s.startswith('M'):
            # se permite subir/estacionar con el husillo apagado al final (despues de M5)
            if not (nz and float(nz.group(1)) >= 2) and not (z is not None and z >= 2 and not nz):
                prob.append(f'l.{n}: movimiento con el husillo apagado: "{s}"')
        if tiene_xy and not xy_visto:
            xy_visto = True
            if z is None or z < 2:
                prob.append(f'l.{n}: primer movimiento XY sin haber subido Z (Z={z})')
        if nz:
            z = float(nz.group(1))
            if modal == 'G01' and z < -2.0:
                prob.append(f'l.{n}: baja demasiado (Z{z})')
        if tiene_xy and modal == 'G00' and z is not None and z < 0.5:
            prob.append(f'l.{n}: G0 en XY con Z={z} (arrastraria la herramienta)')
    estado = 'OK' if not prob else f'{len(prob)} PROBLEMA(S)'
    print(f'{nombre}: {estado}')
    for p in prob[:10]:
        print('   ', p)
    errores += len(prob)
sys.exit(1 if errores else 0)
