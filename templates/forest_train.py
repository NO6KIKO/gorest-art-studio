"""A little green train winding into a yarn forest beside a swirling river.

  python templates/forest_train.py out.png [--size 1080x1350] [--seed 9] [--palette NAME]
  python templates/forest_train.py out.mp4 --size 720x900 --frames 144     # the train runs through, the river flows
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

FAR = ['#1C5446', '#236654', '#2B7862', '#1A4A44']
MID = ['#2C8048', '#389652', '#4CAB60', '#2F8A6A', '#3FA896']
NEAR = ['#4FA65A', '#6FB85A', '#93C866', '#3F9A56', '#B5D676', '#45A584']
WATER = ['#3A8AD0', '#62AEE6', '#9FD2F2', '#2C6FB6', '#56BFD0', '#C9E8F6']
SAND, SAND2, RAIL, TIE = '#DCC38C', '#CBB078', '#3A2E2A', '#5A4636'
TRAIN, TRAIN2, ROOF, GLASS, GOLD, RED, CREAM, TRUNK = '#3FA66B', '#33905C', '#7CCB8E', '#5AA8E6', '#F6CF5A', '#D8503C', '#F6F0DC', '#2A2320'


CAR_L = 236


def curve(pts, step=6.0):
    """Evenly spaced points, tangents and normals along a smooth path."""
    c = np.asarray(W.smooth(pts, closed=False, n=40), np.float32)
    seg = np.hypot(*np.diff(c, axis=0).T)
    L = np.concatenate([[0], np.cumsum(seg)])
    u = np.arange(0, L[-1], step)
    p = np.stack([np.interp(u, L, c[:, 0]), np.interp(u, L, c[:, 1])], 1)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    return p, t, np.stack([-t[:, 1], t[:, 0]], 1)


def quad(S, p, t, n, L, w_, smooth=True):
    pts = [p - t * L / 2 - n * w_ / 2, p - n * w_ / 2, p + t * L / 2 - n * w_ / 2, p + t * L / 2 + n * w_ / 2, p + n * w_ / 2,
           p - t * L / 2 + n * w_ / 2]
    pts = [tuple(q) for q in pts]
    return W.spoly(S, pts) if smooth else W.poly(S, pts)


def build(Wd=1080, Hd=1350, seed=9, anim=False):
    sc = Y.Hoop(Wd, Hd, cloth='#2C8048', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    sk = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731

    # ---- meadow floor
    sc.stitches(W.rect(S, (-20, -20, Wd + 20, Hd + 20)), lambda x, y: (FAR if y < 380 * k else MID if y < 850 * k else NEAR)[rng.integers(4)],
                Y.wave_field(S, 0.3, 0.9, 260 * k, rng), width=12 * k, length=26 * k, shadow=0, puff=0, edge_wobble=0)

    # ---- river: stitches follow the current and curl into eddies
    rpts = sk([(800, -40), (850, 190), (720, 400), (880, 620), (770, 850), (940, 1070), (860, 1400)])
    rp, rt, rn = curve(rpts)
    rw = np.interp(rp[:, 1], [0, Hd], [80, 190]) * k
    river = W.poly(S, [tuple(q) for q in rp + rn * rw[:, None] / 2] + [tuple(q) for q in (rp - rn * rw[:, None] / 2)[::-1]])
    bank = W.poly(S, [tuple(q) for q in rp + rn * (rw[:, None] / 2 + 16 * k)] + [tuple(q) for q in (rp - rn * (rw[:, None] / 2 + 16 * k))[::-1]])
    sc.yarn(bank, ['#B9DA72', '#9CCB62', '#D2E28A'], mode='contour', width=8 * k, order='random', puff=0.8, shadow=0.3)
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    idx = np.clip(np.searchsorted(rp[:, 1], yy.ravel()), 0, len(rp) - 1).reshape(Hd, Wd)
    vx, vy = rt[idx, 0].copy(), rt[idx, 1].copy()
    for (ex, ey, er, spin) in ((800, 300, 70, 1), (800, 560, 80, -1), (800, 760, 70, 1), (880, 980, 90, -1), (890, 1230, 90, 1)):
        dx, dy = xx - ex * k, yy - ey * k
        r = np.sqrt(dx * dx + dy * dy) + 1
        g = np.exp(-(r / (er * k)) ** 2 / 2) * 4 * spin
        vx += (-dy / r - 0.2 * dx / r) * g
        vy += (dx / r - 0.2 * dy / r) * g
    sc.stitches(river, WATER, np.arctan2(vy, vx).astype(np.float32), width=10 * k, length=26 * k, puff=0.5, shadow=0.4, jitter=0.08)

    # ---- track: sand bed, sleepers, two rails; it narrows as it runs away into the trees
    tp, tt, tn = curve(sk([(-60, 1310), (170, 1200), (360, 1010), (455, 780), (470, 560), (520, 380), (600, 230), (700, 100), (800, -30)]))
    depth = np.interp(tp[:, 1], [200 * k, Hd], [0.5, 1.0])
    bw = 104 * k * depth
    bed = W.poly(S, [tuple(q) for q in tp + tn * bw[:, None] / 2] + [tuple(q) for q in (tp - tn * bw[:, None] / 2)[::-1]])
    sc.yarn(bed, [SAND, SAND2, '#E6D2A0'], mode='contour', width=9 * k, order='random', stitch=60 * k, puff=0.7, shadow=0.4)
    ties = [quad(S, tp[i], tt[i], tn[i], 9 * k * depth[i], bw[i] * 0.74, smooth=False) for i in range(2, len(tp) - 2, 5)]
    sc.yarn(W.union(*ties), [TIE, '#4A3A2C'], mode='contour', width=5 * k, order='random', puff=0.9, shadow=0.3, edge_wobble=0.2)
    for s_ in (-1, 1):
        off = tp + tn * (bw[:, None] * 0.26 * s_)
        hw = (3.2 * k * depth)[:, None]
        sc.yarn(W.poly(S, [tuple(q) for q in off + tn * hw] + [tuple(q) for q in (off - tn * hw)[::-1]]), [RAIL, '#55463E'],
                mode='contour', width=4 * k, puff=1.4, shadow=0.35, edge_wobble=0.1, fuzz=0.2)

    # ---- the train: three cars strung along the curve, the front one already under the trees
    def car(i, front=False, rear=False):
        p, t, n, d = tp[i], tt[i], tn[i], depth[i]
        if n[1] < 0:
            n = -n                                              # n points towards the viewer's side
        L, w_ = CAR_L * k * d, 108 * k * d
        ang = float(np.arctan2(t[1], t[0]))
        sc.yarn(quad(S, p + n * 6 * k * d, t, n, L * 0.96, w_ * 0.96), [TRUNK, '#3A3A40'], mode='dir', angle=ang, width=6 * k * d,
                puff=0.8, shadow=0.5)                                                   # underframe
        sc.yarn(quad(S, p, t, n, L, w_), [TRAIN, TRAIN2, '#48B076'], mode='dir', angle=ang, width=8 * k * d, order='random',
                puff=1.9, shadow=0.5, edge_wobble=0.3)
        sc.yarn(quad(S, p - n * w_ * 0.16, t, n, L * 0.84, w_ * 0.36), [ROOF, '#93D6A2'], mode='dir', angle=ang, width=6 * k * d,
                order='random', puff=1.3, shadow=0.3, edge_wobble=0.2)
        for j in np.linspace(-0.36, 0.36, 5):
            sc.yarn(quad(S, p + t * L * j + n * w_ * 0.27, t, n, L * 0.11, w_ * 0.2), [GLASS, '#7FC0F0'], mode='dir', angle=ang + np.pi / 2,
                    width=4 * k * d, order='random', puff=1.0, shadow=0.2, edge_wobble=0.15, fuzz=0.2)
        end = p + t * L * 0.47 if front else p - t * L * 0.47
        if front or rear:
            for s_ in (-0.22, 0.22):
                q = end + n * w_ * s_
                r_ = 7 * k * d
                sc.yarn(W.ellipse(S, (q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_)), GOLD if front else RED, mode='spiral',
                        width=3.5 * k, puff=1.8, shadow=0.3, edge_wobble=0.1)

    if anim:                                                   # draw each car once at one spot; frame() slides and turns it along the track
        ref = int(len(tp) * 0.42)
        gap = int((CAR_L * k * depth[ref] + 12 * k) / 6.0)
        for j, (fr, re) in enumerate(((True, False), (False, False), (False, True))):
            sc.group = f'car{j}'
            car(ref, fr, re)
            sc.group = None
            sc.merge(f'car{j}', tp[ref], CAR_L * k * depth[ref] * 0.5 + 50 * k)
        sc.train = dict(tp=tp, tt=tt, ref=ref, gap=gap)
    else:
        i = int(len(tp) * 0.58)                                # front car; the others couple on behind it
        for fr, re in ((True, False), (False, False), (False, True)):
            car(i, fr, re)
            i -= int((CAR_L * k * depth[i] + 12 * k) / 6.0)

    # ---- forest: canopies of looped yarn, small and dark far away, big and bright up close
    def tree(x, y, r, cols, trunk=True):
        if trunk:
            sc.yarn(W.ribbon(S, [(x, y + r * 0.2), (x + r * 0.08, y + r * 0.8), (x, y + r * 1.35)], max(5, r * 0.13)), [TRUNK, '#3E3028'],
                    mode='dir', angle=np.pi / 2, width=max(4, r * 0.07), order='random', puff=1.0, shadow=0.35, edge_wobble=0.2)
        base = cols[rng.integers(len(cols))]
        others = [cols[rng.integers(len(cols))] for _ in range(2)]
        bm = blob(S, x, y, r, r * 0.9, rng, 5)
        sc.add(Y.loops(bm, [base, base, others[0], others[1]], Y.contour_field(bm), rng, width=max(7, r * 0.2), puff=2.0, jitter=0.1),
               0.5, 0.5)

    def clear(x, y, r):
        dt = np.min(np.hypot(tp[:, 0] - x, tp[:, 1] - y) - bw / 2)
        dr = np.min(np.hypot(rp[:, 0] - x, rp[:, 1] - y) - rw / 2)
        return dt > r * 0.95 + 34 * k and dr > r * 0.75 + 14 * k

    spots = []
    for _ in range(4000):
        x, y = rng.uniform(-30, Wd + 30), rng.uniform(-30, Hd + 10)
        r = (30 + 46 * (max(y, 0) / Hd) ** 1.2) * rng.uniform(0.8, 1.25) * k
        if clear(x, y, r) and all((x - a) ** 2 + (y - b) ** 2 > (0.72 * (r + c)) ** 2 for a, b, c in spots):
            spots.append((x, y, r))
        if len(spots) >= 150:
            break
    for x, y, r in sorted(spots, key=lambda s_: s_[1]):
        tree(x, y, r, FAR if y < 330 * k else MID if y < 820 * k else NEAR, trunk=y > 250 * k)
    for x, y, r in ((560, 300, 62), (640, 250, 58), (500, 240, 56), (610, 170, 60), (700, 190, 50), (540, 150, 52)):   # the tunnel of trees
        tree(x * k, y * k, r * k, FAR + MID[:2], trunk=False)

    # ---- flowers along the trackside
    for _ in range(46):
        i = rng.integers(len(tp) // 8, len(tp) * 3 // 5)
        q = tp[i] + tn[i] * (bw[i] / 2 + rng.uniform(10, 34) * k) * rng.choice([-1, 1])
        r_ = rng.uniform(5, 9) * k * depth[i]
        sc.yarn(W.ellipse(S, (q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_)), [CREAM, GOLD, '#F2A7B4', '#FFFFFF'][rng.integers(4)],
                mode='spiral', width=3.5 * k, puff=1.8, shadow=0.35, edge_wobble=0.2)
    return sc


def frame(sc, t):
    """Finished frame at loop time t (0..1): the train runs up the track into the trees and comes round again."""
    off, rot = {}, {}
    if hasattr(sc, 'train'):
        tp, tt, ref, gap = sc.train['tp'], sc.train['tt'], sc.train['ref'], sc.train['gap']
        n = len(tp)
        total = n + 3 * gap + 8
        a_ref = np.arctan2(tt[ref, 1], tt[ref, 0])
        for j in range(3):
            f = (n * 0.3 + t * total - j * gap) % total - gap
            if 0 <= f < n - 1:
                i, fr = int(f), f - int(f)
                p = tp[i] * (1 - fr) + tp[i + 1] * fr
                a = np.arctan2(tt[i, 1], tt[i, 0])
                off[f'car{j}'] = tuple(p - tp[ref])
                rot[f'car{j}'] = -np.degrees(a - a_ref)
            else:
                off[f'car{j}'] = (10 ** 5, 10 ** 5)
    im = Y.finish(sc.render(off, rot), np.random.default_rng(int(t * 1000)))
    m = int(sc.W * 0.012)
    return im.crop((m, m, sc.W - m, sc.H - m)).resize((sc.W, sc.H))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=9)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    ap.add_argument('--frames', type=int, default=96)
    ap.add_argument('--fps', type=int, default=24)
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    anim = a.out.lower().endswith('.mp4')
    sc = build(Wd, Hd, a.seed, anim)
    if anim:
        F.animate(lambda t: frame(sc, t), a.out, a.frames, a.fps)
    else:
        frame(sc, 0.0).save(a.out)
    print('wrote', a.out)
