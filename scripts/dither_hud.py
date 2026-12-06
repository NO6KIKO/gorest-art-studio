"""dither_hud.py - turn pictures into a blue dithered "tracking HUD" plate, still or looping video.

  python dither_hud.py out.png  [images ...]            # 1 to 3 images fill the panels; none = built-in sky scene
  python dither_hud.py out.mp4  a.jpg b.jpg c.jpg --names SPIRE,DOME,EMBLEM --frames 144

The look: pictures reduced to chunky ordered-dither blocks in two blues on near-black, laid out on a
golden-section grid (wide top panel, square lower-left, golden spiral, small lower-right panel), under a
big dashed circle, with tracking dots, x/y read-outs, LOCK reticles and ZOOM insets. In video the panels
drift, the dots orbit, the read-outs count, a scan line sweeps and the zoom insets follow their targets.
"""
import argparse
import math
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
                  [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]],
                 np.float32) / 64.0
THEMES = {'blue': dict(bg='#05070F', hi='#A8D4FF', lo='#5E9CEC', dot='#1F3DFF', line='#F2F2F2'),
          'amber': dict(bg='#0B0704', hi='#FFD9A0', lo='#E89A3C', dot='#FF4A1F', line='#F4EEE4'),
          'mint': dict(bg='#04090A', hi='#B8F5DC', lo='#4EC8A0', dot='#1FD0FF', line='#EEF4F2'),
          'rose': dict(bg='#0C0508', hi='#FFC4D6', lo='#E8648C', dot='#8A3DFF', line='#F6EEF0')}


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def font(px):
    for name in ('DejaVuSansMono.ttf', 'DejaVu Sans Mono', 'Menlo.ttc', 'consola.ttf'):
        try:
            return ImageFont.truetype(name, int(px))
        except OSError:
            pass
    try:
        p = subprocess.run(['fc-match', '-f', '%{file}', 'monospace'], capture_output=True, text=True).stdout
        return ImageFont.truetype(p, int(px))
    except Exception:
        return ImageFont.load_default()


def prep(im, black=0.42, edges=0.0):
    """Grey, local contrast stretched, so any picture dithers with clear lights and darks."""
    g = np.asarray(im.convert('L'), np.float32) / 255
    lo, hi = np.percentile(g, [4, 96])
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    g = np.clip(g + 0.6 * (g - ndi.gaussian_filter(g, max(g.shape) / 40)), 0, 1)       # unsharp: keeps edges after dithering
    g0 = g
    g = np.clip((g - black) / (1 - black), 0, 1) ** 0.85
    if edges:                                                                          # draw the contours in, for pale subjects on pale grounds
        e = np.hypot(ndi.sobel(ndi.gaussian_filter(g0, 1.5), 0), ndi.sobel(ndi.gaussian_filter(g0, 1.5), 1))
        g = np.clip(g + edges * e / (np.percentile(e, 99) + 1e-6), 0, 1)
    return g                            # crush the darks to black so shapes float


