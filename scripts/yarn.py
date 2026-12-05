"""yarn.py - yarn embroidery / couched-yarn "painting" look, built on wool.py.

Every region is filled with thick twisted yarn strands laid side by side. What
changes from region to region is the *direction field* the strands follow:

  mode='dir'      straight rows at `angle` (sky bands, waterfalls, fields)
  mode='contour'  strands follow the outline inwards (clouds, hills, stars);
                  a colour list gives rainbow outlines for free
  mode='spiral'   one strand coiled from the centre (suns, swirls, knots)
  mode='radial'   strands fan out from `center` (petals, rays)

Per pixel we compute (s, a): s = position across the strands, a = position
along them. From those: strand index, round cross-section, diagonal ply twist,
stitch ends, fibre streaks. Height -> normals -> soft light + sheen.
"""
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

import wool as W

_TAB = np.random.default_rng(12345).random(8192).astype(np.float32)
_HALF = W.LIGHT + np.array([0, 0, 1], np.float32)
_HALF /= np.linalg.norm(_HALF)


def _rnd(k, salt=0):
    return _TAB[np.mod(k.astype(np.int64) * 7919 + salt * 104729, 8192)]


def _streak(x):
    i = np.floor(x).astype(np.int64)
    f = x - i
    return _TAB[np.mod(i, 8192)] * (1 - f) + _TAB[np.mod(i + 1, 8192)] * f


def _light(hgt):
    gy, gx = np.gradient(hgt)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip(0.50 + 0.62 * (n @ W.LIGHT), 0.18, 1.3)
    spec = np.clip(n @ _HALF, 0, 1) ** 22 * 0.05
    return diff, spec


