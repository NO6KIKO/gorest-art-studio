"""wool.py - procedural wool rendering (needle felt + chunky knit) with numpy/PIL/scipy.

Core idea: every object is a soft mask + a colour. `felt()` and `knit()` turn a
mask into an RGBA "sprite" that looks like wool:
  1. wobble the outline (hand-made, never a clean vector edge)
  2. puff it up: distance-to-edge -> dome height -> normals -> soft lighting
  3. heathered colour (low + high frequency value noise)
  4. thousands of short curved fibres inside, plus a fuzzy halo sticking out
A `Scene` stacks sprites back-to-front with contact shadows and per-layer
depth-of-field blur, and `finish()` adds the macro / miniature photo look.
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

LIGHT = np.array([-0.45, -0.60, 0.66], np.float32)   # upper-left key light
SS = 2                                               # supersampling for masks/fibres


# ----------------------------------------------------------------- utilities
def hexrgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
    return np.asarray(c, np.float32)


def noise(h, w, scale, rng):
    """Smooth value noise in 0..1 with features about `scale` px wide."""
    sh = (max(2, int(h / scale) + 2), max(2, int(w / scale) + 2))
    n = (rng.random(sh) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC), np.float32) / 255


def _mask(size, fn):
    W, H = size
    im = Image.new('L', (W * SS, H * SS), 0)
    fn(ImageDraw.Draw(im))
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255


def poly(size, pts):
    return _mask(size, lambda d: d.polygon([(x * SS, y * SS) for x, y in pts], fill=255))


def smooth(pts, closed=True, n=14):
    """Catmull-Rom curve through `pts`: turns a few corner points into a flowing outline."""
    p = np.asarray(pts, np.float32)
    if closed:
        p = np.vstack([p[-1], p, p[0], p[1]])
    else:
        p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (-a + 3 * b - 3 * c + d) * t ** 3))
    out = np.vstack(out)
    if not closed:
        out = np.vstack([out, p[-2]])
    return [tuple(q) for q in out]


def spoly(size, pts):
    """Polygon with rounded, flowing edges (use this instead of poly for organic shapes)."""
    return poly(size, smooth(pts, True))


def ribbon(size, pts, width):
    """A winding band of even `width` along a smooth curve through `pts` (paths, streams, stems)."""
    c = np.asarray(smooth(pts, closed=False, n=16), np.float32)
    d = np.gradient(c, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    w = np.broadcast_to(np.asarray(width, np.float32), (len(c),))[:, None] / 2
    return poly(size, [tuple(p) for p in c + n * w] + [tuple(p) for p in (c - n * w)[::-1]])


def blob(size, cx, cy, rx, ry, rng, n=5):
    """Lumpy cloud / bush / drift shape made of overlapping ellipses."""
    ms = [ellipse(size, (cx - rx, cy - ry * 0.55, cx + rx, cy + ry * 0.55))]
    for _ in range(n):
        ox, r = rng.uniform(-rx * 0.7, rx * 0.7), rng.uniform(0.35, 0.6) * ry
        ms.append(ellipse(size, (cx + ox - r * 1.3, cy - ry * 0.3 - r, cx + ox + r * 1.3, cy - ry * 0.3 + r)))
    return union(*ms)


def ridge(size, ys, base):
    """Rolling hill: a smooth curve through the heights `ys` (spread across the width), closed down to `base`."""
    xs = np.linspace(-40, size[0] + 40, len(ys))
    return poly(size, [(-40, base)] + smooth(list(zip(xs, ys)), closed=False, n=20) + [(size[0] + 40, base)])


def ellipse(size, box):
    return _mask(size, lambda d: d.ellipse([v * SS for v in box], fill=255))


def rect(size, box, radius=0):
    return _mask(size, lambda d: d.rounded_rectangle([v * SS for v in box], radius * SS, fill=255))


def union(*masks):
    return np.clip(np.maximum.reduce(masks), 0, 1)


def _crop(mask, pad):
    ys, xs = np.where(mask > 0.02)
    if len(xs) == 0:
        return None
    H, W = mask.shape
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, W)
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, H)
    return x0, y0, x1, y1


def _shade(height, bump=0.0):
    gy, gx = np.gradient(height)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    lam = n @ LIGHT
    return np.clip(0.60 + 0.58 * lam + bump, 0.25, 1.35)


def _fibres(m, d, col, rng, density, halo, length):
    """Draw short curved fibres inside the mask and a fuzzy halo outside it."""
    h, w = m.shape
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    inside = np.argwhere(m > 0.5)
    if len(inside) == 0:
        return np.zeros((h, w, 4), np.float32)
    c255 = col * 255

    def stroke(y, x, ang, ln, a, f):
        bend = rng.normal(0, 0.5)
        mx, my = x + np.cos(ang) * ln / 2, y + np.sin(ang) * ln / 2
        ex, ey = mx + np.cos(ang + bend) * ln / 2, my + np.sin(ang + bend) * ln / 2
        c = tuple(int(v) for v in np.clip(c255 * f, 0, 255)) + (int(a),)
        dr.line([(x * SS, y * SS), (mx * SS, my * SS), (ex * SS, ey * SS)], fill=c, width=1)

    n_in = int(min(len(inside) * density / 4, 60000))
    idx = rng.integers(0, len(inside), n_in)
    ang = rng.random(n_in) * np.pi * 2
    ln = rng.uniform(0.5, 1.4, n_in) * length
    f = rng.normal(1.0, 0.16, n_in)
    al = rng.uniform(60, 150, n_in)
    for i in range(n_in):
        y, x = inside[idx[i]]
        stroke(y, x, ang[i], ln[i], al[i], f[i])

    if halo > 0:
        edge = np.argwhere((m > 0.5) & (d < 1.6))
        if len(edge):
            gy, gx = np.gradient(ndi.gaussian_filter(m, 2.0))
            n_h = int(min(len(edge) * halo * 1.2, 30000))
            idx = rng.integers(0, len(edge), n_h)
            for i in idx:
                y, x = edge[i]
                out = np.arctan2(-gy[y, x], -gx[y, x]) + rng.normal(0, 0.9)
                stroke(y, x, out, rng.uniform(0.3, 1.0) * min(length, 9) * 0.7,
                       rng.uniform(50, 130), rng.normal(0.95, 0.12))
    return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255


def _finish_sprite(m, d, base, shade, col, rng, density, halo, length, r):
    F = _fibres(m, d, col, rng, density, halo, length)
    fa = F[..., 3:4]
    shade3 = shade[..., None]
    rgb = base * shade3
    rgb = rgb * (1 - fa) + F[..., :3] * np.clip(shade3, 0.75, 1.25) * fa
    ao = 0.72 + 0.28 * (1 - np.exp(-d / max(r * 0.45, 1.5)))
    ao = np.where(m > 0.5, ao, 0.95)
    rgb *= ao[..., None]
    alpha = np.maximum(m, fa[..., 0] * 0.95)
    return np.dstack([np.clip(rgb, 0, 1), alpha]).astype(np.float32)


# ------------------------------------------------------------------- felt
def felt(mask, color, rng, puff=1.0, fuzz=1.0, wobble=1.0, fibre_len=None):
    """Needle-felted wool blob. Returns (rgba float sprite, (x0, y0)) or None."""
    bb = _crop(mask, 18)
    if bb is None:
        return None
    x0, y0, x1, y1 = bb
    m = mask[y0:y1, x0:x1]
    h, w = m.shape
    col = hexrgb(color)
    if wobble > 0:
        m = ndi.gaussian_filter(m, 0.9) + (noise(h, w, 7, rng) - 0.5) * 0.42 * wobble
        m = np.clip((m - 0.5) * 5 + 0.5, 0, 1)
    d = ndi.distance_transform_edt(m > 0.5).astype(np.float32)
    area = float((m > 0.5).sum())
    r = float(np.clip(np.sqrt(area) * 0.16, 2.5, 34)) * puff
    hgt = r * (1 - np.exp(-d / r)) * 1.25
    hgt = ndi.gaussian_filter(hgt, 1.2)
    lumps = (noise(h, w, 14, rng) - 0.5) * r * 0.35           # hand-poked lumpiness
    grain = ndi.gaussian_filter(rng.normal(0, 1, (h, w)).astype(np.float32), 0.8) * 0.10
    shade = _shade(hgt + lumps, grain)
    tone = 1 + 0.16 * (noise(h, w, 36, rng) - 0.5) + 0.10 * (noise(h, w, 3, rng) - 0.5)
    base = col[None, None, :] * tone[..., None]
    L = fibre_len or float(np.clip(np.sqrt(area) * 0.09, 4, 13))
    return _finish_sprite(m, d, base, shade, col, rng, 1.0 * fuzz, fuzz, L, r), (x0, y0)


# ------------------------------------------------------------------- knit
def knit_height(u, v):
    """Height field of stockinette 'V' stitches. u, v are in stitch units."""
    fu, fv = u % 1.0, v % 1.0
    a = np.abs(fu - 0.5) * 2                      # 0 centre of V, 1 between columns
    t = (fv + 0.55 * a) % 1.0                     # chevron rows
    band = np.sin(np.pi * t) ** 0.7               # round yarn cross-section
    col_groove = np.sin(np.pi * np.clip(a, 0.02, 0.98)) ** 0.45
    ply = 0.10 * np.sin(2 * np.pi * (3.0 * a + 2.0 * t))   # twisted plies
    return band * (0.35 + 0.65 * col_groove) + ply


def knit(mask, color, rng, stitch=(22, 18), uv=None, fuzz=0.6, relief=1.0):
    """Chunky knitted fabric. `color` is one colour or an HxWx3 array (per-pixel,
    e.g. a per-stitch mosaic). `uv` = (U, V) arrays in stitch units overrides the
    flat grid (use it for perspective)."""
    bb = _crop(mask, 14)
    if bb is None:
        return None
    x0, y0, x1, y1 = bb
    m = mask[y0:y1, x0:x1]
    h, w = m.shape
    if uv is None:
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        U, V = xx / stitch[0], yy / stitch[1]
        px = float(stitch[0])
    else:
        U, V = uv[0][y0:y1, x0:x1], uv[1][y0:y1, x0:x1]
        px = float(np.median(1 / np.maximum(np.abs(np.gradient(U, axis=1)), 1e-4)))
    # wobble the grid a little so no two stitches are identical
    U = U + (noise(h, w, 60, rng) - 0.5) * 0.35
    V = V + (noise(h, w, 60, rng) - 0.5) * 0.35
    scale = 1 / np.maximum(np.abs(np.gradient(U, axis=1)), 1e-4)   # local stitch px
    hgt = knit_height(U, V) * scale * 0.34 * relief
    grain = ndi.gaussian_filter(rng.normal(0, 1, (h, w)).astype(np.float32), 0.8) * 0.07
    shade = _shade(ndi.gaussian_filter(hgt, 0.8), grain)
    occl = 0.62 + 0.38 * np.clip(knit_height(U, V), 0, 1) ** 0.6   # dark between yarns
    c = np.asarray(color, np.float32) if not isinstance(color, str) else hexrgb(color)
    if c.ndim == 3:
        base, col = c[y0:y1, x0:x1], c[y0:y1, x0:x1].reshape(-1, 3).mean(0)
    else:
        base, col = np.broadcast_to(c, (h, w, 3)), c
    tone = 1 + 0.10 * (noise(h, w, 40, rng) - 0.5)
    base = base * (tone * occl)[..., None]
    d = ndi.distance_transform_edt(m > 0.5).astype(np.float32)
    F = _fibres(m, d, col, rng, 0.45 * fuzz, 0.5 * fuzz, float(np.clip(px * 0.35, 4, 14)))
    if c.ndim == 3:                                 # tint fibres with local colour
        g = F[..., :3].mean(2, keepdims=True) / max(col.mean(), 1e-3)
        F = np.dstack([np.clip(base / np.maximum((tone * occl)[..., None], 1e-3) * g, 0, 1), F[..., 3]])
    fa = F[..., 3:4] * 0.8
    rgb = base * shade[..., None]
    rgb = rgb * (1 - fa) + F[..., :3] * fa
    alpha = np.maximum(m, fa[..., 0])
    return np.dstack([np.clip(rgb, 0, 1), alpha]).astype(np.float32), (x0, y0)


def ground_uv(size, horizon, stitch_px=46, row_ratio=0.8, cam_h=1.0):
    """Perspective (U, V) for a knitted floor receding to a horizon line (in px).
    `stitch_px` is the stitch width at the bottom edge."""
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dy = np.maximum(yy - horizon, 1.0)
    z = (H - horizon) / dy                       # 1 at bottom edge, grows with distance
    U = (xx - W / 2) * z / stitch_px
    V = z * (H - horizon) / (stitch_px * row_ratio) * cam_h
    return U, V


# ------------------------------------------------------------------ scene
class Scene:
    def __init__(self, W, H, seed=7, focus=0.5, dof=7.0, bg=None):
        self.W, self.H = W, H
        self.size = (W, H)
        self.rng = np.random.default_rng(seed)
        self.focus, self.dof = focus, dof
        self.layers = []
        self.bg = np.zeros((H, W, 3), np.float32) if bg is None else bg.astype(np.float32)

    def add(self, sprite, depth=0.5, shadow=0.38, name=None):
        if sprite is None:
            return
        rgba, (x0, y0) = sprite
        sig = abs(depth - self.focus) * self.dof
        pad = int(sig * 3) + 14
        rgba = np.pad(rgba, ((pad, pad), (pad, pad), (0, 0)))
        prem = rgba.copy()
        prem[..., :3] *= prem[..., 3:4]
        if sig > 0.3:
            prem = ndi.gaussian_filter(prem, (sig, sig, 0))
        sh = None
        if shadow > 0:
            sh = ndi.gaussian_filter(rgba[..., 3], 5 + sig)
            sh = np.roll(sh, (6, 4), (0, 1)) * shadow
        self.layers.append(dict(p=prem, sh=sh, x=x0 - pad, y=y0 - pad, name=name))

    def felt(self, mask, color, depth=0.5, name=None, shadow=0.38, **kw):
        self.add(felt(mask, color, self.rng, **kw), depth, shadow, name)

    def knit(self, mask, color, depth=0.5, name=None, shadow=0.38, **kw):
        self.add(knit(mask, color, self.rng, **kw), depth, shadow, name)

    def _region(self, L, dx, dy):
        h, w = L['p'].shape[:2]
        x, y = L['x'] + dx, L['y'] + dy
        cx0, cy0, cx1, cy1 = max(x, 0), max(y, 0), min(x + w, self.W), min(y + h, self.H)
        if cx0 >= cx1 or cy0 >= cy1:
            return None
        return (slice(cy0, cy1), slice(cx0, cx1)), (slice(cy0 - y, cy1 - y), slice(cx0 - x, cx1 - x))

    def merge(self, name, center, radius):
        """Flatten every layer called `name` into one square sprite centred on `center`,
        so the whole group can be spun with render(rotations={name: degrees})."""
        idx = [i for i, L in enumerate(self.layers) if L['name'] == name]
        if not idx:
            return
        r = int(radius)
        x0, y0 = int(round(center[0])) - r, int(round(center[1])) - r
        buf = np.zeros((2 * r, 2 * r, 4), np.float32)
        for i in idx:
            L = self.layers[i]
            h, w = L['p'].shape[:2]
            bx, by = L['x'] - x0, L['y'] - y0
            cx0, cy0, cx1, cy1 = max(bx, 0), max(by, 0), min(bx + w, 2 * r), min(by + h, 2 * r)
            if cx0 >= cx1 or cy0 >= cy1:
                continue
            ss = (slice(cy0 - by, cy1 - by), slice(cx0 - bx, cx1 - bx))
            cs = (slice(cy0, cy1), slice(cx0, cx1))
            if L['sh'] is not None:
                buf[cs][..., :3] *= (1 - L['sh'][ss])[..., None]
            p = L['p'][ss]
            buf[cs] = buf[cs] * (1 - p[..., 3:4]) + p
        sh = np.roll(ndi.gaussian_filter(buf[..., 3], 5), (6, 4), (0, 1)) * 0.35
        self.layers[idx[0]] = dict(p=buf, sh=sh, x=x0, y=y0, name=name)
        for i in reversed(idx[1:]):
            del self.layers[i]

    def render(self, offsets=None, rotations=None):
        """Composite all layers. offsets = {name: (dx, dy)} moves named sprites;
        rotations = {name: degrees} spins a group made with merge(). Wool is rendered
        once, only compositing repeats, so animation is cheap and fibres do not flicker."""
        offsets, rotations = offsets or {}, rotations or {}
        out = self.bg.copy()
        for L in self.layers:
            dx, dy = offsets.get(L['name'], (0, 0))
            if L['name'] in rotations:
                deg = rotations[L['name']]
                L = dict(L, p=np.clip(ndi.rotate(L['p'], deg, axes=(1, 0), reshape=False, order=1), 0, 1),
                         sh=None if L['sh'] is None else np.clip(ndi.rotate(L['sh'], deg, axes=(1, 0), reshape=False, order=1), 0, 1))
            r = self._region(L, int(round(dx)), int(round(dy)))
            if r is None:
                continue
            cs, ss = r
            if L['sh'] is not None:
                out[cs] *= (1 - L['sh'][ss])[..., None]
            p = L['p'][ss]
            out[cs] = out[cs] * (1 - p[..., 3:4]) + p[..., :3]
        return out


def sky(size, top='#8fc0ea', bottom='#dcecf7', rng=None):
    W, H = size
    t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    g = hexrgb(top) * (1 - t) + hexrgb(bottom) * t
    g = np.broadcast_to(g, (H, W, 3)).copy()
    if rng is not None:
        g *= (1 + 0.05 * (noise(H, W, 90, rng) - 0.5))[..., None]
    return g


def finish(img, rng=None, tilt=(0.16, 0.20), warmth=1.0, grain=0.018, vignette=0.32, saturation=1.18):
    """Macro-photo look: tilt-shift blur bands, bloom, warm grade, vignette, grain."""
    H, W = img.shape[:2]
    img = img.astype(np.float32)
    blur = ndi.gaussian_filter(img, (7, 7, 0))
    y = np.linspace(0, 1, H, dtype=np.float32)
    top = np.clip((tilt[0] - y) / max(tilt[0], 1e-3), 0, 1)
    bot = np.clip((y - (1 - tilt[1])) / max(tilt[1], 1e-3), 0, 1)
    k = np.maximum(top, bot)[:, None, None] ** 1.3
    img = img * (1 - k) + blur * k
    glow = ndi.gaussian_filter(np.clip(img - 0.72, 0, 1), (14, 14, 0))
    img = img + glow * 0.55
    img = img * np.array([1 + 0.045 * warmth, 1.0, 1 - 0.06 * warmth], np.float32)
    lum = img.mean(2, keepdims=True)
    img = np.clip(lum + (img - lum) * saturation, 0, 1)
    img = img * img * (3 - 2 * img) * 0.45 + img * 0.55          # gentle contrast
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 2
    img *= (1 - vignette * rr)[..., None]
    if rng is not None and grain > 0:
        img += rng.normal(0, grain, (H, W, 1)).astype(np.float32)
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