def builtin(seed=0, n=3, size=900):
    """Original stand-in pictures: clouds with a crescent, a ringed planet, a mountain range."""
    rng = np.random.default_rng(seed)

    def fbm(s):
        out = np.zeros((s, s), np.float32)
        for o in range(5):
            k = 2 ** (o + 2)
            a = rng.random((k + 1, k + 1)).astype(np.float32)
            out += np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((s, s), Image.BICUBIC), np.float32) / 255 / 2 ** o
        return out / out.max()

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    a = np.clip((fbm(size) - 0.45) * 3.2, 0, 1) * np.clip(1.3 - yy * 0.9, 0, 1)
    moon = (np.hypot(xx - 0.72, yy - 0.3) < 0.14) & ~(np.hypot(xx - 0.78, yy - 0.27) < 0.13)
    a = np.maximum(a, moon * 1.0)
    r = np.hypot(xx - 0.5, yy - 0.5)
    lit = np.clip(1.2 - np.hypot(xx - 0.38, yy - 0.36) * 2.6, 0, 1)
    b = (r < 0.3) * (0.25 + 0.75 * lit) * (0.8 + 0.2 * np.sin(yy * 60 + fbm(size) * 6))
    ring = np.abs(np.hypot((xx - 0.5), (yy - 0.5) * 3.2) - 0.43) < 0.035
    b = np.maximum(b, ring * (0.9 - 0.5 * ((r < 0.3) & (yy < 0.5))))
    h1 = 0.55 + 0.25 * (fbm(size)[size // 2][None, :] - 0.5) * 2 - 0.18 * np.exp(-((xx - 0.45) / 0.18) ** 2)
    c = (yy > h1) * np.clip(0.95 - (yy - h1) * 2.2 + 0.25 * (fbm(size) - 0.5), 0.08, 1) + (yy <= h1) * (fbm(size) > 0.78) * 0.9
    return [Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)) for v in (a, b, c)][:n]


