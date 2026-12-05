"""Felted-wool Christmas village on a knitted floor. Example scene for wool.py.

  python templates/felt_village.py out.png                 # still
  python templates/felt_village.py out.mp4 --frames 72     # looping animation (needs ffmpeg)
"""
import argparse
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402


blob = W.blob


def hill(size, pts_y, base):
    Wd, _ = size
    xs = np.linspace(-20, Wd + 20, len(pts_y))
    return W.poly(size, [(-20, base)] + list(zip(xs, pts_y)) + [(Wd + 20, base)])


def pine(sc, x, y, s, depth, name=None):
    S = sc.size
    sc.felt(W.rect(S, (x - s * 0.07, y - s * 0.2, x + s * 0.07, y), 2), '#6b4a34', depth, name)
    for i in range(3):
        w, top, bot = s * (0.42 - i * 0.09), y - s * (0.45 + i * 0.26), y - s * (0.12 + i * 0.24)
        sc.felt(W.poly(S, [(x - w, bot), (x, top), (x + w, bot)]), ['#2f6b45', '#377a4d', '#3f8a55'][i], depth, name)
        sc.felt(W.poly(S, [(x - w * 0.55, bot - (bot - top) * 0.45), (x, top - 2), (x + w * 0.55, bot - (bot - top) * 0.45),
                           (x + w * 0.2, bot - (bot - top) * 0.3), (x - w * 0.15, bot - (bot - top) * 0.36)]),
                '#f6f4ee', depth, name, shadow=0.2)


def house(sc, x, y, w, h, body, roof, depth):
    S = sc.size
    sc.felt(W.rect(S, (x, y - h, x + w, y), 6), body, depth)
    rh = h * 0.62
    sc.felt(W.poly(S, [(x - w * 0.12, y - h + 6), (x + w / 2, y - h - rh), (x + w * 1.12, y - h + 6)]), roof, depth)
    sc.felt(W.poly(S, [(x - w * 0.14, y - h + 2), (x + w / 2, y - h - rh - 6), (x + w * 1.14, y - h + 2),
                       (x + w * 0.9, y - h - rh * 0.2), (x + w / 2, y - h - rh * 0.55), (x + w * 0.1, y - h - rh * 0.2)]),
            '#f8f6f0', depth, shadow=0.25)
    sc.felt(W.rect(S, (x + w * 0.72, y - h - rh * 0.95, x + w * 0.86, y - h - rh * 0.35), 2), '#8a4b3a', depth)
    ww = w * 0.2
    for wx in (x + w * 0.16, x + w * 0.64):
        sc.felt(W.rect(S, (wx - 3, y - h * 0.72 - 3, wx + ww + 3, y - h * 0.72 + ww + 3), 3), '#fbf3df', depth, shadow=0.2)
        sc.felt(W.rect(S, (wx, y - h * 0.72, wx + ww, y - h * 0.72 + ww), 2), '#f6c64f', depth, shadow=0, wobble=0.5)
    sc.felt(W.rect(S, (x + w * 0.4, y - h * 0.5, x + w * 0.6, y), 4), '#7a4a2f', depth, shadow=0.2)


def tower(sc, x, y, depth):
    S = sc.size
    sc.felt(W.rect(S, (x - 34, y - 250, x + 34, y), 6), '#c9a26b', depth)
    sc.felt(W.rect(S, (x - 42, y - 262, x + 42, y - 240), 5), '#a87f4f', depth)
    sc.felt(W.poly(S, [(x - 40, y - 258), (x, y - 360), (x + 40, y - 258)]), '#3f6f8f', depth)
    sc.felt(W.poly(S, [(x - 22, y - 310), (x, y - 368), (x + 22, y - 310), (x, y - 322)]), '#f8f6f0', depth, shadow=0.2)
    sc.felt(W.ellipse(S, (x - 27, y - 228, x + 27, y - 174)), '#fbf6e6', depth)
    sc.felt(W.rect(S, (x - 2, y - 220, x + 2, y - 200), 1), '#3a2f2a', depth, shadow=0, wobble=0.3, fuzz=0.3)
    sc.felt(W.rect(S, (x - 1, y - 203, x + 15, y - 199), 1), '#3a2f2a', depth, shadow=0, wobble=0.3, fuzz=0.3)
    for wy in (y - 140, y - 85):
        sc.felt(W.rect(S, (x - 9, wy, x + 9, wy + 28), 8), '#f6c64f', depth, shadow=0.15)


