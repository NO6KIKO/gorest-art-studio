"""Santorini: blue domes and white walls above a deep blue caldera, as a yarn painting.

  python templates/santorini.py out.png [--size 1350x1080] [--seed 33] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402

SKYS = ['#1C3FA8', '#2450BC', '#2E62CC', '#3E78DA', '#5A92E4']
SEA = ['#1A2C96', '#2136AC', '#152486', '#2844BE', '#1E30A0']
TURQ = ['#1FA2A6', '#3ABEB6', '#178A94', '#62D0C4']
DOME = ['#1F56C8', '#2E6ADC', '#184AB0', '#4884E8', '#2560D2']
WHITE = ['#FFFFFF', '#F6F4EE', '#ECE8DE', '#FBFAF6']
CREAM = ['#EADFB8', '#F2E8C6', '#DCCFA4', '#F6EED2']
ROCK = ['#8A5A3E', '#A46A46', '#6E4A3A', '#B8845A', '#7A3E32', '#5E4238']
FAR = ['#6E5660', '#806468', '#94766E', '#5A4A5C']
SHADE, OPEN, OPEN2 = '#C9C6C0', '#3A4A7A', '#5A4A44'


def build(Wd=1350, Hd=1080, seed=33):
    sc = Y.Hoop(Wd, Hd, cloth='#2450BC', seed=seed)
    S, rng, k = sc.size, sc.rng, Hd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731

    # ---- sky with long wind-combed clouds
    fld = Y.flow_field(S, base=-0.22, vortices=[(1000 * k, 60 * k, 260 * k, 0.3)], rng=rng, turbulence=0.35)
    sc.stitches(W.rect(S, B(-20, -20, 1370, 440)), lambda x, y: SKYS[int(np.clip(y / (430 * k) * 4.4 + rng.normal(0, 0.5), 0, 4))], fld,
                width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    for pts, w_ in (([(560, 190), (820, 110), (1100, 70), (1370, 40)], 70), ([(700, 250), (940, 180), (1200, 150)], 40),
                    ([(880, 60), (1100, 20), (1300, 0)], 34), ([(520, 140), (680, 100)], 24)):
        cm = W.ribbon(S, P(pts), np.linspace(w_ * 0.3, w_, 16 * (len(pts) - 1) + 1) * k)
        sc.stitches(cm, ['#FFFFFF', '#EAF0FA', '#D6E2F6', '#FFFFFF'], fld, width=11 * k, length=30 * k, puff=0.6, shadow=0.12, edge_wobble=2.2,
                    jitter=0.03)

    # ---- far rim of the caldera, the sea, the bright shallows and a rock
    far = W.spoly(S, P([(-40, 300), (200, 276), (420, 292), (620, 326), (780, 352), (780, 396), (300, 392), (160, 372), (-40, 360)]))
    sc.stitches(far, FAR, Y.wave_field(S, 0.05, 0.4, 260 * k, rng), width=10 * k, length=28 * k, puff=0.6, shadow=0.3)
    sc.yarn(W.rect(S, B(-20, 356, 820, 1100)), SEA, mode='dir', angle=0.0, width=13 * k, stitch=150 * k, order='random', wave=(14 * k, 380 * k),
            puff=0, shadow=0.3, edge_wobble=0)
    sh = W.spoly(S, P([(170, 590), (300, 560), (400, 620), (420, 760), (380, 900), (330, 1000), (300, 860), (320, 720), (250, 660)]))
    sc.stitches(sh, TURQ, Y.contour_field(sh), width=10 * k, length=26 * k, puff=0.3, shadow=0.15, edge_wobble=1.6)
    for x, y in ((200, 630), (240, 690), (300, 800), (180, 600)):
        sc.yarn(W.ellipse(S, B(x - 9, y - 4, x + 9, y + 4)), '#FFFFFF', mode='dir', angle=0, width=4 * k, puff=1.0, shadow=0.2, fuzz=0.3)
    isl = W.blob(S, 265 * k, 590 * k, 66 * k, 36 * k, rng, 5)
    sc.add(Y.loops(isl, ['#3A3238', '#4E424A', '#2E282E', '#5E5258'], Y.contour_field(isl), rng, width=9 * k, puff=1.8), 0.5, 0.5)

    # ---- the cliff dropping to the water
    cliff = W.spoly(S, P([(300, 1100), (330, 880), (420, 700), (540, 600), (640, 470), (760, 370), (920, 340), (980, 1100)]))
    sc.stitches(cliff, ROCK, Y.contour_field(cliff), width=12 * k, length=30 * k, puff=1.0, shadow=0.5, edge_wobble=1.0)

    def box(x0, y0, x1, y1, cols=WHITE, r=10, puff=1.3, shadow=0.5):
        sc.yarn(W.rect(S, B(x0, y0, x1, y1), r * k), list(cols), mode='dir', angle=0.0, width=9 * k, order='random', stitch=70 * k,
                wave=(3 * k, 260 * k), puff=puff, shadow=shadow, edge_wobble=0.3)

    def arch(x, y, w_, h_, col=OPEN):
        m = W.union(W.rect(S, B(x - w_ / 2, y, x + w_ / 2, y + h_), 3 * k), W.ellipse(S, B(x - w_ / 2, y - w_ / 2, x + w_ / 2, y + w_ / 2)))
        sc.yarn(m, [col, col], mode='dir', angle=np.pi / 2, width=5 * k, puff=0.4, shadow=0.15, edge_wobble=0.1, fuzz=0.2)

    def dome(cx, base, rx, h, ring=True):
        m = W.spoly(S, P([(cx - rx, base), (cx - rx * 0.96, base - h * 0.5), (cx - rx * 0.62, base - h * 0.88), (cx, base - h),
                          (cx + rx * 0.62, base - h * 0.88), (cx + rx * 0.96, base - h * 0.5), (cx + rx, base), (cx, base + 6)]))
        sc.yarn(m, DOME, mode='radial', center=(cx * k, (base - h * 1.9) * k), width=10 * k, order='random', puff=2.6, shadow=0.55,
                edge_wobble=0.15, jitter=0.1)
        if ring:
            sc.yarn(W.rect(S, B(cx - rx - 8, base - 6, cx + rx + 8, base + 12), 8 * k), WHITE, mode='dir', angle=0, width=6 * k, order='random',
                    puff=1.7, shadow=0.4)

    # ---- the village climbing the ridge: small white cubes with a few pastel ones
    pastel = ['#F2C9A6', '#F6DEB0', '#C9DCF0', '#F0B8A0']
    for _ in range(46):
        x, y = rng.uniform(740, 1350), rng.uniform(250, 470)
        if y > 250 + (1350 - x) * 0.34:
            w_, h_ = rng.uniform(38, 80), rng.uniform(28, 54)
            box(x, y, x + w_, y + h_, WHITE if rng.random() < 0.78 else [pastel[rng.integers(4)]] * 2, r=7, puff=1.1, shadow=0.42)
            if rng.random() < 0.6:
                arch(x + w_ * 0.5, y + h_ * 0.45, 9, 12, OPEN2)

    # ---- upper church with its own blue dome
    box(1040, 300, 1230, 430)
    for x in (1078, 1128, 1186):
        arch(x, 334, 16, 40)
    box(1056, 262, 1204, 310, r=8)
    dome(1130, 266, 80, 78)
    sc.yarn(W.union(W.rect(S, B(1127, 170, 1133, 196), 2 * k), W.rect(S, B(1120, 177, 1140, 183), 2 * k)), '#FFFFFF', mode='contour', width=3.5 * k,
            puff=1.4, shadow=0.3, fuzz=0.2)
    box(1060, 420, 1330, 560, [WHITE[1], WHITE[2], WHITE[0]])
    arch(1118, 470, 22, 50)

    # ---- terraces and walls stepping down
    box(1090, 540, 1200, 720, [WHITE[1], WHITE[0], WHITE[2]])
    box(1180, 540, 1370, 700, [WHITE[2], WHITE[1], '#E2DDD0'])
    box(780, 660, 1140, 800)
    box(1100, 700, 1370, 860, [WHITE[1], WHITE[2], WHITE[0]])
    sc.yarn(W.spoly(S, P([(800, 720), (840, 660), (920, 632), (1000, 660), (1040, 720), (920, 730)])), WHITE, mode='contour', width=9 * k, puff=2.0,
            shadow=0.45)                                                                # barrel vault
    for x, y in ((1240, 600), (1300, 600), (1220, 760), (1290, 760)):
        arch(x, y, 20, 44, OPEN2 if y > 700 else OPEN)

    # ---- the great dome on its drum
    box(828, 486, 1108, 690, WHITE, r=14, puff=1.6)
    for x in (880, 946, 1046):
        arch(x, 560, 22, 52)
    dome(968, 490, 134, 138)

    # ---- bell tower: arcades, a bell, a small ribbed dome
    box(616, 600, 792, 760, WHITE, r=12)
    box(636, 468, 772, 612, [WHITE[0], WHITE[3], WHITE[1]], r=10, puff=1.6)
    for x in (670, 704, 738):
        arch(x, 508, 22, 74, '#6E5A54')
    for x in (660, 748):
        arch(x, 652, 30, 78, '#6E5A54')
    sc.yarn(W.spoly(S, P([(690, 664), (696, 640), (704, 632), (712, 640), (718, 664), (704, 670)])), ['#8A6A3A', '#A8844A'], mode='contour', width=4.5 * k,
            puff=1.8, shadow=0.4)
    dome(704, 470, 64, 78)
    sc.yarn(W.union(W.rect(S, B(701, 366, 707, 394), 2 * k), W.rect(S, B(694, 374, 714, 380), 2 * k)), '#FFFFFF', mode='contour', width=3.5 * k, puff=1.4,
            shadow=0.3, fuzz=0.2)

    # ---- parasols, a pot of flowers
    for x, y, r in ((1110, 700, 62), (1330, 388, 70)):
        sc.yarn(W.rect(S, B(x - 2.5, y, x + 2.5, y + 70), 2 * k), '#8A7A6A', mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.15, edge_wobble=0)
        sc.yarn(W.spoly(S, P([(x - r, y + 8), (x - r * 0.5, y - r * 0.3), (x, y - r * 0.42), (x + r * 0.5, y - r * 0.3), (x + r, y + 8), (x, y + 2)])),
                [CREAM[1], CREAM[3], '#FFFFFF'], mode='radial', center=(x * k, (y - r * 1.4) * k), width=8 * k, order='cycle', puff=1.9, shadow=0.5)
    for x, y in ((1190, 690), (1206, 672), (1178, 668)):
        sc.yarn(W.ellipse(S, B(x - 9, y - 9, x + 9, y + 9)), ['#D8405A', '#F08098'][x % 2], mode='spiral', width=4 * k, puff=1.8, shadow=0.35)

    # ---- foreground: warm plaster wall sweeping across, and a round chimney
    wall = W.spoly(S, P([(140, 1100), (300, 930), (560, 900), (760, 820), (1000, 770), (1240, 790), (1300, 860), (1280, 1100)]))
    sc.yarn(wall, CREAM, mode='contour', width=13 * k, order='random', stitch=110 * k, puff=1.6, shadow=0.6, edge_wobble=0.4)
    sc.yarn(W.rect(S, B(334, 716, 556, 920), 40 * k), CREAM, mode='dir', angle=0.0, width=12 * k, order='random', stitch=90 * k,
            wave=(6 * k, 260 * k), puff=2.4, shadow=0.6, edge_wobble=0.3)
    sc.yarn(W.ellipse(S, B(336, 690, 554, 760)), [CREAM[3], CREAM[1], CREAM[0]], mode='contour', width=10 * k, puff=1.6, shadow=0.4)
    sc.yarn(W.spoly(S, P([(376, 724), (372, 660), (410, 632), (430, 606), (450, 606), (466, 632), (512, 660), (508, 724)])), [CREAM[3], CREAM[1], CREAM[2]],
            mode='contour', width=9 * k, puff=1.9, shadow=0.5)
    arch(442, 690, 56, 30, '#8A7A5A')
    rocks = W.spoly(S, P([(1130, 1100), (1170, 960), (1290, 800), (1360, 790), (1380, 860), (1380, 1100)]))
    sc.yarn(rocks, [WHITE[1], WHITE[2], SHADE, WHITE[0], '#E6E0D0'], mode='contour', width=13 * k, order='random', stitch=90 * k, puff=1.8, shadow=0.6,
            edge_wobble=0.6)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1350x1080')
    ap.add_argument('--seed', type=int, default=33)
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
