"""render.py - Dibuja mallas en 3D con z-buffer (sin OpenGL), para las imagenes de referencia de las piezas.
Desarrollado por Tostatronic - Ing. Jorge Alvarado

matplotlib ordena los triangulos por distancia y con piezas llenas de barrenos los encima mal; aqui se pinta
pixel por pixel. Proyeccion ortogonal (sin perspectiva), asi que las medidas no se deforman.

Uso:  img = render([(malla, '#d05050'), (otra, '#2a7a3a', 0.5)], elev=35, azim=-60)   -> arreglo RGB para imshow
"""
import numpy as np
from matplotlib.colors import to_rgb


def _camara(elev, azim):
    e, a = np.radians(elev), np.radians(azim)
    d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])      # hacia la camara
    r = np.array([-np.sin(a), np.cos(a), 0.0])
    return np.array([r, np.cross(d, r), d])


def _pintar(tri, color, zbuf, img, luz, tope=None, alpha=1.0):
    """tri: (n, 3, 3) en pixeles (x, y, profundidad). tope: z-buffer de lo opaco, para las piezas transparentes."""
    H, W = zbuf.shape
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    largo = np.linalg.norm(n, axis=1)
    for t, nn, ln in zip(tri, n, largo):
        if ln < 1e-9 or abs(nn[2]) < 1e-9:
            continue
        x0, y0 = np.floor(t[:, :2].min(0)).astype(int)
        x1, y1 = np.ceil(t[:, :2].max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        z = w0 * az + w1 * bz + w2 * cz
        zona = zbuf[y0:y1 + 1, x0:x1 + 1]
        ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (z > zona)
        if tope is not None:
            ok &= z > tope[y0:y1 + 1, x0:x1 + 1]
        if not ok.any():
            continue
        u = nn / ln * np.sign(nn[2])                           # normal viendo a la camara
        c = np.array(color) * (0.22 + 0.78 * max(float(u @ luz), 0.0))
        zona[ok] = z[ok]
        px = img[y0:y1 + 1, x0:x1 + 1]
        px[ok] = c if alpha >= 1 else px[ok]                   # lo transparente se mezcla al final
        if alpha < 1:
            px[ok] = c * alpha + px[ok] * (1 - alpha)


def render(piezas, elev=35, azim=-60, ancho=900, margen=20, fondo=(1, 1, 1), suavizado=2):
    """piezas: lista de (malla, color) o (malla, color, alpha). Regresa la imagen RGB (alto x ancho x 3)."""
    R = _camara(elev, azim)
    luz = np.array([-0.45, 0.55, 0.70])
    luz /= np.linalg.norm(luz)
    proy = [(m.vertices @ R.T)[m.faces] for m, *_ in piezas]
    todo = np.concatenate([p.reshape(-1, 3) for p in proy])
    lo, hi = todo.min(0), todo.max(0)
    W = ancho * suavizado
    esc = (W - 2 * margen * suavizado) / (hi[0] - lo[0])
    H = int(np.ceil((hi[1] - lo[1]) * esc)) + 2 * margen * suavizado
    img = np.ones((H, W, 3)) * np.array(fondo)
    zbuf = np.full((H, W), -np.inf)

    def a_pixeles(p):
        q = p.copy()
        q[..., 0] = (p[..., 0] - lo[0]) * esc + margen * suavizado
        q[..., 1] = (hi[1] - p[..., 1]) * esc + margen * suavizado    # la imagen crece hacia abajo
        return q

    for (m, color, *resto), p in zip(piezas, proy):            # primero lo opaco
        if not resto or resto[0] >= 1:
            _pintar(a_pixeles(p), to_rgb(color), zbuf, img, luz)
    for (m, color, *resto), p in zip(piezas, proy):            # luego lo transparente: solo su cara de enfrente
        if resto and resto[0] < 1:
            capa = np.full((H, W), -np.inf)
            tinta = img.copy()
            _pintar(a_pixeles(p), to_rgb(color), capa, tinta, luz, tope=zbuf)
            visto = np.isfinite(capa)
            img[visto] = tinta[visto] * resto[0] + img[visto] * (1 - resto[0])
    s = suavizado
    return img.reshape(H // s, s, W // s, s, 3).mean((1, 3)) if H % s == 0 else img[:H - H % s].reshape(H // s, s, W // s, s, 3).mean((1, 3))
