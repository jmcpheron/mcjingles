# McJingles

Our family's homemade take on Jingles, the anise-flavored Christmas shortbread
cookies with red and green sugar on top. This repo holds three things:

1. **A 3D-printable press mold** that shapes the cookies, generated from simple drawings.
2. **The recipe** for the anise shortbread, with a log of each test bake.
3. **A way for the family to add shapes**: draw one, or just ask for one.

![The classic twelve-cavity press board](docs/renders/board-classic.jpg)

![All six cookie shapes](docs/previews/all-shapes.png)

This is a homemade homage. It is not affiliated with, or endorsed by, the makers
of Jingles or Santa's Favorites cookies, and every shape here was drawn from scratch.

## Status

Design stage. The molds build and pass their checks, but **nothing has been
printed or baked yet**. The first job is printing single-cavity test coupons to
tune depth, wall slope and detail. See [docs/mold-concept.md](docs/mold-concept.md).

## The shapes

| Shape | Set | Notes |
| --- | --- | --- |
| Ornament | Classic | Round bauble with a cap and a wide strip across the middle |
| Wreath | Classic | Scalloped ring with a rope pattern that holds lots of sugar |
| Bell | Classic | Plain |
| Tree | Classic | Plain |
| Star | Classic | Plain |
| Reindeer | Family | Our own. Red sugar on the nose makes it Rudolph |

The classic five are the lineup as we remember it from the box. `shapes/family/`
is for our own additions and `shapes/whimsical/` is for the funny ones.

## How the mold works

It is a press board, like a speculaas board: a plate of shallow cavities. Press
cold dough in, scrape it flush, chill, knock the cookies out, add sugar, bake.
The printed plastic only ever touches cold dough and never goes in the oven.

Each shape can be built four ways:

| Output | What it is for |
| --- | --- |
| `coupon-<shape>` | One cavity in a small plate. A quick print for testing |
| `board-<name>` | A full board of cavities, laid out in `boards/<name>.toml` |
| `master-<shape>` | The cookie standing on a plate, for casting a food-grade silicone mold |
| `cookie-<shape>` | The cookie on its own, for pictures |

## Build the models

You need [uv](https://docs.astral.sh/uv/). Then, from this folder:

```sh
uv sync                    # one-time setup
uv run mcjingles check     # read every shape, report sizes and warnings
uv run mcjingles build     # write STL and 3MF files to out/
uv run mcjingles preview   # redraw the cookie pictures in docs/previews/
uv run pytest              # run the tests
```

Useful variations:

```sh
uv run mcjingles build star --kinds coupon         # just the star test coupon
uv run mcjingles build --boards classic            # just the twelve-cavity board
uv run mcjingles render out/board/board-classic.stl  # 3D picture (needs Blender)
```

Every dimension lives in [`mold.toml`](mold.toml): cookie size, depth, wall
slope, detail height and so on. Change a number, rebuild, reprint.

## Print it

Starting points, not yet tested:

- Cavity side up, no supports needed. Nothing in the mold overhangs.
- PETG, 0.4 mm nozzle, 0.12 mm layers for clean cavity walls.
- 3 walls, 15% infill, 5 top layers.
- Print one coupon before committing to a whole board (about 245 mL of plastic if solid).

Read the food-safety notes in [docs/mold-concept.md](docs/mold-concept.md#food-safety) first.

## Add or suggest a shape

- **Have an idea?** [Open a shape suggestion](../../issues/new?template=shape-suggestion.yml)
  with a description or a sketch. A photo of a napkin drawing is fine.
- **Want to draw it yourself?** A shape is one SVG file. See
  [docs/adding-a-shape.md](docs/adding-a-shape.md).

## What is where

| Path | Contents |
| --- | --- |
| `shapes/` | One SVG (and optional `.toml`) per shape, in `classic/`, `family/`, `whimsical/` |
| `boards/` | Which shapes go where on each board |
| `mold.toml` | Every mold dimension |
| `cad/mcjingles/` | The Python that turns drawings into printable models |
| `recipe/` | The anise shortbread recipe and bake log |
| `docs/` | Design notes, the shape-drawing guide, pictures |

## Licence

Code is MIT ([LICENSE](LICENSE)). Shape drawings, generated models, docs and the
recipe are CC BY-SA 4.0 ([LICENSE-designs.md](LICENSE-designs.md)).
