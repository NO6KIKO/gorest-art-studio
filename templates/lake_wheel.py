"""A white big wheel on a lakeside quay under a wooded mountain, as a yarn painting.

  python templates/lake_wheel.py out.png [--size 1080x1350] [--seed 18] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKYS = ['#8FBFE6', '#A6CEEE', '#BFDDF4', '#D6E9F6', '#E6F0F4']
WHITE, IVORY, PALE, STEEL = '#FFFFFF', '#F4F2EA', '#DCE8EE', '#B9C9D2'
MT = ['#2C5650', '#38685C', '#244A48', '#427666', '#30605A']
DGREEN = ['#1F4A38', '#2A5C42', '#1A3E32', '#356C4A']
LGREEN = ['#6FA04A', '#86B458', '#5C9044', '#9CC466']
LAKE = ['#2A93A8', '#44AEC0', '#66C2CE', '#2484A0', '#8AD4DA', '#3AA2B4']
RED, STONE, STONE2, STONE3, ROOFG, TRUNK = '#D0342C', '#A9ADA6', '#8E948E', '#C2C5BC', '#6A7078', '#3A2E28'


def build(Wd=1080, Hd=1350, seed=18):
    sc = Y.Hoop(Wd, Hd, cloth='#A6CEEE', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    G = 1010

    sc.stitches(W.rect(S, B(-20, -20, 1100, 900)), lambda x, y: SKYS[int(np.clip(y / (800 * k) * 4 + rng.normal(0, 0.5), 0, 4))],
                Y.wave_field(S, -0.1, 0.5, 360 * k, rng), width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    for x, y, rx, ry, n in ((760, 120, 300, 70, 7), (220, 90, 220, 50, 6), (980, 250, 160, 44, 5)):
        cm = blob(S, x * k, y * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, [WHITE, IVORY, '#EEF4F8'], Y.wave_field(S, -0.1, 0.5, 240 * k, rng), width=13 * k, length=30 * k, puff=0.8, shadow=0.15,
                    edge_wobble=1.6, jitter=0.03)

    # ---- the mountain, with a pale band of cliff
    xs = np.linspace(-40, 1120, 8)
    mt = W.poly(S, P([(-40, 900)] + W.smooth(list(zip(xs, [640, 600, 520, 420, 330, 280, 250, 235])), closed=False, n=20) + [(1120, 900)]))
    sc.stitches(mt, MT, Y.contour_field(mt), width=12 * k, length=28 * k, puff=0.9, shadow=0.4)
    sc.yarn(W.ribbon(S, P([(520, 500), (700, 430), (880, 405), (1110, 380)]), np.linspace(10, 30, 49) * k), ['#93A69C', '#A9B8AC', '#7F958C'],
            mode='contour', width=7 * k, order='random', puff=0.7, shadow=0.25, edge_wobble=1.0)

    lawn = W.rect(S, B(-20, 870, 1100, G + 6), 10 * k)                                 # parkland between mountain and quay
    sc.stitches(lawn, ['#5E8E4C', '#6E9C56', '#4E7E46', '#7FAA62'], Y.wave_field(S, 0.0, 0.6, 220 * k, rng), width=11 * k, length=26 * k,
                puff=0.4, shadow=0.3)

    # ---- buildings on the quay
    sc.yarn(W.spoly(S, P([(520, 800), (530, 690), (640, 640), (760, 650), (800, 700), (800, 800)])), [WHITE, IVORY, PALE], mode='contour',
            width=9 * k, order='random', puff=1.3, shadow=0.4)
    sc.yarn(W.rect(S, B(650, 720, 810, 900), 6 * k), ['#E9E2CE', '#DDD5BE', '#F2ECDA'], mode='dir', angle=0, width=9 * k, order='random',
            stitch=50 * k, puff=0.9, shadow=0.45)
    sc.yarn(W.poly(S, P([(636, 728), (700, 678), (790, 678), (826, 728)])), [ROOFG, '#5A606A', '#7A8088'], mode='dir', angle=0, width=7 * k,
            order='random', puff=1.3, shadow=0.4)
    for wy in (748, 800):
        for wx in range(668, 800, 34):
            sc.yarn(W.rect(S, B(wx, wy, wx + 14, wy + 24), 3 * k), ['#3A4450', '#4A5664'], mode='dir', angle=np.pi / 2, width=4 * k, order='random',
                    puff=0.6, shadow=0.15, fuzz=0.2)
    sc.yarn(W.rect(S, B(960, 600, 1100, 700), 6 * k), [WHITE, IVORY, PALE], mode='dir', angle=0, width=9 * k, order='random', stitch=50 * k,
            puff=0.9, shadow=0.4)

    # ---- the wheel
    cx, cy, R = 330, 560, 300
    for s_, top in ((-1, 0), (1, 0), (-0.45, 0.5), (0.45, 0.5)):                      # A-frame legs behind the rim
        sc.yarn(W.ribbon(S, P([(cx + s_ * 8, cy), (cx + s_ * 170, G)]), 14 * k), [WHITE, IVORY, STEEL], mode='contour', width=5 * k, puff=1.4,
                shadow=0.4, edge_wobble=0.15)
    for i in range(12):
        a = i * np.pi / 12
        dx, dy = np.cos(a) * (R - 4), np.sin(a) * (R - 4)
        nx, ny = -np.sin(a) * 2.6, np.cos(a) * 2.6
        sc.yarn(W.poly(S, P([(cx - dx - nx, cy - dy - ny), (cx + dx - nx, cy + dy - ny), (cx + dx + nx, cy + dy + ny), (cx - dx + nx, cy - dy + ny)])),
                [WHITE, IVORY], mode='dir', angle=a, width=5 * k, shadow=0.2, puff=0.7, edge_wobble=0.1, fuzz=0.3)
    for r_, wd, cols in ((R, 20, [WHITE, IVORY, STEEL]), (R - 46, 10, [IVORY, WHITE]), (R * 0.45, 8, [IVORY, PALE])):
        ring = np.clip(W.ellipse(S, B(cx - r_, cy - r_, cx + r_, cy + r_)) - W.ellipse(S, B(cx - r_ + wd, cy - r_ + wd, cx + r_ - wd, cy + r_ - wd)), 0, 1)
        sc.yarn(ring, cols, mode='contour', width=min(wd / 2, 7) * k, puff=1.5, shadow=0.4, edge_wobble=0.15)
    for i in range(16):                                                                 # gondolas hang upright
        a = i * np.pi / 8 + 0.2
        gx, gy = cx + np.cos(a) * R, cy + np.sin(a) * R
        sc.yarn(W.rect(S, B(gx - 2, gy - 2, gx + 2, gy + 16), 2 * k), STEEL, mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.15, edge_wobble=0)
        sc.yarn(W.rect(S, B(gx - 17, gy + 12, gx + 17, gy + 44), 9 * k), [PALE, WHITE, '#C4DCEA'], mode='contour', width=6 * k, puff=1.7,
                shadow=0.45, edge_wobble=0.2)
        sc.yarn(W.rect(S, B(gx - 10, gy + 18, gx + 10, gy + 28), 3 * k), '#7FA8C4', mode='dir', angle=0, width=4 * k, puff=0.6, shadow=0.1, fuzz=0.2)
    sc.yarn(W.rect(S, B(cx - 36, cy - 36, cx + 36, cy + 36), 6 * k), [RED, '#DC463C', RED], mode='contour', width=7 * k, puff=1.8, shadow=0.5,
            edge_wobble=0.15)
    sc.yarn(W.union(W.rect(S, B(cx - 7, cy - 22, cx + 7, cy + 22), 2 * k), W.rect(S, B(cx - 22, cy - 7, cx + 22, cy + 7), 2 * k)), WHITE,
            mode='contour', width=5 * k, puff=1.4, shadow=0.3, edge_wobble=0.1)
    for fx, fy in ((120, 468), (168, 448)):
        sc.yarn(W.rect(S, B(fx, fy, fx + 26, fy + 22), 3 * k), [RED, '#E8B23C'][fx > 150], mode='dir', angle=0, width=5 * k, puff=1.2, shadow=0.3)

    # ---- trees: one big dark one, a row of clipped light-green ones
    def tree(x, y, r, cols, trunk_to):
        sc.yarn(W.ribbon(S, P([(x, y + r * 0.3), (x + 4, (y + trunk_to) / 2), (x, trunk_to)]), max(8, r * 0.1) * k), [TRUNK, '#4E3E34'], mode='dir',
                angle=np.pi / 2, width=5 * k, order='random', puff=1.3, shadow=0.35, edge_wobble=0.2)
        bm = blob(S, x * k, y * k, r * k, r * 0.86 * k, rng, 6)
        sc.add(Y.loops(bm, cols, Y.contour_field(bm), rng, width=max(8, r * 0.1) * k, puff=2.0, jitter=0.1), 0.5, 0.5)

    tree(900, 700, 210, DGREEN, G)
    tree(1060, 860, 120, DGREEN, G)
    for x, y, r in ((30, 900, 110), (250, 900, 100), (455, 880, 105), (640, 905, 90), (-30, 760, 120)):
        tree(x, y, r, LGREEN, G)
    for x in (760, 830, 980):
        bm = blob(S, x * k, (G - 26) * k, 54 * k, 34 * k, rng, 4)
        sc.add(Y.loops(bm, LGREEN[:2] + DGREEN[1:3], Y.contour_field(bm), rng, width=8 * k, puff=1.6), 0.5, 0.4)

    # ---- quay: railing, stone wall, mooring posts; then the lake
    sc.yarn(W.rect(S, B(-20, G - 26, 1100, G - 18), 3 * k), [STEEL, '#8A98A2'], mode='dir', angle=0, width=4.5 * k, order='random', puff=1.2, shadow=0.3)
    for x in range(10, 1080, 30):
        sc.yarn(W.rect(S, B(x - 2, G - 28, x + 2, G + 4), 2 * k), '#8A98A2', mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.15, edge_wobble=0, fuzz=0.2)
    sc.yarn(W.rect(S, B(-20, G, 1100, 1110), 6 * k), [STONE, STONE2, STONE3, STONE], mode='dir', angle=0.0, width=11 * k, order='random',
            stitch=64 * k, puff=1.0, shadow=0.5, edge_wobble=0.2)
    for x in (215, 420, 800, 830):
        sc.yarn(W.rect(S, B(x - 10, G - 30, x + 10, 1118), 6 * k), [IVORY, STEEL, WHITE], mode='dir', angle=np.pi / 2, width=6 * k, order='random',
                puff=2.0, shadow=0.45, edge_wobble=0.2)
    sc.yarn(W.rect(S, B(-20, 1104, 1100, 1370)), LAKE, mode='dir', angle=0.0, width=13 * k, stitch=140 * k, order='random', wave=(20 * k, 300 * k),
            puff=0, shadow=0.35, edge_wobble=0)
    for _ in range(70):
        x, y = rng.uniform(0, 1080), rng.uniform(1130, 1340)
        w_ = rng.uniform(14, 46)
        sc.yarn(W.ellipse(S, B(x - w_, y - 5, x + w_, y + 5)), [WHITE, '#DFF4F4', '#BFE8EA'][rng.integers(3)], mode='dir', angle=rng.uniform(-0.15, 0.15),
                width=5 * k, puff=0.8, shadow=0.18, edge_wobble=0.5)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=18)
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
