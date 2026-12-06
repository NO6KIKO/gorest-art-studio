---
name: gorest-artstudio
description: Render pictures, scenes and short loops that look hand-made from wool and yarn, in 2D and 3D, with pure Python code (no image model). Also restyles any picture as a dithered tracking-HUD plate or a retro pixel RPG screen. Covers yarn embroidery and "famous painting redone in yarn" stitches, punch-needle loop pile, knitted fabric, needle felt, and 3D crochet (amigurumi) objects. Use when the user asks for a wool, yarn, knitted, crochet, embroidery, felt, punch-needle or 毛线/针织/钩针/刺绣/羊毛毡 look, wants an image converted to yarn, or wants a cozy wool diorama.
---

# Gorest Art Studio: wool and yarn pictures, rendered by code

Everything is procedural: numpy + Pillow + scipy (ffmpeg only for video). The result is a
stylised craft look. It is not a photoreal generative model; if the user's reference is
one, say so once and aim for "charming and clearly yarn", not "photograph".

## Pick the route

| Wanted | Use |
|---|---|
| An existing picture or painting redone in yarn stitches | `python scripts/woolify.py in.png out.png --mode stitch --stitch 15` |
| A picture as punch-needle / rug loop pile, flat colours | `... --mode punch --colors 14` |
| A picture as a knitted jumper chart | `... --mode knit --stitch 18 --colors 8` |
| A logo or flat art as felt applique | `... --mode felt --colors 8` |
| New 2D yarn embroidery scene (landscape, flowers, sky) | scene script with `yarn.py`; start from `templates/embroidery_lake.py` |
| Swirling, brush-stroke-like yarn (night sky, water, hair) | `yarn.stitches` + `flow_field`; start from `templates/starry_night.py` |
| A poster with yarn lettering (title, quote, greeting) on a woven panel | `Y.text()` mask + `mode='contour'`; start from `templates/tapestry_poster.py` |
| A famous painting rebuilt by hand (not converted from an image) | start from `templates/starry_night.py` |
| A city or landmark scene (buildings, bridge, lights, reflections) | start from `templates/london_night.py` or `templates/shanghai_dusk.py` |
| A scene that must feel three-dimensional; a hillside town of cubes and domes | start from `templates/santorini.py` |
| A single building or monument, front on (temple, arch, cathedral, tower) | start from `templates/temple_of_heaven.py`, `templates/arc_de_triomphe.py` or `templates/notre_dame.py` |
| A view from above with many small buildings, or a skyline of stacked blocks | start from `templates/geneva_aerial.py` or `templates/st_pauls_skyline.py` |
| Wheels, rings and spoked structures | start from `templates/lake_wheel.py` |
| Gateways, signs and plaques with lettering, hanging lanterns | start from `templates/chinatown_gate.py` |
| Food and still life (scoops, fruit, cakes, dishes) | start from `templates/ice_cream_fondue.py`; draw generic items, never a brand's logo or wordmark |
| Things that follow a winding path (track, road, river, vehicles on it), dense forest | start from `templates/forest_train.py` |
| 3D crochet objects (fruit, balls, vases, toys' bodies) | `wool3d.py`; start from `templates/crochet_berries_3d.py` |
| Felt diorama with knitted floor, or an animated loop | `wool.py` (`W.felt`, `W.knit`, `W.Scene` with `depth`); for a loop see `templates/london_night.py` (`out.mp4 --frames 144`) |

Layout: `scripts/` is the library (`wool.py`, `yarn.py`, `wool3d.py`, `palettes.py`) plus the `woolify.py` converter;
`templates/` holds one finished, runnable scene per kind of picture. To make something new, copy the nearest template
into the working folder, keep its structure, and change shapes, colours and text. Every template takes
`out.png [--size WxH] [--seed N] [--palette NAME]`. `gallery/` shows what each template renders; `gallery/loops/` has a moving loop per template and `gallery/reel.mp4` joins them all.
`extras/yarn-london-3d/index.html` is a browsable 3D yarn world (one HTML file, three.js) to adapt when the user wants something to walk around in.

2D and 3D mix freely: every renderer returns a sprite `(rgba, origin)` that goes into one
`Scene` with shadows and depth of field. Run a demo first if unsure what a look is.

## Two picture filters (not yarn)

These restyle an existing picture; they do not draw the subject. Say so if the user asks whether it was "drawn by code": only the overlay is.
Use them when the user asks for a dithered / halftone / tracking-HUD / blueprint look, or a retro pixel-art RPG screen.

- `python scripts/dither_hud.py out.png|out.mp4 [1 to 3 images] [--theme blue|amber|mint|rose] [--cell 5] [--black 0.34] [--edges 0.5] [--names A,B,C]`
  One image is spread across the whole frame (best for a single subject); three images fill the three panels. Pale subject on a pale ground:
  lower `--black` and add `--edges`. Subject lost in noise: raise `--black`. No image: a built-in sky scene.
- `python scripts/pixel_rpg.py out.png|out.mp4 image [--palette crypt|frost|ember|moss] [--title ...] [--log "line|line"] [--focus-y 0..1]`
  `--focus-y` picks which part of a tall picture shows. Write the title and log lines to suit the picture. Interface, names and numbers are
  invented; never copy an existing game's interface, characters or logo.

Check the still before delivering: is the subject recognisable? If not, adjust `--black`, `--edges`, `--cell` or the crop. The output keeps the
rights of the input picture, so prefer the user's own or public-domain images and mention it when they supply someone else's artwork.

## The four renderers

**`wool.felt(mask, color)`** needle felt: wobbly outline, dome puff, heathered colour,
fibres inside plus a fuzzy halo. `wool.knit(mask, color, uv=ground_uv(...))` is stockinette
V stitches, in perspective for floors.

**`yarn.yarn(mask, colors, mode=...)`** long twisted strands laid side by side.
`mode='dir'` rows at an `angle` (skies, water, fields); `'contour'` strands follow the
outline, and a colour list gives rainbow rings; `'spiral'` one coiled strand (suns, knots);
`'radial'` fans from a centre. `stitch=<px>` breaks strands into staggered stitches.
`order='bands'|'cycle'|'random'` with `band=n` controls how a colour list is used.

**`yarn.stitches(mask, colors, field)`** short chunky stitches placed end to end along a
direction field, evenly spaced, holes plugged with bobbles. This is the "painting in yarn"
look: stitches act as brush strokes. Fields: `flow_field(size, base, vortices=[(x,y,R,spin)])`
for swirls, `contour_field(mask)` to run round a shape, `image_field(rgb)` to follow a
picture's own edges, or a plain angle. `colors` may be a list (one colour per row of
stitches), an HxWx3 map (`band_colors` for rings), or a function `(x, y) -> colour`.
`yarn.loops(...)` is the same with tiny round loops (punch needle).

