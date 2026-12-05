"""An ice-cream fondue platter in yarn: chocolate pot on a stand, scoops, strawberries, little cakes.

  python templates/ice_cream_fondue.py out.png [--size 1080x1350] [--seed 27] [--palette NAME]
  python templates/ice_cream_fondue.py out.mp4 --size 720x900 --frames 96     # everything moves and the yarn flows (needs ffmpeg)
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import flow as F  # noqa: E402
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402

IVORY, WHITE, SHADE, GOLD, GOLD2 = '#F6F1E6', '#FFFFFF', '#DCD4C4', '#DDB44A', '#F0D272'
CHOC, CHOC2, CHOC3 = '#4A2A1E', '#5E3626', '#3A2018'
PINK, PINK2, ROSE, MANGO, MANGO2, BERRY, BERRY2 = '#F2A6B4', '#F7C2CA', '#E88898', '#F2B63C', '#F7CE62', '#C8303A', '#DC4650'
MATCHA, MATCHA2, VAN, VAN2, LEAF, TAN, TAN2 = '#8FAE4E', '#A6C262', '#F2E2C0', '#F8EED6', '#4E8A3A', '#D9A866', '#C8924E'


def build(Wd=1080, Hd=1350, seed=27):
    sc = Y.Hoop(Wd, Hd, cloth='#E9C27A', seed=seed)
    sc.items = 0
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    cx, cy, RX, RY = 540, 900, 470, 290

    def scoop(x, y, r, cols):
        sc.yarn(W.ellipse(S, B(x - r, y - r, x + r, y + r * 0.92)), cols, mode='spiral', width=max(6, r * 0.16) * k, band=2, puff=2.6, shadow=0.55,
                edge_wobble=0.5, jitter=0.12)

    def strawberry(x, y, r, ang=np.pi / 2):
        sc.yarn(Y.petal(S, (x - np.cos(ang) * r) * k, (y - np.sin(ang) * r) * k, ang, r * 2.1 * k, r * 1.7 * k), [BERRY, BERRY2, '#B52630'], mode='dir',
                angle=ang, width=max(5, r * 0.2) * k, order='random', puff=2.4, shadow=0.5, edge_wobble=0.3)
        for _ in range(int(r / 3)):
            sx_, sy_ = x + rng.uniform(-0.5, 0.5) * r, y + rng.uniform(-0.6, 0.5) * r
            sc.yarn(W.ellipse(S, B(sx_ - 2.5, sy_ - 3.5, sx_ + 2.5, sy_ + 3.5)), VAN, mode='spiral', width=3 * k, puff=1.2, shadow=0.15, fuzz=0.2)
        tx_, ty_ = x - np.cos(ang) * r * 0.9, y - np.sin(ang) * r * 0.9
        for a in (-0.9, 0, 0.9):
            sc.yarn(Y.petal(S, tx_ * k, ty_ * k, ang + np.pi + a, r * 0.75 * k, r * 0.4 * k), [LEAF, '#62A04A'], mode='dir', angle=ang + np.pi + a,
                    width=4.5 * k, order='random', puff=1.5, shadow=0.35, edge_wobble=0.2)

    def blossom(x, y, r, cols=(PINK2, WHITE)):
        sc.yarn(W.ellipse(S, B(x - r, y - r * 0.8, x + r, y + r * 0.9)), [PINK, PINK2, ROSE] if cols[0] == PINK2 else [VAN2, WHITE, IVORY], mode='spiral',
                width=max(6, r * 0.17) * k, band=2, puff=2.6, shadow=0.55, edge_wobble=0.3)
        Y.flower(sc, x * k, (y - r * 0.35) * k, r * 0.46 * k, cols[0] if cols[0] != PINK2 else '#FBD6DC', centre=MANGO2, n=5, rot=0.3)

    def cupcake(x, y, r):
        sc.yarn(W.poly(S, P([(x - r * 0.8, y), (x + r * 0.8, y), (x + r * 0.62, y + r * 0.9), (x - r * 0.62, y + r * 0.9)])), [TAN, TAN2, '#E6BC7E'],
                mode='dir', angle=np.pi / 2, width=5 * k, order='random', puff=1.6, shadow=0.5, edge_wobble=0.2)
        sc.yarn(W.ellipse(S, B(x - r, y - r * 0.9, x + r, y + r * 0.3)), [WHITE, IVORY, VAN2], mode='spiral', width=max(6, r * 0.2) * k, band=3, puff=2.6,
                shadow=0.5, edge_wobble=0.4)
        for _ in range(6):
            sx_, sy_ = x + rng.uniform(-0.45, 0.45) * r, y - r * 0.35 + rng.uniform(-0.3, 0.3) * r
            sc.yarn(W.ellipse(S, B(sx_ - 4, sy_ - 4, sx_ + 4, sy_ + 4)), BERRY, mode='spiral', width=3 * k, puff=1.2, shadow=0.15, fuzz=0.2)

    def biscuit(x, y, w_, h_, rot):
        c, s_ = np.cos(rot), np.sin(rot)
        pts = [(x + dx * c - dy * s_, y + dx * s_ + dy * c) for dx, dy in ((-w_, -h_), (0, -h_ * 1.12), (w_, -h_), (w_, h_), (0, h_ * 1.05), (-w_, h_))]
        sc.yarn(W.spoly(S, P(pts)), [TAN, '#E6BC7E', TAN2, TAN], mode='contour', width=7 * k, puff=1.6, shadow=0.5, edge_wobble=0.3)
        for _ in range(5):
            dx, dy = rng.uniform(-0.6, 0.6) * w_, rng.uniform(-0.6, 0.6) * h_
            px_, py_ = x + dx * c - dy * s_, y + dx * s_ + dy * c
            sc.yarn(W.ellipse(S, B(px_ - 6, py_ - 5, px_ + 6, py_ + 5)), [CHOC, '#8A4A3A'][rng.integers(2)], mode='spiral', width=3.5 * k, puff=1.2,
                    shadow=0.15, fuzz=0.2)

    for li, (x, y, r) in enumerate(((150, 150, 90), (420, 90, 60), (900, 420, 70), (980, 130, 110), (260, 380, 50), (60, 520, 70))):   # warm blurred lights
        sc.group = f'light{li}'
        sc.felt(W.ellipse(S, B(x - r, y - r, x + r, y + r)), ['#F6DEA6', '#FBEBC4', '#F2D08E'][(x + y) % 3], 0.5, shadow=0, puff=0.25, fuzz=0.2, wobble=0.3)

    sc.group = None
    # ---- tray: a wide ring, seen from above at an angle
    sc.yarn(W.ellipse(S, B(cx - RX - 14, cy - RY + 40, cx + RX + 14, cy + RY + 66)), ['#D9C6B4', '#CDB8A4'], mode='contour', width=10 * k, puff=0.2,
            shadow=0.5)                                                                # soft shadow pad under the tray
    ring = np.clip(W.ellipse(S, B(cx - RX, cy - RY, cx + RX, cy + RY)) - W.ellipse(S, B(cx - 215, cy - 120, cx + 215, cy + 120)), 0, 1)
    sc.yarn(ring, [IVORY, WHITE, IVORY, SHADE, IVORY, WHITE], mode='contour', width=13 * k, puff=1.2, shadow=0.55, edge_wobble=0.15)
    wall = np.clip(W.ellipse(S, B(cx - RX, cy - RY + 46, cx + RX, cy + RY + 46)) - W.ellipse(S, B(cx - RX, cy - RY, cx + RX, cy + RY)), 0, 1)
    sc.yarn(wall, [WHITE, IVORY, GOLD2, IVORY, SHADE], mode='contour', width=9 * k, puff=1.4, shadow=0.45, edge_wobble=0.15)

    def at(theta, rr=0.74):
        return cx + RX * rr * np.cos(theta), cy + RY * rr * np.sin(theta)

    # back of the ring (behind the pot)
    for th, fn in ((-2.55, lambda x, y: scoop(x, y, 52, [CHOC2, CHOC, '#70402C'])), (-2.2, lambda x, y: strawberry(x, y, 30)),
                   (-1.9, lambda x, y: scoop(x, y, 40, [BERRY, BERRY2, '#B02A34'])), (-0.72, lambda x, y: biscuit(x, y, 30, 62, 0.25)),
                   (-0.5, lambda x, y: biscuit(x, y, 30, 62, 0.4)), (-0.24, lambda x, y: biscuit(x, y, 34, 56, 0.7))):
        sc.items += 1
        sc.group = f'item{sc.items}'
        fn(*at(th))

    sc.items += 1
    sc.group = f'item{sc.items}'
    gx, gy = at(-2.85)
    for dx, dy in ((0, 0), (44, -26), (-30, -40), (20, -70), (62, -74), (-8, -98)):                      # a bunch of grapes
        sc.yarn(W.ellipse(S, B(gx + dx - 30, gy + dy - 30, gx + dx + 30, gy + dy + 30)), ['#6E2A4A', '#8A3A5E', '#5A2040'], mode='spiral', width=7 * k,
                band=2, puff=2.6, shadow=0.5, edge_wobble=0.2)

    sc.group = None
    # ---- stand, candle and the chocolate pot
    for lx in (-120, 0, 120):
        sc.yarn(W.ribbon(S, P([(cx + lx * 0.8, 690), (cx + lx, 900)]), 14 * k), [GOLD, GOLD2, '#C9973A'], mode='contour', width=5 * k, puff=1.7, shadow=0.45)
    sc.yarn(W.rect(S, B(cx - 44, 842, cx + 44, 900), 14 * k), [IVORY, WHITE, GOLD2], mode='dir', angle=0, width=7 * k, order='random', puff=1.6, shadow=0.45)
    sc.group = 'flame'
    sc.yarn(Y.petal(S, cx * k, 846 * k, -np.pi / 2, 54 * k, 26 * k), [MANGO2, MANGO, '#F28A2E'], mode='contour', width=5 * k, puff=1.6, shadow=0.3)
    sc.group = None
    sc.yarn(W.spoly(S, P([(cx - 236, 560), (cx - 226, 650), (cx - 150, 716), (cx, 736), (cx + 150, 716), (cx + 226, 650), (cx + 236, 560)])),
            [WHITE, IVORY, GOLD2, IVORY, SHADE, IVORY], mode='dir', angle=0.0, width=11 * k, order='bands', band=2, wave=(8 * k, 520 * k), puff=2.2,
            shadow=0.55, edge_wobble=0.15)
    sc.yarn(W.ellipse(S, B(cx - 240, 486, cx + 240, 636)), [WHITE, IVORY, WHITE], mode='contour', width=11 * k, puff=1.5, shadow=0.4, edge_wobble=0.1)
    sc.yarn(W.ellipse(S, B(cx - 204, 506, cx + 204, 618)), [CHOC, CHOC2, CHOC3, CHOC2], mode='spiral', width=11 * k, band=3, puff=0.6, shadow=0.3,
            edge_wobble=0.1)
    sc.yarn(W.spoly(S, P([(cx - 96, 520), (cx - 20, 500), (cx + 60, 512), (cx + 104, 494), (cx + 84, 566), (cx + 40, 606), (cx - 60, 606), (cx - 104, 572)])),
            [WHITE, IVORY, WHITE, VAN2, VAN2], mode='contour', width=10 * k, puff=1.8, shadow=0.5)
    for s_ in (-1, 1):
        sc.yarn(W.ellipse(S, B(cx + s_ * 250 - 22, 590, cx + s_ * 250 + 22, 634)), [GOLD, GOLD2], mode='contour', width=6 * k, puff=1.8, shadow=0.45)

    # front of the ring, left to right
    front = [(2.92, lambda x, y: blossom(x, y, 46, (WHITE, WHITE))), (2.62, lambda x, y: strawberry(x, y, 34)),
             (2.34, lambda x, y: scoop(x, y, 60, [PINK, PINK2, ROSE])), (2.02, lambda x, y: blossom(x, y, 56)),
             (2.5, lambda x, y: scoop(x, y - 84, 50, [MANGO, MANGO2, '#E9A22E'])), (1.72, lambda x, y: strawberry(x, y, 38)),
             (1.42, lambda x, y: blossom(x, y, 58)), (1.08, lambda x, y: scoop(x, y - 10, 60, [PINK2, PINK, VAN])),
             (0.8, lambda x, y: strawberry(x, y + 8, 40, 2.2)), (0.5, lambda x, y: scoop(x, y, 62, [VAN, VAN2, '#E2C89A'])),
             (1.02, lambda x, y: scoop(x + 60, y - 110, 50, [BERRY, BERRY2, '#B02A34'])), (0.2, lambda x, y: scoop(x - 20, y - 20, 58, [MATCHA, MATCHA2, '#7A9A42'])),
             (-0.02, lambda x, y: cupcake(x + 10, y - 78, 44)), (0.08, lambda x, y: cupcake(x + 34, y - 20, 46))]
    for th, fn in sorted(front, key=lambda f: np.sin(f[0])):
        sc.items += 1
        sc.group = f'item{sc.items}'
        fn(*at(th))

    row = [(2.3, [VAN2, VAN, IVORY]), (2.02, [BERRY, BERRY2, '#B02A34']), (1.74, ['#B98A5E', '#C89A6E', '#8A5A3A']), (1.46, [PINK, PINK2, ROSE]),
           (1.18, [MATCHA, MATCHA2, '#7A9A42']), (0.9, [MANGO2, MANGO, '#F7DE9A']), (0.64, [CHOC2, '#70402C', CHOC])]
    for th, cols in row:                                                               # the front row: a rainbow of scoops on the rim
        sc.items += 1
        sc.group = f'item{sc.items}'
        x, y = at(th, 0.97)
        scoop(x, y - 6, 66, cols)

    # ---- the fork, a dipped scoop and its drip
    sc.group = 'fork'
    sc.yarn(W.ribbon(S, P([(1100, 96), (900, 190), (742, 262)]), 9 * k), ['#C2C8CC', '#E2E6E8', '#A6AEB4'], mode='contour', width=4.5 * k, puff=1.6, shadow=0.4)
    fx, fy = 700, 300
    scoop(fx, fy, 66, [PINK, PINK2, ROSE])
    dip = W.ellipse(S, B(fx - 66, fy - 66, fx + 66, fy + 62)) * W.rect(S, B(fx - 80, fy + 6, fx + 80, fy + 80))
    sc.yarn(dip, [CHOC, CHOC2, CHOC3], mode='contour', width=8 * k, puff=1.6, shadow=0.3, edge_wobble=0.5)
    sc.yarn(W.ribbon(S, P([(fx - 4, fy + 56), (fx - 2, fy + 96), (fx - 5, fy + 132)]), np.linspace(16, 5, 33) * k), [CHOC, CHOC2], mode='contour',
            width=4.5 * k, puff=1.7, shadow=0.35)
    sc.group = 'drop'
    sc.yarn(W.ellipse(S, B(fx - 12, fy + 136, fx + 2, fy + 156)), CHOC, mode='spiral', width=4 * k, puff=1.8, shadow=0.35)
    sc.group = 'fork'
    Y.flower(sc, fx * k, (fy - 44) * k, 30 * k, '#FBD6DC', centre=MANGO2, n=5, rot=0.2)
    sc.group = None
    return sc


def offsets(sc, t):
    """Where every movable group sits at time t (0..1). Everything is back where it started at t = 1."""
    k, tau = sc.W / 1080, 2 * np.pi
    off = {}
    for i in range(1, sc.items + 1):                                   # scoops and fruit hop in a travelling wave round the tray
        off[f'item{i}'] = (np.sin(t * tau + i * 0.9) * 2 * k, -max(0.0, np.sin(t * tau * 2 - i * 0.55)) ** 2 * 16 * k)
    sway = np.sin(t * tau)
    off['fork'] = (sway * 14 * k, np.cos(t * tau) * 9 * k)
    fall = (t * 3) % 1.0                                               # three drips per loop
    off['drop'] = (sway * 14 * k, np.cos(t * tau) * 9 * k + fall ** 2 * 150 * k)
    off['flame'] = (np.sin(t * tau * 5) * 2.5 * k, -abs(np.sin(t * tau * 7)) * 3 * k)
    for i in range(6):
        off[f'light{i}'] = (np.sin(t * tau + i * 1.7) * 26 * k, np.cos(t * tau + i * 2.3) * 18 * k)
    return off


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=27)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    ap.add_argument('--frames', type=int, default=96)
    ap.add_argument('--fps', type=int, default=24)
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    sc = build(Wd, Hd, a.seed)
    if a.out.lower().endswith('.mp4'):
        still = np.asarray(Y.finish(sc.render(offsets(sc, 0.0)), np.random.default_rng(0)), np.float32) / 255
        fl = F.Flow(still, speed=16.0 * Wd / 720)

        def frames():
            for i in range(a.frames):
                t = i / a.frames
                img = np.asarray(Y.finish(sc.render(offsets(sc, t)), np.random.default_rng(i)), np.float32) / 255
                yield fl.apply(img, t)

        F.write_video(frames(), a.out, a.fps)
    else:
        Y.finish(sc.render(), np.random.default_rng(0)).save(a.out)
    print('wrote', a.out)
