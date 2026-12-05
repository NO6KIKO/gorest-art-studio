"""Swirling night sky in chunky yarn stitches (flow-field stitches). Example for yarn.stitches().

  python templates/swirl_night.py out.png [--size 1080x1350] [--seed 3]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
ridge = W.ridge


def build(Wd=1080, Hd=1350, seed=3):
    sc = Y.Hoop(Wd, Hd, cloth='#16264f', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    vort = [(470 * k, 470 * k, 190 * k, 1.0), (800 * k, 700 * k, 120 * k, -1.0), (160 * k, 760 * k, 110 * k, 1.0)]
    fld = Y.flow_field(S, base=-0.08, vortices=vort, rng=rng, turbulence=0.5)
    light, dark = ['#a9c8ec', '#dfeaf5', '#7fb0e0', '#f3e3a0', '#8fb7e6'], ['#1d3475', '#27479a', '#3160b8', '#22408a', '#2b55aa']

    def sky_col(x, y):
        p = max(np.exp(-((x - vx) ** 2 + (y - vy) ** 2) / (2 * (R * 1.25) ** 2)) for vx, vy, R, _ in vort)
        p = max(p, 0.55 * np.exp(-((y - 800 * k) / (70 * k)) ** 2))          # pale band above the hills
        return (light if rng.random() < p * 0.95 else dark)[rng.integers(5)]

    sc.stitches(W.rect(S, (-20, -20, Wd + 20, 1000 * k)), sky_col, fld, width=15 * k, length=30 * k, shadow=0,
                puff=0, edge_wobble=0)

    # moon and stars: coiled yarn, pale ring to warm centre
    sc.yarn(W.ellipse(S, (800 * k, 90 * k, 1010 * k, 300 * k)), ['#f7f0cf', '#f6e7a6', '#f3d369', '#eeb83a', '#eeb83a'],
            mode='contour', width=15 * k, puff=1.4, stitch=40 * k, edge_wobble=0.3)
    for x, y, r in ((130, 130, 52), (330, 90, 40), (620, 150, 46), (120, 430, 44), (720, 420, 38), (930, 480, 50),
                    (300, 660, 36), (560, 800, 42)):
        sc.yarn(W.ellipse(S, ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k)), ['#f3f1e4', '#f6e7a6', '#f2c230'],
                mode='contour', width=max(9, r * 0.3) * k, puff=1.5, stitch=26 * k, edge_wobble=0.3, shadow=0.35)

    # hills: stitches follow each ridge line
    for ys, base, cols in (([850, 760, 850, 740, 800, 880, 790], 1150, ['#2c4f9c', '#3b68b5', '#5a86c9', '#27479a']),
                           ([970, 900, 880, 960, 1000, 930, 900], 1250, ['#3f8fa0', '#2f7c8c', '#5aa9ad', '#2b6c86']),
                           ([1100, 1030, 1080, 1130, 1070, 1040, 1100], 1400, ['#3c8f7a', '#2f7566', '#59a88a', '#4a9c70'])):
        hm = ridge(S, [v * k for v in ys], base * k)
        sc.stitches(hm, cols, Y.contour_field(hm), width=14 * k, length=30 * k, puff=0.7)

    # village lights: rounded cottages
    for x, y, w_, h_, roof in ((560, 1075, 92, 62, '#c23b2e'), (700, 1090, 70, 50, '#d9642b'), (860, 1070, 100, 66, '#b5332b')):
        sc.yarn(W.rect(S, (x * k, (y - h_) * k, (x + w_) * k, y * k), 14 * k), ['#f2c230', '#f6d75e'], mode='contour',
                width=9 * k, order='random', stitch=30 * k, puff=0.8, edge_wobble=0.4)
        rm = W.spoly(S, [((x - 16) * k, (y - h_ + 10) * k), ((x + w_ * 0.2) * k, (y - h_ - 40) * k),
                         ((x + w_ / 2) * k, (y - h_ - 62) * k), ((x + w_ * 0.8) * k, (y - h_ - 40) * k),
                         ((x + w_ + 16) * k, (y - h_ + 10) * k), ((x + w_ / 2) * k, (y - h_ + 16) * k)])
        sc.stitches(rm, [roof], Y.contour_field(rm), width=11 * k, length=20 * k, puff=1.4, edge_wobble=0.8)

    # tall dark tree in front: a flame shape, stitches licking upwards
    tree = W.spoly(S, [(175 * k, 1300 * k), (120 * k, 1120 * k), (190 * k, 900 * k), (160 * k, 700 * k), (245 * k, 520 * k),
                       (235 * k, 380 * k), (290 * k, 250 * k), (325 * k, 420 * k), (300 * k, 560 * k), (390 * k, 720 * k),
                       (360 * k, 900 * k), (450 * k, 1100 * k), (400 * k, 1300 * k)])
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    tf = -np.pi / 2 + 0.55 * np.sin(yy / (95 * k) + xx / (70 * k)) + (W.noise(Hd, Wd, 120, rng) - 0.5) * 0.5
    sc.stitches(tree, ['#3b3222', '#4a3d28', '#2f3d2a', '#55452b', '#27331f'], tf, width=15 * k, length=40 * k,
                puff=1.5, edge_wobble=1.2, shadow=0.5)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    Y.finish(build(Wd, Hd, a.seed).render(), np.random.default_rng(0)).save(a.out)
    print('wrote', a.out)
