"""Notre-Dame de Paris, west front in evening light, as a yarn painting.

  python templates/notre_dame.py out.png [--size 1080x1350] [--seed 16] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402

SKYS = ['#27397E', '#33509A', '#4868B0', '#6C86C2', '#9AA6CC', '#C9B8B4']
ST, ST2, ST3, ST4, SH, DK, HOLE, HOLE2 = '#E4B874', '#D8A65E', '#F0CC92', '#C8924E', '#9A6C3C', '#6E4A2A', '#2A2430', '#3A3246'


def gothic(S, x, top, w, bottom, k):
    """Pointed-arch mask: two arcs meeting at (x, top), half-width w, straight sides down to `bottom`."""
    spring = top + 1.732 * w
    a = np.linspace(0, np.pi / 3, 14)
    left = [((x + w) - 2 * w * np.cos(t), spring - 2 * w * np.sin(t)) for t in a]
    right = [((x - w) + 2 * w * np.cos(t), spring - 2 * w * np.sin(t)) for t in a[::-1]]
    return W.poly(S, [(px * k, py * k) for px, py in [(x - w, bottom)] + left + right + [(x + w, bottom)]])


def build(Wd=1080, Hd=1350, seed=16):
    sc = Y.Hoop(Wd, Hd, cloth='#33509A', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    cx = 540

    sc.stitches(W.rect(S, B(-20, -20, 1100, 1370)), lambda x, y: SKYS[int(np.clip(y / (1350 * k) * 5.4 + rng.normal(0, 0.45), 0, 5))],
                Y.wave_field(S, -0.12, 0.45, 380 * k, rng), width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    for pts, w_ in (([(700, 760), (880, 720), (1100, 735)], 16), ([(-20, 640), (120, 655), (230, 700)], 14), ([(860, 980), (1000, 950), (1100, 960)], 16)):
        sc.yarn(W.ribbon(S, P(pts), w_ * k), ['#D9C6C6', '#E9D8CC'], mode='contour', width=7 * k, puff=0.5, shadow=0.1, edge_wobble=1.2)

    def stone(mask, angle=0.0, w_=10, stitch=58, puff=0.9, cols=(ST, ST2, ST3, ST4, ST), shadow=0.5):
        sc.yarn(mask, list(cols), mode='dir', angle=angle, width=w_ * k, order='random', stitch=stitch * k, puff=puff, shadow=shadow,
                edge_wobble=0.15, jitter=0.08)

    def course(y0, y1, x0, x1, puff=1.7):
        stone(W.rect(S, B(x0, y0, x1, y1), 5 * k), 0.0, 7, 40, puff, (ST3, ST4, SH, ST3), 0.45)

    def carved(y0, y1, x0, x1, w_=8, cols=(ST3, ST, SH, ST3)):
        m = W.rect(S, B(x0, y0, x1, y1), 4 * k)
        sc.add(Y.loops(m, list(cols), Y.wave_field(S, 0.0, 0.8, 90 * k, rng), rng, width=w_ * k, puff=0.9, jitter=0.08), 0.5, 0.4)

    def lancet(x, top, w_, bottom, frame=True):
        if frame:
            sc.yarn(gothic(S, x, top - 12, w_ + 12, bottom, k), [ST3, SH, ST3], mode='contour', width=6 * k, puff=1.5, shadow=0.4, edge_wobble=0.1)
        sc.yarn(gothic(S, x, top, w_, bottom, k), [HOLE, HOLE2, '#221C28'], mode='dir', angle=np.pi / 2, width=7 * k, order='random', puff=0.2,
                shadow=0.1, edge_wobble=0.1)

    # the slender spire behind, then roofs of the city low at the sides
    sc.yarn(W.spoly(S, P([(cx - 12, 580), (cx - 6, 420), (cx, 250), (cx + 6, 420), (cx + 12, 580), (cx, 590)])), ['#5A5560', '#6E6874', '#474250'],
            mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=1.2, shadow=0.35, edge_wobble=0.2)
    for x0, x1, top in ((-20, 190, 1120), (900, 1100, 1190)):
        sc.yarn(W.rect(S, B(x0, top, x1, 1370), 8 * k), ['#3E3A48', '#4A4656', '#34303E'], mode='dir', angle=0, width=9 * k, order='random',
                stitch=50 * k, puff=0.6, shadow=0.35)
        for x in range(x0 + 20, x1 - 10, 34):
            sc.yarn(W.rect(S, B(x, top + 30, x + 10, top + 52), 3 * k), ['#F2C86A', '#2A2430'][(x // 34) % 2], mode='dir', angle=np.pi / 2,
                    width=4 * k, puff=0.8, shadow=0.15, fuzz=0.2)

    # ---- two towers
    for tx in (335, 745):
        stone(W.rect(S, B(tx - 122, 140, tx + 122, 590), 4 * k))
        for bx in (tx - 122, tx, tx + 122):                                        # clustered shafts
            stone(W.rect(S, B(bx - 15, 150, bx + 15, 590), 8 * k), np.pi / 2, 6, 70, 1.8, (ST3, ST, ST4, ST3), 0.45)
        for lx in (tx - 60, tx + 60):
            lancet(lx, 218, 34, 560)
        carved(118, 150, tx - 130, tx + 130, 7)
        course(104, 122, tx - 134, tx + 134, 1.9)
        sx = tx - 100 if tx < cx else tx + 100                                       # corner turret
        sc.yarn(W.spoly(S, P([(sx - 16, 108), (sx - 9, 70), (sx, 34), (sx + 9, 70), (sx + 16, 108), (sx, 114)])), [ST4, SH, ST2], mode='dir',
                angle=np.pi / 2, width=6 * k, order='random', puff=1.6, shadow=0.4)

    # ---- the façade below: open gallery, rose level, gallery of kings, three portals
    stone(W.rect(S, B(196, 585, 884, 1370), 4 * k))
    gal = W.rect(S, B(214, 610, 866, 720), 4 * k)                                    # open arcade
    sc.yarn(gal, [HOLE, HOLE2, '#4A4058'], mode='dir', angle=np.pi / 2, width=9 * k, order='random', puff=0.2, shadow=0.25, edge_wobble=0.1)
    for x in range(222, 866, 23):
        sc.yarn(W.rect(S, B(x - 3.5, 616, x + 3.5, 720), 3 * k), [ST3, ST][(x // 23) % 2], mode='dir', angle=np.pi / 2, width=5 * k, puff=1.6,
                shadow=0.35, edge_wobble=0.1, fuzz=0.3)
    carved(588, 616, 200, 880, 7)
    course(574, 592, 190, 890, 2.0)
    course(716, 736, 190, 890, 2.0)

    for bx in (214, 468, 612, 866):                                                   # four great buttresses
        stone(W.rect(S, B(bx - 24, 590, bx + 24, 1370), 6 * k), np.pi / 2, 8, 80, 2.0, (ST3, ST, ST2, ST3), 0.5)

    # rose window: rings and radiating tracery
    rx, ry, R = cx, 852, 98
    sc.yarn(W.ellipse(S, B(rx - R - 22, ry - R - 22, rx + R + 22, ry + R + 22)), [ST3, SH, ST3, ST4], mode='contour', width=7 * k, puff=1.6,
            shadow=0.5, edge_wobble=0.1)
    sc.yarn(W.ellipse(S, B(rx - R, ry - R, rx + R, ry + R)), [HOLE, ST3, HOLE2, ST, HOLE, ST3], mode='radial', center=(rx * k, ry * k),
            width=8.5 * k, order='cycle', puff=0.9, shadow=0.3, edge_wobble=0.1, jitter=0.05)
    for rr, cols in ((R * 0.62, [ST3, SH]), (R * 0.2, [ST3, ST, ST3])):
        ring = np.clip(W.ellipse(S, B(rx - rr - 7, ry - rr - 7, rx + rr + 7, ry + rr + 7)) - (W.ellipse(S, B(rx - rr, ry - rr, rx + rr, ry + rr)) if rr > 30 else 0), 0, 1)
        sc.yarn(ring, cols, mode='contour' if rr > 30 else 'spiral', width=6 * k, puff=1.5, shadow=0.35, edge_wobble=0.1)
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        px, py = rx + np.cos(a) * R * 0.82, ry + np.sin(a) * R * 0.82
        sc.yarn(W.ellipse(S, B(px - 9, py - 9, px + 9, py + 9)), [ST3, ST], mode='spiral', width=4 * k, puff=1.5, shadow=0.25, fuzz=0.2)
    for sx in (342, 738):                                                              # side bays: paired windows under a small rose
        sc.yarn(gothic(S, sx, 742, 96, 960, k), [ST3, SH, ST4, ST], mode='contour', width=7 * k, puff=1.2, shadow=0.4, edge_wobble=0.1)
        for lx in (sx - 42, sx + 42):
            lancet(lx, 842, 26, 958)
        sc.yarn(W.ellipse(S, B(sx - 30, 776, sx + 30, 836)), [ST3, HOLE, ST, HOLE2, ST3], mode='contour', width=6 * k, puff=1.5, shadow=0.4)

    course(962, 984, 196, 884, 2.0)                                                    # balustrade
    kings = W.rect(S, B(232, 992, 848, 1068), 4 * k)                                   # gallery of kings
    sc.yarn(kings, [DK, SH, '#5A3C24'], mode='dir', angle=np.pi / 2, width=9 * k, order='random', puff=0.3, shadow=0.3, edge_wobble=0.1)
    for x in range(246, 846, 22):
        sc.yarn(W.rect(S, B(x - 5, 1002, x + 5, 1064), 5 * k), [ST3, ST, '#F6DAA6'][(x // 22) % 3], mode='dir', angle=np.pi / 2, width=5 * k,
                puff=2.0, shadow=0.4, edge_wobble=0.15, fuzz=0.3)
        sc.yarn(W.ellipse(S, B(x - 5, 994, x + 5, 1006)), ST3, mode='spiral', width=3.5 * k, puff=1.6, shadow=0.2, fuzz=0.2)
    course(1066, 1086, 196, 884, 2.0)
    for px, w_, top in ((342, 92, 1150), (cx, 108, 1118), (738, 92, 1150)):            # portals: nested arches round a dark door
        sc.yarn(gothic(S, px, top, w_, 1370, k), [ST3, SH, ST, DK, ST3, SH, ST4, DK], mode='contour', width=7 * k, puff=1.3, shadow=0.5,
                edge_wobble=0.1)
        sc.yarn(gothic(S, px, top + 96, w_ - 56, 1370, k), [HOLE, '#3A2A22', HOLE2], mode='dir', angle=np.pi / 2, width=7 * k, order='random',
                puff=0.2, shadow=0.15, edge_wobble=0.1)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=16)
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
