"""Van Gogh's The Starry Night (1889, public domain) redone as a yarn painting.

  python templates/starry_night.py out.png [--size 1350x1080] [--seed 2] [--palette NAME]
  python templates/starry_night.py out.mp4 --size 900x720 --frames 144      # stars and curls turn, the sky streams, the cypress sways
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

DEEP, ULTRA, COBALT, AZURE, SKY, ICE, WHITE = '#15296B', '#1F3F97', '#2B5BB8', '#4E86D4', '#86B4E6', '#C4DCF2', '#F3F3E6'
LEMON, YEL, GOLD, ORANGE, MINT = '#F4E98A', '#F0CF3C', '#E3A622', '#E07B1C', '#A8D4B0'
PINE, MOSSY, BARK, NIGHT = '#1E3324', '#33492A', '#3E3220', '#101A16'


def build(Wd=1350, Hd=1080, seed=2):
    sc = Y.Hoop(Wd, Hd, cloth=DEEP, seed=seed)
    S, rng, k = sc.size, sc.rng, Hd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    stars = [(70, 120, 46), (60, 380, 42), (400, 80, 40), (545, 215, 46), (430, 455, 62), (735, 95, 40), (890, 245, 44),
             (985, 80, 38), (120, 590, 30), (1060, 400, 36)]
    moon = (1190, 150, 108)
    v1, v2 = (690 * k, 410 * k, 175 * k), (955 * k, 520 * k, 105 * k)

    # --- sky: stitches ride one flow field; whole rows share a colour, so the swirls read as bands
    vort = [(v1[0], v1[1], v1[2], 1.0), (v2[0], v2[1], v2[2], -0.9), (moon[0] * k, moon[1] * k, 150 * k, 0.55)]
    vort += [(x * k, y * k, r * 2.0 * k, 0.45 * (1 if i % 2 else -1)) for i, (x, y, r) in enumerate(stars)]
    fld = Y.flow_field(S, base=-0.05, vortices=vort, rng=rng, turbulence=0.45)

    def sky_col(x, y):
        g = lambda cx, cy, r: np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))  # noqa: E731
        swirl = max(g(v1[0], v1[1], v1[2] * 1.25), 0.9 * g(v2[0], v2[1], v2[2] * 1.3))
        band = 0.85 * np.exp(-((y - (655 + 35 * np.sin(x / (150 * k))) * k) / (48 * k)) ** 2) * (x > 330 * k)
        halo = max([g(sx * k, sy * k, sr * 2.3 * k) for sx, sy, sr in stars] + [g(moon[0] * k, moon[1] * k, 210 * k)])
        r = rng.random()
        if r < 0.5 * halo:
            return [LEMON, MINT, ICE, YEL][rng.integers(4)]
        if r < max(swirl, band) * 0.8 + 0.06:
            return [SKY, ICE, WHITE, AZURE, MINT][rng.integers(5)]
        if r < 0.5:
            return [COBALT, AZURE, ULTRA][rng.integers(3)]
        return [ULTRA, DEEP, '#1A3484', COBALT][rng.integers(4)]

    sc.stitches(W.rect(S, B(-20, -20, 1370, 860)), sky_col, fld, width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)

    # --- the two great curls: one coiled strand each, alternating light and dark turns
    sc.group = 'curl1'
    sc.yarn(W.ellipse(S, (v1[0] - 105 * k, v1[1] - 105 * k, v1[0] + 105 * k, v1[1] + 105 * k)),
            [ICE, AZURE, WHITE, COBALT, SKY, LEMON, AZURE], mode='spiral', width=13 * k, order='cycle', band=4, puff=0.4, shadow=0.12,
            edge_wobble=1.2, jitter=0.12)
    sc.merge('curl1', v1[:2], 150 * k)
    sc.group = 'curl2'
    sc.yarn(W.ellipse(S, (v2[0] - 66 * k, v2[1] - 66 * k, v2[0] + 66 * k, v2[1] + 66 * k)),
            [SKY, COBALT, ICE, AZURE, WHITE], mode='spiral', width=12 * k, order='cycle', band=3, puff=0.4, shadow=0.12, edge_wobble=1.2)

    sc.merge('curl2', v2[:2], 110 * k)
    # --- stars: rings of light, warm at the heart
    for i, (x, y, r) in enumerate(stars):
        sc.group = f'star{i}'
        rings = [ICE, MINT, LEMON, YEL, YEL, GOLD, ORANGE] if i != 4 else [ICE, WHITE, WHITE, LEMON, WHITE, YEL, GOLD]
        sc.yarn(W.ellipse(S, B(x - r, y - r, x + r, y + r)), rings, mode='contour', width=max(7, r * 0.2) * k, puff=1.5,
                stitch=26 * k, shadow=0.4, edge_wobble=0.5)
        sc.merge(f'star{i}', (x * k, y * k), (r + 36) * k)
    sc.nstars = len(stars)
    mx, my, mr = moon
    sc.group = 'moon'
    sc.yarn(W.ellipse(S, B(mx - mr, my - mr, mx + mr, my + mr)), [MINT, LEMON, LEMON, YEL, YEL, GOLD, GOLD], mode='contour',
            width=12 * k, puff=1.4, stitch=40 * k, shadow=0.4, edge_wobble=0.5)
    sc.merge('moon', (mx * k, my * k), (mr + 40) * k)
    sc.group = None
    cres = np.clip(W.ellipse(S, B(mx - 62, my - 62, mx + 62, my + 62)) - W.ellipse(S, B(mx - 92, my - 70, mx + 20, my + 42)), 0, 1)
    sc.yarn(cres, [ORANGE, GOLD, '#EE9A2A'], mode='contour', width=9 * k, order='random', puff=2.0, shadow=0.5, edge_wobble=0.3)

    # --- hills rolling in from the right
    def ridge(ys, base):
        xs = np.linspace(-40, 1390, len(ys))
        return W.poly(S, P([(-40, base)] + W.smooth(list(zip(xs, ys)), closed=False, n=20) + [(1390, base)]))

    for ys, base, cols in (([800, 790, 770, 740, 700, 640, 560, 600, 540], 1000, [DEEP, ULTRA, '#1A3484', COBALT, ULTRA]),
                           ([830, 820, 800, 790, 760, 730, 690, 720, 700], 1000, [COBALT, AZURE, ULTRA, '#3E7A9E', COBALT]),
                           ([850, 845, 835, 840, 820, 800, 790, 800, 780], 1100, ['#2E6A6E', '#3B8278', COBALT, '#27545C', MOSSY])):
        m = ridge(ys, base)
        sc.stitches(m, cols, Y.contour_field(m), width=12 * k, length=28 * k, puff=0.8, shadow=0.4)

    # --- village: ground, trees, houses with lit windows, the church
    gm = W.rect(S, B(-20, 880, 1370, 1100))
    sc.stitches(gm, ['#1E3F6E', '#27545C', DEEP, '#2E6A6E', ULTRA, MOSSY], Y.wave_field(S, 0.0, 0.5, 300 * k, rng), width=12 * k,
                length=28 * k, puff=0.3, shadow=0.3, edge_wobble=0)
    for x, y, r in ((470, 900, 44), (585, 925, 36), (800, 905, 50), (930, 935, 40), (1090, 905, 56), (1240, 945, 44),
                    (1310, 880, 50), (520, 1010, 46), (980, 1040, 50)):
        bm = blob(S, x * k, y * k, r * k, r * 0.85 * k, rng, 4)
        sc.add(Y.loops(bm, ['#27545C', '#2E6A6E', MOSSY, '#1E4A52'], Y.contour_field(bm), rng, width=10 * k, puff=1.6), 0.5, 0.45)
    houses = [(410, 985, 80, 46), (540, 965, 70, 42), (640, 1000, 86, 48), (760, 975, 74, 44), (860, 1005, 90, 48),
              (1000, 975, 76, 44), (1110, 1010, 88, 50), (1230, 990, 80, 46), (700, 1050, 80, 44), (930, 1062, 84, 40)]
    for i, (x, y, w_, h_) in enumerate(houses):
        sc.yarn(W.rect(S, B(x, y - h_, x + w_, y), 10 * k), ['#2A4C86', '#345E9A', '#23407A'], mode='contour', width=8 * k,
                order='random', puff=1.0, shadow=0.45, edge_wobble=0.4)
        rf = W.spoly(S, P([(x - 10, y - h_ + 8), (x + w_ * 0.25, y - h_ - 24), (x + w_ * 0.75, y - h_ - 24), (x + w_ + 10, y - h_ + 8),
                           (x + w_ / 2, y - h_ + 14)]))
        sc.yarn(rf, [DEEP, '#1A3484', '#3E6FB0'], mode='contour', width=7 * k, order='random', puff=1.4, shadow=0.4)
        for wx in ((0.28, 0.68) if i % 3 else (0.5,)):
            sc.yarn(W.rect(S, B(x + w_ * wx - 8, y - h_ * 0.68, x + w_ * wx + 8, y - h_ * 0.3), 5 * k), [YEL, GOLD, ORANGE][i % 3],
                    mode='spiral', width=5 * k, puff=1.6, shadow=0.3, edge_wobble=0.2)
    cx_ = 835
    sc.yarn(W.rect(S, B(cx_ - 36, 880, cx_ + 44, 960), 8 * k), ['#3E6FB0', '#4E86D4', '#345E9A'], mode='contour', width=8 * k,
            order='random', puff=1.1, shadow=0.45)
    sc.yarn(W.rect(S, B(cx_ - 16, 800, cx_ + 14, 900), 6 * k), ['#345E9A', '#2A4C86'], mode='dir', angle=np.pi / 2, width=7 * k,
            order='random', puff=1.1, shadow=0.4, edge_wobble=0.3)
    sc.yarn(W.spoly(S, P([(cx_ - 20, 806), (cx_ - 9, 740), (cx_ - 1, 640), (cx_ + 7, 740), (cx_ + 18, 806), (cx_ - 1, 814)])),
            [DEEP, '#1A3484', ULTRA], mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=1.5, shadow=0.45,
            edge_wobble=0.3)

    # --- the cypress: a dark flame up the left side, stitches licking upwards
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    tf = -np.pi / 2 + 0.6 * np.sin(yy / (80 * k) + xx / (55 * k)) + (W.noise(Hd, Wd, 110, rng) - 0.5) * 0.6
    sc.group = 'tree'
    small = W.spoly(S, P([(330, 1100), (318, 930), (352, 800), (340, 690), (372, 600), (392, 700), (420, 820), (400, 940), (440, 1100)]))
    sc.stitches(small, [PINE, NIGHT, '#26301C', MOSSY, NIGHT], tf, width=13 * k, length=36 * k, puff=1.4, edge_wobble=1.4, shadow=0.5)
    tree = W.spoly(S, P([(150, 1100), (120, 960), (168, 800), (140, 640), (196, 500), (176, 380), (226, 260), (236, 170),
                         (262, 95), (280, 190), (268, 300), (312, 420), (290, 540), (346, 680), (318, 820), (372, 960), (350, 1100)]))
    sc.stitches(tree, [PINE, NIGHT, '#26301C', NIGHT, MOSSY, '#18241A', BARK], tf, width=14 * k, length=42 * k, puff=1.7,
                edge_wobble=1.6, shadow=0.55)
    sc.group = None
    return sc


def frame(sc, t):
    """Finished frame at loop time t (0..1): every star turns on the spot, the two curls wind against each other."""
    rot = {f'star{i}': 360 * t * (1 if i % 2 else -1) for i in range(sc.nstars)}
    rot.update(moon=360 * t, curl1=-360 * t, curl2=360 * t)
    off = {'tree': (np.sin(t * 2 * np.pi) * 5 * sc.H / 1080, 0)}
    im = Y.finish(sc.render(off, rot), np.random.default_rng(int(t * 1000)))
    m = int(sc.W * 0.012)
    return im.crop((m, m, sc.W - m, sc.H - m)).resize((sc.W, sc.H))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1350x1080')
    ap.add_argument('--seed', type=int, default=2)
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
