"""Mixed-technique tapestry poster with yarn lettering: woven text panel, stitched sky,
snow mountains, autumn hills, raised flowers. Palette: tapestry_earth.

  python templates/tapestry_poster.py out.png [--title "好事\\n慢慢来"] [--caption "GOOD THINGS TAKE TIME"]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
ridge = W.ridge
blob = W.blob

NAVY, DENIM, BLUE, PALE = '#2F4A6B', '#3F628A', '#5E86A8', '#9DB7CC'
CREAM, IVORY, SAND = '#EDE3CC', '#F6EFDF', '#D9C8A4'
MUST, GOLD, RUST, BRICK, BROWN, BARK, OLIVE, MOSS = '#C8922E', '#E0B04A', '#A8482A', '#8A3A24', '#6B3A22', '#4A2A1A', '#7C8A4A', '#5C6B3A'


def build(title, caption, Wd=1080, Hd=1350, seed=8):
    sc = Y.Hoop(Wd, Hd, cloth=NAVY, seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731

    # sky: rolling denim rows, with a few rows of pale running stitch
    sc.yarn(W.rect(S, B(-20, -20, 1100, 900)), [DENIM, BLUE, DENIM, NAVY, BLUE, '#4E7499', DENIM, PALE, BLUE, DENIM], mode='dir',
            angle=0.0, width=13 * k, stitch=90 * k, order='cycle', wave=(18 * k, 420 * k), shadow=0, puff=0, edge_wobble=0)
    sc.yarn(W.ellipse(S, B(800, 40, 1010, 250)), [MUST, GOLD, MUST], mode='spiral', width=12 * k, puff=1.4, edge_wobble=0.25)
    for cx, cy, rx, ry in ((930, 300, 170, 50), (640, 120, 150, 42), (760, 520, 190, 48), (1010, 640, 140, 44)):
        cm = blob(S, cx * k, cy * k, rx * k, ry * k, rng, 6)
        sc.add(Y.loops(cm, [IVORY, CREAM, '#FFFFFF'], Y.contour_field(cm), rng, width=12 * k, puff=1.8, jitter=0.05), 0.5, 0.45)

    # snow mountains: stitches lie along the slopes, snow line zigzags
    for ys, base, snow, lo in (([700, 560, 660, 520, 640, 600, 700], 1010, 70, [NAVY, DENIM, '#25405E']),
                               ([820, 760, 640, 760, 700, 780, 840], 1040, 50, [DENIM, BLUE, NAVY])):
        m = ridge(S, [v * k for v in ys], base * k)
        top = np.argmax(m > 0.5, axis=0).astype(np.float32)

        def col(x, y, top=top, snow=snow, lo=lo):
            h = y - top[int(np.clip(x, 0, Wd - 1))]
            edge = (snow + 34 * np.sin(x / (19 * k)) + 18 * np.sin(x / (7 * k))) * k
            if h < edge:
                return [IVORY, '#FFFFFF', CREAM][rng.integers(3)]
            if h < edge + 40 * k and rng.random() < 0.4:
                return PALE
            return lo[rng.integers(len(lo))]

        sc.stitches(m, col, Y.contour_field(m), per='stitch', width=12 * k, length=30 * k, puff=1.0, shadow=0.45)

    # autumn hills
    for ys, base, cols in (([930, 900, 860, 900, 940, 880, 860], 1100, [MUST, GOLD, '#B9822A', OLIVE]),
                           ([1010, 960, 990, 1040, 990, 950, 1000], 1200, [RUST, '#BC5A30', BRICK, '#B5522E']),
                           ([1120, 1060, 1100, 1150, 1090, 1050, 1110], 1400, [BROWN, '#7D4A2A', '#8A5A30', MOSS])):
        sc.yarn(ridge(S, [v * k for v in ys], base * k), cols, mode='contour', width=13 * k, order='random', stitch=110 * k, puff=0.9)
    # a pale stream winding down, bushes, two sheep
    sc.yarn(W.ribbon(S, P([(690, 1010), (760, 1080), (640, 1160), (740, 1250), (640, 1360)]), np.linspace(22, 70, 65) * k),
            [PALE, IVORY, BLUE, PALE], mode='contour', width=9 * k, puff=0.7, shadow=0.35)
    for x, y, r, c in ((560, 1010, 46, RUST), (880, 1000, 54, MUST), (960, 1090, 60, BRICK), (500, 1120, 40, OLIVE),
                       (840, 1190, 50, GOLD), (1030, 1230, 66, RUST)):
        bm = blob(S, x * k, y * k, r * k, r * 0.9 * k, rng, 5)
        sc.add(Y.loops(bm, [c, c, MUST if c != MUST else RUST], Y.contour_field(bm), rng, width=10 * k, puff=2.0), 0.5, 0.5)
        sc.yarn(W.rect(S, B(x - 4, y + r * 0.2, x + 4, y + r * 0.75), 3 * k), BARK, mode='dir', angle=np.pi / 2, width=5 * k, shadow=0.2)
    for x, y, s_ in ((900, 1300, 1.0), (790, 1320, 0.8)):
        sm = blob(S, x * k, y * k, 46 * s_ * k, 34 * s_ * k, rng, 5)
        sc.add(Y.loops(sm, [IVORY, '#FFFFFF', CREAM], Y.contour_field(sm), rng, width=9 * k, puff=2.2), 0.5, 0.5)
        sc.felt(W.ellipse(S, B(x - 58 * s_, y - 26 * s_, x - 26 * s_, y + 6 * s_)), BARK, 0.5, puff=1.4)

    # woven text panel with a looped, ragged edge
    panel = W.spoly(S, P([(-40, 250), (120, 215), (330, 235), (520, 205), (610, 300), (570, 430), (640, 560), (580, 700),
                          (430, 760), (250, 735), (90, 770), (-40, 740)]))
    sc.knit(panel, SAND, 0.5, stitch=(9 * k, 8 * k), fuzz=0.5, relief=0.8, shadow=0.5)
    inner = np.clip(panel - (Y.ndi.distance_transform_edt(panel > 0.5) > 20 * k), 0, 1)
    sc.add(Y.loops(inner, [IVORY, CREAM], Y.contour_field(panel), rng, width=11 * k, puff=1.2), 0.5, 0.35)
    tm = Y.text(S, title, 78 * k, 262 * k, 138 * k, spacing=0.08)
    sc.yarn(tm, [RUST, '#BC5A30', BRICK], mode='contour', width=7 * k, puff=2.2, shadow=0.55, edge_wobble=0.25, jitter=0.12)
    for x in range(114, 460, 44):                               # running-stitch rule
        sc.yarn(W.rect(S, B(x, 668, x + 28, 676), 4 * k), BROWN, mode='dir', angle=0, width=6 * k, shadow=0.25, edge_wobble=0.3)
    cm_ = Y.text(S, caption, 112 * k, 692 * k, 28 * k, font='DM Sans:style=Bold')
    sc.yarn(cm_, BARK, mode='contour', width=3.5 * k, puff=1.2, shadow=0.3, edge_wobble=0.1, fuzz=0.2)

    # raised flowers, leaves and berries climbing the left edge
    for x0, y0, ang, L in ((120, 1240, -1.9, 260), (160, 1100, -1.2, 230), (70, 980, -1.75, 250), (210, 1280, -0.6, 220),
                           (60, 1180, -2.5, 200), (250, 1010, -0.9, 190), (40, 860, -1.4, 210)):
        sc.yarn(Y.petal(S, x0 * k, y0 * k, ang, L * k, L * 0.36 * k), [MOSS, OLIVE, '#8E9A56'], mode='dir', angle=ang, width=8 * k,
                order='random', puff=1.6, shadow=0.55, edge_wobble=0.4)
    for x, y in ((290, 900), (320, 935), (268, 948), (305, 975), (340, 1150), (372, 1180), (330, 1195)):
        sc.yarn(W.ellipse(S, B(x - 19, y - 19, x + 19, y + 19)), [RUST, BRICK][(x + y) % 2], mode='spiral', width=7 * k, puff=2.2,
                shadow=0.55, edge_wobble=0.2)
    for x, y, r, rot in ((150, 930, 118, 0.3), (250, 1130, 128, 1.0), (95, 1255, 100, 0.1)):
        Y.flower(sc, x * k, y * k, r * k, [IVORY, CREAM][int(r) % 2], centre=MUST, n=6, rot=rot)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--title', default='好事\\n慢慢来')
    ap.add_argument('--caption', default='GOOD THINGS TAKE TIME')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=8)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    sc = build(a.title.replace('\\n', '\n'), a.caption, Wd, Hd, a.seed)
    Y.finish(sc.render(), np.random.default_rng(0)).save(a.out)
    print('wrote', a.out)
