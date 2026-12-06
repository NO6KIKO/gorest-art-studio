# gorest-art-studio

Yarn and wool pictures drawn by code. Pure procedural Python (numpy + Pillow + scipy). No image generation model is involved.

It is both a Claude skill (see `SKILL.md`) and a set of runnable templates.

**Community:** come share what you knit, ask questions and request new scenes on Discord: https://discord.gg/mVqGnaDZt

| | | |
|---|---|---|
| ![](gallery/starry_night.jpg) `starry_night` | ![](gallery/shanghai_dusk.jpg) `shanghai_dusk` | ![](gallery/temple_of_heaven.jpg) `temple_of_heaven` |
| ![](gallery/notre_dame.jpg) `notre_dame` | ![](gallery/arc_de_triomphe.jpg) `arc_de_triomphe` | ![](gallery/chinatown_gate.jpg) `chinatown_gate` |
| ![](gallery/forest_train.jpg) `forest_train` | ![](gallery/london_night.jpg) `london_night` | ![](gallery/tapestry_poster.jpg) `tapestry_poster` |
| ![](gallery/lake_wheel.jpg) `lake_wheel` | ![](gallery/st_pauls_skyline.jpg) `st_pauls_skyline` | ![](gallery/lakeside_hotel.jpg) `lakeside_hotel` |
| ![](gallery/geneva_aerial.jpg) `geneva_aerial` | ![](gallery/embroidery_lake.jpg) `embroidery_lake` | ![](gallery/santorini.jpg) `santorini` |
| ![](gallery/ice_cream_fondue.jpg) `ice_cream_fondue` | ![](gallery/crochet_berries_3d.jpg) `crochet_berries_3d` | |

Moving versions of every scene are in `gallery/loops/`, and `gallery/reel.mp4` joins them all.

## Picture filters

Two more looks are included. Unlike the yarn templates, these are **filters**: they restyle a picture you give them, they do not draw the subject themselves. Only the overlay (grid, spiral, read-outs, menus, bars) is generated.

| | |
|---|---|
| ![](gallery/dither_hud.jpg) `dither_hud.py`: blue ordered-dither blocks under a golden-section tracking HUD | ![](gallery/pixel_rpg_crypt.jpg) `pixel_rpg.py`: limited-palette pixel art framed as a retro dungeon-crawler screen |

```bash
python scripts/dither_hud.py out.png photo.jpg --names WING,DRAPERY,HEM --cell 5 --edges 0.5   # one picture fills the frame
python scripts/dither_hud.py out.mp4 a.jpg b.jpg c.jpg --theme amber                            # three pictures, one per panel; looping video
python scripts/pixel_rpg.py out.png photo.jpg --palette frost --title "Frozen Gate" --focus-y 0.2
python scripts/pixel_rpg.py out.mp4 photo.jpg --palette ember --log "Oxygen at 12 percent.|Solar flare incoming!"
```

Subjects with a clear shape on a plain ground (statues, portraits, single buildings) work best. The result keeps the rights of the picture you feed in, so use your own or public-domain images. The gallery examples here are made from this repo's own yarn renders.

## Quick start

```bash
pip install -r requirements.txt

python templates/starry_night.py out.png                          # render a template
python templates/embroidery_lake.py out.png --palette blue_night  # change the palette
python templates/tapestry_poster.py out.png --title "Slow\nis fine" --caption "GOOD THINGS TAKE TIME"
python templates/london_night.py out.mp4 --size 720x900 --frames 144   # looping animation (needs ffmpeg)

python scripts/flow.py out.png out.mp4                       # make the yarn of any finished picture flow
python templates/ice_cream_fondue.py out.mp4 --size 720x900  # things move and the yarn flows
python scripts/reel.py reel.mp4 a.mp4 b.mp4 c.mp4            # join several clips into one video

python scripts/woolify.py photo.jpg out.png --mode stitch    # any image to yarn stitches
python scripts/woolify.py photo.jpg out.png --mode punch     # punch-needle loop pile
python scripts/woolify.py photo.jpg out.png --mode knit      # knitted chart
python scripts/palettes.py                                   # list all palettes
```

Every template takes `out.png [--size WxH] [--seed N] [--palette NAME]`. These also animate when given an `.mp4` output:
`ice_cream_fondue`, `forest_train`, `shanghai_dusk`, `santorini`, `starry_night`, `london_night`.

## Layout

| Path | What it holds |
|---|---|
| `SKILL.md` | Instructions for Claude: which technique to pick, how to build a scene, colour, lettering, depth, animation |
| `scripts/wool.py` | Needle felt, knit, scene compositing, depth of field, photo finish |
| `scripts/yarn.py` | Laid yarn, short stitches along a direction field, loop pile, yarn lettering |
| `scripts/wool3d.py` | 3D crochet solids of revolution (balls, fruit, vases, domes) |
| `scripts/palettes.py` | 14 named palettes and one-line recolouring |
| `scripts/woolify.py` | Image to yarn (stitch / punch needle / knit / felt) |
| `scripts/flow.py` | Makes a finished picture flow: strands creep along their own grain in a seamless loop |
| `scripts/reel.py` | Joins several clips into one video |
| `scripts/dither_hud.py` | Filter: any picture to dithered blocks with a tracking HUD (4 colour themes), still or loop |
| `scripts/pixel_rpg.py` | Filter: any picture to a retro pixel RPG screen (4 palettes), still or loop |
| `templates/` | 17 complete scenes; start a new picture from the nearest one |
| `gallery/` | The render of each template and a palette comparison sheet; `gallery/loops/` has a loop per template; `gallery/reel.mp4` is the full reel |
| `extras/yarn-london-3d/` | A small 3D yarn world you can walk around in the browser (one HTML file, three.js) |

## How it works

Every object is a shape plus a colour. The renderer fills the shape with yarn:

- **Laid yarn**: thick strands side by side, in rows, following the outline, coiled, or fanned out.
- **Stitches**: short stitches placed end to end along a direction field, like brush strokes. Good for skies, water and paintings redone in yarn.
- **Relief**: each strand is shaded as a cylinder, raised pieces cast shadows, edges carry loose fibres. The result is a 2D picture with a raised look.
- **3D**: `wool3d.py` renders solids of revolution with true depth, so the yarn wraps round the form. One fixed camera only.

## Use as a Claude skill

Zip the repository with `SKILL.md` at the top level and add it to Claude as a skill. Then ask for "a yarn version of ...".

## Limits

A stylised hand-craft look, not photorealism. Portraits and fine architecture lose detail. 3D covers solids of revolution only.

## Notes

`tapestry_poster` and `chinatown_gate` render Chinese lettering by default to show CJK support; pass `--title` or `--plaque` to change the text.

## Community

Everyone is welcome. Join the Discord to show your renders, get help, or suggest the next template: https://discord.gg/mVqGnaDZt

## License

MIT, see `LICENSE`. The Starry Night is a public-domain work; the other scenes are original compositions. No brand marks are included.
