"""3D crochet strawberries and a ball of yarn on a knitted table. Example for wool3d.py.

  python templates/crochet_berries_3d.py out.png [--size 1080x1350] [--seed 11]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import wool3d as D  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob


def strawberry(sc, cx, top, r, depth, body=('#e8583f', '#ee6a4c', '#e04f3a'), stitch=None, seeds=True):
    S, rng = sc.size, sc.rng
    stitch = stitch or max(8, r * 0.105)
    obj = D.Revolve(S, cx, top, D.berry_profile(r))
    bx, by = obj.project(obj.T, 0)
    sc.add(D.ground_shadow(S, cx, by + r * 0.05, r * 0.95, r * 0.22), depth, shadow=0)
    sc.add(obj.render(list(body), rng, tex='crochet', stitch=stitch), depth, shadow=0.25)
    if seeds:
        for ti in np.linspace(0.2, 0.86, 6):
            nth = max(2, int(round(5 * obj.R(ti * obj.T) / r)))
            for th in np.linspace(-1.0, 1.0, nth) + rng.uniform(-0.12, 0.12):
                t = (ti + rng.uniform(-0.03, 0.03)) * obj.T
                x, y = obj.project(t, th)
                sr = max(2.5, r * 0.035) * np.cos(th) ** 0.5
                sc.felt(W.ellipse(S, (x - sr * 0.8, y - sr * 1.2, x + sr * 0.8, y + sr * 1.2)), '#f7e7b2', depth,
                        shadow=0.3, wobble=0.3, fuzz=0.3, puff=1.5)
    # calyx: yarn-stitched leaves fanning out from the crown, plus a stem
    kx, ky = obj.project(obj.T * 0.04, 0)
    n = 7
    for i in range(n):
        a = np.pi * (0.04 + 0.92 * i / (n - 1))                       # fan across the front
        ang = np.arctan2(np.sin(a) * 0.55 + 0.25, np.cos(a))
        L = r * (0.62 if i % 2 else 0.5)
        sc.yarn(Y.petal(S, kx - np.cos(a) * r * 0.05, ky - r * 0.06, ang, L, r * 0.3), ['#5f9a4a', '#6dab55', '#4f8a40'],
                mode='dir', angle=ang, width=max(4, r * 0.055), order='random', puff=1.6, shadow=0.4, depth=depth,
                edge_wobble=0.3, fuzz=1.0)
    sc.yarn(W.rect(S, (kx - r * 0.07, ky - r * 0.42, kx + r * 0.07, ky - r * 0.02), r * 0.06), ['#5f9a4a', '#4f8a40'],
            mode='dir', angle=np.pi / 2, width=max(4, r * 0.05), order='random', puff=2.0, depth=depth, edge_wobble=0.2)


class Stage(W.Scene):
    def yarn(self, mask, colors, shadow=0.42, depth=0.5, name=None, **kw):
        self.add(Y.yarn(mask, colors, self.rng, **kw), depth, shadow, name)


def build(Wd=1080, Hd=1350, seed=11):
    rng0 = np.random.default_rng(seed)
    sc = Stage(Wd, Hd, seed=seed, focus=0.55, dof=9.0, bg=W.sky((Wd, Hd), '#2f8ea3', '#8fd0d2', rng0))
    S, rng, k = sc.size, sc.rng, Wd / 1080
    for cx, cy, rx in ((230, 170, 210), (860, 380, 230), (520, 520, 150)):
        sc.felt(blob(S, cx * k, cy * k, rx * k, 95 * k, rng), '#fbfaf6', 0.0, shadow=0)
    sc.felt(blob(S, 150 * k, 930 * k, 300 * k, 170 * k, rng, 6), '#7fb7a0', 0.2, shadow=0.2)
    sc.felt(blob(S, 960 * k, 950 * k, 280 * k, 150 * k, rng, 6), '#6aa890', 0.25, shadow=0.2)

    hz = 900 * k
    sc.knit(W.rect(S, (-10, 960 * k, Wd + 10, Hd + 10)), '#e9f1ea', 0.55, shadow=0.3,
            uv=W.ground_uv(S, hz, stitch_px=64 * k, row_ratio=1.1), fuzz=0.9)

    # yarn ball behind, small berries, hero berry in focus
    ball = D.Revolve(S, 850 * k, 800 * k, D.ball_profile(125 * k))
    sc.add(D.ground_shadow(S, 850 * k, 1040 * k, 125 * k, 28 * k), 0.42, shadow=0)
    sc.add(ball.render(['#f3c9a6', '#f0bd95', '#f6d3b5'], rng, tex='coil', stitch=22 * k, row=15 * k), 0.42, shadow=0.25)
    strawberry(sc, 180 * k, 830 * k, 92 * k, 0.45)
    strawberry(sc, 500 * k, 420 * k, 300 * k, 0.55)
    strawberry(sc, 900 * k, 1040 * k, 112 * k, 0.72, body=('#f0a37c', '#f3b08a', '#ec9670'))
    strawberry(sc, 120 * k, 1130 * k, 130 * k, 0.9, seeds=False)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=11)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    W.finish(build(Wd, Hd, a.seed).render(), np.random.default_rng(0), tilt=(0.1, 0.12)).save(a.out)
    print('wrote', a.out)