**`wool3d.Revolve(size, cx, top, profile).render(colors, rng, tex=...)`** a 3D surface of
revolution seen from slightly above: true depth, stitches that wrap round the form and
bunch at the silhouette, wrapped light and a soft rim. `tex='crochet'|'knit'|'coil'`;
profiles: `ball_profile`, `berry_profile`, `vase_profile`, or any `[(t, r), ...]` list.
`obj.project(t, theta)` gives the screen position of a surface point, for attaching seeds,
eyes, leaves. Add `ground_shadow(...)` before the object. Build characters by stacking
several revolved parts and felt or yarn pieces. Limits: axis is vertical, one fixed camera,
no arbitrary meshes; flat parts (leaves, petals, ears) are puffy 2.5D pieces.

## What makes it read as yarn (keep these)

1. Strands or stitches are visible and follow the form: pick the direction per region on
   purpose (rows for sky, vertical for waterfalls and trees, round the outline for clouds,
   spiral for suns, along the stroke for painting conversions).
2. Every strand is round and twisted: cross-section shading plus diagonal ply grooves.
3. Colour varies per strand and along the fibre; never one flat fill.
4. Raised pieces cast contact shadows on what is below; clouds, flowers, stars get `puff`.
5. Fuzz at edges, matte surface, warm soft light; `finish()` adds the photo treatment.

## Curves first (the most common fault is a boxy result)