def person(sc, x, y, s, coat, hat, depth, name=None):
    S = sc.size
    sc.felt(W.ellipse(S, (x - s * 0.33, y - s * 0.95, x + s * 0.33, y)), coat, depth, name)
    sc.felt(W.ellipse(S, (x - s * 0.47, y - s * 0.62, x - s * 0.24, y - s * 0.25)), coat, depth, name, shadow=0.2)
    sc.felt(W.ellipse(S, (x + s * 0.24, y - s * 0.62, x + s * 0.47, y - s * 0.25)), coat, depth, name, shadow=0.2)
    sc.felt(W.ellipse(S, (x - s * 0.27, y - s * 1.42, x + s * 0.27, y - s * 0.88)), '#f1cda9', depth, name)
    sc.felt(W.rect(S, (x - s * 0.33, y - s * 0.98, x + s * 0.33, y - s * 0.82), s * 0.08), hat, depth, name, shadow=0.2)
    sc.felt(W.poly(S, [(x - s * 0.3, y - s * 1.22), (x - s * 0.05, y - s * 1.72), (x + s * 0.3, y - s * 1.22)]), hat, depth, name)
    sc.felt(W.ellipse(S, (x - s * 0.15, y - s * 1.84, x + s * 0.07, y - s * 1.62)), '#fbf8f0', depth, name, shadow=0.15)
    for ex in (-0.1, 0.1):
        sc.felt(W.ellipse(S, (x + s * ex - 2, y - s * 1.14 - 2, x + s * ex + 2, y - s * 1.14 + 2)), '#2a2422', depth, name,
                shadow=0, wobble=0, fuzz=0)


def tram(sc, x, y, depth, name='tram'):
    S = sc.size
    for wx in (x + 38, x + 172):
        sc.felt(W.ellipse(S, (wx - 17, y - 22, wx + 17, y + 10)), '#3b3432', depth, name)
    sc.felt(W.rect(S, (x, y - 108, x + 210, y - 8), 16), '#c5382f', depth, name)
    sc.felt(W.rect(S, (x - 6, y - 122, x + 216, y - 100), 10), '#f3ead6', depth, name)
    sc.felt(blob(S, x + 105, y - 124, 100, 14, sc.rng, 4), '#f9f7f1', depth, name, shadow=0.2)
    sc.felt(W.rect(S, (x + 8, y - 44, x + 202, y - 34), 4), '#f0c23f', depth, name, shadow=0.15)
    for i in range(4):
        wx = x + 16 + i * 47
        sc.felt(W.rect(S, (wx, y - 92, wx + 36, y - 54), 6), '#ffe9a6', depth, name, shadow=0.15)
    sc.felt(W.ellipse(S, (x + 196, y - 40, x + 214, y - 22)), '#fff3c0', depth, name, shadow=0.1)


