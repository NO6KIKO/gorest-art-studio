"""The Hall of Prayer for Good Harvests (Temple of Heaven, Beijing) as a yarn painting.

  python templates/temple_of_heaven.py out.png [--size 1080x1350] [--seed 12] [--palette NAME]
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import wool as W  # noqa: E402
import yarn as Y  # noqa: E402
blob = W.blob

SKYS = ['#2F6AB4', '#3E7FC8', '#5A98D8', '#7FB2E4', '#A6CBEE']
ROOF = ['#1C2C5A', '#26407A', '#20356A', '#2E4E8C', '#182650']
GOLD, GOLD2, RED, RED2, WINE = '#DDAE3C', '#F0CB62', '#B63A2C', '#C94A36', '#8E2A22'
TEAL, BLUE, GREEN, IVORY, MARBLE, GREY, SHADE = '#2E8C86', '#2F62B0', '#3E9A68', '#F6F2E8', '#E9E4D8', '#CFCABC', '#A9A598'


def build(Wd=1080, Hd=1350, seed=12):
    sc = Y.Hoop(Wd, Hd, cloth='#3E7FC8', seed=seed)
    S, rng, k = sc.size, sc.rng, Wd / 1080
    P = lambda pts: [(x * k, y * k) for x, y in pts]  # noqa: E731
    B = lambda *b: tuple(v * k for v in b)            # noqa: E731
    cx = 540

    # ---- sky and big summer clouds
    fld = Y.flow_field(S, base=-0.08, vortices=[(230 * k, 300 * k, 220 * k, 0.4), (880 * k, 520 * k, 220 * k, -0.4)], rng=rng, turbulence=0.5)
    sc.stitches(W.rect(S, B(-20, -20, 1100, 1060)),
                lambda x, y: SKYS[int(np.clip(y / (1050 * k) * 4 + rng.normal(0, 0.5), 0, 4))], fld, width=13 * k, length=30 * k,
                shadow=0, puff=0, edge_wobble=0)
    for x, y, rx, ry, n in ((190, 170, 250, 120, 7), (860, 140, 230, 100, 6), (930, 470, 240, 120, 7), (110, 560, 210, 100, 6),
                            (150, 880, 220, 90, 6), (960, 850, 200, 90, 6), (560, 90, 150, 60, 5)):
        cm = blob(S, x * k, y * k, rx * k, ry * k, rng, n)
        sc.stitches(cm, Y.band_colors(cm, ['#DCE7F0', IVORY, '#FFFFFF', '#FFFFFF', IVORY], 16 * k), Y.contour_field(cm), per='stitch',
                    width=14 * k, length=28 * k, puff=1.6, shadow=0.3, jitter=0.04)

    # ---- three blue roofs, each fanning down from the peak, with a painted band beneath
    def roof(top_y, top_w, eave_y, eave_w, sag, fan_y):
        m = W.spoly(S, P([(cx - top_w, top_y), (cx, top_y - 6), (cx + top_w, top_y), (cx + (top_w + eave_w) / 2 + 8, (top_y + eave_y) / 2 + 12),
                          (cx + eave_w, eave_y), (cx + eave_w * 0.5, eave_y + sag * 0.8), (cx, eave_y + sag), (cx - eave_w * 0.5, eave_y + sag * 0.8),
                          (cx - eave_w, eave_y), (cx - (top_w + eave_w) / 2 - 8, (top_y + eave_y) / 2 + 12)]))
        sc.yarn(m, ROOF, mode='radial', center=(cx * k, fan_y * k), width=11 * k, order='random', stitch=70 * k, puff=1.6, shadow=0.55,
                edge_wobble=0.35, jitter=0.12)
        rim = [(cx - eave_w + 6, eave_y + 2), (cx - eave_w * 0.5, eave_y + sag * 0.8 + 2), (cx, eave_y + sag + 2),
               (cx + eave_w * 0.5, eave_y + sag * 0.8 + 2), (cx + eave_w - 6, eave_y + 2)]
        sc.yarn(W.ribbon(S, P(rim), 20 * k), [WINE, RED, GOLD], mode='contour', width=6 * k, puff=1.5, shadow=0.45, edge_wobble=0.2)
        for t in np.linspace(0.03, 0.97, int(eave_w / 11)):                       # row of round tile ends
            x = cx - eave_w + 2 * eave_w * t
            y = eave_y + sag * (1 - (2 * t - 1) ** 2) + 2
            sc.yarn(W.ellipse(S, B(x - 5, y - 5, x + 5, y + 5)), [GOLD, TEAL][int(t * 100) % 2], mode='spiral', width=3.5 * k, puff=1.4,
                    shadow=0.2, edge_wobble=0.1, fuzz=0.2)

    def band(y0, y1, half):
        m = W.rect(S, B(cx - half, y0, cx + half, y1), 8 * k)
        sc.yarn(m, [TEAL, BLUE, GREEN, TEAL, BLUE, GOLD, TEAL, GREEN, BLUE], mode='dir', angle=np.pi / 2, width=9 * k, order='cycle',
                puff=1.0, shadow=0.5, edge_wobble=0.25)
        sc.yarn(W.rect(S, B(cx - half, y0 + (y1 - y0) * 0.42, cx + half, y0 + (y1 - y0) * 0.58), 4 * k), [GOLD, GOLD2], mode='dir', angle=0,
                width=5 * k, order='random', puff=0.9, shadow=0.2, edge_wobble=0.2)

    # drawn bottom-up so every eave overhangs what is below it
    wall = W.rect(S, B(cx - 345, 905, cx + 345, 1035), 6 * k)
    sc.yarn(wall, [RED, RED2, '#A93426'], mode='dir', angle=np.pi / 2, width=9 * k, order='random', stitch=80 * k, puff=0.8, shadow=0.5)
    for x in range(cx - 345, cx + 346, 69):
        sc.yarn(W.rect(S, B(x - 9, 900, x + 9, 1035), 6 * k), [WINE, '#7A2420'], mode='dir', angle=np.pi / 2, width=6 * k, order='random',
                puff=1.6, shadow=0.4, edge_wobble=0.2)
    for x in range(cx - 310, cx + 300, 69):
        for dx in (0, 22):
            sc.yarn(W.rect(S, B(x + dx - 2, 935, x + dx + 16, 1030), 5 * k), [GOLD, '#C9973A'], mode='dir', angle=np.pi / 2, width=4.5 * k,
                    order='random', stitch=16 * k, puff=0.8, shadow=0.2, edge_wobble=0.2, fuzz=0.2)
    band(850, 912, 350)
    roof(735, 262, 812, 418, 34, 250)
    band(672, 742, 250)
    roof(560, 160, 640, 318, 30, 180)
    band(498, 566, 150)
    roof(292, 14, 468, 215, 26, 250)
    # plaque, neck and golden finial
    sc.yarn(W.rect(S, B(cx - 34, 468, cx + 34, 560), 6 * k), [GOLD, GOLD2, GOLD], mode='contour', width=7 * k, puff=1.8, shadow=0.5, edge_wobble=0.2)
    sc.yarn(W.rect(S, B(cx - 18, 484, cx + 18, 544), 4 * k), [BLUE, '#274F96'], mode='dir', angle=np.pi / 2, width=6 * k, order='random',
            puff=0.8, shadow=0.2, edge_wobble=0.15)
    sc.yarn(W.rect(S, B(cx - 16, 262, cx + 16, 300), 6 * k), ROOF[:3], mode='dir', angle=0, width=6 * k, order='random', puff=1.4, shadow=0.4)
    sc.yarn(W.ellipse(S, B(cx - 30, 196, cx + 30, 268)), [GOLD, GOLD2, GOLD, '#C9973A'], mode='spiral', width=8 * k, band=2, puff=2.2,
            shadow=0.5, edge_wobble=0.2)

    # ---- three marble terraces with balustrades, and the long central stair
    def terrace(y0, y1, inset, post_h):
        sc.yarn(W.rect(S, B(inset, y0, 1080 - inset, y1 + 30), 8 * k), [MARBLE, IVORY, GREY, MARBLE], mode='dir', angle=0.0, width=11 * k,
                order='random', stitch=70 * k, wave=(3 * k, 400 * k), puff=0.7, shadow=0.5, edge_wobble=0.2)
        sc.yarn(W.rect(S, B(inset - 6, y0 - post_h * 0.55, 1086 - inset, y0 - post_h * 0.55 + 12), 6 * k), [IVORY, '#FFFFFF'], mode='dir',
                angle=0, width=6 * k, order='random', puff=1.5, shadow=0.4, edge_wobble=0.2)
        for x in np.arange(inset + 4, 1080 - inset, 46):
            if abs(x - cx) < 150:
                continue
            sc.yarn(W.rect(S, B(x - 8, y0 - post_h, x + 8, y0 + 6), 7 * k), [IVORY, MARBLE, '#FFFFFF'], mode='dir', angle=np.pi / 2,
                    width=6 * k, order='random', puff=1.8, shadow=0.45, edge_wobble=0.2)
            sc.yarn(W.ellipse(S, B(x - 9, y0 - post_h - 14, x + 9, y0 - post_h + 4)), IVORY, mode='spiral', width=4.5 * k, puff=1.8, shadow=0.3,
                    edge_wobble=0.15)

    terrace(1050, 1130, 70, 40)
    terrace(1150, 1240, 30, 46)
    terrace(1262, 1350, -10, 52)
    stair = W.poly(S, P([(cx - 108, 1040), (cx + 108, 1040), (cx + 150, 1360), (cx - 150, 1360)]))
    sc.yarn(stair, [IVORY, MARBLE, SHADE, IVORY, GREY], mode='dir', angle=0.0, width=10 * k, order='cycle', puff=0.6, shadow=0.5, edge_wobble=0.15)
    sc.yarn(W.poly(S, P([(cx - 30, 1040), (cx + 30, 1040), (cx + 42, 1360), (cx - 42, 1360)])), [IVORY, '#FFFFFF', MARBLE], mode='contour',
            width=8 * k, puff=1.3, shadow=0.4, stitch=40 * k)
    for s_ in (-1, 1):
        sc.yarn(W.poly(S, P([(cx + s_ * 104, 1034), (cx + s_ * 122, 1034), (cx + s_ * 166, 1360), (cx + s_ * 146, 1360)])), [IVORY, '#FFFFFF', GREY],
                mode='dir', angle=np.pi / 2, width=6 * k, order='random', puff=2.0, shadow=0.5, edge_wobble=0.2)
    return sc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--size', default='1080x1350')
    ap.add_argument('--seed', type=int, default=12)
    ap.add_argument('--palette', default=None, help='see palettes.py')
    a = ap.parse_args()
    if a.palette:
        import palettes
        palettes.use(a.palette)
    Wd, Hd = map(int, a.size.split('x'))
    im = Y.finish(build(Wd, Hd, a.seed).render(), np.random.default_rng(0))
    m = int(Wd * 0.012)
    im.crop((m, m, Wd - m, Hd - m)).resize((Wd, Hd)).save(a.out)
    print('wrote', a.out)
