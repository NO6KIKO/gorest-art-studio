"""pixel_rpg.py - turn any picture into a limited-palette, dithered pixel-art scene framed as a retro
dungeon-crawler screen (message log, title banner, command menu, party status bars). Still or looping video.

  python pixel_rpg.py out.png scene.jpg --palette crypt --title "Frozen Gate" --log "Aria uses Freeze.|It was a critical hit!"
  python pixel_rpg.py out.mp4 scene.jpg --palette frost --frames 72

Everything is drawn on a small canvas (default 320x240) with hard pixels and a bitmap font, then scaled up
with nearest-neighbour. Names, numbers and interface are invented; nothing is taken from an existing game.
"""
import argparse
import math
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16
# ramp dark -> light (5 steps), then ui panel, ui text, accent
PALETTES = {'crypt': (['#120a12', '#3a1a22', '#243a5a', '#b58a5a', '#f2dca0'], '#101c38', '#f2dca0', '#d83a2e'),
            'frost': (['#16161e', '#4a4e62', '#8a90a4', '#b6d6c0', '#eef2ee'], '#16161e', '#eef2ee', '#d83a4a'),
            'ember': (['#140a1e', '#4a1e32', '#7a3e3a', '#b87a52', '#f0d49a'], '#140a1e', '#f0d49a', '#e0a04a'),
            'moss': (['#0e120e', '#1e3a2a', '#3a6a3e', '#c8b06a', '#f4e6b0'], '#0e1a30', '#f4e6b0', '#d83a2e')}


