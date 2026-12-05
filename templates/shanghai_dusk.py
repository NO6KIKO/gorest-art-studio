"""Shanghai at dusk in yarn: the Oriental Pearl Tower, Lujiazui towers, the Huangpu and a ferry.

  python templates/shanghai_dusk.py out.png [--size 1080x1350] [--seed 6] [--palette NAME]
  python templates/shanghai_dusk.py out.mp4 --size 720x900 --frames 144     # the ferry crosses, lights shimmer, clouds drift
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import flow as F  # noqa: E402
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKY = ['#24506E', '#2F6682', '#4A8496', '#7FA6A4', '#BDB9A2', '#E9BE96', '#F4A870', '#F08F52', '#F6B56C', '#F9CF8E']
CRIM, RED, WINE = '#B5283A', '#CF3D48', '#8C1E30'
CREAM, IVORY, STONE, GREY = '#F4E9D2', '#FBF4E4', '#D8CDB8', '#A9A69C'
TEAL, DTEAL, SEA, AQUA, MINT = '#2F7F8A', '#1F5A68', '#2B7180', '#4E9AA2', '#8CC4BC'
GOLD, AMBER, ORANGE, HAZE, HAZE2 = '#F6C453', '#F2A23E', '#EE7F2E', '#C98F6E', '#B4785F'
NAVY, OLIVE, MOSS = '#1B3A4E', '#6E8A4E', '#4E6E44'


def build(Wd=1080, Hd=1350, seed=6):
    sc = Y.Hoop(Wd, Hd, cloth='#24506E', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    G = 1012                                           # ground line

    # ---- sky: teal overhead, burning orange at the horizon, stitched along a slow drift
    fld = Y.flow_field(S, base=-0.06, vortices=[(820 * k, 260 * k, 220 * k, 0.35), (200 * k, 480 * k, 200 * k, -0.3)],
                       rng=rng, turbulence=0.4)

    def sky_col(x, y):
        t = np.clip(y / (1000 * k), 0, 1) ** 1.1 + 0.05 * np.sin(x / (150 * k)) + rng.normal(0, 0.04)
        return SKY[int(np.clip(t, 0, 0.999) * len(SKY))]

    sc.stitches(W.rect(S, B(-20, -20, 1100, 1040)), sky_col, fld, width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    sc.yarn(W.ellipse(S, B(118, 760, 318, 960)), [GOLD, '#F9D98A', GOLD, AMBER], mode='spiral', width=13 * k, band=3, puff=1.0,
            shadow=0.25, edge_wobble=0.3)
    for ci, (cx, cy, rx, ry) in enumerate(((230, 210, 200, 60), (760, 120, 180, 52), (960, 420, 170, 50), (120, 520, 150, 44), (620, 330, 130, 38))):
        sc.group = f'cloud{ci}'
        cm = blob(S, cx * k, cy * k, rx * k, ry * k, rng, 5)
        sc.stitches(cm, Y.band_colors(cm, ['#F6C9B0', '#EBA79A', '#D58B92', '#B9788E'], 13 * k), Y.contour_field(cm), per='stitch',
                    width=12 * k, length=26 * k, puff=1.3, shadow=0.3, jitter=0.06)

    sc.group = None

    def windows(x0, y0, x1, y1, dx, dy, col=GOLD, w_=7, h_=10, p=0.8):
        for yy_ in np.arange(y0, y1, dy):
            for xx_ in np.arange(x0, x1, dx):
                if rng.random() < p:
                    sc.yarn(W.rect(S, B(xx_, yy_, xx_ + w_, yy_ + h_), 3 * k), [col, AMBER, IVORY][rng.integers(3)] if col == GOLD else col,
                            mode='dir', angle=np.pi / 2, width=4 * k, puff=0.9, shadow=0.15, edge_wobble=0.15, fuzz=0.2)

    # ---- hazy far city
    for x, top, w_, c in ((-10, 800, 80, HAZE), (60, 740, 60, HAZE2), (150, 850, 70, HAZE), (470, 820, 70, HAZE2), (520, 770, 56, HAZE),
                          (930, 780, 64, HAZE2), (1010, 720, 80, HAZE)):
        sc.yarn(W.rect(S, B(x, top, x + w_, G + 10), 14 * k), [c, '#D49C78'], mode='dir', angle=np.pi / 2, width=9 * k,
                order='random', wave=(4 * k, 180 * k), puff=0.4, shadow=0.2)
        windows(x + 10, top + 24, x + w_ - 12, G - 30, 16, 26, p=0.45, w_=6, h_=8)

    # ---- Lujiazui towers (right)
    jm = W.union(W.rect(S, B(588, 720, 654, G), 8 * k), W.rect(S, B(596, 610, 646, 730), 8 * k), W.rect(S, B(604, 520, 638, 620), 7 * k),
                 W.rect(S, B(611, 455, 631, 530), 6 * k), W.spoly(S, P([(612, 462), (618, 420), (621, 365), (624, 420), (630, 462)])))
    sc.yarn(jm, [STONE, GREY, CREAM, '#BDB6A4'], mode='dir', angle=np.pi / 2, width=8 * k, order='random', stitch=70 * k,
            wave=(3 * k, 200 * k), puff=1.0, shadow=0.45)
    for yb in (722, 612, 522):
        sc.yarn(W.rect(S, B(586, yb - 5, 656, yb + 6), 5 * k), [GOLD, AMBER], mode='dir', angle=0, width=5 * k, order='random',
                puff=1.0, shadow=0.25, edge_wobble=0.3)
    windows(598, 745, 646, G - 20, 14, 30, p=0.75)

    sw = np.clip(W.spoly(S, P([(688, G + 6), (690, 700), (698, 470), (712, 372), (752, 372), (764, 470), (772, 700), (774, G + 6)]))
                 - W.poly(S, P([(714, 392), (750, 392), (745, 448), (719, 448)])), 0, 1)
    sc.yarn(sw, [TEAL, SEA, '#3A8E98', DTEAL], mode='dir', angle=np.pi / 2, width=8 * k, order='random', stitch=90 * k,
            wave=(3 * k, 240 * k), puff=1.1, shadow=0.5)
    windows(700, 520, 764, G - 20, 16, 44, p=0.55)

    st = W.spoly(S, P([(812, G + 6), (806, 760), (816, 480), (838, 250), (858, 178), (878, 250), (900, 480), (912, 760), (908, G + 6)]))
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    twist = (np.pi / 2 + 0.22 * np.sin(yy / (120 * k))).astype(np.float32)
    sc.stitches(st, ['#55808A', '#6A949A', '#44707C', '#7FA6A4', '#3A6470'], twist, width=10 * k, length=34 * k, puff=1.4, shadow=0.5,
                edge_wobble=0.5)
    for yb in range(300, G - 20, 58):
        half = np.interp(yb, [178, 250, 480, 760, G], [4, 18, 40, 50, 46])
        sc.yarn(W.ribbon(S, P([(858 - half, yb + 8), (858, yb), (858 + half, yb - 8)]), 5 * k), [GOLD, AMBER][yb % 2], mode='dir', angle=-0.2,
                width=4.5 * k, puff=0.9, shadow=0.2, edge_wobble=0.2, fuzz=0.2)
    sc.yarn(W.ellipse(S, B(848, 168, 868, 188)), RED, mode='spiral', width=5 * k, puff=1.6, shadow=0.3)

    for x, top, w_, c in ((950, 640, 62, [CREAM, STONE]), (1030, 560, 70, [DTEAL, SEA])):
        sc.yarn(W.rect(S, B(x, top, x + w_, G + 6), 26 * k), c + [c[0]], mode='dir', angle=0.0, width=8 * k, order='random',
                wave=(2 * k, 200 * k), puff=1.4, shadow=0.45)
        windows(x + 10, top + 30, x + w_ - 10, G - 20, 15, 26, p=0.6, w_=6, h_=8)

    # ---- the Oriental Pearl Tower
    tx = 372
    sc.yarn(W.ellipse(S, B(tx - 128, G - 62, tx + 128, G + 66)), [AQUA, MINT, TEAL, AQUA, MINT], mode='contour', width=9 * k, puff=1.6,
            shadow=0.45, stitch=40 * k)
    for s_ in (-1, 1):                                                      # splayed legs
        sc.yarn(W.poly(S, P([(tx + s_ * 118, G), (tx + s_ * 96, G), (tx + s_ * 16, 790), (tx + s_ * 34, 790)])), [CREAM, STONE, IVORY],
                mode='dir', angle=np.arctan2(G - 790, s_ * 82), width=7 * k, order='random', puff=1.2, shadow=0.45, edge_wobble=0.3)
    for dx in (-24, 0, 24):                                                 # three shafts
        sc.yarn(W.rect(S, B(tx + dx - 8, 430, tx + dx + 8, G - 30), 6 * k), [CREAM, IVORY, STONE], mode='dir', angle=np.pi / 2,
                width=6 * k, order='random', stitch=60 * k, puff=1.3, shadow=0.4, edge_wobble=0.25)
    for yb in range(470, 690, 44):                                          # little pods up the shafts
        sc.yarn(W.rect(S, B(tx - 36, yb - 5, tx + 36, yb + 5), 5 * k), [STONE, GREY], mode='dir', angle=0, width=5 * k, order='random',
                puff=1.0, shadow=0.25, edge_wobble=0.2)
        sc.yarn(W.ellipse(S, B(tx - 13, yb - 13, tx + 13, yb + 13)), [CRIM, RED], mode='spiral', width=5 * k, puff=1.8, shadow=0.4,
                edge_wobble=0.2)

    def pearl(cy, r):
        ball = W.ellipse(S, B(tx - r, cy - r, tx + r, cy + r))
        sc.yarn(ball, [CRIM, RED, WINE, CRIM, '#C23244'], mode='dir', angle=0.0, width=max(7, r * 0.13) * k, order='random',
                wave=(r * 0.07 * k, r * 2.2 * k), stitch=r * 0.9 * k, puff=2.6, shadow=0.55, edge_wobble=0.25)
        band = ball * W.rect(S, B(tx - r - 4, cy - r * 0.16, tx + r + 4, cy + r * 0.2))
        sc.yarn(band, [IVORY, CREAM], mode='dir', angle=0.0, width=max(5, r * 0.1) * k, order='random', puff=0.8, shadow=0.2, edge_wobble=0.2)
        for a in np.linspace(-0.8, 0.8, max(3, int(r / 9))):
            sc.yarn(W.ellipse(S, B(tx + np.sin(a) * r * 0.93 - 4, cy - 2, tx + np.sin(a) * r * 0.93 + 4, cy + 8)), GOLD, mode='spiral',
                    width=3.5 * k, puff=1.2, shadow=0.15, edge_wobble=0.1, fuzz=0.2)

    pearl(760, 76)
    pearl(398, 52)
    sc.yarn(W.rect(S, B(tx - 9, 280, tx + 9, 352), 6 * k), [CREAM, STONE], mode='dir', angle=np.pi / 2, width=6 * k, order='random',
            puff=1.2, shadow=0.35)
    sc.yarn(W.ellipse(S, B(tx - 22, 262, tx + 22, 306)), [CRIM, RED, WINE], mode='dir', angle=0.0, width=6 * k, order='random', puff=2.4,
            shadow=0.45, edge_wobble=0.2)
    sc.yarn(W.spoly(S, P([(tx - 8, 268), (tx - 4, 190), (tx, 78), (tx + 4, 190), (tx + 8, 268), (tx, 274)])), [CRIM, RED, CREAM, RED],
            mode='dir', angle=0.0, width=9 * k, order='cycle', band=2, puff=1.5, shadow=0.4, edge_wobble=0.2)
    sc.yarn(W.ellipse(S, B(tx - 7, 66, tx + 7, 80)), GOLD, mode='spiral', width=4 * k, puff=1.6, shadow=0.3)

    # ---- waterfront: trees, promenade wall, lamps
    for x, r, c in ((60, 44, OLIVE), (210, 40, MOSS), (540, 42, OLIVE), (660, 36, MOSS), (790, 40, OLIVE), (935, 38, MOSS), (1040, 46, OLIVE)):
        bm = blob(S, x * k, (G - 6) * k, r * k, r * 0.8 * k, rng, 4)
        sc.add(Y.loops(bm, [c, MOSS, '#86A05C'], Y.contour_field(bm), rng, width=9 * k, puff=1.8), 0.5, 0.45)
    sc.yarn(W.rect(S, B(-20, G + 10, 1100, G + 52), 14 * k), [STONE, CREAM, GREY, IVORY], mode='dir', angle=0.0, width=10 * k,
            order='random', stitch=46 * k, wave=(3 * k, 300 * k), puff=1.2, shadow=0.5)
    for lx in range(40, 1080, 96):
        sc.yarn(W.rect(S, B(lx - 2.5, G - 20, lx + 2.5, G + 16), 2 * k), NAVY, mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.15, edge_wobble=0)
        sc.yarn(W.ellipse(S, B(lx - 10, G - 38, lx + 10, G - 18)), [GOLD, IVORY], mode='spiral', width=5 * k, puff=1.8, shadow=0.35, edge_wobble=0.2)

    # ---- the river, with the sky and the lights laid across it
    sc.yarn(W.rect(S, B(-20, G + 46, 1100, 1370)), [DTEAL, SEA, TEAL, SEA, AQUA, DTEAL, TEAL, '#3A8794', SEA, '#E9A66E', TEAL], mode='dir',
            angle=0.0, width=14 * k, stitch=150 * k, order='cycle', wave=(22 * k, 340 * k), puff=0, shadow=0.3, edge_wobble=0)

    sc.glints = []

    def glitter(x, y0, y1, maxw, cols, step=24):
        y = y0
        while y < y1:
            sc.group = f'g{len(sc.glints)}'
            sc.glints.append((rng.uniform(0, 6.28), rng.uniform(5, 16) * k, int(rng.integers(1, 4))))
            w_ = maxw * rng.uniform(0.25, 1.0) * (0.55 + 0.45 * (y - y0) / max(y1 - y0, 1))
            ox = rng.uniform(-0.25, 0.25) * maxw
            sc.yarn(W.ellipse(S, B(x + ox - w_, y - 6, x + ox + w_, y + 6)), cols[rng.integers(len(cols))], mode='dir',
                    angle=rng.uniform(-0.12, 0.12), width=6 * k, puff=0.9, shadow=0.25, edge_wobble=0.5, jitter=0.15)
            y += step * rng.uniform(0.8, 1.5)

    glitter(218, G + 80, 1340, 110, [GOLD, '#F9D98A', AMBER, ORANGE, IVORY], step=20)
    glitter(tx, G + 80, 1300, 46, [CRIM, RED, CREAM, RED], step=26)
    for x, col in ((620, GOLD), (730, MINT), (858, AMBER), (980, GOLD), (1050, ORANGE), (520, AMBER)):
        glitter(x, G + 80, 1180 + (x % 90), 26, [col, col, IVORY], step=24)

    # ---- ferry
    sc.group = 'ferry'
    fx, fy = 700, 1210
    sc.yarn(W.spoly(S, P([(fx - 150, fy), (fx + 150, fy), (fx + 118, fy + 52), (fx - 110, fy + 52)])), [CREAM, CRIM, WINE, CRIM], mode='contour',
            width=9 * k, puff=1.6, shadow=0.55)
    for i, (w_, h0) in enumerate(((112, 0), (84, 34), (50, 66))):
        sc.yarn(W.rect(S, B(fx - w_, fy - h0 - 36, fx + w_, fy - h0 + 2), 10 * k), [[IVORY, CREAM], [CRIM, RED], [IVORY, CREAM]][i],
                mode='contour', width=7 * k, order='random', puff=1.3, shadow=0.4, edge_wobble=0.3)
        windows(fx - w_ + 14, fy - h0 - 26, fx + w_ - 12, fy - h0 - 12, 20, 40, p=1.0, w_=9, h_=12)
    sc.yarn(W.rect(S, B(fx - 5, fy - 150, fx + 5, fy - 100), 3 * k), CRIM, mode='dir', angle=np.pi / 2, width=5 * k, puff=1.2, shadow=0.3)
    sc.group = None
    return sc


def frame(sc, t):
    """Finished frame at loop time t (0..1): the ferry crosses and wraps round, reflections shimmer, clouds breathe."""
    k, tau = sc.W / 1080, 2 * np.pi
    span = 1080 + 420
    off = {'ferry': ((((700 + 210 + t * span) % span) - 210 - 700) * k, np.sin(t * tau * 3) * 4 * k)}
    for i, (ph, amp, sp) in enumerate(sc.glints):
        off[f'g{i}'] = (np.sin(t * tau * sp + ph) * amp, np.sin(t * tau * sp * 2 + ph) * 1.5 * k)
    for ci in range(5):
        off[f'cloud{ci}'] = (np.sin(t * tau + ci * 1.7) * 22 * k, np.sin(t * tau * 2 + ci) * 3 * k)
    im = Y.finish(sc.render(off), np.random.default_rng(int(t * 1000)))
    m = int(sc.W * 0.012)
    return im.crop((m, m, sc.W - m, sc.H - m)).resize((sc.W, sc.H))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=6)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    ap.add_argument('--frames', type=int, default=96)
    ap.add_argument('--fps', type=int, default=24)
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    anim = a.out.lower().endswith('.mp4')
    sc = build(Wd, Hd, a.seed)
    if anim:
        F.animate(lambda t: frame(sc, t), a.out, a.frames, a.fps)
    else:
        frame(sc, 0.0).save(a.out)
    print('wrote', a.out)
