"""An original belle-epoque lakeside hotel on a summer morning, as a yarn painting.

  python templates/lakeside_hotel.py out.png [--size 1080x1350] [--seed 31] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKYS = ['#6FB2E0', '#8AC2E8', '#A8D2EE', '#C6E2F2', '#E2F0F2']
WALL = ['#F6EFDC', '#EDE3CA', '#FBF6E8', '#E6DABC']
SLATE = ['#2F7F86', '#3A9098', '#256C74', '#48A0A4']
COPPER = ['#5FA890', '#74BCA2', '#4E947E', '#8CCAB0']
CORAL, CORAL2, WHITE, GOLD, GLASS, GLASS2, DARK = '#E8684E', '#F08468', '#FFFFFF', '#E2B43C', '#4A6A82', '#6A8AA0', '#2E3A44'
LAKE = ['#2E8FB4', '#48A6C6', '#6CBCD4', '#2480A4', '#8CD0DE']
PALM = ['#3E8A4A', '#4E9E58', '#2E7440', '#62B068']


def build(Wd=1080, Hd=1350, seed=31):
    sc = Y.Hoop(Wd, Hd, cloth='#8AC2E8', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    G = 1010

    sc.stitches(W.rect(S, B(-20, -20, 1100, 1040)), lambda x, y: SKYS[int(np.clip(y / (1000 * k) * 4.4 + rng.normal(0, 0.5), 0, 4))],
                Y.wave_field(S, -0.08, 0.5, 380 * k, rng), width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    for x, y, rx, ry, n in ((200, 150, 230, 80, 6), (820, 110, 200, 66, 6), (560, 260, 150, 44, 5)):
        cm = blob(S, x * k, y * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, Y.band_colors(cm, ['#DCEAF4', '#F8F6F0', WHITE, WHITE], 16 * k), Y.contour_field(cm), per='stitch', width=14 * k,
                    length=28 * k, puff=1.5, shadow=0.28, jitter=0.04)
    xs = np.linspace(-40, 1120, 7)
    hill = W.poly(S, P([(-40, 1020)] + W.smooth(list(zip(xs, [700, 640, 690, 620, 600, 660, 630])), closed=False, n=20) + [(1120, 1020)]))
    sc.stitches(hill, ['#5E9A6A', '#6EAA76', '#4E8A5E', '#82B886'], Y.contour_field(hill), width=12 * k, length=28 * k, puff=0.7, shadow=0.3)

    def wall(x0, y0, x1, y1):
        sc.yarn(W.rect(S, B(x0, y0, x1, y1), 5 * k), WALL, mode='dir', angle=0.0, width=10 * k, order='random', stitch=58 * k, puff=0.9, shadow=0.5,
                edge_wobble=0.15)

    def cornice(y, x0, x1, cols=(WALL[2], WALL[3], WHITE)):
        sc.yarn(W.rect(S, B(x0, y, x1, y + 14), 5 * k), list(cols), mode='dir', angle=0, width=6 * k, order='random', puff=1.7, shadow=0.4, edge_wobble=0.15)

    def window(x, y, w_=30, h_=54, arch=False, balcony=False, awning=False):
        m = W.union(W.rect(S, B(x - w_ / 2, y, x + w_ / 2, y + h_), 4 * k), W.ellipse(S, B(x - w_ / 2, y - w_ / 2, x + w_ / 2, y + w_ / 2))) if arch \
            else W.rect(S, B(x - w_ / 2, y, x + w_ / 2, y + h_), 5 * k)
        sc.yarn(m, [WHITE, GLASS, GLASS2, GLASS], mode='contour', width=5 * k, puff=1.2, shadow=0.35, edge_wobble=0.1)
        if balcony:
            sc.yarn(W.rect(S, B(x - w_ / 2 - 8, y + h_ - 14, x + w_ / 2 + 8, y + h_ + 4), 4 * k), [DARK, '#44525E'], mode='dir', angle=np.pi / 2, width=4 * k,
                    order='random', stitch=10 * k, puff=1.3, shadow=0.35, edge_wobble=0.1, fuzz=0.2)
        if awning:
            sc.yarn(W.poly(S, P([(x - w_ / 2 - 6, y - 6), (x + w_ / 2 + 6, y - 6), (x + w_ / 2 + 16, y + 24), (x - w_ / 2 - 16, y + 24)])), [CORAL, WHITE],
                    mode='dir', angle=np.pi / 2, width=7 * k, order='cycle', puff=1.8, shadow=0.45, edge_wobble=0.15)

    def mansard(x0, x1, y0, y1, dormers):
        sc.yarn(W.poly(S, P([(x0 + 16, y0), (x1 - 16, y0), (x1 + 4, y1), (x0 - 4, y1)])), SLATE, mode='dir', angle=np.pi / 2, width=8 * k, order='random',
                stitch=26 * k, puff=1.3, shadow=0.5, edge_wobble=0.15)
        for dx in dormers:
            sc.yarn(W.spoly(S, P([(dx - 20, y1 - 4), (dx - 20, y0 + 26), (dx, y0 + 6), (dx + 20, y0 + 26), (dx + 20, y1 - 4)])), [WALL[2], WALL[0]],
                    mode='contour', width=6 * k, puff=1.6, shadow=0.4)
            sc.yarn(W.ellipse(S, B(dx - 9, y0 + 30, dx + 9, y1 - 14)), [GLASS, GLASS2], mode='dir', angle=np.pi / 2, width=4.5 * k, order='random', puff=0.6,
                    shadow=0.15, fuzz=0.2)
        cornice(y0 - 8, x0 + 10, x1 - 10, (GOLD, '#C9973A', GOLD))

    # ---- left wing (lower), main block, and a taller domed corner tower on the right: deliberately lopsided
    wall(70, 640, 330, G)
    mansard(70, 330, 566, 646, (130, 200, 270))
    for row, y in enumerate((676, 772, 880)):
        for x in (118, 200, 282):
            window(x, y, balcony=row == 1, awning=row == 2, h_=58 if row < 2 else 76)
    cornice(748, 64, 336)
    cornice(852, 64, 336)

    wall(318, 520, 790, G)
    mansard(318, 790, 432, 526, tuple(range(372, 760, 76)))
    for row, y in enumerate((556, 660, 764)):
        for x in range(366, 770, 68):
            window(x, y, arch=row == 0, balcony=row == 1)
    cornice(636, 312, 796)
    cornice(740, 312, 796)
    cornice(846, 312, 796)
    for x in range(366, 770, 68):                                                    # ground-floor arcade with striped awnings
        if abs(x - 570) < 60:
            continue
        window(x, 890, w_=40, h_=104, arch=True, awning=True)
    # entrance: glass canopy, doors, steps
    sc.yarn(W.rect(S, B(506, 884, 634, G), 8 * k), [WALL[2], WHITE, WALL[0]], mode='contour', width=7 * k, puff=1.5, shadow=0.45)
    sc.yarn(W.union(W.rect(S, B(530, 920, 610, G)), W.ellipse(S, B(530, 880, 610, 960))), [GOLD, DARK, GLASS, GLASS2], mode='contour', width=6 * k,
            puff=1.2, shadow=0.35)
    sc.yarn(W.spoly(S, P([(480, 880), (570, 846), (660, 880), (650, 896), (570, 868), (490, 896)])), [CORAL, CORAL2, WHITE], mode='contour', width=6 * k,
            puff=1.9, shadow=0.5)

    wall(776, 430, 990, G)
    for row, y in enumerate((470, 574, 678, 782)):
        for x in (826, 884, 942):
            window(x, y, arch=row == 0, balcony=row in (1, 3), h_=58)
    for y in (552, 656, 760, 866):
        cornice(y, 770, 996)
    for x in (826, 884, 942):
        window(x, 896, w_=38, h_=98, arch=True, awning=True)
    cornice(414, 764, 1002, (GOLD, '#C9973A', GOLD))
    dome = W.spoly(S, P([(776, 420), (780, 350), (820, 286), (883, 262), (946, 286), (986, 350), (990, 420), (883, 428)]))
    sc.yarn(dome, COPPER, mode='radial', center=(883 * k, 190 * k), width=9 * k, order='random', puff=2.2, shadow=0.5, edge_wobble=0.15, jitter=0.1)
    sc.yarn(W.rect(S, B(868, 226, 898, 268), 6 * k), [WALL[2], WALL[0]], mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=1.6, shadow=0.4)
    sc.yarn(W.spoly(S, P([(866, 230), (876, 200), (883, 160), (890, 200), (900, 230), (883, 236)])), COPPER, mode='dir', angle=np.pi / 2, width=5 * k,
            order='random', puff=1.6, shadow=0.4)
    sc.yarn(W.ellipse(S, B(876, 146, 890, 160)), GOLD, mode='spiral', width=4 * k, puff=1.8, shadow=0.3)
    sc.yarn(W.ellipse(S, B(853, 326, 913, 386)), [GOLD, WHITE, WHITE, WALL[0]], mode='contour', width=6 * k, puff=1.6, shadow=0.4)   # clock
    sc.yarn(W.union(W.rect(S, B(881, 338, 885, 358), 2 * k), W.rect(S, B(881, 354, 899, 358), 2 * k)), DARK, mode='contour', width=3.5 * k, puff=1.2,
            shadow=0.2, fuzz=0.2)

    # ---- promenade: terrace, palms, lamps, parasols
    sc.yarn(W.rect(S, B(-20, G - 6, 1100, G + 60), 8 * k), ['#EADFC8', '#DDD0B4', '#F4EBD8', '#D2C4A6'], mode='dir', angle=0.0, width=10 * k, order='random',
            stitch=60 * k, puff=1.1, shadow=0.5)

    def palm(x, base, h):
        sc.yarn(W.ribbon(S, P([(x, base), (x + 10, base - h * 0.5), (x - 4, base - h)]), np.linspace(16, 9, 33) * k), ['#8A6A4A', '#9A7A56', '#74583C'],
                mode='dir', angle=0.0, width=6 * k, order='cycle', puff=1.6, shadow=0.4, edge_wobble=0.2)
        for a in np.linspace(-np.pi * 1.08, np.pi * 0.08, 8):
            sc.yarn(Y.petal(S, (x - 4) * k, (base - h) * k, a, h * 0.5 * k, h * 0.13 * k), PALM, mode='dir', angle=a, width=6 * k, order='random', puff=1.6,
                    shadow=0.4, edge_wobble=0.4)

    for x, h in ((40, 300), (250, 240), (700, 230), (1040, 320)):
        palm(x, G + 20, h)
    for x, c in ((150, CORAL), (430, GOLD), (620, '#3A9098'), (820, CORAL)):
        sc.yarn(W.rect(S, B(x - 2.5, G - 44, x + 2.5, G + 30), 2 * k), DARK, mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.15, edge_wobble=0)
        sc.yarn(W.spoly(S, P([(x - 52, G - 36), (x - 30, G - 62), (x, G - 72), (x + 30, G - 62), (x + 52, G - 36), (x, G - 44)])), [c, WHITE], mode='radial',
                center=(x * k, (G - 110) * k), width=8 * k, order='cycle', puff=1.9, shadow=0.5, edge_wobble=0.15)

    # ---- lake with rowing boats
    sc.yarn(W.rect(S, B(-20, G + 54, 1100, 1370)), LAKE, mode='dir', angle=0.0, width=13 * k, stitch=140 * k, order='random', wave=(20 * k, 320 * k), puff=0,
            shadow=0.35, edge_wobble=0)
    for _ in range(46):
        x, y = rng.uniform(0, 1080), rng.uniform(G + 90, 1340)
        w_ = rng.uniform(14, 44)
        sc.yarn(W.ellipse(S, B(x - w_, y - 5, x + w_, y + 5)), [WHITE, '#E2F2F4', '#F6EFDC'][rng.integers(3)], mode='dir', angle=rng.uniform(-0.12, 0.12),
                width=5 * k, puff=0.8, shadow=0.18, edge_wobble=0.5)
    for x, y, c, s_ in ((260, 1180, CORAL, 1.0), (760, 1250, GOLD, 1.2), (560, 1130, '#3A9098', 0.8)):
        sc.yarn(W.spoly(S, P([(x - 70 * s_, y), (x + 70 * s_, y), (x + 52 * s_, y + 30 * s_), (x - 52 * s_, y + 30 * s_)])), [WHITE, c, c, WALL[3]],
                mode='contour', width=6 * k, puff=1.7, shadow=0.5)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=31)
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