Hand-laid yarn never runs dead straight, and nothing has sharp corners.

- Outlines: build organic shapes with `W.spoly(size, pts)` or `W.smooth(pts)` (a flowing
  curve through a few points), not `W.poly`. Hills are rolling crests, trees are flames,
  roofs are domes, rectangles get a large `radius`.
- Rows: give every `mode='dir'` fill a `wave=(amplitude, wavelength)`, about `(30, 550)`
  for skies and `(20, 300)` for water and grass, so bands undulate.
- Hills, leaves, petals, clouds: prefer `mode='contour'` or `contour_field`, so strands
  bend with the outline. For stitches use `wave_field` or `flow_field`, not a fixed angle.
- Keep straight edges only where the subject demands them, and even then round the ends.

## Colour palettes

`scripts/palettes.py` holds named palettes: old-master moods (`repin_cool_warm`,
`caravaggio_drama`, `vermeer_pearl`, `vangogh_wheat`, `rembrandt_gold`) and impressionist
landscapes (`venice_rose`, `brittany_meadow`, `sunrise_sea`, `blooming_field`,
`blue_night`, `apple_tree`, `moonlit_violet`), plus `papercut_dusk` and `tapestry_earth`. `python scripts/palettes.py` lists the hex codes.

- Any demo or `woolify.py`: add `--palette NAME`.
- In a scene script: `import palettes as P; P.use('blue_night')` before building; every
  colour used afterwards is pulled into the palette (light-to-dark gradient map blended with
  nearest hue). `P.use(name, keep_hue=0.2)` is more unified, `0.8` keeps more variety.
- To hand-pick instead: `P.yarns('vermeer_pearl')` returns the hex list, dark to light.
- When the user shows a palette image, add it: `P.PALETTES['name'] = ['#..', ...]` (5 to 7
  colours), then `P.use('name')`. If they ask for a mood ("old master", "impressionist",
  "moody", "pastel") without colours, pick the closest named palette and say which.
- Old-master palettes are dark: keep the subject in the two lightest colours so it reads.
- A scene in one hue at one brightness looks muddy. Use papercut logic (`papercut_dusk`,
  as in `templates/london_night.py`): few hues, clear value steps, far layers pale and hazy,
  near layers dark, a cool-to-warm gradient across the sky, and one warm accent for lights.
  Every object must differ in value from what is directly behind it.

## Building a scene

```python
import numpy as np, wool as W, yarn as Y, wool3d as D
sc = Y.Hoop(1080, 1350, cloth='#f3d9cf')                     # cloth ground, flat-lay
S = sc.size
sc.yarn(W.rect(S, (0, 0, 1080, 800)), ['#e7a9b4', '#f2b98f', '#f7d98e'], mode='dir',
        width=17, stitch=150, band=6, shadow=0, wave=(34, 560))   # rolling sky rows
cloud = W.ellipse(S, (120, 200, 520, 420))
sc.stitches(cloud, Y.band_colors(cloud, ['#fbf8f1', '#f3a6a0', '#fbf8f1'], 15),
            Y.contour_field(cloud), per='stitch', width=15, puff=1.6)
Y.finish(sc.render(), np.random.default_rng(0)).save('out.png')
```

- Lettering: `Y.text(size, 'text', x, y, px, font=...)` returns a mask; fill it with
  `mode='contour'`, `puff` about 2 and a strong shadow so it stands off the cloth. Use heavy fonts
  and a CJK font for Chinese; strokes thinner than about 3 strand widths fill poorly.
- Paths, streams and stems: `W.ribbon(size, pts, width)`.
- Masks: `W.spoly` (curved), `W.ellipse`, `W.rect(radius=)`, `W.union`, `Y.petal`; `W.poly` only for
  truly angular things. Add back to front.
- For 3D or dioramas use `W.Scene(..., focus=0.55, dof=9)` and give each sprite a `depth`
  (0 far, 1 near); the hero sits at `focus`.
- Strand width 14 to 18 px at 1080 px wide reads as chunky yarn; under 8 px it turns to
  noise. Small details: fewer, bigger, simpler.
