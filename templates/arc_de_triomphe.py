"""The Arc de Triomphe on a bright winter day, as a yarn painting.

  python templates/arc_de_triomphe.py out.png [--size 1080x1350] [--seed 14] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKYS = ['#2F6FC0', '#3F82CE', '#5E9ADA', '#86B6E6', '#B4D2F0']
ST, ST2, ST3, ST4, SH, DK = '#E6D8BC', '#DACAA8', '#F1E7D0', '#CEBD9A', '#B39E7C', '#8A775A'
ROAD, ROAD2, ROAD3, WHITE, TRUNK, TWIG, TWIG2 = '#565B66', '#666C78', '#4A4F5A', '#F4F1E8', '#4A3A34', '#9A7F7A', '#B59A92'


def build(Wd=1080, Hd=1350, seed=14):
    sc = Y.Hoop(Wd, Hd, cloth='#3F82CE', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    cx, G = 540, 1030

    fld = Y.flow_field(S, base=-0.25, vortices=[(300 * k, 250 * k, 240 * k, 0.35), (850 * k, 620 * k, 220 * k, -0.35)], rng=rng, turbulence=0.5)
    sc.stitches(W.rect(S, B(-20, -20, 1100, 1060)), lambda x, y: SKYS[int(np.clip(y / (1050 * k) * 4 + rng.normal(0, 0.5), 0, 4))],
                fld, width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    for x, y, rx, ry, n in ((640, 130, 330, 90, 8), (170, 330, 210, 80, 6), (960, 360, 200, 90, 6), (330, 620, 180, 60, 5), (900, 700, 170, 60, 5)):
        cm = blob(S, x * k, y * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, Y.band_colors(cm, ['#D9E6F2', WHITE, '#FFFFFF', '#FFFFFF'], 16 * k), Y.wave_field(S, -0.25, 0.5, 240 * k, rng),
                    per='stitch', width=14 * k, length=30 * k, puff=1.2, shadow=0.22, jitter=0.04, edge_wobble=1.4)

    # distant roofs
    for x0, x1, top in ((-20, 260, 950), (820, 1100, 940)):
        sc.yarn(W.rect(S, B(x0, top, x1, G + 6), 10 * k), ['#C9C0B4', '#B8AEA2', '#D6CEC2'], mode='dir', angle=0, width=9 * k, order='random',
                stitch=50 * k, puff=0.5, shadow=0.25)
        sc.yarn(W.rect(S, B(x0, top - 16, x1, top + 6), 8 * k), ['#6E7480', '#5A606C'], mode='dir', angle=0, width=7 * k, order='random', puff=0.9, shadow=0.3)

    # ---- the arch: masonry rows, the great opening, bands of carving
    opening = W.union(W.rect(S, B(cx - 86, 660, cx + 86, G + 10)), W.ellipse(S, B(cx - 86, 574, cx + 86, 746)))
    body = np.clip(W.rect(S, B(268, 470, 812, G), 4 * k) - opening, 0, 1)
    sc.yarn(body, [ST, ST2, ST3, ST4, ST], mode='dir', angle=0.0, width=11 * k, order='random', stitch=64 * k, puff=0.9, shadow=0.55,
            edge_wobble=0.15, jitter=0.08)
    ring = np.clip(Y.ndi.binary_dilation(opening > 0.5, iterations=int(30 * k)).astype(np.float32) - opening, 0, 1) * W.rect(S, B(0, 0, 1080, G))
    sc.yarn(ring, [ST3, SH, ST3], mode='contour', width=9 * k, puff=1.6, shadow=0.45, edge_wobble=0)
    inner = np.clip(opening - Y.ndi.binary_erosion(opening > 0.5, iterations=int(20 * k)).astype(np.float32), 0, 1) * W.rect(S, B(0, 0, cx + 10, G))
    sc.yarn(inner, [SH, DK], mode='contour', width=8 * k, order='random', puff=0.6, shadow=0.2, edge_wobble=0.1)           # shaded inner wall

    def course(y0, y1, x0, x1, cols, puff=1.5):
        sc.yarn(W.rect(S, B(x0, y0, x1, y1), 5 * k), cols, mode='dir', angle=0.0, width=7 * k, order='random', stitch=40 * k, puff=puff,
                shadow=0.45, edge_wobble=0.15)

    def carved(y0, y1, x0, x1, w_=8):
        m = W.rect(S, B(x0, y0, x1, y1), 4 * k)
        sc.add(Y.loops(m, [ST3, ST, SH, ST3], Y.wave_field(S, 0.0, 0.8, 90 * k, rng), rng, width=w_ * k, puff=0.9, jitter=0.08), 0.5, 0.4)

    course(985, G + 4, 254, 826, [ST4, SH, ST2], 1.8)                 # plinth
    for x0, x1 in ((262, cx - 108), (cx + 108, 818)):                # impost band, broken by the opening
        course(640, 658, x0, x1, [ST3, ST, ST4])
    sc.yarn(W.rect(S, B(268, 280, 812, 392), 4 * k), [ST, ST2, ST3], mode='dir', angle=0.0, width=10 * k, order='random', stitch=60 * k,
            puff=0.9, shadow=0.5)                                      # attic
    for x in range(300, 800, 44):
        sc.yarn(W.ellipse(S, B(x - 14, 318, x + 14, 346)), [ST3, SH], mode='spiral', width=5 * k, band=2, puff=1.8, shadow=0.4, edge_wobble=0.15)
    course(258, 284, 256, 824, [ST3, ST4, SH], 1.8)
    carved(240, 262, 262, 818, 7)
    course(388, 408, 246, 834, [ST3, ST4, SH], 2.0)                   # cornice
    carved(408, 446, 262, 818)                                        # frieze
    course(446, 474, 252, 828, [SH, ST4, ST3], 1.9)
    for x0 in (300, 656):                                             # relief panels
        sc.yarn(W.rect(S, B(x0, 520, x0 + 124, 606), 5 * k), [ST3, SH, ST4], mode='contour', width=7 * k, puff=1.4, shadow=0.45)
        carved(534, 592, x0 + 14, x0 + 110, 7)
    for x0 in (362, 718):                                             # sculpture groups on their pedestals
        sc.yarn(W.rect(S, B(x0 - 62, 930, x0 + 62, 990), 5 * k), [ST4, ST2, SH], mode='dir', angle=0, width=8 * k, order='random', puff=1.6, shadow=0.45)
        gm = W.spoly(S, P([(x0 - 54, 935), (x0 - 60, 840), (x0 - 30, 760), (x0, 715), (x0 + 34, 760), (x0 + 58, 850), (x0 + 52, 935)]))
        sc.add(Y.loops(gm, [ST3, WHITE, ST, SH], Y.contour_field(gm), rng, width=9 * k, puff=2.4, jitter=0.08), 0.5, 0.55)

    # ---- winter trees and lamps down both sides
    def tree(x, base, h, r):
        sc.yarn(W.ribbon(S, P([(x, base), (x + 6, base - h * 0.5), (x - 4, base - h)]), np.linspace(16, 6, 33) * k * (h / 300)), [TRUNK, '#5E4A42'],
                mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=1.4, shadow=0.4, edge_wobble=0.3)
        for dx, dy, rr in ((0, -h, r), (-r * 0.6, -h * 0.82, r * 0.7), (r * 0.65, -h * 0.86, r * 0.75)):
            bm = blob(S, (x + dx) * k, (base + dy) * k, rr * k, rr * 0.85 * k, rng, 5)
            sc.add(Y.loops(bm, [TWIG, TWIG2, '#84696A', TWIG], Y.contour_field(bm), rng, width=8 * k, puff=1.5, jitter=0.1), 0.5, 0.35)

    for x, base, h, r in ((215, G, 250, 60), (150, G + 10, 330, 78), (60, G + 26, 460, 104), (865, G, 250, 60), (935, G + 10, 330, 78),
                          (1030, G + 26, 460, 104)):
        tree(x, base, h, r)
    for x, h in ((250, 150), (830, 150), (110, 260), (975, 260)):
        sc.yarn(W.rect(S, B(x - 3, G - h, x + 3, G + 14), 2 * k), '#2E2A2C', mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.2, edge_wobble=0)
        sc.yarn(W.ellipse(S, B(x - 9, G - h - 16, x + 9, G - h + 2)), [WHITE, '#F6E7B0'], mode='spiral', width=4.5 * k, puff=1.8, shadow=0.3)

    # ---- the avenue, a zebra crossing and the traffic
    sc.yarn(W.rect(S, B(-20, G, 1100, 1370)), [ROAD, ROAD2, ROAD3, ROAD, ROAD2], mode='dir', angle=0.0, width=13 * k, order='random',
            stitch=120 * k, wave=(6 * k, 420 * k), puff=0, shadow=0.35, edge_wobble=0)
    for x in range(40, 1080, 96):
        sc.yarn(W.poly(S, P([(x, 1236), (x + 52, 1236), (x + 60, 1262), (x - 4, 1262)])), [WHITE, '#E6E2D8'], mode='dir', angle=0, width=6 * k,
                order='random', puff=0.9, shadow=0.25, edge_wobble=0.3)
    for y in range(1110, 1220, 44):
        sc.yarn(W.rect(S, B(cx - 4, y, cx + 4, y + 24), 3 * k), WHITE, mode='dir', angle=np.pi / 2, width=5 * k, puff=0.8, shadow=0.2)

    def car(x, y, s, col):
        sc.yarn(W.rect(S, B(x - 34 * s, y - 52 * s, x + 34 * s, y - 20 * s), 14 * s * k), [col, col], mode='contour', width=6 * s * k, puff=1.4, shadow=0.4)
        sc.yarn(W.rect(S, B(x - 26 * s, y - 46 * s, x + 26 * s, y - 28 * s), 6 * s * k), ['#2E3948', '#40506A'], mode='dir', angle=0, width=4.5 * s * k,
                order='random', puff=0.7, shadow=0.15, edge_wobble=0.1, fuzz=0.2)
        sc.yarn(W.rect(S, B(x - 46 * s, y - 28 * s, x + 46 * s, y), 12 * s * k), [col, col], mode='contour', width=7 * s * k, puff=1.8, shadow=0.5)
        for dx in (-34, 34):
            sc.yarn(W.ellipse(S, B(x + dx * s - 7 * s, y - 20 * s, x + dx * s + 7 * s, y - 8 * s)), '#D8402E', mode='spiral', width=3.5 * k, puff=1.4,
                    shadow=0.15, fuzz=0.2)
            sc.yarn(W.ellipse(S, B(x + dx * s * 0.9 - 9 * s, y - 6 * s, x + dx * s * 0.9 + 9 * s, y + 8 * s)), '#1E1E22', mode='spiral', width=4 * k,
                    puff=1.2, shadow=0.2, fuzz=0.2)

    for x, y, s, col in ((300, 1068, 0.62, '#2E3238'), (392, 1072, 0.66, '#F1EEE6'), (470, 1066, 0.6, '#3A5A8A'), (628, 1070, 0.64, '#F1EEE6'),
                         (715, 1066, 0.6, '#8A8E96'), (790, 1074, 0.68, '#B8382C'), (330, 1150, 0.95, '#3E434C'), (800, 1140, 0.9, '#F1EEE6'),
                         (905, 1160, 1.0, '#C9463A')):
        car(x, y, s, col)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=14)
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
