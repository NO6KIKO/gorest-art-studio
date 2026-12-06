# gorest-art-studio

用代码画毛线画。纯 Python 程序化渲染（numpy + Pillow + scipy），不调用任何图像生成模型。
Yarn and wool pictures drawn by code: pure procedural Python, no image model.

它同时是一个 Claude skill（见 `SKILL.md`）和一套可直接运行的模板。
It is both a Claude skill (see `SKILL.md`) and a set of runnable templates.

| | | |
|---|---|---|
| ![](gallery/starry_night.jpg) `starry_night` | ![](gallery/shanghai_dusk.jpg) `shanghai_dusk` | ![](gallery/temple_of_heaven.jpg) `temple_of_heaven` |
| ![](gallery/notre_dame.jpg) `notre_dame` | ![](gallery/arc_de_triomphe.jpg) `arc_de_triomphe` | ![](gallery/chinatown_gate.jpg) `chinatown_gate` |
| ![](gallery/forest_train.jpg) `forest_train` | ![](gallery/london_night.jpg) `london_night` | ![](gallery/tapestry_poster.jpg) `tapestry_poster` |
| ![](gallery/lake_wheel.jpg) `lake_wheel` | ![](gallery/st_pauls_skyline.jpg) `st_pauls_skyline` | ![](gallery/lakeside_hotel.jpg) `lakeside_hotel` |
| ![](gallery/geneva_aerial.jpg) `geneva_aerial` | ![](gallery/embroidery_lake.jpg) `embroidery_lake` | ![](gallery/santorini.jpg) `santorini` |
| ![](gallery/ice_cream_fondue.jpg) `ice_cream_fondue` | ![](gallery/crochet_berries_3d.jpg) `crochet_berries_3d` | |

## 快速开始 / Quick start

```bash
pip install -r requirements.txt

python templates/starry_night.py out.png                 # 渲染一个模板
python templates/embroidery_lake.py out.png --palette blue_night   # 换配色
python templates/tapestry_poster.py out.png --title "好事\n慢慢来" --caption "GOOD THINGS TAKE TIME"
python templates/london_night.py out.mp4 --size 720x900 --frames 144   # 循环动画（需要 ffmpeg）

python scripts/flow.py out.png out.mp4                      # 让任意一张成图的毛线流动起来
python templates/ice_cream_fondue.py out.mp4 --size 720x900 # 物体会动 + 毛线流动（forest_train / shanghai_dusk / santorini / starry_night / london_night 同理）
python scripts/reel.py reel.mp4 a.mp4 b.mp4 c.mp4           # 多段拼成一个视频

python scripts/woolify.py photo.jpg out.png --mode stitch   # 任意图片转毛线针脚
python scripts/woolify.py photo.jpg out.png --mode punch    # 戳戳绣
python scripts/woolify.py photo.jpg out.png --mode knit     # 针织图
python scripts/palettes.py                                  # 列出所有色板
```

每个模板都接受 `out.png [--size 宽x高] [--seed N] [--palette 名称]`。
Every template takes `out.png [--size WxH] [--seed N] [--palette NAME]`.

## 目录 / Layout

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 给 Claude 的使用说明：选哪种画法、怎么搭场景、配色、文字、动画 |
| `scripts/wool.py` | 羊毛毡、针织、场景合成、景深和后期 |
| `scripts/yarn.py` | 毛线排线、沿方向场的短针脚、线圈绒面、毛线文字 |
| `scripts/wool3d.py` | 3D 钩针旋转体（球、水果、花瓶） |
| `scripts/palettes.py` | 命名色板和一键换色 |
| `scripts/woolify.py` | 图片转毛线（针脚 / 戳戳绣 / 针织 / 毛毡） |
| `scripts/flow.py` | 让成图流动：毛线沿自身纹路缓慢爬行的无缝循环 |
| `scripts/reel.py` | 把多段视频拼成一个合集 |
| `templates/` | 17 个完整场景，新画从最接近的一个改起 |
| `gallery/` | 每个模板的渲染结果和配色对比图；`gallery/loops/` 是每个模板的循环视频；`gallery/reel.mp4` 是全部场景的合集 |
| `extras/yarn-london-3d/` | 可以在浏览器里逛的 3D 毛线小世界（单个 HTML，three.js） |

## 画法 / How it works

每个物体是一块形状加一种颜色。渲染器把形状填成毛线：

- **排线**：粗毛线并排铺，方向可以是横排、顺着轮廓、盘绕或放射。
- **针脚**：短针脚沿一个方向场首尾相接，像笔触一样，适合天空、水流和名画改编。
- **立体感**：每根线按圆柱上明暗，凸起的部分投下阴影，边缘有浮毛。成图是浮雕感的 2D 图片。
- **3D**：`wool3d.py` 能把旋转体按真实深度渲染，针脚绕着形体走，但只支持固定视角。

## 作为 Claude skill 使用 / Use as a Claude skill

把整个仓库打包成 zip（`SKILL.md` 在顶层），在 Claude 里添加为 skill。之后直接说"画一张毛线版的 XX"即可。

## 局限 / Limits

风格化的手工质感，不是照片级真实感；人像和精细建筑会丢细节；3D 只有旋转体。

## 许可 / License

MIT，见 `LICENSE`。《星月夜》原作为公有领域作品；其余场景为原创构图。模板中不包含任何品牌标识。
