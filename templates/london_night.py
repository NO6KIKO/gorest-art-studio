"""London by moonlight in yarn: clock tower, bridge, big wheel, river. Papercut-style dusk palette: layered values, cool sky to warm horizon.

  python templates/london_night.py out.png [--size 1080x1350] [--seed 4] [--palette NAME]
  python templates/london_night.py out.mp4 --size 720x900 --frames 144     # seamless loop (needs ffmpeg)
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

# Papercut logic: few hues, clear value steps. Far = pale and hazy, near = dark; warm light against cool dusk.
INK, NAVY, IND, VIO, LAV = '#1B2A49', '#22365C', '#2C4670', '#4A6FA0', '#8C8FC0'
ROSE, PEACH, APRI, CREAM, PEARL = '#D7A6B8', '#F4B89A', '#FAD9A8', '#FBF1DC', '#FFF7E6'
MIST = '#C9A6C8'
GOLD, AMBER, RED = '#F6C453', '#EFA24A', '#E2553E'
BUS_X, BUS_LOOP = (420, 1040), 1240          # two buses half a lap apart: the loop closes after half a lap
SKY = [INK, NAVY, IND, '#3A5C8C', VIO, '#6C7FB5', LAV, '#B39BC6', ROSE, '#E9AFA6', PEACH, '#F8C9A0', APRI]


def build(Wd=1080, Hd=1350, seed=4):
    sc = Y.Hoop(Wd, Hd, cloth=INK, seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    mx, my = 790 * k, 190 * k                          # moon

    # sky: stitches drift in long curves and curl round the moon
    fld = Y.flow_field(S, base=-0.12, vortices=[(mx, my, 150 * k, 0.7), (230 * k, 300 * k, 150 * k, -0.35)],
                        rng=rng, turbulence=0.35)

    def sky_col(x, y):
        # layered bands like stacked paper: deep blue overhead, rose then apricot at the horizon
        t = np.clip(y / (930 * k), 0, 1) ** 1.25 + 0.05 * np.sin(x / (170 * k)) + rng.normal(0, 0.035)
        t += 0.16 * np.exp(-((x - mx) ** 2 + (y - my) ** 2) / (2 * (190 * k) ** 2))      # glow round the moon
        return SKY[int(np.clip(t, 0, 0.999) * len(SKY))]

    sc.stitches(W.rect(S, B(-20, -20, 1100, 960)), sky_col, fld, width=14 * k, length=30 * k, shadow=0, puff=0,
                edge_wobble=0)

    # moon with a pale ring, and moon-rimmed clouds
    sc.yarn(W.ellipse(S, (mx - 78 * k, my - 78 * k, mx + 78 * k, my + 78 * k)), [PEACH, APRI, CREAM, PEARL, PEARL],
            mode='contour', width=14 * k, puff=1.5, stitch=44 * k, edge_wobble=0.3)
    for ci, (cx, cy, rx, ry, n) in enumerate(((560, 250, 190, 80, 5), (960, 330, 170, 70, 4), (170, 150, 200, 80, 5),
                                              (330, 520, 170, 60, 4))):
        cm = blob(S, cx * k, cy * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, Y.band_colors(cm, [CREAM, '#F7D2BE', '#E9B9BE', MIST, '#B39BC6'], 13 * k), Y.contour_field(cm), per='stitch',
                    width=13 * k, length=28 * k, puff=1.3, jitter=0.07, shadow=0.35, name=f'cloud{ci}')

    # far skyline: soft rounded blocks with lit windows
    for x, top, w_ in ((20, 760, 90), (120, 700, 70), (200, 780, 110), (470, 800, 80), (560, 740, 60), (1000, 770, 90)):
        sc.yarn(W.rect(S, B(x, top, x + w_, 960), 16 * k), ['#8E8FBF', '#7C80B4', '#9C97C6'], mode='dir', angle=np.pi / 2, width=10 * k,
                order='random', wave=(5 * k, 200 * k), puff=0.5, shadow=0.25)
        for _ in range(int(w_ / 14)):
            wx, wy = x + rng.uniform(12, w_ - 12), rng.uniform(top + 22, 930)
            sc.yarn(W.ellipse(S, B(wx - 5, wy - 4, wx + 5, wy + 4)), [GOLD, CREAM][rng.integers(2)], mode='spiral',
                    width=4 * k, puff=1.2, shadow=0.2, edge_wobble=0.2)

    # big wheel: one ring of yarn, spokes and glowing pods
    wx_, wy_, R = 835 * k, 640 * k, 185 * k
    ring = np.clip(W.ellipse(S, (wx_ - R, wy_ - R, wx_ + R, wy_ + R)) - W.ellipse(S, (wx_ - R + 22 * k, wy_ - R + 22 * k,
                                                                                    wx_ + R - 22 * k, wy_ + R - 22 * k)), 0, 1)
    for i in range(8):
        a = i * np.pi / 8
        dx, dy = np.cos(a) * R * 0.93, np.sin(a) * R * 0.93
        nx, ny = -np.sin(a) * 2.5 * k, np.cos(a) * 2.5 * k
        sc.yarn(W.poly(S, [(wx_ - dx - nx, wy_ - dy - ny), (wx_ + dx - nx, wy_ + dy - ny), (wx_ + dx + nx, wy_ + dy + ny),
                           (wx_ - dx + nx, wy_ - dy + ny)]), '#B39BC6', mode='dir', angle=a, width=5 * k, shadow=0.15, puff=0.6,
                edge_wobble=0.1, name='wheel')
    sc.yarn(ring, [CREAM, '#F7D2BE'], mode='contour', width=11 * k, puff=1.4, edge_wobble=0.2, name='wheel')
    sc.yarn(W.ellipse(S, (wx_ - 20 * k, wy_ - 20 * k, wx_ + 20 * k, wy_ + 20 * k)), CREAM, mode='spiral', width=7 * k, puff=1.6, name='wheel')
    for i in range(16):
        a = i * np.pi / 8 + 0.2
        px, py = wx_ + np.cos(a) * (R + 6 * k), wy_ + np.sin(a) * (R + 6 * k)
        sc.yarn(W.ellipse(S, (px - 13 * k, py - 10 * k, px + 13 * k, py + 10 * k)), [GOLD, CREAM][i % 2], mode='spiral',
                width=5 * k, puff=1.6, shadow=0.35, edge_wobble=0.2, name='wheel')
    sc.merge('wheel', (wx_, wy_), R + 60 * k)
    sc.yarn(W.spoly(S, P([(800, 960), (822, 800), (835, 650), (848, 800), (870, 960)])), ['#6C7FB5', '#7C80B4'], mode='dir',
            angle=np.pi / 2, width=7 * k, order='random', puff=0.8)

    # palace: long hall with little spires
    hall = W.union(W.rect(S, B(360, 800, 720, 965), 12 * k),
                   *[W.spoly(S, P([(x - 13, 812), (x - 8, 770), (x, 725), (x + 8, 770), (x + 13, 812)])) for x in range(385, 715, 47)])
    sc.yarn(hall, ['#566099', '#4B5590', '#6069A6'], mode='dir', angle=np.pi / 2, width=9 * k, order='random', stitch=60 * k,
            wave=(6 * k, 180 * k), puff=0.8)
    for x in range(380, 712, 24):
        sc.yarn(W.rect(S, B(x, 850, x + 9, 900), 4 * k), [GOLD, AMBER, CREAM][rng.integers(3)], mode='dir', angle=np.pi / 2,
                width=4.5 * k, shadow=0.15, puff=0.8, edge_wobble=0.2)

    # clock tower
    tx = 250
    body = W.union(W.rect(S, B(tx - 52, 430, tx + 52, 968), 10 * k), W.rect(S, B(tx - 62, 418, tx + 62, 560), 14 * k))
    sc.yarn(body, ['#2F3D6B', '#35457A', '#293660', '#3B4C85'], mode='dir', angle=np.pi / 2, width=10 * k, order='random', stitch=90 * k,
            wave=(5 * k, 260 * k), puff=1.1, shadow=0.5)
    for yb in (575, 610):
        sc.yarn(W.rect(S, B(tx - 56, yb, tx + 56, yb + 13), 6 * k), [PEACH, APRI], mode='dir', angle=0, width=6 * k,
                order='random', shadow=0.25, puff=0.8, edge_wobble=0.3)
    for x in (tx - 30, tx - 6, tx + 18):
        sc.yarn(W.rect(S, B(x, 650, x + 12, 930), 6 * k), ['#222C52', INK], mode='dir', angle=np.pi / 2, width=6 * k,
                order='random', shadow=0.2, puff=0.5, edge_wobble=0.3)
    roof = W.spoly(S, P([(tx - 64, 428), (tx - 46, 372), (tx - 30, 352), (tx - 16, 290), (tx, 200), (tx + 16, 290),
                         (tx + 30, 352), (tx + 46, 372), (tx + 64, 428), (tx, 440)]))
    sc.stitches(roof, ['#35457A', '#3B4C85', '#2F3D6B'], Y.contour_field(roof), width=10 * k, length=22 * k, puff=1.3, shadow=0.45)
    sc.yarn(W.rect(S, B(tx - 30, 350, tx + 30, 366), 7 * k), [GOLD, AMBER], mode='dir', angle=0, width=6 * k,
            order='random', puff=1.0, shadow=0.3)
    sc.yarn(W.ellipse(S, B(tx - 46, 444, tx + 46, 536)), [GOLD, APRI, CREAM, PEARL], mode='contour', width=10 * k,
            puff=1.6, stitch=30 * k, edge_wobble=0.2, shadow=0.45)
    sc.yarn(W.rect(S, B(tx - 3, 458, tx + 3, 492), 3 * k), INK, mode='dir', angle=np.pi / 2, width=5 * k, shadow=0.2, edge_wobble=0)
    sc.yarn(W.poly(S, P([(tx - 2, 488), (tx + 22, 504), (tx + 19, 510), (tx - 4, 494)])), INK, mode='dir', angle=0.6,
            width=5 * k, shadow=0.2, edge_wobble=0)

    # river: rolling rows, then the moon path and lamp reflections
    sc.yarn(W.rect(S, B(-20, 955, 1100, 1370)), ['#3A5C8C', VIO, '#5677A8', '#6C7FB5', VIO, LAV, '#3A5C8C', IND, '#5677A8', ROSE, VIO], mode='dir',
            angle=0.0, width=14 * k, stitch=150 * k, order='cycle', wave=(22 * k, 340 * k), puff=0, shadow=0.3, edge_wobble=0)
    sc.glints = []

    def glitter(x, y0, y1, maxw, cols, step=24):
        """Broken reflection: a column of short wavy dashes that widen and thin at random."""
        y = y0
        while y < y1:
            w_ = maxw * rng.uniform(0.25, 1.0) * (0.55 + 0.45 * (y - y0) / max(y1 - y0, 1))
            ox = rng.uniform(-0.25, 0.25) * maxw
            sc.yarn(W.ellipse(S, B(x + ox - w_, y - 6, x + ox + w_, y + 6)), cols[rng.integers(len(cols))], mode='dir',
                    angle=rng.uniform(-0.12, 0.12), width=6 * k, puff=0.9, shadow=0.25, edge_wobble=0.5, jitter=0.15,
                    name=f'g{len(sc.glints)}')
            sc.glints.append((rng.uniform(0, 6.28), rng.uniform(5, 16) * k, int(rng.integers(1, 4))))
            y += step * rng.uniform(0.8, 1.5)

    glitter(790, 1030, 1340, 120, [PEARL, CREAM, APRI, PEACH, PEARL], step=20)
    for gx in (120, 330, 520, 960):                       # the warm horizon mirrored in the water
        glitter(gx, 1030, 1250, 70, [PEACH, ROSE, APRI, '#E9AFA6'], step=30)
    glitter(760, 1040, 1330, 60, [PEARL, CREAM], step=34)
    for x, col, y1 in ((250, GOLD, 1190), (150, AMBER, 1150), (430, RED, 1170), (480, GOLD, 1130), (650, RED, 1180),
                       (600, GOLD, 1140), (990, AMBER, 1200), (60, GOLD, 1130), (360, GOLD, 1120)):
        glitter(x, 1030, y1, 28, [col, col, CREAM], step=22)

    # bridge with arches, lamps and two red buses
    deck = W.rect(S, B(-20, 930, 1100, 1010), 10 * k)
    for ax in (90, 330, 570, 810, 1050):
        deck = np.clip(deck - W.ellipse(S, B(ax - 95, 962, ax + 95, 1080)), 0, 1)
    sc.yarn(deck, ['#1E2848', '#263257', '#2B3963'], mode='dir', angle=0.0, width=10 * k, order='random', stitch=70 * k,
            wave=(3 * k, 300 * k), puff=1.0, shadow=0.5)
    for bi, bx in enumerate(BUS_X):
        sc.yarn(W.rect(S, B(bx, 868, bx + 118, 934), 16 * k), [RED, '#EB6A4E', '#CF4632'], mode='contour', width=8 * k,
                order='random', puff=1.5, shadow=0.45, edge_wobble=0.3, name=f'bus{bi}')
        for row in (880, 905):
            for i in range(4):
                sc.yarn(W.rect(S, B(bx + 12 + i * 25, row, bx + 30 + i * 25, row + 13), 4 * k), CREAM, mode='dir', angle=0,
                        width=4.5 * k, shadow=0.12, puff=0.6, edge_wobble=0.15, name=f'bus{bi}')
    for lx in range(40, 1080, 105):
        sc.yarn(W.rect(S, B(lx - 2.5, 890, lx + 2.5, 934), 2 * k), '#1E2848', mode='dir', angle=np.pi / 2, width=4 * k, shadow=0.15,
                edge_wobble=0)
        sc.yarn(W.ellipse(S, B(lx - 10, 874, lx + 10, 894)), [GOLD, CREAM], mode='spiral', width=5 * k, puff=1.8, shadow=0.35,
                edge_wobble=0.2)

    # a little boat
    sc.yarn(W.spoly(S, P([(150, 1215), (330, 1215), (300, 1262), (185, 1262)])), [PEACH, '#263257', '#1E2848', INK], mode='contour',
            width=8 * k, puff=1.5, shadow=0.5, name='boat')
    sc.yarn(W.rect(S, B(205, 1172, 275, 1220), 12 * k), ['#263257', '#2F3D6B'], mode='contour', width=7 * k, order='random', puff=1.3,
            name='boat')
    sc.yarn(W.ellipse(S, B(228, 1184, 252, 1206)), [GOLD, CREAM], mode='spiral', width=5 * k, puff=1.6, shadow=0.3, name='boat')
    return sc


def frame(sc, t, rng):
    """One frame of the loop, t in 0..1. Everything returns to its start at t = 1."""
    k, tau = sc.W / 1080, 2 * np.pi
    off = {}
    for bi, bx in enumerate(BUS_X):                                   # buses cross the bridge and wrap round
        x = (bx - t * BUS_LOOP / 2 + 160) % BUS_LOOP - 160
        off[f'bus{bi}'] = ((x - bx) * k, -abs(np.sin(t * tau * 6 + bi)) * 1.5 * k)
    for i, (ph, amp, sp) in enumerate(sc.glints):                     # reflections shimmer sideways
        off[f'g{i}'] = (np.sin(t * tau * sp + ph) * amp, np.sin(t * tau * sp * 2 + ph) * 1.5 * k)
    for ci in range(4):                                               # clouds breathe
        off[f'cloud{ci}'] = (np.sin(t * tau + ci * 1.7) * 16 * k, np.sin(t * tau * 2 + ci) * 3 * k)
    off['boat'] = (np.sin(t * tau) * 26 * k, np.sin(t * tau * 3) * 4 * k)
    return Y.finish(sc.render(off, {'wheel': -45 * t}), rng)           # pods alternate, so 45 degrees closes the loop


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=4)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    ap.add_argument('--frames', type=int, default=144)
    ap.add_argument('--fps', type=int, default=24)
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    sc = build(Wd, Hd, a.seed)
    if a.out.lower().endswith('.mp4'):
        tmp = tempfile.mkdtemp()
        for i in range(a.frames):
            frame(sc, i / a.frames, np.random.default_rng(i)).save(f'{tmp}/{i:04d}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{tmp}/%04d.png',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', a.out], check=True)
    else:
        frame(sc, 0.0, np.random.default_rng(0)).save(a.out)
    print('wrote', a.out)
