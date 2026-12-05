"""Geneva from the air at dusk, as a yarn painting: rooftops, the lake and its tall fountain,
bridges, and the river running turquoise out of the lake.

  python templates/geneva_aerial.py out.png [--size 1080x1350] [--seed 21] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKYS = ['#A9A8C6', '#BDB2CC', '#D2BCCB', '#E4C6C4', '#EDD0C4']
ROOFS = ['#D2643A', '#C4502E', '#E07A48', '#B8452A', '#D2643A', '#C4502E', '#8A8E96', '#737882', '#8A5A3C', '#A9684A']
WALLS = ['#F0E2C0', '#E8D2A6', '#F6ECD2', '#E2C48E', '#EAD9B4', '#D9B67C']
TREES = ['#C9A83A', '#B8B04A', '#8FA04A', '#D8B84E', '#6E8A44']


def build(Wd=1080, Hd=1350, seed=21):
    sc = Y.Hoop(Wd, Hd, cloth='#C9B48E', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731

    # ---- dusk sky, far mountain, wooded far shore
    sc.stitches(W.rect(S, B(-20, -20, 1100, 380)), lambda x, y: SKYS[int(np.clip(y / (340 * k) * 4 + rng.normal(0, 0.5), 0, 4))],
                Y.wave_field(S, -0.05, 0.4, 380 * k, rng), width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    xs = np.linspace(-40, 1120, 8)
    mt = W.poly(S, P([(-40, 360)] + W.smooth(list(zip(xs, [300, 290, 262, 215, 205, 240, 262, 280])), closed=False, n=20) + [(1120, 360)]))
    sc.stitches(mt, ['#7483A6', '#6878A0', '#8492B2', '#5E6E98'], Y.contour_field(mt), width=11 * k, length=26 * k, puff=0.5, shadow=0.25)
    sh = W.poly(S, P([(-40, 372)] + W.smooth(list(zip(xs, [318, 310, 322, 314, 326, 316, 322, 318])), closed=False, n=20) + [(1120, 372)]))
    sc.add(Y.loops(sh, ['#3E5A4A', '#4A6A52', '#34503F', '#5A7A5C'], Y.wave_field(S, 0, 0.5, 200 * k, rng), rng, width=9 * k, puff=0.8), 0.5, 0.3)

    # ---- water: pale lake above, river narrowing under the bridges, turquoise basin below
    lake = W.spoly(S, P([(-40, 350), (1120, 350), (1120, 440), (800, 470), (720, 520), (430, 505), (280, 450), (-40, 430)]))
    river = W.spoly(S, P([(450, 490), (730, 480), (745, 560), (770, 650), (900, 760), (1120, 820), (1120, 1380), (770, 1380), (700, 1100),
                          (640, 900), (600, 800), (630, 700), (600, 600)]))
    water = W.union(lake, river)
    wet = Y.ndi.binary_dilation(water > 0.5, iterations=int(10 * k))

    def wcol(x, y):
        t = np.clip((y - 400 * k) / (500 * k), 0, 1)
        cols = [['#A9BACF', '#B9C8D8', '#97AEC6', '#C6CFDA'], ['#5FA6B0', '#7AB6BC', '#4C98A6'], ['#1F8A8C', '#2A9C9A', '#167478', '#3AAEA8', '#12666E']]
        return cols[min(int(t * 3 + rng.normal(0, 0.25)), 2) if t > 0 else 0][rng.integers(3)]

    sc.stitches(water, wcol, Y.wave_field(S, 0.05, 0.6, 240 * k, rng), width=11 * k, length=28 * k, puff=0.2, shadow=0.45, edge_wobble=0.4)

    # the fountain: one tall white plume and its drifting spray
    sc.yarn(W.ribbon(S, P([(563, 446), (562, 360), (561, 262)]), np.linspace(9, 4, 33) * k), ['#FFFFFF', '#F2F4F6'], mode='dir',
            angle=np.pi / 2, width=4 * k, order='random', puff=1.8, shadow=0.35, edge_wobble=0.3)
    for i in range(16):                                                    # spray drifting downwind as it falls
        t = i / 15
        sx_, sy_, r_ = 566 + 46 * t ** 1.4 + rng.uniform(-4, 4), 272 + 172 * t, 3 + 5 * t
        sc.yarn(W.ellipse(S, B(sx_ - r_, sy_ - r_, sx_ + r_, sy_ + r_)), ['#FFFFFF', '#EEF2F6'][i % 2], mode='spiral', width=3.5 * k,
                puff=1.0, shadow=0.15, edge_wobble=0.4, fuzz=0.6)
    # island with trees, three bridges, a boat
    for pts, w_ in (([(430, 535), (600, 520), (760, 540)], 11), ([(520, 590), (640, 575), (770, 600)], 11), ([(590, 680), (690, 665), (790, 690)], 12)):
        sc.yarn(W.ribbon(S, P(pts), w_ * k), ['#E6DCC6', '#D2C6AC', '#F2EAD8'], mode='contour', width=5 * k, puff=1.5, shadow=0.45, edge_wobble=0.2)
    isl = blob(S, 610 * k, 548 * k, 52 * k, 26 * k, rng, 4)
    sc.add(Y.loops(isl, TREES[2:] + ['#C4803A'], Y.contour_field(isl), rng, width=8 * k, puff=1.8), 0.5, 0.45)
    sc.yarn(W.spoly(S, P([(905, 1010), (985, 1000), (1000, 1026), (915, 1040)])), ['#FFFFFF', '#E8ECEE'], mode='contour', width=6 * k, puff=1.6, shadow=0.45)

    # ---- the city: hundreds of little blocks, small and pale far away, big and warm up close
    def block(x, y, w_, h_, s):
        if wet[int(np.clip((y - h_ * 0.4) * k, 0, Hd - 1)), int(np.clip((x + w_ / 2) * k, 0, Wd - 1))] or \
           wet[int(np.clip(y * k, 0, Hd - 1)), int(np.clip(x * k, 0, Wd - 1))] or wet[int(np.clip(y * k, 0, Hd - 1)), int(np.clip((x + w_) * k, 0, Wd - 1))]:
            return
        roof, wall = ROOFS[rng.integers(len(ROOFS))], WALLS[rng.integers(len(WALLS))]
        sc.yarn(W.rect(S, B(x, y - h_ * 0.52, x + w_, y), 5 * s * k), [wall, wall], mode='dir', angle=0, width=max(4, 7 * s) * k, puff=0.9,
                shadow=0.45, edge_wobble=0.2, stitch=40 * s * k)
        if s > 0.5:
            wins = [W.rect(S, B(wx, y - h_ * 0.36, wx + 5 * s, y - h_ * 0.36 + 9 * s), 2 * k) for wx in np.arange(x + 7 * s, x + w_ - 8 * s, 13 * s)]
            if wins:
                sc.yarn(W.union(*wins), ['#5A4A40', '#3E3A40'], mode='dir', angle=np.pi / 2, width=4 * k, puff=0.5, shadow=0.1, edge_wobble=0, fuzz=0.1)
        sk_ = rng.uniform(-0.12, 0.12) * w_
        sc.yarn(W.spoly(S, P([(x - 3 * s, y - h_ * 0.48), (x + sk_ + w_ * 0.08, y - h_), (x + w_ * 0.5, y - h_ * 1.04), (x + sk_ + w_ * 0.92, y - h_),
                              (x + w_ + 3 * s, y - h_ * 0.48), (x + w_ * 0.5, y - h_ * 0.44)])), [roof, roof, roof], mode='dir',
                angle=rng.choice([0.0, 0.5, -0.5]), width=max(4, 6.5 * s) * k, jitter=0.16, puff=1.5, shadow=0.5, edge_wobble=0.25)

    y = 470.0
    while y < 1420:
        s = float(np.interp(y, [450, 1350], [0.34, 1.3]))
        x = -30 + rng.uniform(0, 30)
        while x < 1100:
            w_ = 74 * s * rng.uniform(0.8, 1.6)
            block(x, y + rng.uniform(-6, 6) * s, w_, 62 * s * rng.uniform(0.85, 1.25), s)
            x += w_ + rng.uniform(5, 16) * s
        y += 46 * s

    # ---- quayside road and its row of autumn trees along the river
    for (x, y) in ((596, 800), (606, 860), (628, 930), (650, 1010), (672, 1090), (694, 1170), (716, 1250), (740, 1330)):
        r_ = float(np.interp(y, [800, 1350], [26, 46]))
        bm = blob(S, x * k, y * k, r_ * k, r_ * 0.85 * k, rng, 4)
        sc.add(Y.loops(bm, TREES, Y.contour_field(bm), rng, width=max(7, r_ * 0.22) * k, puff=2.0, jitter=0.1), 0.5, 0.5)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=21)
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
