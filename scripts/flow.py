"""flow.py - make any yarn picture flow: the strands creep along their own direction, in a seamless loop.

  python scripts/flow.py still.png out.mp4 [--frames 96] [--fps 24] [--speed 16] [--width 720]

How it works: the direction of the yarn is read from the picture itself (structure tensor), each pixel is
slid a little way along that direction, and two copies half a cycle apart are cross-faded so the motion
never has to jump back. Strong outlines are held still so shapes do not wobble.

In a scene script, combine it with moving sprites:
    fl = Flow(reference_frame)            # float HxWx3 in 0..1, e.g. the first finished frame
    frame = fl.apply(this_frame, t)       # t in 0..1 around the loop
"""
import argparse
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage as ndi


class Flow:
    def __init__(self, ref, speed=16.0, sigma=5.0, hold_edges=0.85, mask=None):
        ref = np.asarray(ref, np.float32)
        h, w = ref.shape[:2]
        g = ndi.gaussian_filter(ref.mean(2), 1.2)
        gx, gy = ndi.sobel(g, 1), ndi.sobel(g, 0)
        jxx, jyy, jxy = (ndi.gaussian_filter(v, sigma) for v in (gx * gx, gy * gy, gx * gy))
        ang = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2          # along the strands
        vx, vy = np.cos(ang), np.sin(ang)
        flip = (vx < -0.25) | ((np.abs(vx) <= 0.25) & (vy < 0))        # one consistent sense: rightwards, or downwards if vertical
        vx, vy = np.where(flip, -vx, vx), np.where(flip, -vy, vy)
        vx, vy = ndi.gaussian_filter(vx, 3), ndi.gaussian_filter(vy, 3)
        n = np.maximum(np.hypot(vx, vy), 1e-4)
        coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-6)   # how clearly directional the texture is
        big = ndi.gaussian_filter(ref.mean(2), 5.0)                      # object outlines (not individual strands)
        edge = ndi.gaussian_filter(np.hypot(ndi.sobel(big, 1), ndi.sobel(big, 0)), 4.0)
        edge = np.clip(edge / (np.percentile(edge, 97) + 1e-6), 0, 1)
        amp = speed * np.clip(coh * 1.6, 0.3, 1.0) * (1 - hold_edges * edge)
        if mask is not None:
            amp = amp * mask
        self.dx, self.dy = (vx / n * amp).astype(np.float32), (vy / n * amp).astype(np.float32)
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float32)

    def _warp(self, img, d):
        co = [self.yy - self.dy * d, self.xx - self.dx * d]
        return np.dstack([ndi.map_coordinates(img[..., c], co, order=1, mode='nearest') for c in range(3)])

    def apply(self, img, t):
        """t in 0..1 around the loop. Returns the flowing frame (float HxWx3)."""
        img = np.asarray(img, np.float32)
        p1, p2 = t % 1.0, (t + 0.5) % 1.0
        w1 = 1 - abs(2 * p1 - 1)
        return self._warp(img, p1 - 0.5) * w1 + self._warp(img, p2 - 0.5) * (1 - w1)


def write_video(frames, out, fps=24, crf=22):
    """frames: iterable of PIL images or float arrays. Needs ffmpeg."""
    tmp = tempfile.mkdtemp()
    for i, f in enumerate(frames):
        if not isinstance(f, Image.Image):
            f = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8))
        if f.width % 2 or f.height % 2:
            f = f.crop((0, 0, f.width - f.width % 2, f.height - f.height % 2))
        f.save(f'{tmp}/{i:04d}.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', f'{tmp}/%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', str(crf), out], check=True)


def animate(render, out, frames=96, fps=24, speed=16.0, crf=22):
    """render(t) -> finished PIL frame for t in 0..1. Adds the yarn flow on top and writes a seamless loop."""
    first = np.asarray(render(0.0).convert('RGB'), np.float32) / 255
    fl = Flow(first, speed=speed * first.shape[1] / 720)
    write_video((fl.apply(np.asarray(render(i / frames).convert('RGB'), np.float32) / 255, i / frames) for i in range(frames)), out, fps, crf)


def flow_still(src, out, frames=96, fps=24, speed=16.0, width=720, crf=22):
    im = Image.open(src).convert('RGB')
    if width and im.width != width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    fl = Flow(a, speed=speed * im.width / 720)
    write_video((fl.apply(a, i / frames) for i in range(frames)), out, fps, crf)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--frames', type=int, default=96)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--speed', type=float, default=16.0, help='how far the yarn creeps per loop, in px at 720 wide')
    ap.add_argument('--width', type=int, default=720)
    ap.add_argument('--crf', type=int, default=22)
    a = ap.parse_args()
    flow_still(a.src, a.out, a.frames, a.fps, a.speed, a.width, a.crf)
    print('wrote', a.out)
