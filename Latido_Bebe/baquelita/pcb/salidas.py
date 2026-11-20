"""Salidas de diseno.py: Gerber + Excellon en ../gerber, y las vistas montaje.png, cobre.png y plantilla_1a1.pdf.

Gerber como cualquier otro: mm, Y hacia arriba, origen en la esquina inferior izquierda de la placa, VISTA DESDE
ARRIBA (lado de los componentes). El CLI de la app hace el espejo al fresar la cara inferior.
  Gerber_BottomLayer.GBL        todo el cobre
  Gerber_TopLayer.GTL           solo los pads (asi la app reconoce que es una placa de una cara)
  Gerber_BoardOutlineLayer.GKO  contorno
  Drill_PTH_Through.DRL         barrenos; los M3 van como guia de 1.0 (terminar_gcode.py los agranda)
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
import diseno as D

SAL = os.path.join(D.AQUI, '..', 'gerber')
COLOR = {'GND': '#222222', 'VSYS': '#d62728', 'BAT+': '#ff7f0e', 'BAT-': '#1f77b4', '3V3': '#e377c2', 'ADC': '#8c564b',
         'LRC': '#2ca02c', 'BCLK': '#17becf', 'DIN': '#9467bd', 'LCD_RST': '#7f7f7f', 'LCD_CS': '#bcbd22',
         'LCD_DC': '#17a589', 'LCD_SDA': '#af7ac5', 'LCD_SCL': '#5dade2'}


def mm(x, y):
    return x - D.X0, y - D.Y0


def c(v):
    return str(round(v * 1e6))


def gerber(nombre, capa, elementos):
    aps, cuerpo = {}, []

    def ap(defin):
        if defin not in aps:
            aps[defin] = 10 + len(aps)
        return aps[defin]

    for tipo, *datos in elementos:
        if tipo == 'pista':
            w, pts = datos
            cuerpo.append(f'D{ap(f"C,{w:.4f}")}*')
            for i, (x, y) in enumerate(pts):
                cuerpo.append(f'X{c(x)}Y{c(y)}D0{2 if i == 0 else 1}*')
        else:
            x, y, d, forma = datos
            cuerpo.append(f'D{ap(f"R,{d:.4f}X{d:.4f}" if forma == "R" else f"C,{d:.4f}")}*')
            cuerpo.append(f'X{c(x)}Y{c(y)}D03*')
    with open(os.path.join(SAL, nombre), 'w', newline='\n') as f:
        f.write(f'G04 Layer: {capa}*\nG04 Latido - baquelita v1 - generado por pcb/diseno.py*\n')
        f.write('%FSLAX46Y46*%\n%MOMM*%\n')
        for defin, n in aps.items():
            f.write(f'%ADD{n}{defin}*%\n')
        f.write('%LPD*%\nG01*\n' + '\n'.join(cuerpo) + '\nM02*\n')


def gerbers():
    os.makedirs(SAL, exist_ok=True)
    flash = [('pad', *mm(p['x'], p['y']), p['d'], p['forma']) for p in D.pads]
    pistas = [('pista', t['w'], [mm(*pt) for pt in t['pts']]) for t in D.tracks]
    W, H = D.X1 - D.X0, D.Y1 - D.Y0
    gerber('Gerber_BottomLayer.GBL', 'BottomLayer', pistas + flash)
    gerber('Gerber_TopLayer.GTL', 'TopLayer', flash)
    gerber('Gerber_BoardOutlineLayer.GKO', 'BoardOutlineLayer', [('pista', 0.254, [(0, 0), (W, 0), (W, H), (0, H), (0, 0)])])
    grupos = {}
    for p in D.pads:
        grupos.setdefault(p['h'], []).append(mm(p['x'], p['y']))
    for x, y in D.M3:
        grupos.setdefault(1.0, []).append(mm(x, y))
    with open(os.path.join(SAL, 'Drill_PTH_Through.DRL'), 'w', newline='\n') as f:
        f.write('M48\nMETRIC\n;Latido baquelita v1 - los 2 M3 van como guia de 1.0 mm\n')
        for i, d in enumerate(sorted(grupos), 1):
            f.write(f'T{i:02d}C{d:.3f}\n')
        f.write('%\nG90\nG05\n')
        for i, d in enumerate(sorted(grupos), 1):
            f.write(f'T{i:02d}\n')
            for x, y in grupos[d]:
                f.write(f'X{x:.3f}Y{y:.3f}\n')
        f.write('M30\n')
    print('gerber: placa %.2f x %.2f mm;' % (W, H), 'barrenos', {d: len(v) for d, v in sorted(grupos.items())},
          '; M3 vistos de arriba:', [tuple(round(v, 3) for v in mm(x, y)) for x, y in D.M3])


ETIQ = {'U1': 'ESP32-C3\nSuper Mini', 'U2': 'TP4056', 'U3': 'MAX98357A', 'J1': 'BAT', 'J2': 'pantalla'}


def dibuja(ax, espejo, modulos=True, nombres=True, cobre=1.0):
    sx = (lambda x: D.X1 - x) if espejo else (lambda x: x - D.X0)
    sy = lambda y: y - D.Y0
    W, H = D.X1 - D.X0, D.Y1 - D.Y0
    ax.add_patch(Rectangle((0, 0), W, H, fc='#f3ead2' if not espejo else '#c98a4b', ec='k', lw=1.2, zorder=0))
    for t in D.tracks:
        xs = [sx(x) for x, _ in t['pts']]
        ys = [sy(y) for _, y in t['pts']]
        ax.plot(xs, ys, color=COLOR.get(t['net'], '#555'), lw=t['w'] * ax.figure._ppmm, alpha=cobre,
                solid_capstyle='round', solid_joinstyle='round', zorder=2)
    for p in D.pads:
        x, y, r = sx(p['x']), sy(p['y']), p['d'] / 2
        col = COLOR.get(p['net'], '#999999')
        if p['forma'] == 'R':
            ax.add_patch(Rectangle((x - r, y - r), 2 * r, 2 * r, fc=col, ec='none', alpha=cobre, zorder=3))
        else:
            ax.add_patch(Circle((x, y), r, fc=col, ec='none', alpha=cobre, zorder=3))
        ax.add_patch(Circle((x, y), p['h'] / 2, fc='w', ec='none', zorder=4))
    for x, y in D.M3:
        ax.add_patch(Circle((sx(x), sy(y)), D.M3_R, fc='w', ec='k', lw=0.8, zorder=4))
        ax.add_patch(Circle((sx(x), sy(y)), D.CABEZA_R, fc='none', ec='k', lw=0.5, ls=':', zorder=4))
    if modulos:
        for n, (a, b, c2, d2) in D.MODULOS.items():
            xa, xb = sorted((sx(a), sx(c2)))
            ax.add_patch(Rectangle((xa, sy(b)), xb - xa, d2 - b, fc='none', ec='#0a58ca', lw=1.2, ls='--', zorder=5))
        # conector USB del TP4056 y bornera de la bocina
        xa, xb = sorted((sx(D.TP_USB - 7.4), sx(D.TP_USB)))
        ax.add_patch(Rectangle((xa, sy(D.TP_YC - 4.5)), xb - xa, 9.0, fc='#bbbbbb', ec='k', lw=0.6, alpha=0.6, zorder=5))
        xa, xb = sorted((sx(D.C3_X[7] + 4.7 - 7.4), sx(D.C3_X[7] + 4.7)))
        ax.add_patch(Rectangle((xa, sy((D.C3_YB + D.C3_YT) / 2 - 4.5)), xb - xa, 9.0, fc='#bbbbbb', ec='k', lw=0.6, alpha=0.6, zorder=5))
        a, b, c2, d2 = D.MODULOS['MAX98357A']
        xa, xb = sorted((sx((a + c2) / 2 - 3.6), sx((a + c2) / 2 + 3.6)))
        ax.add_patch(Rectangle((xa, sy(d2 - 7.2)), xb - xa, 7.2, fc='#2e9e4f', ec='k', lw=0.6, alpha=0.6, zorder=5))
    if nombres:
        for p in D.pads:
            ref, pin = p['id'].split('.')
            x, y = sx(p['x']), sy(p['y'])
            if ref in ('U1',):
                arriba = p['y'] > D.C3_YB + 1
                ax.text(x, y + (-1.5 if arriba else 1.5), pin.replace('IO', ''), ha='center', va='top' if arriba else 'bottom',
                        fontsize=6.5, rotation=90, zorder=6)
            elif ref == 'J2':
                ax.text(x, y - 1.3, pin, ha='center', va='top', fontsize=5.5, rotation=90, zorder=6, color='#0a58ca', fontweight='bold')
            elif ref == 'U3':
                ax.text(x, y + 1.4, pin, ha='center', va='bottom', fontsize=6, rotation=90, zorder=6)
            elif ref == 'U2':
                izq = p['x'] < 40
                ax.text(x + (1.7 if izq != espejo else -1.7), y, pin, ha='left' if izq != espejo else 'right', va='center', fontsize=6.5, zorder=6)
            elif ref == 'J1':
                ax.text(x, y - 2.0, 'BAT' + pin, ha='center', va='top', fontsize=7, fontweight='bold', zorder=6)
            elif ref == 'SW':
                ax.text(x + (1.6 if not espejo else -1.6), y, 'SW', ha='left' if not espejo else 'right', va='center', fontsize=7, fontweight='bold', zorder=6)
        ax.text(sx((D.R_XN + D.R_XI) / 2), sy(D.R1_Y), 'R1 100k', ha='center', va='center', fontsize=6, zorder=6,
                bbox=dict(fc='#e8d9a8', ec='k', lw=0.4, pad=1))
        ax.text(sx((D.R_XN + D.R_XI) / 2), sy(D.R2_Y), 'R2 100k', ha='center', va='center', fontsize=6, zorder=6,
                bbox=dict(fc='#e8d9a8', ec='k', lw=0.4, pad=1))
        for n, (a, b, c2, d2) in D.MODULOS.items():
            if n == 'BAT':
                continue
            ax.text(sx((a + c2) / 2), sy((b + d2) / 2) + (2.5 if n == 'MAX98357A' else 0), n, ha='center', va='center', fontsize=8,
                    color='#0a58ca', fontweight='bold', zorder=6)
    ax.set_xlim(-2, W + 2)
    ax.set_ylim(-2, H + 2)
    ax.set_aspect('equal')
    ax.axis('off')


def figura(esc_mm, titulo=None):
    """figura a escala: esc_mm = pulgadas por mm"""
    W, H = D.X1 - D.X0 + 4, D.Y1 - D.Y0 + 4
    fig = plt.figure(figsize=(W * esc_mm, H * esc_mm + (0.5 if titulo else 0)))
    alto = H * esc_mm / (H * esc_mm + (0.5 if titulo else 0))
    ax = fig.add_axes([0, 0, 1, alto])
    fig._ppmm = 72 * esc_mm                          # puntos por mm (para el ancho de las pistas)
    if titulo:
        fig.text(0.5, 1 - 0.25 / (H * esc_mm + 0.5), titulo, ha='center', va='center', fontsize=9)
    return fig, ax


def vistas():
    fig, ax = figura(0.17, 'Latido - baquelita v1: MONTAJE (lado de los componentes)\nlas pistas van por abajo; aqui se ven al trasluz')
    dibuja(ax, espejo=False, cobre=0.45)
    fig.savefig(os.path.join(D.AQUI, 'montaje.png'), dpi=150)
    plt.close(fig)
    fig, ax = figura(0.17, 'Latido - baquelita v1: COBRE (como se fresa y se suelda)')
    dibuja(ax, espejo=True, modulos=False)
    fig.savefig(os.path.join(D.AQUI, 'cobre.png'), dpi=150)
    plt.close(fig)
    # plantilla 1:1 en hoja carta, para presentar los modulos sobre el papel antes de fresar
    HOJA = (215.9, 279.4)
    fig = plt.figure(figsize=(HOJA[0] / 25.4, HOJA[1] / 25.4))
    fig._ppmm = 72 / 25.4
    W, H = D.X1 - D.X0 + 4, D.Y1 - D.Y0 + 4
    for k, (espejo, titulo) in enumerate(((False, 'COMPONENTES (presenta aqui los modulos)'), (True, 'COBRE (como queda fresada)'))):
        x0, y0 = 30 + k * 85, 125
        ax = fig.add_axes([x0 / HOJA[0], y0 / HOJA[1], W / HOJA[0], H / HOJA[1]])
        dibuja(ax, espejo=espejo, modulos=not espejo, nombres=False, cobre=0.35 if not espejo else 1.0)
        fig.text((x0 + W / 2) / HOJA[0], (y0 + H + 3) / HOJA[1], titulo, ha='center', fontsize=9)
    ax = fig.add_axes([30 / HOJA[0], 100 / HOJA[1], 110 / HOJA[0], 14 / HOJA[1]])
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 14)
    ax.axis('off')
    ax.plot([5, 105], [8, 8], color='k', lw=0.8)
    for i in range(0, 101, 10):
        ax.plot([5 + i, 5 + i], [6, 10], color='k', lw=0.8)
        ax.text(5 + i, 3, str(i), ha='center', fontsize=7)
    fig.text(30 / HOJA[0], 255 / HOJA[1], 'Latido - baquelita v1 - plantilla a tamano real', fontsize=14, fontweight='bold')
    fig.text(30 / HOJA[0], 244 / HOJA[1],
             'Imprime al 100 % (sin "ajustar a la pagina") y mide la regla de abajo: debe dar 100 mm.\n'
             'Presenta los modulos sobre la vista de COMPONENTES: los barrenos del TP4056 deben caer en sus 6 pads\n'
             'y la boca de su USB en la orilla derecha del rectangulo gris (sale 0.25 mm de la placa).\n'
             'Si el TP4056 no coincide, no freses: mide con vernier y cambia TP_XF, TP_XU, TP_DOUT y TP_DB en diseno.py.',
             fontsize=9, va='top', linespacing=1.5)
    fig.text(30 / HOJA[0], 96 / HOJA[1], 'regla en mm', fontsize=8)
    fig.savefig(os.path.join(D.AQUI, 'plantilla_1a1.pdf'))
    plt.close(fig)


def todo():
    gerbers()
    vistas()


if __name__ == '__main__':
    todo()
