"""palettes.py - named colour palettes (old-master and impressionist moods) and a
one-line way to re-colour any wool scene or picture with them.

  import palettes as P
  P.use('vermeer_pearl')      # every colour used afterwards is pulled into the palette
  ...build and render the scene as usual...
  P.use(None)                 # back to the scene's own colours

All demos and woolify.py accept  --palette NAME.  `python palettes.py` lists them.
Add your own: PALETTES['name'] = ['#hex', ...]  (5 to 7 colours, any order).
"""
import numpy as np

import wool as W

PALETTES = {
    # old masters: deep, few hues, strong light-dark
    'repin_cool_warm':   ['#1E2A3E', '#3E4A5E', '#8B6E5E', '#C49A8A', '#E8D2C0'],   # Repin, cool and warm
    'caravaggio_drama':  ['#1E0E0E', '#5C1A1A', '#8B2D2D', '#C4705A', '#E8C8B0'],   # Caravaggio drama
    'vermeer_pearl':     ['#2D3E56', '#5A6E8E', '#B4B0A0', '#D8D2C0', '#F0ECE0'],   # Vermeer pearl
    'vangogh_wheat':     ['#1E3A6E', '#3A6BA0', '#C9A83C', '#E5C84A', '#F2E88A'],   # Van Gogh wheat field
    'rembrandt_gold':    ['#2A1A0E', '#5C3A1E', '#8B5E2E', '#C49A50', '#E8C870'],   # Rembrandt dark gold
    # impressionist landscapes: soft, many hues, close in value
    'venice_rose':       ['#BB3C40', '#797466', '#AF98A2', '#D27675', '#C67E4F', '#C88E48', '#9F5F6E'],
    'brittany_meadow':   ['#7A7348', '#D8AC50', '#D28C9A', '#B2CFD0', '#8B7784', '#A68F5E', '#E37247'],
    'sunrise_sea':       ['#B2787D', '#9E585B', '#CAC5A8', '#975B4E', '#573943', '#A68F5E', '#A1B3B5'],
    'blooming_field':    ['#999760', '#C9511B', '#D0A083', '#5B6C5C', '#C8A11D', '#7A9886', '#BABEA8'],
    'blue_night':        ['#987B85', '#616783', '#F6E1C4', '#EAB87B', '#373338', '#5C2F2D', '#314F66'],
    'apple_tree':        ['#8EAEC5', '#D4ABB6', '#597E76', '#DE401D', '#BF494C', '#636B54', '#F9C69B'],
    # papercut / layered-paper dusk: cool sky stepping down to a warm horizon, one coral accent
    'papercut_dusk':     ['#1B2A49', '#2C4670', '#4A6FA0', '#8C8FC0', '#D7A6B8', '#F4B89A', '#FBF1DC'],
    # woven wall-hanging: denim blues against cream, mustard, rust and bark brown
    'tapestry_earth':    ['#2F4A6B', '#5E86A8', '#EDE3CC', '#C8922E', '#A8482A', '#6B3A22', '#7C8A4A'],
    # estimated by eye from a moonlit river nocturne (no hex codes were given)
    'moonlit_violet':    ['#1F2452', '#3B3F8C', '#6F73C2', '#A9A3D6', '#E8E4F2', '#F2C14E', '#C8452F'],
}

_LUM = np.array([0.299, 0.587, 0.114], np.float32)
_orig_hexrgb = W.hexrgb
_active = [None]


def _pal(name):
    P = np.array([_orig_hexrgb(c) for c in PALETTES[name]], np.float32)
    return P[np.argsort(P @ _LUM)]


def grade(rgb, name, keep_hue=0.55):
    """Pull colours (any shape [..., 3], 0..1) into palette `name`.
    Two votes are blended: a light-to-dark gradient map through the palette, and the
    palette colour whose hue is closest. keep_hue=0 is a pure gradient map (most unified),
    1 keeps the most hue variety."""
    P = _pal(name)
    n = len(P)
    x = np.asarray(rgb, np.float32)
    flat = x.reshape(-1, 3)
    L = flat @ _LUM
    t = np.clip((L - 0.28) / 0.62, 0, 1) ** 1.15      # scene colours are mostly mid-to-light: stretch so the darks get used
    pos = t * (n - 1)
    i0 = np.clip(np.floor(pos).astype(int), 0, n - 2)
    f = (pos - i0)[:, None]
    G = P[i0] * (1 - f) + P[i0 + 1] * f
    tp = np.linspace(0, 1, n, dtype=np.float32)
    xc, pc = flat - L[:, None], P - (P @ _LUM)[:, None]
    out = np.empty_like(flat)
    for s in range(0, len(flat), 400000):                       # chunked: works on full images
        d = ((xc[s:s + 400000, None, :] - pc[None]) ** 2).sum(2) + 0.35 * (t[s:s + 400000, None] - tp[None]) ** 2
        w = np.exp(-(d - d.min(1, keepdims=True)) / 0.012)
        N = (w / w.sum(1, keepdims=True)) @ P
        out[s:s + 400000] = G[s:s + 400000] * (1 - keep_hue) + N * keep_hue
    return out.reshape(x.shape)


def use(name, keep_hue=0.55):
    """Re-colour everything rendered from now on. use(None) switches it off."""
    if name is None:
        W.hexrgb = _orig_hexrgb
    else:
        if name not in PALETTES:
            raise SystemExit(f'unknown palette {name!r}; choose from: ' + ', '.join(PALETTES))
        W.hexrgb = lambda c: grade(_orig_hexrgb(c), name, keep_hue)
    _active[0] = name


def yarns(name, n=None):
    """The palette as a list of hex colours, dark to light (for hand-picking)."""
    P = _pal(name)
    if n and n != len(P):
        idx = np.linspace(0, len(P) - 1, n)
        P = np.array([P[int(np.floor(i))] * (1 - i % 1) + P[min(int(np.floor(i)) + 1, len(P) - 1)] * (i % 1) for i in idx])
    return ['#%02x%02x%02x' % tuple(int(round(v * 255)) for v in c) for c in P]


if __name__ == '__main__':
    for k, v in PALETTES.items():
        print(f'{k:18s}', ' '.join(v))
