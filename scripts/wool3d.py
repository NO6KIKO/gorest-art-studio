"""wool3d.py - 3D crochet / knit objects (amigurumi look) without a 3D engine.

Objects are surfaces of revolution (ball, berry, vase, body, cone, mushroom...)
seen by a camera pitched slightly downwards. For every pixel we solve for the
point on the surface, which gives true depth, a surface normal and (u, v)
surface coordinates. A crochet / knit / coiled-yarn height texture is laid out
in (u, v), so stitches wrap round the form and bunch up at the silhouette. Depth
+ stitch relief are lit with wrapped diffuse light and a soft rim (the "halo"
real wool shows against the light), then fuzz is added at the outline.

Sprites plug into wool.Scene (depth of field, shadows), so 3D objects can sit on
a knitted floor in front of felt or yarn-stitched scenery.
"""
import numpy as np
from scipy import ndimage as ndi

import wool as W


def crochet_height(u, v):
    """Single-crochet rounds: rows of chunky beads, each row offset by half."""
    kv = np.floor(v)
    fu = (u + 0.5 * (kv % 2)) % 1.0
    fv = v - kv
    a = np.abs(fu - 0.5) * 2
    bead = np.sqrt(np.clip(1 - a ** 2.0, 0, 1)) * np.sqrt(np.clip(1 - (2 * fv - 1) ** 2, 0, 1))
    return bead * (0.85 + 0.15 * np.sin(2 * np.pi * (1.5 * a + 1.2 * fv)))


def coil_height(u, v):
    """Yarn wound round the form: twisted strands lying side by side."""
    fv = v % 1.0
    prof = np.sqrt(np.clip(1 - (2 * fv - 1) ** 2, 0, 1))
    return prof * (0.72 + 0.28 * np.abs(np.sin(np.pi * (u * 1.1 + fv * 0.9))) ** 0.55)


TEX = {'crochet': crochet_height, 'knit': W.knit_height, 'coil': coil_height}