- Palette: dusty saturated yarn colours, off-white `#fbf8f1`, never pure black.
- Painting conversions work best on images with clear shapes and strokes. Faces and fine
  architecture lose detail; raise `--width`, lower `--stitch`, and warn the user.

## Depth: making a flat yarn picture feel three-dimensional

When the user wants more 3D feeling, start from `templates/santorini.py` and use all of these together:

- Round forms (domes, drums, towers, balls, pots) are real 3D: `wool3d.Revolve(...).render(tex='coil')`, so the yarn wraps the form and
  the light falls off round it. Do not fake them with a flat `radial` fill.
- Boxy forms get three faces: a lit front, a brighter top, and a shaded side in a cool grey-blue. One light direction for the whole scene.
- Openings show wall thickness: a pale sliver on one inner edge.
- Build with `W.Scene(focus=..., dof=8)` and give every sprite a `depth`. Keep the subject at `focus`; let the far background and one big
  near object go soft.
- Distance fades: far land paler and bluer, water pale at the horizon and dark close by.
- Overlap generously, and make near objects much larger than far ones.

## Buildings

- Masonry is `mode='dir'`, `angle=0`, with `stitch` about 5 strand widths: the staggered stitch ends read as stone courses.
- Columns, shafts and buttresses are narrow vertical pieces laid on top with high `puff`; cornices are thin horizontal ones.
- Openings (windows, doors, arcades) are dark vertical yarn with a lighter `contour` frame; subtract big openings from the wall mask
  so the sky shows through. Carved friezes and sculpture are `Y.loops` in the stone colours.
- Roof tiles fan from the peak with `mode='radial'`; rose windows are `radial` with alternating dark and light strands.
- Work bottom-up or back-to-front so each overhang covers what is below, and never run a band across an opening.

## Animating: yarn worlds should move

Two layers of motion; use both when the user wants something lively.

1. **The yarn flows** (works on any finished picture, no scene changes needed):
   `python scripts/flow.py still.png out.mp4 --frames 96 --speed 16`. The strands creep along their own direction in a seamless loop while
   outlines stay put. In a script: `fl = flow.Flow(first_frame)` then `fl.apply(frame, t)`. Raise `--speed` for water and sky, lower it
   (8 to 10) for pictures full of small detail or lettering.
2. **Things move** (scripted per scene): sprites are rendered once and only re-composited, so fibres do not flicker.
   On a `Y.Hoop`, set `sc.group = 'name'` before drawing a movable thing and `sc.group = None` after; then
   `sc.render({'name': (dx, dy)})` shifts it. `sc.merge('wheel', centre, radius)` plus `render(rotations={'wheel': deg})` spins a group.
   Drive every offset with `sin(2*pi*t)` and whole-number multiples so the loop closes; hops, bobbing, swaying, drips that fall and
   reappear, things that cross and wrap round.

Templates that already move when given an `.mp4` output (each has a `frame(sc, t)` to copy from):
`ice_cream_fondue` (hopping scoops, drips), `forest_train` (a train that follows and turns with a curved track: draw each car once,
`merge` it, then slide and rotate it along the path), `shanghai_dusk` (a ferry that wraps round, shimmering reflections),
`santorini` (boat, gulls, drifting clouds), `starry_night` (stars and curls turning on the spot), `london_night` (traffic, a rotating wheel).
`flow.animate(lambda t: frame(sc, t), 'out.mp4', frames)` adds the yarn flow on top and writes the loop.

To put several clips into one video: `python scripts/reel.py out.mp4 a.mp4 b.mp4 ... --size 720x900`. Clips of a different shape are shown
whole over a blurred copy of themselves, with a short dip between clips. 12 to 24 fps; 96 frames at 24 fps is a good 4 second loop. `gallery/loops/` has one per template.

## Check before delivering

Open the render and a 2x crop of the main subject. Look for: individual strands visible,
no dark gaps between stitches, outlines and rows that curve (nothing boxy), raised parts casting shadows, 3D forms reading as round,
subject in focus. Fixes: gaps, lower `length` or raise `backing`; plastic look, more
`jitter` and `fuzz`; flat 3D, smaller `stitch` so more rows wrap the form.
