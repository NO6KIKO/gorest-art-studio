"""Turn any picture into wool.

  python woolify.py in.jpg out.png --mode stitch --stitch 14   # yarn "painting": stitches follow the brush strokes
  python woolify.py in.jpg out.png --mode punch  --colors 8    # punch-needle loop pile, flat colour areas

  python woolify.py in.jpg out.png --mode knit  --stitch 18   # knitted jumper / pixel-knit
  python woolify.py in.jpg out.png --mode felt  --colors 10   # needle-felt applique

knit: one colour per stitch (the image becomes a knitting chart), stockinette relief.
felt: the image is reduced to a few flat colour regions, each rendered as a puffy
      felt patch and stacked largest-first. Works best on logos, icons, flat art.
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402


def load(path, width):
    im = Image.open(path).convert('RGB')
    if im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    return im


def as_knit(im, stitch, colors, rng):
    Wd, Hd = im.size
    sw, sh = stitch, max(2, round(stitch * 0.8))
    grid = (max(1, Wd // sw), max(1, Hd // sh))
    if colors:      # quantise first, then pick one yarn per stitch (no muddy in-between colours)
        q = im.quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        small = q.filter(ImageFilter.ModeFilter(5)).resize(grid, Image.NEAREST).convert('RGB')
    else:
        small = im.resize(grid, Image.BOX)
    a = np.asarray(small, np.float32) / 255
    yy, xx = np.mgrid[0:Hd, 0:Wd]
    # each V stitch takes its colour from the row it hangs from
    U, V = xx / sw, yy / sh
    row = np.clip(np.floor(V - 0.55 * np.abs((U % 1) - 0.5) * 2 + 0.5).astype(int), 0, a.shape[0] - 1)
    colmap = a[row, np.clip(xx // sw, 0, a.shape[1] - 1)]
    sprite = W.knit(np.ones((Hd, Wd), np.float32), colmap, rng, stitch=(sw, sh), fuzz=0.8)
    sc = W.Scene(Wd, Hd, bg=np.zeros((Hd, Wd, 3), np.float32), focus=0.5)
    sc.add(sprite, 0.5, shadow=0)
    return W.finish(sc.render(), rng, tilt=(0.0, 0.0), vignette=0.18)


def as_felt(im, colors, rng):
    Wd, Hd = im.size
    q = im.filter(ImageFilter.MedianFilter(7)).quantize(colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = q.filter(ImageFilter.ModeFilter(9))
    idx = np.asarray(q)
    pal = np.asarray(q.getpalette()[:colors * 3], np.float32).reshape(-1, 3) / 255
    order = sorted(range(len(pal)), key=lambda i: -(idx == i).sum())
    sc = W.Scene(Wd, Hd, bg=np.tile(pal[order[0]], (Hd, Wd, 1)), focus=0.5)
    sc.felt(np.ones((Hd, Wd), np.float32), pal[order[0]], 0.5, shadow=0, puff=0.3, wobble=0)
    for i in order[1:]:
        m = (idx == i).astype(np.float32)
        if m.sum() < 40:
            continue
        sc.felt(m, pal[i], 0.5, shadow=0.3, puff=0.8)
    return W.finish(sc.render(), rng, tilt=(0.0, 0.0), vignette=0.18)


def as_stitch(im, width, colors, rng, punch=False):
    """Yarn painting: stitches follow the picture's own edges and strokes."""
    Wd, Hd = im.size
    if colors:
        q = im.filter(ImageFilter.MedianFilter(5)).quantize(colors, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
        im = q.filter(ImageFilter.ModeFilter(7 if punch else 3)).convert('RGB')
    a = np.asarray(im, np.float32) / 255
    lum = a.mean(2, keepdims=True)
    a = np.clip(lum + (a - lum) * 1.15, 0, 1)                    # yarn is a bit more saturated than paint
    fld = Y.image_field(a, sigma=width * 0.6)
    full = np.ones((Hd, Wd), np.float32)
    fn = Y.loops if punch else Y.stitches
    kw = dict(width=width, per='stitch', puff=0, edge_wobble=0, jitter=0.08)
    if not punch:
        kw['length'] = width * 2.2
    sc = W.Scene(Wd, Hd, bg=a * 0.4, focus=0.5)
    sc.add(fn(full, a, fld, rng, **kw), 0.5, shadow=0)
    return Y.finish(sc.render(), rng)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--mode', choices=['knit', 'felt', 'stitch', 'punch'], default='knit')
    ap.add_argument('--width', type=int, default=1200)
    ap.add_argument('--stitch', type=int, default=18, help='stitch width in px (knit)')
    ap.add_argument('--colors', type=int, default=0, help='yarn colours (0 = unlimited for knit, 10 for felt)')
    ap.add_argument('--seed', type=int, default=3)
    ap.add_argument('--palette', default=None, help='re-colour with a named palette, see palettes.py')
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    im = load(a.src, a.width)
    if a.palette:
        import palettes
        im = Image.fromarray((palettes.grade(np.asarray(im, np.float32) / 255, a.palette) * 255).astype(np.uint8))
    if a.mode == 'knit':
        out = as_knit(im, a.stitch, a.colors, rng)
    elif a.mode == 'felt':
        out = as_felt(im, a.colors or 10, rng)
    else:
        out = as_stitch(im, max(5, a.stitch * 0.6), a.colors or (14 if a.mode == 'punch' else 0), rng, a.mode == 'punch')
    out.save(a.out)
    print('wrote', a.out)