class Revolve:
    """profile = [(t, r), ...]: radius r (px) at distance t (px) down the axis.
    (cx, top) is where the top of the axis lands on screen."""

    def __init__(self, size, cx, top, profile, pitch=0.32):
        self.size, self.cx, self.top, self.pitch = size, float(cx), float(top), pitch
        p = np.asarray(profile, np.float32)
        self.T = float(p[-1, 0])
        self.tt = np.linspace(0, self.T, int(self.T * 2) + 2).astype(np.float32)
        r = np.interp(self.tt, p[:, 0], p[:, 1])
        self.rr = ndi.gaussian_filter1d(r, max(self.T * 0.012, 1.0), mode='nearest').astype(np.float32)
        self.rr[0], self.rr[-1] = r[0], r[-1]
        self.dr = np.gradient(self.rr, self.tt)
        self.vv = np.concatenate([[0], np.cumsum(np.hypot(np.diff(self.tt), np.diff(self.rr)))]).astype(np.float32)

    def R(self, t):
        return np.interp(t, self.tt, self.rr)

    def project(self, t, theta):
        """Surface point (distance t down the axis, angle theta, 0 = facing camera) -> screen (x, y)."""
        r = self.R(t)
        return (self.cx + r * np.sin(theta),
                self.top + t * np.cos(self.pitch) + r * np.cos(theta) * np.sin(self.pitch))

    def render(self, colors, rng, tex='crochet', stitch=14, row=None, band=1, order='cycle', fuzz=0.8,
               relief=1.0, jitter=0.07):
        Wd, Hd = self.size
        rmax = float(self.rr.max())
        cp, sp = np.cos(self.pitch), np.sin(self.pitch)
        x0, x1 = int(max(self.cx - rmax - 16, 0)), int(min(self.cx + rmax + 16, Wd))
        y0, y1 = int(max(self.top - 16, 0)), int(min(self.top + self.T * cp + rmax * sp + 16, Hd))
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        dx, ys = xx - self.cx, yy - self.top
        t = np.clip(ys / cp, 0, self.T)
        for _ in range(14):                      # solve  t*cos + z(t)*sin = y  for t
            Rt = self.R(t)
            z = np.sqrt(np.clip(Rt * Rt - dx * dx, 0, None))
            t = np.clip(0.5 * t + 0.5 * (ys - z * sp) / cp, 0, self.T)
        Rt = self.R(t)
        z = np.sqrt(np.clip(Rt * Rt - dx * dx, 0, None))
        err = np.abs(t * cp + z * sp - ys)
        cover = np.clip(Rt - np.abs(dx), 0, 1) * (err < 1.5)
        m = ndi.gaussian_filter(cover.astype(np.float32), 0.6)
        inside = m > 0.5
        h, w = m.shape
        sn = np.clip(dx / np.maximum(Rt, 1e-3), -1, 1)
        row = row or stitch * 0.85
        v = np.interp(t, self.tt, self.vv) / row
        kv = np.floor(v)
        # stitches per round follow that round's own radius, like real crochet
        t_row = np.interp((kv + 0.5) * row, self.vv, self.tt)
        Rrow = np.maximum(self.R(t_row), 1.0)
        u = np.arcsin(sn) * (Rrow if tex != 'knit' else rmax) / stitch
        hgt = TEX[tex](u, v)
        depth = z * cp - t * sp
        depth = np.where(inside, depth, depth[inside].min() if inside.any() else 0)
        Z = ndi.gaussian_filter(depth, 1.0) + ndi.gaussian_filter(hgt, 0.6) * stitch * 0.30 * relief
        gy, gx = np.gradient(Z)
        n = np.dstack([-gx, -gy, np.ones_like(gx)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        diff = np.clip((n @ W.LIGHT + 0.42) / 1.42, 0, 1)
        # smooth form shading on top, so the round shape reads even through busy stitches
        nz = np.sqrt(np.clip(1 - sn * sn, 0, 1)) / np.sqrt(1 + np.interp(t, self.tt, self.dr) ** 2)
        form = np.clip((sn * W.LIGHT[0] * 0.9 - (ys / max(self.T, 1) - 0.5) * 0.45 + 0.80), 0.25, 1.15)
        rim = (1 - np.clip(nz, 0, 1)) ** 2.5

        cols = np.array([W.hexrgb(c) for c in (colors if isinstance(colors, (list, tuple)) else [colors])], np.float32)
        ki = (kv // band).astype(np.int64)
        ci = np.clip(ki, 0, len(cols) - 1) if order == 'bands' else np.mod(ki, len(cols))
        base = cols[ci]
        cell = np.floor(u + 0.5 * (kv % 2)) * 31 + kv * 17
        tone = 1 + jitter * (np.sin(cell * 12.9898) * 43758.5453 % 1 - 0.5) * 2 + 0.07 * (W.noise(h, w, 40, rng) - 0.5)
        grain = ndi.gaussian_filter(rng.normal(0, 1, (h, w)).astype(np.float32), 0.8) * 0.06
        occl = 0.45 + 0.55 * np.clip(hgt, 0, 1) ** 0.6
        lit = (0.20 + 0.92 * diff) * form * occl * tone + grain
        rgb = base * lit[..., None] + base * (rim * 0.55)[..., None] + (rim * 0.10)[..., None]

        d = ndi.distance_transform_edt(inside).astype(np.float32)
        F = W._fibres(m, d, cols.mean(0), rng, 0.35 * fuzz, 0.9 * fuzz, 7.0)
        fa = F[..., 3:4] * 0.7
        ftint = np.clip(base * (F[..., :3].mean(2, keepdims=True) / max(cols.mean(), 1e-3)) * 1.15, 0, 1)
        ftint = np.where(inside[..., None], ftint, np.clip(cols.mean(0) * 1.15, 0, 1))
        rgb = rgb * (1 - fa) + ftint * fa
        alpha = np.maximum(m, fa[..., 0])
        return np.dstack([np.clip(rgb, 0, 1), alpha]).astype(np.float32), (x0, y0)


def ball_profile(r, n=40):
    th = np.linspace(0, np.pi, n)
    return list(zip(r - r * np.cos(th), r * np.sin(th)))


def berry_profile(r, length=None, n=48):
    """Fat shoulders, pointed tip (strawberry, acorn, radish, heart-ish bodies)."""
    length = length or r * 2.05
    s = np.linspace(0, 1, n)
    top = np.sqrt(np.clip(1 - (1 - s / 0.3) ** 2, 0, 1))
    taper = np.clip(1 - (np.clip(s - 0.3, 0, 1) / 0.7) ** 1.9, 0, 1) ** 0.55
    rad = r * np.where(s < 0.3, top, taper)
    return list(zip(s * length, np.maximum(rad, 0)))


def vase_profile(r, height, neck=0.55, n=40):
    s = np.linspace(0, 1, n)
    rad = r * (neck + (1 - neck) * np.sin(np.pi * np.clip(s * 1.08, 0, 1)) ** 0.8)
    rad[0] = r * neck * 0.92
    return list(zip(s * height, rad))


def ground_shadow(size, cx, cy, rx, ry, strength=0.5):
    """Soft contact shadow sprite to add to the Scene before the object."""
    m = ndi.gaussian_filter(W.ellipse(size, (cx - rx, cy - ry, cx + rx, cy + ry)), max(ry * 0.5, 3))
    bb = W._crop(m, 4)
    if bb is None:
        return None
    x0, y0, x1, y1 = bb
    a = m[y0:y1, x0:x1] * strength
    return np.dstack([np.zeros(a.shape + (3,), np.float32), a]).astype(np.float32), (x0, y0)
