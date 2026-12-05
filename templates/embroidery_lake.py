"""Yarn-embroidery landscape: lake at dusk. Example scene for yarn.py.

  python templates/embroidery_lake.py out.png [--size 1080x1350] [--seed 5]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob


ridge = W.ridge


def build(Wd=1080, Hd=1350, seed=5):
    sc = Y.Hoop(Wd, Hd, cloth='#f3d9cf', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    full = lambda y0, y1: W.rect(S, (-20, y0 * k, Wd + 20, y1 * k))  # noqa: E731

    # sky: horizontal brick-stitched rows, colour drifting from rose to butter
    sky = ['#e7a9b4', '#e7a9b4', '#d9a2c4', '#c9a0d0', '#eab0a6', '#f2b98f', '#f0a078', '#e88f8a',
           '#c58fb8', '#b98fc6', '#f0b494', '#f5c98a', '#f7d98e', '#f3c07e', '#f2a57a', '#f6d79a']
    sc.yarn(full(-20, 820), sky, mode='dir', angle=0.0, width=17 * k, stitch=150 * k, order='bands', band=3,
            shadow=0, puff=0, wobble=1.2, wave=(34 * k, 560 * k), jitter=0.14, edge_wobble=0)

    # sun: one coiled strand
    sc.yarn(W.ellipse(S, (610 * k, 150 * k, 930 * k, 470 * k)), ['#ef7d2a'], mode='spiral', width=17 * k,
            puff=1.2, jitter=0.2, edge_wobble=0.25)

    # rainbow-edged cloud + plain clouds: short stitches running round the outline
    rb = ['#fbf8f1', '#f3a6a0', '#b99ad6', '#7fcfc4', '#f3cf6b', '#fbf8f1']
    for (cx, cy, rx, ry, n), cols in (((300, 300, 235, 150, 6), rb), ((880, 610, 190, 110, 5), ['#fbf8f1', '#f3cf6b', '#fbf8f1']),
                                      ((120, 640, 150, 90, 4), ['#fbf8f1'])):
        cm = blob(S, cx * k, cy * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, Y.band_colors(cm, cols, 15 * k), Y.contour_field(cm), per='stitch', width=15 * k,
                    length=34 * k, puff=1.6, jitter=0.06)

    # mountains and hills: strands run parallel to each rolling crest
    for ys, base, cols in (([700, 560, 690, 600, 520, 660, 740], 990, ['#b79bd3', '#a98bc8', '#c3a9dc']),
                           ([830, 800, 720, 790, 850, 770, 800], 1010, ['#e9dca0', '#dccf8e', '#f0e4b0']),
                           ([880, 840, 885, 910, 860, 835, 880], 1030, ['#9fba6a', '#8dab5c', '#b3c97c'])):
        sc.yarn(ridge(S, [v * k for v in ys], base * k), cols, mode='contour', width=15 * k, order='random',
                stitch=130 * k, puff=0.9)
    for tx, ty, ts in ((120, 890, 1.0), (190, 900, 0.8), (930, 870, 1.1), (1010, 885, 0.85)):
        sc.yarn(Y.petal(S, tx * k, ty * k, -np.pi / 2, 120 * ts * k, 62 * ts * k), ['#2f6b4a', '#3d7d55'], mode='contour',
                width=9 * k, order='random', shadow=0.4, puff=1.4)

    # lake: wavy rows with white ripples
    lake = ['#2f8f96', '#57b3b0', '#3fa1a3', '#8fd3cc', '#2a7f8c', '#eef6f1', '#57b3b0', '#3fa1a3']
    sc.yarn(full(905, 1180), lake, mode='dir', angle=0.03, width=14 * k, stitch=140 * k, order='cycle',
            wobble=1.5, puff=0.2, shadow=0.3, wave=(20 * k, 330 * k))
    # meadow in front: upright stitches, then flowers
    sc.yarn(ridge(S, [v * k for v in (1150, 1085, 1150, 1190, 1120, 1080, 1140)], 1400 * k),
            ['#8fb062', '#a6c274', '#7fa257', '#b9cf85'], mode='dir', angle=np.pi / 2 - 0.25, width=13 * k,
            stitch=85 * k, order='random', puff=0.6, wave=(22 * k, 260 * k))
    stems = [(150, 1230), (330, 1290), (520, 1215), (700, 1280), (880, 1220), (1000, 1300)]
    for x, y in stems:
        sc.yarn(W.spoly(S, [((x - 5) * k, y * k), ((x + 5) * k, y * k), ((x + 22) * k, 1300 * k), ((x + 12) * k, 1370 * k), ((x + 2) * k, 1370 * k), ((x + 10) * k, 1300 * k)]),
                '#3d7d55', mode='dir', angle=np.pi / 2, width=6 * k, shadow=0.25, edge_wobble=0.2)
    cols = ['#d94f3d', '#f4a7b0', '#fbf8f1', '#b99ad6', '#f29a3c', '#f6d25e']
    for i, (x, y) in enumerate(stems):
        Y.flower(sc, x * k, y * k, (62 + 14 * (i % 3)) * k, cols[i % len(cols)],
                 centre='#f2c94c' if i != 5 else '#e8743b', n=5 + i % 2, rot=i * 0.7)
    for x, y, c in ((60, 1320, '#f4a7b0'), (430, 1335, '#f6d25e'), (610, 1325, '#b99ad6'), (800, 1335, '#fbf8f1'),
                    (960, 1210, '#f4a7b0'), (250, 1195, '#f6d25e')):
        Y.flower(sc, x * k, y * k, 36 * k, c, n=5, rot=x * 0.01)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=5)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    sc = build(Wd, Hd, a.seed)
    Y.finish(sc.render(), np.random.default_rng(0)).save(a.out)
    print('wrote', a.out)
