"""London's City skyline with St Paul's dome and a footbridge over the Thames, in low evening sun.

  python templates/st_pauls_skyline.py out.png [--size 1350x1080] [--seed 23] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

STONE = ['#EDE6D6', '#DCD4C2', '#F6F1E6', '#CFC6B2']
LEAD = ['#D9DDD8', '#C6CCC8', '#E8EAE4', '#B4BCB8']
BRICK = ['#B5512E', '#C4603A', '#A4472A', '#D0703E']
TAN = ['#D9A85E', '#E6BC74', '#C8964E', '#EFCB8A']
GLASS = ['#4E8A8C', '#5E9C9A', '#3E7678', '#7AB0A8']
SLATE, SLATE2, SLATE3, SHADOW, GOLD, CRANE, WIN = '#4A5668', '#5A6678', '#3E4A5C', '#8A8272', '#F2C24E', '#D83A2E', '#3A3438'


def build(Wd=1350, Hd=1080, seed=23):
    sc = Y.Hoop(Wd, Hd, cloth=SLATE, seed=seed)
    S, rng, k = sc.size, sc.rng, Hd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731

    # ---- storm sky: pale blue at the top, a sunlit cloud bank, slate beneath, pale at the horizon
    def sky_col(x, y):
        yy_ = y / k + 26 * np.sin(x / (170 * k)) + rng.normal(0, 16)
        if yy_ < 55:
            return ['#9DB8D0', '#B0C6DA', '#8AA8C4'][rng.integers(3)]
        if yy_ < 190:
            return ['#F1E6D0', '#E6D6BC', '#F8F1E2', '#D9C4A6', '#C9B8A6'][rng.integers(5)]
        if yy_ < 430:
            return [SLATE, SLATE2, SLATE3, '#66728A', SLATE][rng.integers(5)]
        return ['#8A9AAE', '#A6B2C0', '#C2C8CE', '#7A8AA0'][rng.integers(4)]

    sc.stitches(W.rect(S, B(-20, -20, 1370, 640)), sky_col, Y.wave_field(S, -0.04, 0.45, 420 * k, rng), width=13 * k, length=32 * k,
                shadow=0, puff=0, edge_wobble=0)
    for x, y, rx, ry in ((1130, 110, 150, 46), (700, 80, 240, 50), (250, 60, 200, 40)):
        cm = blob(S, x * k, y * k, rx * k, ry * k, rng, 6)
        sc.stitches(cm, Y.band_colors(cm, ['#E6D6BC', '#F8F1E2', '#FFFFFF'], 15 * k), Y.wave_field(S, -0.04, 0.5, 260 * k, rng), per='stitch',
                    width=13 * k, length=28 * k, puff=1.1, shadow=0.25, edge_wobble=1.5, jitter=0.04)

    def block(x0, y0, x1, y1, cols, roof=None, gable=0, win=None, puff=1.0, vertical=False):
        sc.yarn(W.rect(S, B(x0, y0, x1, y1), 6 * k), list(cols), mode='dir', angle=np.pi / 2 if vertical else 0.0, width=9 * k, order='random',
                stitch=54 * k, puff=puff, shadow=0.5, edge_wobble=0.2)
        if gable:
            n = max(1, int((x1 - x0) / gable))
            gw = (x1 - x0) / n
            for i in range(n):
                gx = x0 + i * gw
                sc.yarn(W.poly(S, P([(gx - 2, y0 + 6), (gx + gw / 2, y0 - gw * 0.42), (gx + gw + 2, y0 + 6)])), list(roof or cols), mode='contour',
                        width=6 * k, order='random', puff=1.4, shadow=0.4, edge_wobble=0.2)
        elif roof:
            sc.yarn(W.rect(S, B(x0 - 4, y0 - 10, x1 + 4, y0 + 8), 6 * k), list(roof), mode='dir', angle=0, width=6 * k, order='random', puff=1.5,
                    shadow=0.4, edge_wobble=0.2)
        if win:
            dx, dy = win
            ws = [W.rect(S, B(wx, wy, wx + 7, wy + 12), 2 * k) for wy in np.arange(y0 + 16, y1 - 16, dy) for wx in np.arange(x0 + 10, x1 - 12, dx)
                  if rng.random() < 0.9]
            if ws:
                sc.yarn(W.union(*ws), [WIN, '#55484A'], mode='dir', angle=np.pi / 2, width=4 * k, order='random', puff=0.5, shadow=0.1,
                        edge_wobble=0, fuzz=0.1)

    # ---- far towers and cranes
    block(588, 250, 640, 560, ['#9A6E4A', '#8A5E3E', '#AC7E56'], vertical=True, win=(13, 20))
    block(806, 262, 856, 560, ['#A9825A', '#987248', '#BA9468'], vertical=True, win=(13, 20))
    block(1272, 250, 1336, 560, GLASS, roof=LEAD, vertical=True, win=(14, 22))
    block(1168, 276, 1214, 560, ['#6A7C84', '#7A8C92', '#5A6C74'], vertical=True, win=(13, 22))
    block(330, 300, 372, 470, ['#6E7884', '#5E6874'], vertical=True)
    for x0, x1, y0, c in ((930, 1100, 330, STONE), (1010, 1090, 300, LEAD), (700, 800, 380, STONE), (20, 110, 400, STONE), (1110, 1170, 380, GLASS),
                          (540, 720, 420, GLASS), (860, 940, 400, STONE), (1220, 1280, 400, STONE)):
        block(x0, y0, x1, 580, c, win=(16, 22))
    for mx, top, jx, jy in ((905, 300, 965, 240), (975, 330, 915, 268)):
        sc.yarn(W.ribbon(S, P([(mx, 590), (mx, top)]), 9 * k), [CRANE, '#E8503E'], mode='dir', angle=np.pi / 2, width=4.5 * k, order='random',
                puff=1.3, shadow=0.3, edge_wobble=0.2)
        sc.yarn(W.ribbon(S, P([(mx - (jx - mx) * 0.3, top + (top - jy) * 0.3 + 6), (jx, jy)]), 7 * k), [CRANE, '#E8503E'], mode='contour', width=3.5 * k,
                puff=1.3, shadow=0.3, edge_wobble=0.2)

    # ---- the cathedral
    cx = 440
    block(250, 470, 700, 580, STONE, roof=STONE[2:], win=(22, 40), puff=1.1)
    for x in range(262, 700, 28):
        sc.yarn(W.rect(S, B(x - 4, 484, x + 4, 580), 4 * k), [STONE[2], STONE[0]], mode='dir', angle=np.pi / 2, width=5 * k, order='random',
                puff=1.7, shadow=0.35, edge_wobble=0.15)
    for tx in (146, 186):                                                           # the two west towers
        block(tx - 18, 380, tx + 18, 580, STONE, vertical=True)
        sc.yarn(W.spoly(S, P([(tx - 18, 386), (tx - 12, 330), (tx, 286), (tx + 12, 330), (tx + 18, 386), (tx, 392)])), STONE, mode='dir',
                angle=np.pi / 2, width=6 * k, order='random', puff=1.6, shadow=0.4)
        sc.yarn(W.ellipse(S, B(tx - 5, 276, tx + 5, 286)), GOLD, mode='spiral', width=3.5 * k, puff=1.6, shadow=0.3)
    sc.yarn(W.rect(S, B(cx - 82, 356, cx + 82, 474), 5 * k), [SHADOW, '#9A9282', '#7A7264'], mode='dir', angle=np.pi / 2, width=8 * k,
            order='random', puff=0.6, shadow=0.45)                                    # drum in shade, columns in sun
    for x in np.arange(cx - 76, cx + 78, 15.2):
        sc.yarn(W.rect(S, B(x - 3.5, 366, x + 3.5, 468), 3 * k), [STONE[2], STONE[0]][int(x) % 2], mode='dir', angle=np.pi / 2, width=5 * k,
                puff=1.9, shadow=0.35, edge_wobble=0.1, fuzz=0.3)
    for y0, hw in ((348, 90), (466, 94)):
        sc.yarn(W.rect(S, B(cx - hw, y0, cx + hw, y0 + 14), 5 * k), STONE[1:], mode='dir', angle=0, width=6 * k, order='random', puff=1.8, shadow=0.4)
    dome = W.spoly(S, P([(cx - 78, 352), (cx - 76, 300), (cx - 56, 250), (cx - 24, 222), (cx, 216), (cx + 24, 222), (cx + 56, 250), (cx + 76, 300),
                         (cx + 78, 352), (cx, 358)]))
    sc.yarn(dome, LEAD, mode='radial', center=(cx * k, 150 * k), width=9 * k, order='random', puff=2.2, shadow=0.5, edge_wobble=0.15, jitter=0.1)
    sc.yarn(W.rect(S, B(cx - 16, 178, cx + 16, 224), 6 * k), STONE, mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=1.6, shadow=0.4)
    sc.yarn(W.spoly(S, P([(cx - 14, 182), (cx - 6, 150), (cx, 118), (cx + 6, 150), (cx + 14, 182), (cx, 186)])), LEAD, mode='dir', angle=np.pi / 2,
            width=5 * k, order='random', puff=1.6, shadow=0.4)
    sc.yarn(W.ellipse(S, B(cx - 7, 104, cx + 7, 118)), GOLD, mode='spiral', width=4 * k, puff=1.8, shadow=0.3)

    # ---- the warm city in front: glass, cream, tan gables, red brick
    block(-10, 520, 130, 700, STONE, roof=LEAD, win=(18, 26))
    block(60, 620, 300, 760, ['#E9E0CA', '#DCD2BA', '#F2EBD8'], roof=LEAD, win=(17, 24))
    block(700, 560, 900, 700, GLASS, roof=LEAD, win=(18, 26))
    block(880, 590, 1360, 720, TAN, roof=['#B9A078', '#A89068'], win=(20, 26))
    block(560, 640, 840, 760, ['#D9B678', '#CBA466', '#E6C88E'], roof=LEAD, win=(18, 24))
    block(340, 610, 560, 740, BRICK, roof=['#8A4A34', '#7A3E2C'], win=(18, 24))
    block(-10, 700, 110, 880, ['#C9B48A', '#B9A278', '#D8C49C'], roof=LEAD, win=(18, 26))
    block(700, 720, 1040, 884, TAN, roof=['#C8964E', '#B5823E', '#E6BC74'], gable=68, win=(19, 26), puff=1.2)
    block(1050, 740, 1360, 884, ['#F2ECDD', '#E6DFCC', '#FBF6EA'], roof=LEAD, win=(20, 26), puff=1.2)
    block(130, 760, 660, 884, BRICK, roof=['#8A4A34', '#A4472A', '#7A3E2C'], gable=88, win=(19, 26), puff=1.3)
    for x in (260, 420, 560):
        sc.yarn(W.rect(S, B(x, 800, x + 44, 884), 5 * k), ['#F2ECDD', '#E6DFCC'], mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=1.2,
                shadow=0.3)
    for x, r_ in ((690, 26), (40, 22), (1010, 20)):
        bm = blob(S, x * k, 872 * k, r_ * k, r_ * 0.8 * k, rng, 4)
        sc.add(Y.loops(bm, ['#6E8A44', '#8FA04A', '#B8A040'], Y.contour_field(bm), rng, width=7 * k, puff=1.6), 0.5, 0.4)

    # ---- embankment, river, boat, and the footbridge striding out towards us
    sc.yarn(W.rect(S, B(-20, 880, 1370, 912), 6 * k), ['#D9D0BC', '#C8BEA8', '#E6DECC'], mode='dir', angle=0, width=8 * k, order='random',
            stitch=60 * k, puff=1.3, shadow=0.5)
    sc.yarn(W.rect(S, B(-20, 906, 1370, 1100)), ['#2E4A54', '#3A5A62', '#24404C', '#4A6A6E', '#6A6A52', '#2E4A54', '#3A5A62'], mode='dir',
            angle=0.0, width=12 * k, stitch=130 * k, order='random', wave=(12 * k, 320 * k), puff=0, shadow=0.35, edge_wobble=0)
    for _ in range(46):
        x, y = rng.uniform(0, 1350), rng.uniform(930, 1070)
        w_ = rng.uniform(12, 40)
        sc.yarn(W.ellipse(S, B(x - w_, y - 4, x + w_, y + 4)), ['#E6C88E', '#F2E2B8', '#C8964E', '#9DB8C0'][rng.integers(4)], mode='dir',
                angle=rng.uniform(-0.1, 0.1), width=5 * k, puff=0.8, shadow=0.15, edge_wobble=0.5)
    sc.yarn(W.spoly(S, P([(470, 978), (560, 974), (566, 992), (476, 996)])), ['#FFFFFF', '#E6ECEE'], mode='contour', width=6 * k, puff=1.6, shadow=0.45)
    sc.yarn(W.poly(S, P([(828, 936), (866, 936), (858, 1010), (836, 1010)])), STONE, mode='dir', angle=np.pi / 2, width=6 * k, order='random',
            puff=1.8, shadow=0.45)                                                    # pier
    for s_ in (-1, 1):
        sc.yarn(W.ribbon(S, P([(847, 960), (847 + s_ * 46, 918)]), 9 * k), STONE, mode='contour', width=4.5 * k, puff=1.5, shadow=0.35)
    deck = W.ribbon(S, P([(700, 842), (800, 896), (960, 960), (1180, 1040), (1370, 1100)]), np.linspace(14, 46, 65) * k)
    sc.yarn(deck, ['#D6DADA', '#C2C8CA', '#E6E8E6', '#AEB6BA'], mode='contour', width=6 * k, puff=1.5, shadow=0.55, edge_wobble=0.15)
    for t in np.linspace(0.05, 0.95, 38):                                              # people crossing
        x = np.interp(t, [0, 0.25, 0.5, 0.8, 1], [700, 800, 960, 1180, 1370]) + rng.uniform(-3, 3)
        y = np.interp(t, [0, 0.25, 0.5, 0.8, 1], [842, 896, 960, 1040, 1100]) - 6 - 8 * t
        r_ = 2.5 + 3.5 * t
        sc.yarn(W.ellipse(S, B(x - r_, y - r_ * 1.6, x + r_, y + r_ * 1.6)), ['#2E2A30', '#B5512E', '#3A5A8A', '#EDE6D6'][rng.integers(4)], mode='spiral',
                width=3.5 * k, puff=1.4, shadow=0.25, edge_wobble=0.2, fuzz=0.2)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1350x1080')
    ap.add_argument('--seed', type=int, default=23)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    im = Y.finish(build(Wd, Hd, a.seed).render(), np.random.default_rng(0))
    m = int(Wd * 0.012)
    im.crop((m, m, Wd - m, Hd - m)).resize((Wd, Hd)).save(a.out)
    print('wrote', a.out)