def dither(g, cell, th, level=0.0):
    """g: grey cells (h, w) in 0..1 -> RGB block image (h*cell, w*cell). Two blues: sparse small dots, then full blocks."""
    h, w = g.shape
    T = np.tile(BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w]
    on = g + level > T * 0.92 + 0.06
    big = g + level > T * 0.6 + 0.5
    m = np.zeros((cell, cell), np.float32)
    m[: cell - 1, : cell - 1] = 1                                   # one-pixel gutter between blocks
    s = np.zeros((cell, cell), np.float32)
    pad = max(1, cell // 4)
    s[pad: cell - 1 - pad + 1, pad: cell - 1 - pad + 1] = 1         # the smaller dot
    A = np.kron((on & big).astype(np.float32), m) + np.kron((on & ~big).astype(np.float32), s)
    C = np.kron(np.where(big, 1.0, 0.0).astype(np.float32), np.ones((cell, cell), np.float32))
    col = rgb(th['hi'])[None, None] * C[..., None] + rgb(th['lo'])[None, None] * (1 - C[..., None])
    return rgb(th['bg'])[None, None] * (1 - A[..., None]) + col * A[..., None]


def view(src, w, h, cell, pan=(0, 0), zoom=1.15):
    """Crop `src` (grey array) to the panel's shape with a little pan, and reduce it to one value per cell."""
    H, W = src.shape
    ar = w / h
    cw, ch = (W, W / ar) if W / H < ar else (H * ar, H)
    cw, ch = cw / zoom, ch / zoom
    x0 = (W - cw) / 2 * (1 + pan[0])
    y0 = (H - ch) / 2 * (1 + pan[1])
    im = Image.fromarray((src * 255).astype(np.uint8)).resize((max(1, w // cell), max(1, h // cell)), Image.BOX, box=(x0, y0, x0 + cw, y0 + ch))
    return np.asarray(im, np.float32) / 255


def spiral(d, x, y, w, h, col, n=8, lw=2):
    """Golden squares and quarter arcs inside the rectangle (x, y, w, h); returns the eye of the spiral."""
    for i in range(n):
        k = i % 4
        if k == 0:
            s = h; sq = (x, y, x + s, y + s); c = (x + s, y + s); ang = (180, 270); x, w = x + s, w - s
        elif k == 1:
            s = w; sq = (x, y, x + s, y + s); c = (x, y + s); ang = (270, 360); y, h = y + s, h - s
        elif k == 2:
            s = h; sq = (x + w - s, y, x + w, y + s); c = (x + w - s, y); ang = (0, 90); w = w - s
        else:
            s = w; sq = (x, y + h - s, x + s, y + h); c = (x + s, y + h - s); ang = (90, 180); h = h - s
        if s < 3:
            break
        d.rectangle(sq, outline=col, width=lw)
        d.arc((c[0] - s, c[1] - s, c[0] + s, c[1] + s), ang[0], ang[1], fill=col, width=lw)
    return x + w / 2, y + h / 2


class Plate:
    def __init__(self, images, size=1080, cell=6, theme='blue', names=None, seed=1, black=0.42, edges=0.0):
        self.S, self.cell, self.th = size, cell, THEMES[theme]
        self.whole = len(images) == 1                 # one picture: spread it across the whole frame so the subject stays readable
        self.src = [prep(im, black, edges) for im in (images or builtin(seed))]
        while len(self.src) < 3:
            self.src.append(self.src[len(self.src) % max(1, len(self.src))])
        self.names = (names or ['HORIZON', 'CORE', 'EMBLEM']) + ['TARGET'] * 3
        rng = np.random.default_rng(seed)
        self.stars = rng.random((260, 3))
        self.orbit = [(rng.uniform(0, math.tau), int(rng.choice([-2, -1, 1, 1, 2])), rng.uniform(5, 13)) for _ in range(9)]
        self.free = [(rng.uniform(0.12, 0.88), rng.uniform(0.12, 0.88), rng.uniform(0.03, 0.09), rng.uniform(0, math.tau), int(rng.choice([1, 2, 3])), rng.uniform(4, 10))
                     for _ in range(9)]
        S = size
        m = round(S * 0.068 / cell) * cell
        side = (S - 2 * m) // (2 * cell) * 2 * cell
        self.m, self.side = m, side
        hs = side // 2
        g = int(hs * 0.382 / cell) * cell
        self.P = dict(top=(m, m, side, hs), left=(m, m + hs, hs, hs), gold=(m + hs, m + hs, int(g * 1.618), g),
                      small=(m + hs, m + hs + g, hs - g, hs - g), cross=(m + hs + int(g * 1.618), m + hs, hs - int(g * 1.618), g))

    def frame(self, t):
        S, c, th, P = self.S, self.cell, self.th, self.P
        tau, k = math.tau, S / 1080
        img = np.tile(rgb(th['bg'])[None, None], (S, S, 1))
        for sx, sy, sp in self.stars:                                                  # stars, a few twinkling
            b = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(tau * (t * (1 + int(sp * 3)) + sp)))
            img[int(sy * (S - 1)), int(sx * (S - 1))] = rgb(th['hi']) * b * (0.4 + 0.6 * sp)
        pans = [(0.5 * math.sin(tau * t), 0.2 * math.cos(tau * t)), (0.3 * math.cos(tau * t), 0.35 * math.sin(tau * t)), (0.4 * math.sin(tau * t + 2), 0.3 * math.cos(tau * t + 1))]
        cells = {}
        if self.whole:
            G = view(self.src[0], self.side, self.side, c, (0.25 * math.sin(tau * t), 0.0), zoom=1.04)
        for key, i in (('top', 0), ('left', 1), ('small', 2)):
            x, y, w, h = P[key]
            if self.whole:
                g = G[(y - self.m) // c:(y - self.m + h) // c, (x - self.m) // c:(x - self.m + w) // c].copy()
            else:
                g = view(self.src[i], w, h, c, pans[i])
            if key == 'top':                                                           # a bright scan band sweeping down
                yy = (np.arange(g.shape[0]) / g.shape[0])[:, None]
                g = np.clip(g + 0.22 * np.exp(-((yy - t) % 1.0 / 0.035) ** 2), 0, 1)
            cells[key] = g
            blk = dither(g, c, th)
            img[y:y + blk.shape[0], x:x + blk.shape[1]] = blk[: S - y, : S - x]

        # targets: the brightest region of each panel, nudged round a small loop
        targets = {}
        for key, i in (('top', 0), ('left', 1), ('small', 2)):
            x, y, w, h = P[key]
            g = ndi.gaussian_filter(cells[key], 3)
            gy, gx = np.unravel_index(np.argmax(g[2:-2, 2:-2]), (g.shape[0] - 4, g.shape[1] - 4))
            targets[key] = (x + (gx + 2) * c + 10 * k * math.cos(tau * t * 2 + i), y + (gy + 2) * c + 10 * k * math.sin(tau * t * 2 + i))

        # zoom insets: the cells round each target, drawn 3x bigger
        zb = int(132 * k / (3 * c)) * 3 * c
        insets = (('top', (P['top'][0] + int(12 * k), P['top'][1] + int(12 * k))), ('small', (S - self.m - zb - int(6 * k), S - self.m - zb - int(34 * k))))
        for key, (zx, zy) in insets:
            x, y, w, h = P[key]
            g = cells[key]
            n = zb // (3 * c)
            cx_, cy_ = int((targets[key][0] - x) / c), int((targets[key][1] - y) / c)
            cx_, cy_ = int(np.clip(cx_, n // 2, g.shape[1] - n + n // 2)), int(np.clip(cy_, n // 2, g.shape[0] - n + n // 2))
            sub = g[cy_ - n // 2: cy_ - n // 2 + n, cx_ - n // 2: cx_ - n // 2 + n]
            blk = dither(sub, 3 * c, th, level=-0.12)
            img[zy:zy + blk.shape[0], zx:zx + blk.shape[1]] = blk

        # ---- line work, drawn at 2x and reduced so thin lines stay smooth
        Q = 2
        ov = Image.new('RGBA', (S * Q, S * Q), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        line = tuple(int(v) for v in rgb(th['line']))
        dotc = tuple(int(v) for v in rgb(th['dot']))
        L = lambda a: line + (a,)  # noqa: E731
        q = lambda *v: tuple(int(round(u * Q)) for u in v)  # noqa: E731
        f_s, f_l = font(13 * k * Q), font(12 * k * Q)
        m, side = self.m, self.side
        bgc = tuple(int(v) for v in rgb(th['bg']))

        def label(x, y, text, f):                              # text on a dark plate so it reads over the blocks
            bb = d.textbbox(q(x, y), text, font=f)
            d.rectangle((bb[0] - 4 * Q, bb[1] - 3 * Q, bb[2] + 4 * Q, bb[3] + 3 * Q), fill=bgc + (215,))
            d.text(q(x, y), text, font=f, fill=L(235))

        d.rectangle(q(m, m, m + side, m + side), outline=L(110), width=Q)
        for key in ('left', 'small', 'cross'):
            x, y, w, h = P[key]
            d.rectangle(q(x, y, x + w, y + h), outline=L(230), width=Q)
        d.line(q(m, m + side // 2, m + side, m + side // 2), fill=L(230), width=Q)
        gx, gy, gw, gh = P['gold']
        eye = spiral(d, gx * Q, gy * Q, gw * Q, gh * Q, L(235), lw=Q)
        x, y, w, h = P['cross']                                                        # the X mark
        pad = w * 0.2
        ca = 0.5 + 0.5 * math.sin(tau * t * 2)
        for a_, b_ in (((x + pad, y + pad), (x + w - pad, y + h - pad)), ((x + w - pad, y + pad), (x + pad, y + h - pad))):
            d.line(q(*a_, *b_), fill=tuple(int(v) for v in rgb(th['hi'])) + (int(150 + 100 * ca),), width=int(5 * k * Q))
        x, y, w, h = P['left']                                                         # big arc and inner circles
        d.arc(q(x, y - h, x + 2 * w, y + h), 90, 180, fill=L(240), width=int(1.5 * Q))
        d.ellipse(q(x + w * 0.02, y + h * 0.02, x + w * 0.98, y + h * 0.98), outline=L(70), width=1)
        x, y, w, h = P['small']
        d.ellipse(q(x, y, x + w, y + h), outline=L(90), width=1)
        C0, R = S / 2, side / 2 - 2 * k                                                # the great dashed circle, slowly turning
        nd = 72
        for i in range(nd):
            a0 = tau * (i + t * 3) / nd
            d.arc(q(C0 - R, C0 - R, C0 + R, C0 + R), math.degrees(a0), math.degrees(a0 + tau / nd * 0.55), fill=L(255), width=int(2.4 * Q))

        pts = []
        for ph, sp, r in self.orbit:                                                   # dots riding the circle
            a = ph + tau * t * sp
            pts.append((C0 + R * math.cos(a), C0 + R * math.sin(a), r))
        for fx, fy, amp, ph, sp, r in self.free:                                       # dots wandering inside
            pts.append((m + side * (fx + amp * math.sin(tau * t * sp + ph)), m + side * (fy + amp * math.cos(tau * t * sp + ph * 1.7)), r))
        hub = (eye[0] / Q, eye[1] / Q)
        for i, (px, py, r) in enumerate(pts):
            if i % 2 == 0:
                d.line(q(px, py, *hub), fill=L(38), width=1)
            r_ = r * k * (0.75 + 0.25 * math.sin(tau * t * 2 + i))
            d.ellipse(q(px - r_, py - r_, px + r_, py + r_), fill=dotc + (255 if i % 3 else 170,))
            if i % 2 == 1 or i < 3:
                label(px + 14 * k, py - 8 * k, f'x: {int(px / S * 400):3d}  y: {int(py / S * 400):3d}', f_s)
        for (key, (zx, zy)), nm in zip(insets, (self.names[0], self.names[2])):        # zoom boxes and their lock reticles
            d.rectangle(q(zx - 1, zy - 1, zx + zb, zy + zb), outline=L(170), width=Q)
            label(zx, zy + zb + 7 * k, f'ZOOM  {nm}', f_l)
            tx, ty = targets[key]
            rr = 15 * k
            d.rectangle(q(tx - rr, ty - rr, tx + rr, ty + rr), outline=L(210), width=Q)
            d.line(q(tx, ty, zx + zb / 2, zy + zb / 2), fill=L(60), width=1)
            label(tx + rr + 6 * k, ty - 8 * k, f'LOCK {nm}', f_l)
        tx, ty = targets['left']
        d.ellipse(q(tx - 20 * k, ty - 20 * k, tx + 20 * k, ty + 20 * k), outline=L(200), width=Q)
        label(tx + 26 * k, ty - 8 * k, f'LOCK {self.names[1]}', f_l)
        d.text(q(m, m + side + 10 * k), f'T+{t * 8:05.2f}s   CELL {c}px   PHI 1.618', font=f_l, fill=L(150))
        ov = np.asarray(ov.resize((S, S), Image.LANCZOS), np.float32)
        a = ov[..., 3:4] / 255
        return Image.fromarray(np.clip(img * (1 - a) + ov[..., :3] * a, 0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('images', nargs='*')
    ap.add_argument('--size', type=int, default=1080)
    ap.add_argument('--cell', type=int, default=6, help='dither block size in px (4 fine, 6 default, 9 chunky)')
    ap.add_argument('--theme', default='blue', choices=sorted(THEMES))
    ap.add_argument('--names', default='', help='comma-separated labels for the three panels')
    ap.add_argument('--frames', type=int, default=144)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--black', type=float, default=0.42, help='how much of the dark end is crushed to black (0 keeps everything)')
    ap.add_argument('--edges', type=float, default=0.0, help='add drawn contours, 0 to 1; use for pale subjects on pale grounds')
    a = ap.parse_args()
    pl = Plate([Image.open(p) for p in a.images], a.size, a.cell, a.theme, [n.strip().upper() for n in a.names.split(',') if n.strip()] or None, a.seed, a.black, a.edges)
    if a.out.lower().endswith('.mp4'):
        tmp = tempfile.mkdtemp()
        for i in range(a.frames):
            pl.frame(i / a.frames).save(f'{tmp}/{i:04d}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{tmp}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                        '-crf', '18', a.out], check=True)
    else:
        pl.frame(0.12).save(a.out)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
