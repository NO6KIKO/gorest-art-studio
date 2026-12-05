"""A Chinatown gateway (paifang) hung with red lanterns, as a yarn painting.

  python templates/chinatown_gate.py out.png [--plaque 唐人街] [--size 1080x1350] [--seed 25] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKYS = ['#2F74C8', '#3F86D4', '#5A9CE0', '#86B8EA', '#B4D4F2']
TILE = ['#3A4A3C', '#4A5A46', '#2E3A32', '#5A4E3C', '#44523E']
RED, RED2, WINE, GOLD, GOLD2 = '#C8342A', '#DC4A34', '#7E2A2A', '#E2B43C', '#F2D06A'
BLUE, BLUE2, TEAL, TEAL2, GREEN, CREAM = '#2A3FA8', '#3A56C4', '#1F8C86', '#3AA89C', '#3E9A5A', '#F4EBD6'
BRICK = ['#C4603A', '#B5512E', '#D27448', '#A8482A']


def build(plaque, Wd=1080, Hd=1350, seed=25):
    sc = Y.Hoop(Wd, Hd, cloth='#3F86D4', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    cx = 540

    sc.stitches(W.rect(S, B(-20, -20, 1100, 1370)), lambda x, y: SKYS[int(np.clip(y / (1350 * k) * 4.4 + rng.normal(0, 0.5), 0, 4))],
                Y.flow_field(S, base=-0.2, vortices=[(250 * k, 250 * k, 220 * k, 0.4), (850 * k, 700 * k, 220 * k, -0.4)], rng=rng, turbulence=0.5),
                width=13 * k, length=30 * k, shadow=0, puff=0, edge_wobble=0)
    for x, y, rx, ry, n in ((110, 330, 200, 110, 6), (660, 110, 210, 80, 6), (60, 720, 170, 90, 5), (980, 120, 150, 60, 5)):
        cm = blob(S, x * k, y * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, Y.band_colors(cm, ['#DCE8F4', '#F6F4EE', '#FFFFFF', '#FFFFFF'], 16 * k), Y.contour_field(cm), per='stitch', width=14 * k,
                    length=28 * k, puff=1.5, shadow=0.3, jitter=0.04)

    # ---- the street behind: a curved glass front and a red-brick corner
    sc.yarn(W.spoly(S, P([(900, -40), (1120, -40), (1120, 1100), (1010, 1000), (930, 700), (880, 300)])), ['#DCE8EE', '#C6D8E2', '#EEF4F6', '#B4CAD6'],
            mode='dir', angle=np.pi / 2 - 0.12, width=11 * k, order='random', stitch=90 * k, puff=0.8, shadow=0.4)
    sc.yarn(W.poly(S, P([(300, 1370), (300, 900), (430, 800), (640, 800), (800, 900), (800, 1370)])), BRICK, mode='dir', angle=0.0, width=10 * k,
            order='random', stitch=52 * k, puff=0.9, shadow=0.45)
    for y in (930, 1060, 1190):
        sc.yarn(W.rect(S, B(300, y, 800, y + 14), 5 * k), [CREAM, '#E6DCC6'], mode='dir', angle=0, width=6 * k, order='random', puff=1.5, shadow=0.35)
        for x in range(330, 790, 78):
            sc.yarn(W.rect(S, B(x, y + 30, x + 40, y + 108), 8 * k), [CREAM, '#FFFFFF'], mode='contour', width=6 * k, puff=1.4, shadow=0.35)
            sc.yarn(W.rect(S, B(x + 9, y + 40, x + 31, y + 100), 4 * k), ['#4A5A6E', '#5E7086'], mode='dir', angle=np.pi / 2, width=5 * k,
                    order='random', puff=0.5, shadow=0.1)

    # ---- the gate. Posts first, then beams and panels, then roofs on top.
    for px in (230, 850):
        sc.yarn(W.rect(S, B(px - 44, 560, px + 44, 1370), 8 * k), [WINE, '#8E3030', '#6E2222', RED], mode='dir', angle=np.pi / 2, width=10 * k,
                order='random', stitch=120 * k, puff=1.8, shadow=0.55, edge_wobble=0.2)
        sc.yarn(W.rect(S, B(px - 50, 1250, px + 50, 1280), 6 * k), [GOLD, GOLD2], mode='dir', angle=0, width=6 * k, order='random', puff=1.5, shadow=0.35)

    def beam(y0, y1, x0, x1, cols, w_=8):
        sc.yarn(W.rect(S, B(x0, y0, x1, y1), 6 * k), cols, mode='dir', angle=0.0, width=w_ * k, order='random', stitch=60 * k, puff=1.4, shadow=0.5,
                edge_wobble=0.2)

    def panels(y0, y1, x0, x1, n, cols):
        w_ = (x1 - x0) / n
        for i in range(n):
            a, b = x0 + i * w_ + 5, x0 + (i + 1) * w_ - 5
            sc.yarn(W.rect(S, B(a, y0, b, y1), 6 * k), [GOLD, cols[i % len(cols)], cols[(i + 1) % len(cols)], cols[i % len(cols)]], mode='contour',
                    width=6 * k, puff=1.5, shadow=0.45, edge_wobble=0.15)
            m = W.rect(S, B(a + 20, y0 + 16, b - 20, y1 - 16), 8 * k)
            sc.add(Y.loops(m, [GOLD, GOLD2, GOLD, cols[i % len(cols)]], Y.wave_field(S, 0, 0.9, 70 * k, rng), rng, width=6 * k, puff=1.2), 0.5, 0.3)

    beam(700, 742, 150, 930, [WINE, RED, '#8E3030'])
    panels(626, 704, 170, 910, 6, [BLUE, TEAL, BLUE2, GREEN])
    beam(596, 630, 140, 940, [TEAL, TEAL2, GREEN])
    panels(500, 600, 160, 920, 5, [TEAL, BLUE, GREEN, BLUE2])
    beam(466, 504, 130, 950, [BLUE, BLUE2, '#22348E'])
    for sx, d in ((150, -1), (930, 1)):                                              # carved wings under the beam ends
        sc.yarn(W.spoly(S, P([(sx, 742), (sx - d * 70, 742), (sx - d * 96, 790), (sx - d * 40, 860), (sx - d * 6, 800)])), [GOLD, BLUE, TEAL, BLUE2],
                mode='contour', width=6 * k, puff=1.5, shadow=0.45)

    def roof(rcx, eave, hw, top, lift):
        m = W.spoly(S, P([(rcx - hw - 34, eave - lift), (rcx - hw * 0.6, eave + 2), (rcx, eave + 12), (rcx + hw * 0.6, eave + 2), (rcx + hw + 34, eave - lift),
                          (rcx + hw * 0.5, eave - (eave - top) * 0.62), (rcx, top), (rcx - hw * 0.5, eave - (eave - top) * 0.62)]))
        brk = W.rect(S, B(rcx - hw * 0.86, eave + 4, rcx + hw * 0.86, eave + 44), 6 * k)   # bracket sets under the eave
        sc.add(Y.loops(brk, [BLUE, TEAL, GREEN, GOLD, BLUE2], Y.wave_field(S, 0, 0.9, 60 * k, rng), rng, width=8 * k, puff=1.2), 0.5, 0.45)
        sc.yarn(m, TILE, mode='radial', center=(rcx * k, (top - 190) * k), width=10 * k, order='random', stitch=60 * k, puff=1.7, shadow=0.55,
                edge_wobble=0.3, jitter=0.12)
        rim = [(rcx - hw - 30, eave - lift + 4), (rcx - hw * 0.6, eave + 6), (rcx, eave + 16), (rcx + hw * 0.6, eave + 6), (rcx + hw + 30, eave - lift + 4)]
        sc.yarn(W.ribbon(S, P(rim), 18 * k), ['#8A4A34', RED, GOLD], mode='contour', width=6 * k, puff=1.5, shadow=0.45, edge_wobble=0.2)
        sc.yarn(W.ribbon(S, P([(rcx - hw * 0.5, eave - (eave - top) * 0.62), (rcx, top), (rcx + hw * 0.5, eave - (eave - top) * 0.62)]), 14 * k),
                [TEAL, GREEN, TEAL2], mode='contour', width=6 * k, puff=1.7, shadow=0.4)
        for s_ in (-1, 1):
            sc.yarn(W.ellipse(S, B(rcx + s_ * (hw + 34) - 12, eave - lift - 12, rcx + s_ * (hw + 34) + 12, eave - lift + 12)), [GOLD, GOLD2],
                    mode='spiral', width=5 * k, puff=1.8, shadow=0.35)

    roof(230, 440, 150, 330, 30)
    roof(850, 440, 150, 330, 30)
    # raised centre bay: plaque under the highest roof
    beam(300, 470, 380, 700, [BLUE, BLUE2, '#22348E'], 9)
    sc.yarn(W.rect(S, B(408, 316, 672, 456), 8 * k), [GOLD, GOLD2, RED, GOLD], mode='contour', width=7 * k, puff=1.8, shadow=0.5, edge_wobble=0.15)
    sc.yarn(W.rect(S, B(432, 340, 648, 432), 4 * k), [CREAM, '#FBF6E8', '#EADFC6'], mode='dir', angle=0, width=8 * k, order='random', puff=0.7, shadow=0.2)
    tm = Y.text(S, plaque, cx * k, 386 * k, 70 * k, anchor='mm')
    sc.yarn(tm, [GOLD, '#C9973A'], mode='contour', width=4.5 * k, puff=1.8, shadow=0.4, edge_wobble=0.1, fuzz=0.3)
    roof(cx, 286, 230, 150, 34)

    # ---- lanterns on their swags
    def swag(x0, y0, x1, y1, sag, n):
        pts = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 9)]
        sc.yarn(W.ribbon(S, P(pts), 4 * k), '#3A2E2A', mode='contour', width=3.5 * k, puff=1.0, shadow=0.2, fuzz=0.3)
        for t in np.linspace(0.08, 0.92, n):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            sc.yarn(W.rect(S, B(x - 2, y + 62, x + 2, y + 96), 2 * k), GOLD, mode='dir', angle=np.pi / 2, width=4 * k, puff=1.0, shadow=0.2, fuzz=0.5)
            sc.yarn(W.ellipse(S, B(x - 30, y + 6, x + 30, y + 66)), [RED, RED2, '#B52A24', RED2], mode='dir', angle=np.pi / 2, width=7 * k, order='random',
                    wave=(3 * k, 60 * k), puff=2.6, shadow=0.55, edge_wobble=0.2)
            for yy_ in (y + 2, y + 60):
                sc.yarn(W.rect(S, B(x - 14, yy_, x + 14, yy_ + 10), 4 * k), [GOLD, GOLD2], mode='dir', angle=0, width=5 * k, puff=1.4, shadow=0.3)

    swag(274, 770, 806, 790, 46, 8)
    swag(-40, 1160, 190, 800, 30, 4)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--plaque', default='唐人街')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=25)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    im = Y.finish(build(a.plaque, Wd, Hd, a.seed).render(), np.random.default_rng(0))
    m = int(Wd * 0.012)
    im.crop((m, m, Wd - m, Hd - m)).resize((Wd, Hd)).save(a.out)
    print('wrote', a.out)