def yarn(mask, colors, rng, width=16, mode='contour', angle=0.0, center=None,
         stitch=0.0, puff=1.0, order='bands', band=1, wobble=1.0, fuzz=0.5,
         jitter=0.10, twist=1.0, edge_wobble=0.6, wave=None):
    """Fill `mask` with twisted yarn strands. Returns (rgba sprite, origin).

    colors   one colour or a list. order='bands': strand 0 (outermost in contour
             mode) gets colors[0] ... last colour repeats; 'cycle': repeats the
             list; 'random': random pick per strand. `band` = strands per colour.
    wave     (amplitude, wavelength) in px: rows undulate instead of running straight
             (mode='dir'). Use it almost always; straight rows look machine-made.
    stitch   stitch length in px (0 = continuous yarn). Strands dive into the
             cloth at staggered stitch ends, like satin / brick stitch.
    """
    bb = W._crop(mask, 14)
    if bb is None:
        return None
    x0, y0, x1, y1 = bb
    m = mask[y0:y1, x0:x1]
    h, w = m.shape
    if edge_wobble > 0:
        m = ndi.gaussian_filter(m, 0.8) + (W.noise(h, w, max(width * 0.9, 5), rng) - 0.5) * 0.35 * edge_wobble
        m = np.clip((m - 0.5) * 5 + 0.5, 0, 1)
    inside = m > 0.5
    if not inside.any():
        return None
    d = ndi.distance_transform_edt(inside).astype(np.float32)
    area = float(inside.sum())
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    # hand-laid wobble: warp the coordinate frame a little
    xx = xx + (W.noise(h, w, width * 6, rng) - 0.5) * width * 1.1 * wobble
    yy = yy + (W.noise(h, w, width * 6, rng) - 0.5) * width * 1.1 * wobble
    if center is None:
        ys, xs = np.nonzero(inside)
        center = (x0 + xs.mean(), y0 + ys.mean())
    cx, cy = center
    r = np.hypot(xx - cx, yy - cy)
    th = np.arctan2(yy - cy, xx - cx)

    if mode == 'dir':
        ca, sa = np.cos(angle), np.sin(angle)
        s, a = -xx * sa + yy * ca, xx * ca + yy * sa
        if wave:
            amp, wl = wave
            ph = rng.random(3) * 6.28
            s = s + amp * (np.sin(2 * np.pi * a / wl + ph[0] + s / (wl * 0.9))
                           + 0.45 * np.sin(2 * np.pi * a / (wl * 0.43) + ph[1] - s / (wl * 0.6))
                           + 0.6 * np.sin(2 * np.pi * s / (wl * 1.7) + ph[2]) * np.sin(2 * np.pi * a / (wl * 1.9)))
    elif mode == 'contour':
        dd = ndi.gaussian_filter(d, 1.0) + (W.noise(h, w, width * 5, rng) - 0.5) * width * 0.5 * wobble
        s, a = dd - 0.5, th * np.sqrt(area / np.pi) * 0.9
    elif mode == 'spiral':
        s, a = r + width * th / (2 * np.pi), th * np.maximum(r, width)
    elif mode == 'radial':
        R = np.sqrt(area / np.pi) * 0.75
        s, a = th * R, r
    else:
        raise ValueError(mode)

    k = np.floor(s / width)
    c = s / width - k
    per = mode != 'spiral'                      # a spiral is one single strand
    r1 = _rnd(k, 1) if per else np.zeros_like(c)
    r2 = _rnd(k, 2) if per else np.zeros_like(c)

    prof = np.sqrt(np.clip(1 - (2 * c - 1) ** 2, 0, 1))
    pitch = width * 0.95
    q = a / pitch + (c - 0.5) * 1.15 * twist + r1 * 3.0
    ply = np.abs(np.sin(np.pi * q)) ** 0.55
    hgt = width * 0.5 * prof * (0.70 + 0.30 * ply)
    dip = 1.0
    if stitch > 0:
        e = ((a + (c - 0.5) * width * 0.9) / stitch + r2 * 5.0) % 1.0   # slanted, not square, ends
        dip = np.clip(np.minimum(e, 1 - e) * stitch / (width * 0.55), 0, 1) ** 0.5
        hgt = hgt * (0.50 + 0.50 * dip)
    rr = float(np.clip(np.sqrt(area) * 0.10, 3, 26)) * puff
    dome = rr * (1 - np.exp(-d / max(rr, 1e-3)))
    tuck = np.clip(d / (width * 0.45), 0, 1) ** 0.5       # strands roll under at the edge
    hgt = ndi.gaussian_filter(hgt * tuck + dome, 0.7)
    diff, spec = _light(hgt)

    cols = np.array([W.hexrgb(c_) for c_ in (colors if isinstance(colors, (list, tuple)) else [colors])], np.float32)
    ki = (k // band).astype(np.int64)
    if mode == 'spiral' and len(cols) > 1:
        # one coiled strand: change colour along its length (variegated yarn), so there is no seam
        rc = np.maximum((k + 0.5) * width - width * th / (2 * np.pi), 0)
        ki = np.floor(np.pi * rc * rc / width / (band * width * 9)).astype(np.int64)
    if order == 'bands':
        ci = np.clip(ki, 0, len(cols) - 1)
    elif order == 'cycle':
        ci = np.mod(ki, len(cols))
    else:
        ci = (_rnd(ki, 3) * len(cols)).astype(np.int64) % len(cols)
    base = cols[ci]
    fib = _streak(q * 5.0 + k * 17.3) * 0.6 + _streak(q * 13.0 + k * 5.1) * 0.4
    tone = 1 + jitter * (r1 - 0.5) * 2 + 0.30 * (fib - 0.5) + 0.08 * (W.noise(h, w, width * 4, rng) - 0.5)
    occl = (0.42 + 0.58 * prof ** 0.6) * (0.80 + 0.20 * ply) * (0.74 + 0.26 * dip) * (0.7 + 0.3 * tuck)
    rgb = base * (tone * occl * diff)[..., None] + spec[..., None] * prof[..., None]

    F = W._fibres(m, d, cols.mean(0), rng, 0.12 * fuzz, 0.35 * fuzz, float(np.clip(width * 0.5, 4, 9)))
    fa = F[..., 3:4] * 0.55
    ftint = np.clip(base * (F[..., :3].mean(2, keepdims=True) / max(cols.mean(), 1e-3)) * 1.1, 0, 1)
    rgb = rgb * (1 - fa) + ftint * fa
    alpha = np.maximum(m, fa[..., 0])
    return np.dstack([np.clip(rgb, 0, 1), alpha]).astype(np.float32), (x0, y0)


# ---------------------------------------------------------------- direction fields
def flow_field(size, base=0.0, vortices=(), rng=None, turbulence=0.0):
    """Angle field (HxW). vortices = [(x, y, radius, spin)], spin +1/-1 (strength)."""
    Wd, Hd = size
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    vx = np.full((Hd, Wd), np.cos(base), np.float32)
    vy = np.full((Hd, Wd), np.sin(base), np.float32)
    for x, y, R, spin in vortices:
        dx, dy = xx - x, yy - y
        r = np.sqrt(dx * dx + dy * dy) + 1
        g = np.exp(-(r / R) ** 2 / 2) * 4.0 * spin
        vx += (-dy / r - 0.22 * dx / r) * g
        vy += (dx / r - 0.22 * dy / r) * g
    ang = np.arctan2(vy, vx)
    if rng is not None and turbulence > 0:
        ang += (W.noise(Hd, Wd, 160, rng) - 0.5) * turbulence
    return ang


def wave_field(size, base=0.0, amp=0.5, wavelength=400, rng=None):
    """Angle field of gently rolling waves around direction `base` (amp in radians)."""
    Wd, Hd = size
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    ph = rng.random(2) * 6.28 if rng is not None else (0.0, 1.7)
    a = xx * np.cos(base) + yy * np.sin(base)
    s = -xx * np.sin(base) + yy * np.cos(base)
    return (base + amp * np.sin(2 * np.pi * a / wavelength + s / (wavelength * 0.5) + ph[0])
            + 0.4 * amp * np.sin(2 * np.pi * a / (wavelength * 0.37) + ph[1])).astype(np.float32)


def contour_field(mask):
    """Angle field running parallel to the outline of `mask`."""
    d = ndi.gaussian_filter(ndi.distance_transform_edt(mask > 0.5).astype(np.float32), 3)
    gy, gx = np.gradient(d)
    return np.arctan2(gx, -gy)


def image_field(rgb, sigma=7):
    """Angle field that follows the edges / brush strokes of an image (structure tensor)."""
    g = ndi.gaussian_filter(rgb.mean(2), 1.5)
    gx, gy = ndi.sobel(g, 1), ndi.sobel(g, 0)
    jxx, jyy, jxy = (ndi.gaussian_filter(v, sigma) for v in (gx * gx, gy * gy, gx * gy))
    return 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2


def band_colors(mask, colors, width):
    """HxWx3 colour map: colour i for the i-th band of `width` px in from the edge."""
    d = ndi.distance_transform_edt(mask > 0.5)
    cols = np.array([W.hexrgb(c) for c in colors], np.float32)
    return cols[np.clip((d // width).astype(int), 0, len(cols) - 1)]


# ---------------------------------------------------------------- stitches
def stitches(mask, colors, field, rng, width=14, length=None, per='line', backing=0.62,
             jitter=0.12, puff=0.6, fuzz=0.5, gap=0.06, edge_wobble=0.6):
    """Fill `mask` with short chunky yarn stitches laid end to end along `field`
    (an angle array, or one angle). This is the "painting redone in yarn" look:
    the stitches play the role of brush strokes.

    colors: list (random pick), HxWx3 array (sampled), or callable (x, y) -> colour.
    per='line': one colour per row of stitches; per='stitch': sampled per stitch.
    """
    bb = W._crop(mask, 14)
    if bb is None:
        return None
    x0, y0, x1, y1 = bb
    m = mask[y0:y1, x0:x1]
    h, w = m.shape
    if edge_wobble > 0:
        m = ndi.gaussian_filter(m, 0.8) + (W.noise(h, w, max(width * 0.9, 5), rng) - 0.5) * 0.35 * edge_wobble
        m = np.clip((m - 0.5) * 5 + 0.5, 0, 1)
    inside = m > 0.5
    if not inside.any():
        return None
    length = length or width * 2.0
    th = field[y0:y1, x0:x1] if isinstance(field, np.ndarray) else np.full((h, w), field, np.float32)
    cmap = None
    if isinstance(colors, np.ndarray) and colors.ndim == 3:
        cmap = colors[y0:y1, x0:x1]
        pick = lambda x, y: cmap[int(np.clip(y, 0, h - 1)), int(np.clip(x, 0, w - 1))]  # noqa: E731
    elif callable(colors):
        pick = lambda x, y: W.hexrgb(colors(x + x0, y + y0))  # noqa: E731
    else:
        cl = [W.hexrgb(c) for c in (colors if isinstance(colors, (list, tuple)) else [colors])]
        pick = lambda x, y: cl[rng.integers(len(cl))]  # noqa: E731

    cell = width * 0.5
    gh, gw = int(h / cell) + 3, int(w / cell) + 3
    occ = np.full((gh, gw), -1, np.int64)
    out = []                                       # (cx, cy, ang, L, colour)

    tight = [False]

    def free(px, py, ok):
        if not (0 <= px < w and 0 <= py < h) or not inside[int(py), int(px)]:
            return False
        gy_, gx_ = int(py / cell) + 1, int(px / cell) + 1
        if tight[0]:                               # hole-plugging passes: only the cell itself
            o = occ[gy_, gx_]
            return o == -1 or o in ok
        v = occ[gy_ - 1:gy_ + 2, gx_ - 1:gx_ + 2].ravel()
        return all(o == -1 or o in ok for o in v)

    def trace(sx, sy, L):
        if not free(sx, sy, ()):
            return
        col = pick(sx, sy) if per == 'line' else None
        first = len(out)
        for sign in (1, -1):
            px, py = sx, sy
            a0 = th[int(sy), int(sx)]
            dvx, dvy = np.cos(a0) * sign, np.sin(a0) * sign
            ok = [first]
            for _ in range(400):
                a = th[int(np.clip(py, 0, h - 1)), int(np.clip(px, 0, w - 1))]
                vx, vy = np.cos(a), np.sin(a)
                if vx * dvx + vy * dvy < 0:
                    vx, vy = -vx, -vy
                qx, qy = px + vx * L, py + vy * L
                mx, my = (px + qx) / 2, (py + qy) / 2
                if not (free(mx, my, ok) and free(qx, qy, ok)):
                    break
                idx = len(out)
                c_ = col if col is not None else pick(mx, my)
                out.append((mx, my, np.arctan2(vy, vx), L * (1 - gap), c_))
                for f in (0.0, 0.33, 0.66, 1.0):
                    occ[int((py + (qy - py) * f) / cell) + 1, int((px + (qx - px) * f) / cell) + 1] = idx
                ok = [idx, idx - 1, first]
                px, py, dvx, dvy = qx, qy, vx, vy

    for pi_, L in enumerate((length, length * 0.55, length * 0.4, length * 0.3)):  # later passes plug holes
        tight[0] = pi_ >= 2
        sp = width * (1.0 if pi_ < 2 else 0.6)
        gy_, gx_ = np.mgrid[0:int(h / sp) + 1, 0:int(w / sp) + 1]
        seeds = np.stack([gx_.ravel() * sp + rng.random(gx_.size) * sp, gy_.ravel() * sp + rng.random(gx_.size) * sp], 1)
        rng.shuffle(seeds)
        for sx, sy in seeds:
            if 0 <= sx < w and 0 <= sy < h:
                trace(float(sx), float(sy), L)

    Hm = np.zeros((h, w), np.float32)
    mean = np.mean([o[4] for o in out], 0) if out else np.array([0.5, 0.5, 0.5], np.float32)
    C = (cmap * backing).astype(np.float32).copy() if cmap is not None else np.tile(mean * backing, (h, w, 1)).astype(np.float32)
    pitch = width * 0.95
    for i, (cx, cy, ang, L, col) in enumerate(out):
        hw = width * 0.58 * rng.uniform(0.92, 1.12)
        R = int(L / 2 + hw + 2)
        ax0, ax1, ay0, ay1 = max(int(cx) - R, 0), min(int(cx) + R + 1, w), max(int(cy) - R, 0), min(int(cy) + R + 1, h)
        if ax0 >= ax1 or ay0 >= ay1:
            continue
        Yl, Xl = np.mgrid[ay0:ay1, ax0:ax1].astype(np.float32)
        dx, dy = Xl - cx, Yl - cy
        ca, sa = np.cos(ang), np.sin(ang)
        t, c = dx * ca + dy * sa, -dx * sa + dy * ca
        cc = c / hw
        te = np.clip((np.abs(t) - (L / 2 - hw * 0.6)) / hw, 0, 1)
        hh = hw * np.sqrt(np.clip(1 - cc * cc - te * te, 0, 1))
        q = t / pitch + cc * 0.6 + i * 0.37
        hh *= 0.70 + 0.30 * np.abs(np.sin(np.pi * q)) ** 0.55
        hh += (hh > 0) * rng.random() * hw * 0.12
        win = hh > Hm[ay0:ay1, ax0:ax1]
        tone = 1 + jitter * rng.normal() + 0.28 * (_streak(q * 6.0 + i * 13.1) - 0.5)
        Hm[ay0:ay1, ax0:ax1][win] = hh[win]
        C[ay0:ay1, ax0:ax1][win] = (col[None, None, :] * tone[..., None])[win]

    d = ndi.distance_transform_edt(inside).astype(np.float32)
    area = float(inside.sum())
    rr = float(np.clip(np.sqrt(area) * 0.10, 3, 26)) * puff
    dome = rr * (1 - np.exp(-d / max(rr, 1e-3)))
    diff, spec = _light(ndi.gaussian_filter(Hm, 0.7) + dome)
    occl = 0.50 + 0.50 * np.clip(Hm / (width * 0.5), 0, 1) ** 0.6
    rgb = C * (occl * diff)[..., None] + (spec * (Hm > 0))[..., None]
    F = W._fibres(m, d, mean, rng, 0.12 * fuzz, 0.35 * fuzz, float(np.clip(width * 0.5, 4, 9)))
    fa = F[..., 3:4] * 0.5
    ftint = np.clip(C * 1.25, 0, 1)
    rgb = rgb * (1 - fa) + ftint * fa
    alpha = np.maximum(m, fa[..., 0])
    return np.dstack([np.clip(rgb, 0, 1), alpha]).astype(np.float32), (x0, y0)


def loops(mask, colors, field, rng, width=11, **kw):
    """Punch-needle / rug-hooking loop pile: tiny round loops packed in rows."""
    kw.setdefault('puff', 0.4)
    return stitches(mask, colors, field, rng, width=width, length=width * 1.15, gap=0.0, **kw)


def text(size, s, x, y, px, font='Noto Sans CJK SC:style=Black', anchor='la', align='left', spacing=0.12):
    """Mask of lettering, to be filled with yarn (mode='contour' gives chain-stitched letters).
    `font` is a fontconfig pattern; heavy weights work best, thin strokes vanish in yarn.
    Use a CJK font for Chinese, Japanese or Korean text."""
    out = subprocess.run(['fc-match', '-f', '%{file}|%{index}', font], capture_output=True, text=True).stdout
    path, _, idx = out.partition('|')
    f = ImageFont.truetype(path, int(px), index=int(idx or 0))
    im = Image.new('L', (size[0] * 2, size[1] * 2), 0)
    f2 = ImageFont.truetype(path, int(px * 2), index=int(idx or 0))
    ImageDraw.Draw(im).multiline_text((x * 2, y * 2), s, fill=255, font=f2, anchor=anchor, align=align, spacing=px * 2 * spacing)
    return np.asarray(im.resize(size, Image.LANCZOS), np.float32) / 255


def linen(size, color, rng, thread=3.0):
    """Woven cloth ground (HxWx3) for embroidery to sit on."""
    Wd, Hd = size
    yy, xx = np.mgrid[0:Hd, 0:Wd].astype(np.float32)
    warp = _streak(xx / thread * 1.0 + 0.5 * np.sin(yy / 90)) - 0.5
    weft = _streak(yy / thread * 1.0 + 0.5 * np.sin(xx / 110) + 999) - 0.5
    weave = np.sin(np.pi * xx / thread) * np.sin(np.pi * yy / thread)
    tex = 1 + 0.05 * weave + 0.07 * warp + 0.07 * weft
    wr = W.noise(Hd, Wd, 220, rng)
    gy, gx = np.gradient(ndi.gaussian_filter(wr, 6) * 260)
    tex = tex * (1 - 0.5 * (gx * W.LIGHT[0] + gy * W.LIGHT[1]) * 0.25)
    return (W.hexrgb(color) * tex[..., None]).astype(np.float32)


class Hoop(W.Scene):
    """Scene with a yarn() shortcut. No depth of field: it is a flat-lay photo."""

    def __init__(self, Wd, Hd, cloth='#bfe0e4', seed=5, bg=None):
        rng = np.random.default_rng(seed)
        super().__init__(Wd, Hd, seed=seed, focus=0.5, dof=0,
                         bg=linen((Wd, Hd), cloth, rng) if bg is None else bg)

    group = None        # set sc.group = 'name' and everything added afterwards belongs to that movable group

    def add(self, sprite, depth=0.5, shadow=0.38, name=None):
        super().add(sprite, depth, shadow, name or self.group)

    def yarn(self, mask, colors, shadow=0.42, name=None, **kw):
        self.add(yarn(mask, colors, self.rng, **kw), 0.5, shadow, name)

    def stitches(self, mask, colors, field, shadow=0.42, name=None, **kw):
        self.add(stitches(mask, colors, field, self.rng, **kw), 0.5, shadow, name)


def petal(size, cx, cy, ang, length, wid, n=24):
    """Rounded petal / leaf / grain mask pointing along `ang` from (cx, cy)."""
    t = np.linspace(0, np.pi, n)
    px = np.concatenate([length * (1 - np.cos(t)) / 2, (length * (1 - np.cos(t)) / 2)[::-1]])
    py = np.concatenate([wid / 2 * np.sin(t) ** 0.8, -(wid / 2 * np.sin(t) ** 0.8)[::-1]])
    ca, sa = np.cos(ang), np.sin(ang)
    return W.poly(size, list(zip(cx + px * ca - py * sa, cy + px * sa + py * ca)))


def flower(sc, x, y, r, color, centre='#f2c94c', n=5, rot=0.0):
    for i in range(n):
        a = rot + i * 2 * np.pi / n
        sc.yarn(petal(sc.size, x + np.cos(a) * r * 0.12, y + np.sin(a) * r * 0.12, a, r, r * 0.78), color,
                mode='dir', angle=a, width=max(5, r * 0.19), shadow=0.3, jitter=0.16, puff=0.8, edge_wobble=0.3)
    sc.yarn(W.ellipse(sc.size, (x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3)), centre,
            mode='spiral', width=max(4, r * 0.13), shadow=0.35, puff=1.4, edge_wobble=0.2)


def finish(img, rng):
    return W.finish(img, rng, tilt=(0.0, 0.0), warmth=0.6, grain=0.012, vignette=0.14, saturation=1.1)