def build(Wd=1280, Hd=720, seed=7):
    rng0 = np.random.default_rng(seed)
    sc = W.Scene(Wd, Hd, seed=seed, focus=0.55, dof=6.0, bg=W.sky((Wd, Hd), rng=rng0))
    S, rng = sc.size, sc.rng
    k = Hd / 720

    def Y(v):
        return v * k

    for cx, cy, rx in ((190, 95, 120), (560, 60, 90), (980, 110, 140)):
        sc.felt(blob(S, cx * k, Y(cy), rx * k, 52 * k, rng), '#fbfaf6', 0.0, shadow=0)
    sc.felt(hill(S, [Y(v) for v in (300, 210, 280, 170, 260, 200, 290)], Y(520)), '#e9eef5', 0.08, shadow=0.15)
    sc.felt(hill(S, [Y(v) for v in (360, 330, 372, 318, 350, 372, 336)], Y(520)), '#6f9a5a', 0.18, shadow=0.25)
    sc.felt(hill(S, [Y(v) for v in (400, 384, 410, 390, 414, 392, 404)], Y(540)), '#f4f3ee', 0.3, shadow=0.25)
    for px, ps in ((70, 120), (330, 100), (455, 132), (840, 110), (1010, 138), (1225, 118)):
        pine(sc, px * k, Y(428), ps * k, 0.34)

    houses = [(120, 120, 96, '#d9a441', '#b5392f'), (300, 104, 84, '#7fa7c9', '#5b3f7a'),
              (800, 112, 90, '#e3c9a3', '#2f6b45'), (960, 128, 100, '#c56a5a', '#3f6f8f'), (1120, 100, 82, '#a9c48a', '#b5392f')]
    for hx, hw, hh, body, roof in houses:
        house(sc, hx * k, Y(470), hw * k, hh * k, body, roof, 0.44)
    tower(sc, 620 * k, Y(476), 0.46)
    sc.felt(hill(S, [Y(v) for v in (470, 462, 474, 460, 472, 464, 470)], Y(520)), '#f7f6f1', 0.5, shadow=0.3)

    # knitted floor in perspective
    hz = Y(440)
    gm = W.rect(S, (-10, Y(486), Wd + 10, Hd + 10))
    sc.knit(gm, '#efe6d4', 0.55, shadow=0.3, uv=W.ground_uv(S, hz, stitch_px=46 * k, row_ratio=1.15), fuzz=0.9)

    tram(sc, 420 * k, Y(572), 0.55)
    people = [(180, 566, 50, '#3f6f8f', '#c5382f'), (300, 612, 58, '#c5382f', '#2f6b45'), (760, 588, 52, '#e0a63a', '#5b3f7a'),
              (900, 628, 60, '#2f6b45', '#c5382f'), (1090, 578, 50, '#8a5aa0', '#e0a63a')]
    for i, (px, py, ps, coat, hat) in enumerate(people):
        person(sc, px * k, Y(py), ps * k, coat, hat, 0.55 + (py - 560) / 400, name=f'p{i}')
    pine(sc, -10 * k, Y(760), 330 * k, 0.95)
    pine(sc, 1265 * k, Y(770), 300 * k, 0.95)

    flakes = []
    for i in range(46):
        fx, fy, fr = rng.uniform(0, Wd), rng.uniform(0, Hd), rng.uniform(3, 8) * k
        dep = rng.uniform(0.2, 1.0)
        sc.felt(W.ellipse(S, (fx - fr, fy - fr, fx + fr, fy + fr)), '#ffffff', dep, name=f'f{i}', shadow=0, wobble=0.6)
        flakes.append((fy, rng.integers(1, 3), rng.uniform(0, 6.28), rng.uniform(4, 12)))
    return sc, flakes, people


def frame(sc, flakes, people, t, rng):
    """t in 0..1, loops seamlessly."""
    H = sc.H
    off = {'tram': (np.sin(t * 2 * np.pi) * 150 * sc.W / 1280, abs(np.sin(t * 16 * np.pi)) * -2)}
    for i, (fy, laps, ph, amp) in enumerate(flakes):
        dy = (t * laps * H + fy) % H - fy
        off[f'f{i}'] = (np.sin(t * 2 * np.pi * laps + ph) * amp, dy)
    for i in range(len(people)):
        off[f'p{i}'] = (0, -abs(np.sin(t * 2 * np.pi * (2 + i % 2) + i)) * 5)
    return W.finish(sc.render(off), rng)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1280x720')
    ap.add_argument('--frames', type=int, default=72)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    sc, flakes, people = build(Wd, Hd, a.seed)
    if a.out.lower().endswith(('.mp4', '.gif')):
        tmp = tempfile.mkdtemp()
        for i in range(a.frames):
            frame(sc, flakes, people, i / a.frames, np.random.default_rng(i)).save(f'{tmp}/{i:04d}.png')
        if a.out.lower().endswith('.mp4'):
            cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{tmp}/%04d.png',
                   '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', a.out]
        else:
            cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{tmp}/%04d.png',
                   '-vf', 'scale=640:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse', a.out]
        subprocess.run(cmd, check=True)
    else:
        frame(sc, flakes, people, 0.08, np.random.default_rng(0)).save(a.out)
    print('wrote', a.out)