def hx(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def pixelate(im, w, h, ramp, pan=0.0, shimmer=0.0, focus_y=0.5):
    """Crop to w:h, shrink, stretch contrast, and dither onto the colour ramp. Returns HxWx3 uint8."""
    W, H = im.size
    ar = w / h
    cw, ch = (W, W / ar) if W / H < ar else (H * ar, H)
    cw, ch = cw / 1.08, ch / 1.08
    x0, y0 = (W - cw) / 2 * (1 + pan), (H - ch) * focus_y
    g = np.asarray(im.convert('L').resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)), np.float32) / 255
    lo, hi = np.percentile(g, [3, 97])
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    g = np.clip(g + 0.5 * (g - ndi.gaussian_filter(g, 6)), 0, 1) ** 1.25            # crisp edges, heavier darks
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - 0.55 * (((xx / w - 0.5) * 2) ** 2 + ((yy / h - 0.45) * 2) ** 2) ** 1.2   # dark corners, like a torch-lit room
    g = np.clip(g * np.clip(vig, 0.15, 1) + shimmer, 0, 1)
    n = len(ramp) - 1
    v = g * n
    idx = np.clip(np.floor(v + (np.tile(B4, (h // 4 + 1, w // 4 + 1))[:h, :w] - 0.5) * 0.9 + 0.5), 0, n).astype(int)
    return np.array([hx(c) for c in ramp], np.uint8)[idx]


def render(im, t=0.0, palette='crypt', title='Hollow Gate', log=None, party=None, menu=None, size=(320, 240), scale=4, focus_y=0.5):
    ramp, panel, ink, accent = PALETTES[palette]
    w, h = size
    tau = math.tau
    a = pixelate(im, w, h, ramp, pan=0.25 * math.sin(tau * t), shimmer=0.03 * math.sin(tau * t * 2), focus_y=focus_y)
    cv = Image.fromarray(a)
    d = ImageDraw.Draw(cv)
    d.fontmode = '1'
    f = ImageFont.load_default()
    P, I, A, mid = hx(panel), hx(ink), hx(accent), hx(ramp[2])

    def box(x0, y0, x1, y1, corners=True):
        d.rectangle((x0, y0, x1, y1), fill=P, outline=mid)
        if corners:
            for cx_, cy_ in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
                d.rectangle((cx_ - 1, cy_ - 1, cx_ + 1, cy_ + 1), fill=I)

    # message log, typed out over the loop
    log = log or ['Aria gathers her focus...', 'Bram uses Ember Lance.', 'The gate shudders. Critical hit!']
    box(46, 3, w - 60, 3 + 11 * len(log) + 4, corners=False)
    shown = int((t * 1.4 % 1.0001) * sum(len(s_) for s_ in log) * 1.3) if t > 0 else 10 ** 6
    for i, s_ in enumerate(log):
        d.text((50, 4 + 11 * i), s_[:max(0, shown)], font=f, fill=I)
        shown -= len(s_)
    box(w - 54, 14, w - 4, 28)
    d.text((w - 50, 15), 'Retreat', font=f, fill=I)

    # title banner
    tw = d.textlength(title, font=f)
    box(int(w / 2 - tw / 2 - 14), 44, int(w / 2 + tw / 2 + 14), 58)
    d.text((int(w / 2 - tw / 2), 45), title, font=f, fill=I)

    # floating hit number
    if 0.35 < t % 1.0 < 0.8:
        yy = 96 - int((t % 1.0 - 0.35) * 40)
        d.text((w // 2 - 22, yy), 'CRITICAL', font=f, fill=A)
        d.text((w // 2 - 8, yy + 10), '173', font=f, fill=A)

    # command menu, with a cursor that steps through the entries
    menu = menu or ['Strike', 'Focus', 'Defend', 'Frost Veil', 'Ember Lance', 'Use item']
    sel = int(t * len(menu) * 2) % len(menu)
    for i, s_ in enumerate(menu):
        x0, y0 = 4 + (i % 3) * 78, h - 78 + (i // 3) * 14
        box(x0, y0, x0 + 74, y0 + 12, corners=False)
        if i == sel:
            d.rectangle((x0, y0, x0 + 74, y0 + 12), outline=I)
        d.text((x0 + 6, y0), s_, font=f, fill=I)

    # party bars
    party = party or [('Aria', 135, 174, 44, 80), ('Bram', 110, 119, 90, 90), ('Coda', 17, 154, 81, 81), ('Dell', 142, 147, 73, 83)]
    pw = (w - 8) // len(party)
    for i, (nm, hp, hpm, tp, tpm) in enumerate(party):
        x0, y0 = 4 + i * pw, h - 46
        hp = max(0, hp - (int(20 * max(0, math.sin(tau * t))) if i == 2 else 0))
        box(x0, y0, x0 + pw - 4, h - 4)
        d.text((x0 + 4, y0 + 1), nm, font=f, fill=I)
        d.text((x0 + 4, y0 + 12), f'HP {hp}/{hpm}', font=f, fill=I)
        d.text((x0 + 4, y0 + 22), f'TP {tp}/{tpm}', font=f, fill=I)
        bw = pw - 12
        d.rectangle((x0 + 4, y0 + 35, x0 + 4 + bw, y0 + 36), fill=hx(ramp[1]))
        d.rectangle((x0 + 4, y0 + 35, x0 + 4 + int(bw * hp / hpm), y0 + 36), fill=A if hp / hpm < 0.3 else I)
        d.rectangle((x0 + 4, y0 + 38, x0 + 4 + int(bw * tp / tpm), y0 + 39), fill=mid)
        # tiny crest instead of a portrait: a different simple emblem per member
        ex, ey = x0 + pw - 20, y0 + 5
        d.rectangle((ex, ey, ex + 11, ey + 11), outline=mid)
        if i % 4 == 0:
            d.polygon([(ex + 5, ey + 2), (ex + 9, ey + 9), (ex + 2, ey + 9)], fill=I)
        elif i % 4 == 1:
            d.ellipse((ex + 3, ey + 3, ex + 8, ey + 8), fill=I)
        elif i % 4 == 2:
            d.rectangle((ex + 3, ey + 3, ex + 8, ey + 8), fill=A)
        else:
            d.line((ex + 2, ey + 2, ex + 9, ey + 9), fill=I)
            d.line((ex + 9, ey + 2, ex + 2, ey + 9), fill=I)
    return cv.resize((w * scale, h * scale), Image.NEAREST)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('image')
    ap.add_argument('--palette', default='crypt', choices=sorted(PALETTES))
    ap.add_argument('--title', default='Hollow Gate')
    ap.add_argument('--log', default='', help='log lines separated by |')
    ap.add_argument('--scale', type=int, default=4)
    ap.add_argument('--focus-y', type=float, default=0.5, help='which part of a tall picture to show: 0 top, 1 bottom')
    ap.add_argument('--frames', type=int, default=72)
    ap.add_argument('--fps', type=int, default=12)
    a = ap.parse_args()
    im = Image.open(a.image).convert('RGB')
    kw = dict(palette=a.palette, title=a.title, log=[s for s in a.log.split('|') if s] or None, scale=a.scale, focus_y=a.focus_y)
    if a.out.lower().endswith('.mp4'):
        tmp = tempfile.mkdtemp()
        for i in range(a.frames):
            render(im, i / a.frames, **kw).save(f'{tmp}/{i:04d}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-i', f'{tmp}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                        '-crf', '16', a.out], check=True)
    else:
        render(im, 0.5, **kw).save(a.out)
    print('wrote', a.out)
