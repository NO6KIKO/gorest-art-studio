"""Santorini with real depth: domes and drums are true 3D forms (wool3d), houses are boxes with a lit
front, a bright top and a shaded side, the sea fades towards the horizon, and the camera focuses on
the big dome so the far island and the near wall go soft.

  python templates/santorini.py out.png [--size 1350x1080] [--seed 33] [--palette NAME]
  python templates/santorini.py out.mp4 --size 900x720 --frames 144         # a boat crosses, gulls glide, clouds drift, the sea flows
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import flow as F  # noqa: E402
import wool as W  # noqa: E402
import wool3d as D  # noqa: E402
import yarn as Y  # noqa: E402

SKYS = ['#1C3FA8', '#2450BC', '#2E62CC', '#4A84DC', '#86B2EA']
DOME = ['#1F56C8', '#2E6ADC', '#184AB0', '#2560D2']
TOP, FRONT, SIDE, SIDE2 = ['#FFFFFF', '#FBFAF6'], ['#F3F0E8', '#EAE6DC', '#F8F6F0'], ['#AEB8D2', '#9FAAC8', '#BCC4DA'], ['#8E9ABC', '#9FAAC8']
CREAM, CREAM_S = ['#EFE4BE', '#F5ECCC', '#E4D8AE'], ['#C2B48C', '#B3A57E']
ROCK_L, ROCK_D = ['#B8845A', '#A8744C', '#C8966A', '#9A6A46'], ['#6E4A3A', '#5E3E34', '#7A4E3C', '#523430']
OPEN, OPEN2, PITCH = '#2C3E7A', '#5A4A44', 0.34


class Stage(W.Scene):
    group = None

    def add(self, sprite, depth=0.5, shadow=0.38, name=None):
        super().add(sprite, depth, shadow, name or self.group)

    def yarn(self, mask, colors, depth=0.55, shadow=0.42, **kw):
        self.add(Y.yarn(mask, colors, self.rng, **kw), depth, shadow)

    def stitches(self, mask, colors, field, depth=0.55, shadow=0.42, **kw):
        self.add(Y.stitches(mask, colors, field, self.rng, **kw), depth, shadow)


def build(Wd=1350, Hd=1080, seed=33):
    rng0 = np.random.default_rng(seed)
    sc = Stage(Wd, Hd, seed=seed, focus=0.56, dof=8.0, bg=W.sky((Wd, Hd), '#1C3FA8', '#5A92E4', rng0))
    S, rng, k = sc.size, sc.rng, Hd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731

    # ---------- far things, slightly out of focus ----------
    fld = Y.flow_field(S, base=-0.22, vortices=[(1000 * k, 60 * k, 260 * k, 0.3)], rng=rng, turbulence=0.35)
    sc.stitches(W.rect(S, B(-20, -20, 1370, 430)), lambda x, y: SKYS[int(np.clip(y / (420 * k) * 4.4 + rng.normal(0, 0.5), 0, 4))], fld, 0.3, 0,
                width=13 * k, length=30 * k, puff=0, edge_wobble=0)
    for ci, (pts, w_) in enumerate((([(520, 200), (800, 120), (1100, 80), (1370, 50)], 64), ([(660, 260), (920, 190), (1180, 160)], 38),
                                    ([(860, 60), (1100, 22), (1300, 4)], 30))):
        sc.group = f'cloud{ci}'
        cm = W.ribbon(S, P(pts), np.linspace(w_ * 0.3, w_, 16 * (len(pts) - 1) + 1) * k)
        sc.stitches(cm, ['#FFFFFF', '#EAF0FA', '#D6E2F6'], fld, 0.3, 0.1, width=11 * k, length=30 * k, puff=0.6, edge_wobble=2.2, jitter=0.03)
    for bi, (bx, by) in enumerate(((300, 150), (360, 190), (250, 215))):                 # gulls
        sc.group = f'bird{bi}'
        sc.yarn(W.ribbon(S, P([(bx - 22, by - 9), (bx - 8, by - 3), (bx, by + 4), (bx + 8, by - 3), (bx + 22, by - 9)]), 6 * k), '#FFFFFF', 0.4, 0.1,
                mode='contour', width=3.5 * k, puff=1.2, edge_wobble=0.2)
    sc.group = None
    far = W.spoly(S, P([(-40, 318), (180, 292), (420, 300), (640, 332), (800, 356), (800, 396), (-40, 396)]))
    sc.stitches(far, ['#7C7C9E', '#8A86A4', '#9A92A8', '#6E7098'], Y.wave_field(S, 0.05, 0.4, 260 * k, rng), 0.12, 0.2, width=10 * k, length=28 * k, puff=0.5)

    def sea_col(x, y):                                      # pale and hazy at the horizon, deep ink close by
        t = np.clip((y - 380 * k) / (700 * k), 0, 1) + rng.normal(0, 0.07)
        ramp = ['#4A70D0', '#3A5CC4', '#2C48B4', '#2238A6', '#1A2C96', '#152486', '#101C74']
        return ramp[int(np.clip(t, 0, 0.999) * len(ramp))]

    sc.stitches(W.rect(S, B(-20, 384, 900, 1100)), sea_col, Y.wave_field(S, 0.0, 0.35, 300 * k, rng), 0.36, 0.2, width=12 * k, length=40 * k, puff=0,
                edge_wobble=0)
    sh = W.spoly(S, P([(150, 640), (300, 600), (420, 660), (450, 800), (400, 960), (330, 1090), (280, 900), (310, 760), (240, 700)]))
    sc.stitches(sh, ['#1FA2A6', '#3ABEB6', '#178A94', '#62D0C4'], Y.contour_field(sh), 0.44, 0.1, width=10 * k, length=26 * k, puff=0.3, edge_wobble=1.6)
    isl = W.blob(S, 250 * k, 628 * k, 66 * k, 34 * k, rng, 5)
    sc.add(Y.loops(isl, ['#3A3238', '#4E424A', '#2E282E', '#62565C'], Y.contour_field(isl), rng, width=9 * k, puff=2.0), 0.44, 0.5)

    sc.group = 'boat'                                                                    # a little boat and its wake
    sc.yarn(W.ribbon(S, P([(40, 520), (90, 516), (150, 519)]), np.linspace(3, 12, 33) * k), ['#DCE8FA', '#FFFFFF'], 0.42, 0.1, mode='contour',
            width=4 * k, puff=0.6, edge_wobble=0.8)
    sc.yarn(W.spoly(S, P([(150, 508), (206, 508), (196, 528), (158, 528)])), ['#FFFFFF', '#F2F0EA', '#D8405A'], 0.42, 0.45, mode='contour',
            width=5 * k, puff=1.8)
    sc.group = None
    # ---------- the cliff: a sunlit face and a face in shadow ----------
    dark = W.spoly(S, P([(360, 1100), (420, 860), (520, 700), (640, 520), (780, 390), (960, 350), (1000, 1100)]))
    sc.stitches(dark, ROCK_D, Y.contour_field(dark), 0.46, 0.45, width=12 * k, length=30 * k, puff=1.0, edge_wobble=1.0)
    lit = W.spoly(S, P([(360, 1100), (420, 860), (520, 700), (640, 520), (780, 390), (760, 520), (640, 700), (560, 900), (520, 1100)]))
    sc.stitches(lit, ROCK_L, Y.contour_field(lit), 0.46, 0.3, width=12 * k, length=30 * k, puff=1.2, edge_wobble=1.4)

    # ---------- building blocks ----------
    def box(x0, y0, x1, y1, dx=None, dy=None, depth=0.55, front=FRONT, top=TOP, side=SIDE, shadow=0.5):
        """A house as three faces: lit front, bright top, shaded right side."""
        dx = (x1 - x0) * 0.22 if dx is None else dx
        dy = dx * 0.55 if dy is None else dy
        ang = float(np.arctan2(-dy, dx))
        sc.yarn(W.poly(S, P([(x1, y0), (x1 + dx, y0 - dy), (x1 + dx, y1 - dy), (x1, y1)])), side, depth, shadow, mode='dir', angle=np.pi / 2,
                width=8 * k, order='random', puff=0.5, edge_wobble=0.15)
        sc.yarn(W.poly(S, P([(x0, y0), (x0 + dx, y0 - dy), (x1 + dx, y0 - dy), (x1, y0)])), top, depth, 0.2, mode='dir', angle=ang, width=8 * k,
                order='random', puff=0.5, edge_wobble=0.15)
        sc.yarn(W.rect(S, B(x0, y0, x1, y1), 4 * k), front, depth, 0.3, mode='dir', angle=0.0, width=9 * k, order='random', stitch=70 * k, puff=0.7,
                edge_wobble=0.2)

    def arch(x, y, w_, h_, col=OPEN, depth=0.55):
        m = W.union(W.rect(S, B(x - w_ / 2, y, x + w_ / 2, y + h_), 3 * k), W.ellipse(S, B(x - w_ / 2, y - w_ / 2, x + w_ / 2, y + w_ / 2)))
        sc.yarn(m, [col, col], depth, 0.25, mode='dir', angle=np.pi / 2, width=5 * k, puff=0.3, edge_wobble=0.1, fuzz=0.2)
        sc.yarn(W.poly(S, P([(x - w_ / 2, y + h_ * 0.1), (x - w_ / 2 + w_ * 0.28, y), (x - w_ / 2 + w_ * 0.28, y + h_), (x - w_ / 2, y + h_)])),
                ['#C9CCD6', '#DADCE4'], depth, 0, mode='dir', angle=np.pi / 2, width=4 * k, puff=0.3, edge_wobble=0, fuzz=0.1)   # the reveal: wall thickness

    def round_tower(cx, top_y, r, h, cols, depth, stitch=12):
        obj = D.Revolve(S, cx * k, top_y * k, [(0, r * k), (h * k, r * k)], pitch=PITCH)
        sc.add(obj.render(cols, rng, tex='coil', stitch=stitch * 1.6 * k, row=stitch * k, relief=0.9, fuzz=0.6), depth, 0.5)

    def dome(cx, base_y, r, depth, cols=DOME, squash=0.92):
        """A true hemisphere sitting with its base circle centred at (cx, base_y)."""
        n = 30
        th = np.linspace(0, np.pi / 2, n)
        prof = list(zip((r * squash - r * squash * np.cos(th)) * k, r * np.sin(th) * k))
        obj = D.Revolve(S, cx * k, (base_y - r * squash * np.cos(PITCH)) * k, prof, pitch=PITCH)
        sc.add(obj.render(cols, rng, tex='coil', stitch=20 * k, row=11 * k, relief=1.0, fuzz=0.7), depth, 0.5)
        sc.yarn(W.ellipse(S, B(cx - 7, base_y - r * squash * 1.02 - 8, cx + 7, base_y - r * squash * 1.02 + 6)), '#FFFFFF', depth, 0.3, mode='spiral',
                width=4 * k, puff=1.8)

    def cast(pts, depth=0.55, strength='#A9B4CE'):
        sc.felt(W.spoly(S, P(pts)), strength, depth, shadow=0, puff=0.15, fuzz=0.15, wobble=0.6)

    # ---------- the village climbing the ridge (back rows first) ----------
    slope = W.spoly(S, P([(760, 520), (900, 380), (1080, 270), (1390, 230), (1390, 1010), (800, 1010)]))                 # the hillside the houses sit on
    sc.yarn(slope, ['#D6D4CE', '#CBC9C4', '#DEDCD6', '#C2C2C4'], 0.48, 0.4, mode='dir', angle=-0.3, width=11 * k, order='random', stitch=90 * k,
            wave=(8 * k, 300 * k), puff=0.6, edge_wobble=0.5)
    pastel = [['#F2C9A6', '#EDBE98'], ['#F6DEB0', '#EED2A0'], ['#C9DCF0', '#BCD0E8']]
    rows = [(300, 0.46, 34), (350, 0.48, 40), (402, 0.5, 46), (456, 0.52, 52)]
    for y, dep, h_ in rows:
        x = 760 + (y - 300) * 0.2 + rng.uniform(0, 30)
        while x < 1360:
            w_ = rng.uniform(46, 92)
            if not (1020 < x + w_ / 2 < 1250 and y < 420) and x > 720 + (470 - y) * 1.2:
                fr = FRONT if rng.random() < 0.8 else pastel[rng.integers(3)]
                box(x, y - h_ * rng.uniform(0.8, 1.3), x + w_, y, depth=dep, front=fr, shadow=0.42)
                if rng.random() < 0.7:
                    arch(x + w_ * rng.uniform(0.3, 0.7), y - h_ * 0.5, 9, 14, OPEN2, dep)
            x += w_ + rng.uniform(6, 22)

    # upper church
    box(1050, 300, 1220, 440, 40, 22, depth=0.5)
    for x in (1086, 1134, 1184):
        arch(x, 344, 16, 44, depth=0.5)
    round_tower(1140, 250, 74, 46, FRONT + TOP, 0.5, stitch=9)
    dome(1140, 252, 80, 0.5)

    # terraces stepping down: wide boxes whose bright tops read as floors
    box(1150, 560, 1380, 700, 60, 34, depth=0.55)
    box(790, 690, 1130, 830, 70, 40, depth=0.57)
    box(1110, 730, 1380, 900, 70, 40, depth=0.6)
    for x, y in ((1230, 600), (1300, 600), (1200, 780), (1290, 780)):
        arch(x, y, 22, 50, OPEN2 if y > 700 else OPEN, 0.58)

    # the great church: cubic body, a low round drum, the big dome
    box(820, 500, 1100, 700, 64, 36, depth=0.56)
    for x in (876, 950, 1040):
        arch(x, 578, 24, 58, depth=0.56)
    round_tower(990, 440, 138, 56, FRONT + TOP, 0.56, stitch=10)
    dome(990, 446, 142, 0.56)

    # bell tower: two stacked boxes with arcades, a bell, a small dome
    box(612, 620, 780, 790, 40, 22, depth=0.58)
    box(632, 484, 762, 628, 34, 19, depth=0.58)
    for x in (664, 697, 730):
        arch(x, 520, 22, 78, '#6E5A54', 0.58)
    for x in (654, 738):
        arch(x, 672, 30, 86, '#6E5A54', 0.58)
    sc.yarn(W.spoly(S, P([(682, 690), (688, 664), (696, 654), (704, 664), (710, 690), (696, 696)])), ['#8A6A3A', '#A8844A'], 0.58, 0.4, mode='contour',
            width=4.5 * k, puff=1.8)
    round_tower(714, 452, 60, 30, FRONT + TOP, 0.58, stitch=8)
    dome(714, 452, 62, 0.58)

    # parasols and flowers on the terraces
    for x, y, r in ((1120, 730, 62), (1320, 560, 60)):
        sc.yarn(W.rect(S, B(x - 2.5, y, x + 2.5, y + 70), 2 * k), '#8A7A6A', 0.6, 0.15, mode='dir', angle=np.pi / 2, width=4 * k, edge_wobble=0)
        sc.group = f'para{x}'
        sc.yarn(W.spoly(S, P([(x - r, y + 8), (x - r * 0.5, y - r * 0.3), (x, y - r * 0.42), (x + r * 0.5, y - r * 0.3), (x + r, y + 8), (x, y + 2)])),
                ['#F5ECCC', '#FFFFFF', '#EFE4BE'], 0.6, 0.5, mode='radial', center=(x * k, (y - r * 1.4) * k), width=8 * k, order='cycle', puff=1.9)
    sc.group = None
    for x, y in ((1196, 716), (1212, 698), (1184, 694)):
        sc.yarn(W.ellipse(S, B(x - 9, y - 9, x + 9, y + 9)), ['#D8405A', '#F08098'][x % 2], 0.6, 0.35, mode='spiral', width=4 * k, puff=1.8)

    # ---------- near things, big and soft: round chimney and the plaster wall ----------
    round_tower(450, 760, 118, 190, CREAM, 0.78, stitch=13)
    sc.yarn(W.ellipse(S, B(332, 722, 568, 802)), CREAM[::-1], 0.78, 0.3, mode='contour', width=11 * k, puff=1.2)            # flat top of the drum
    box(392, 668, 500, 748, 26, 14, depth=0.78, front=CREAM, top=['#FBF4DA', '#F5ECCC'], side=CREAM_S)
    arch(446, 706, 52, 30, '#7A6A4A', 0.78)
    wall = W.spoly(S, P([(60, 1100), (240, 980), (560, 950), (800, 880), (1040, 850), (1260, 880), (1380, 960), (1380, 1100)]))
    sc.yarn(wall, CREAM, 0.95, 0.6, mode='contour', width=15 * k, order='random', stitch=120 * k, puff=2.0, edge_wobble=0.4)
    return sc


def frame(sc, t):
    """Finished frame at loop time t (0..1): a boat crosses the caldera, gulls glide over, clouds and parasols stir."""
    k, tau = sc.H / 1080, 2 * np.pi
    off = {'boat': ((((180 + 120 + t * 900) % 900) - 120 - 180) * k, np.sin(t * tau * 4) * 2 * k)}
    for bi in range(3):
        span = 1350 + 200
        off[f'bird{bi}'] = ((((300 + 100 + (t + bi * 0.07) * span) % span) - 100 - 300) * k, (np.sin(t * tau * 2 + bi * 2) * 22 - 60 * t * (1 - t) * 4) * k)
    for ci in range(3):
        off[f'cloud{ci}'] = (np.sin(t * tau + ci * 1.9) * 26 * k, np.sin(t * tau + ci) * 5 * k)
    for x in (1120, 1320):
        off[f'para{x}'] = (np.sin(t * tau * 2 + x) * 3 * k, 0)
    im = W.finish(sc.render(off), np.random.default_rng(int(t * 1000)), tilt=(0.0, 0.1), warmth=0.5, vignette=0.2, saturation=1.12)
    m = int(sc.W * 0.012)
    return im.crop((m, m, sc.W - m, sc.H - m)).resize((sc.W, sc.H))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1350x1080')
    ap.add_argument('--seed', type=int, default=33)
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
