# McJingles

Every December my grandma mailed a box of Jingles from Chicago: small anise
cookies in Christmas shapes with red and green sugar on top. This is my
family's attempt to make them again.

**The website tells the story: <https://jmcpheron.github.io/mcjingles/>**

This repo holds:

1. **The detective work**: what the cookies looked like, measured from a photo of the box.
2. **A 3D-printable cutter and stamp** for each shape, generated from simple drawings.
3. **The recipe**, pieced together from other people's attempts and the label, with a log of each test bake.
4. **A way for the family to add shapes**: draw one in the browser, or just ask for one.
5. **The website** itself, including a 3D viewer and a Shape Lab.

![The wreath's cutter, stamp and handle, pulled apart](docs/renders/assembly-wreath.jpg)

![All six cookie shapes](docs/previews/all-shapes.png)

This is a homemade homage. It is not affiliated with, or endorsed by, the makers
of Jingles or Santa's Favorites cookies, and every shape here was drawn from scratch.

## Status

Design stage, second attempt. The first plan was a one-piece press board; it
wasn't working, so each shape is now a **cutter** for the outline and a **stamp**
for the pattern. Those files build and pass their checks, but they have not been
printed yet.

Most of the shapes below are first drafts, drawn from memory. The box photo has
since been measured ([site/content/cookies.md](site/content/cookies.md)). The
wreath has been redrawn and the ornament partly; the bell, tree and star are
still to come.

## The shapes

| Shape | Set | Notes |
| --- | --- | --- |
| Ornament | Classic | Round bauble with a cap, a ridge round the edge and a curved band across the middle |
| Wreath | Classic | Eight petals, a tiny hole, ridges at the edge and round the hole to fence in the sugar |
| Bell | Classic | Plain |
| Tree | Classic | Plain |
| Star | Classic | Plain |
| Reindeer | Family | Our own. Red sugar on the nose makes it Rudolph |

The classic five are the lineup as we remember it from the box. `shapes/family/`
is for our own additions and `shapes/whimsical/` is for the funny ones.

## How the tools work

Each shape is two printed parts, plus one handle shared by all of them.

1. Roll out cold dough and cut it with the **cutter**. Leave the cutter in place.
2. Press the **stamp** down inside the cutter. Held in by the cutter wall, the
   dough can only move up into the stamp's pattern.
3. The stamp's back plate lands on the cutter's rim, which sets the cookie's
   thickness. Lift the stamp, lift the cutter, add sugar, bake.

The **handle** slides into a dovetail slot on the stamp's back. The printed
plastic only ever touches cold dough and never goes in the oven.

| Output | What it is for |
| --- | --- |
| `cutter-<shape>` | Cuts the outline. Prints rim down, sharp edge up |
| `stamp-<shape>` | Presses the pattern. Prints back down, pattern up |
| `handle` | Slides into any stamp. Prints lying on its side |
| `stamped-<shape>` | The cookie the pair should make, for pictures |
| `assembly-<shape>` | The three parts pulled apart, for pictures |

The first attempt is still buildable: `coupon-<shape>` (one cavity in a small
plate), `board-<name>` (a full press board laid out in `boards/<name>.toml`),
`master-<shape>` (the cookie on a plate, for casting silicone) and
`cookie-<shape>` (that cookie on its own).

## Build the models

You need [uv](https://docs.astral.sh/uv/). Then, from this folder:

```sh
uv sync                    # one-time setup
uv run mcjingles check     # read every shape, report sizes and warnings
uv run mcjingles build     # write every cutter and stamp, and the handle, to out/
uv run mcjingles preview   # redraw the cookie pictures in docs/previews/
uv run mcjingles site      # build the website into _site/
uv run pytest              # run the tests
```

Useful variations:

```sh
uv run mcjingles build wreath                        # just the wreath's cutter and stamp
uv run mcjingles build star --kinds stamped,assembly # picture models for the star
uv run mcjingles build star --kinds coupon --boards  # the old press molds
uv run mcjingles render out/stamp/stamp-wreath.stl   # 3D picture (needs Blender)
```

Every dimension lives in [`mold.toml`](mold.toml): cookie size and thickness,
cutter height, how loosely the stamp and handle fit, detail height and so on.
Change a number, rebuild, reprint.

## Print it

Starting points, not yet tested. Nothing needs supports.

- **Cutter:** rim down, sharp edge up. 0.2 mm layers.
- **Stamp:** back plate down, pattern up. 0.12 mm layers for a clean pattern.
  The roof of the handle slot is a 13 mm bridge.
- **Handle:** lying on its side. 0.2 mm layers.
- PETG, 0.4 mm nozzle, 3 walls, 15% infill.
- Print one shape's cutter and stamp, plus the handle, and test the fits before
  printing the rest. If the handle is tight, raise `slot_fit_mm`; if the stamp
  binds in the cutter, raise `stamp_gap_mm`.

Read the food-safety notes in [docs/mold-concept.md](docs/mold-concept.md#food-safety) first.

## The website

The site is plain files built by the same tool as the molds, so its 3D models
come from the exact numbers the print files do.

```sh
uv run mcjingles site --serve    # build it and open http://127.0.0.1:8000/
```

- **Pages** are Markdown files in [`site/content/`](site/content). Each starts
  with a few settings between `+++` lines (title, summary, where it stands).
- **The menu, site name and credit** are in [`site/site.toml`](site/site.toml).
- **Look and behaviour** are in `site/templates/` and `site/static/`.
- **Publishing** happens on every push to `main`, through
  [`.github/workflows/site.yml`](.github/workflows/site.yml). It needs
  Settings > Pages > Source set to "GitHub Actions", once.

The cookie photographs in `site/static/img/box/` are cropped from a picture of
an old Jingles box, to study the shapes. They are not ours and are not covered
by this repo's licence. [`investigation/untilt.py`](investigation/untilt.py)
is the script that made them.

## Add or suggest a shape

- **Have an idea?** [Open a shape suggestion](../../issues/new?template=shape-suggestion.yml)
  with a description or a sketch. A photo of a napkin drawing is fine.
- **Want to try it first?** Draw it in the
  [Shape Lab](https://jmcpheron.github.io/mcjingles/lab/) and see it in 3D.
- **Want to draw it yourself?** A shape is one SVG file. See
  [docs/adding-a-shape.md](docs/adding-a-shape.md).

## What is where

| Path | Contents |
| --- | --- |
| `shapes/` | One SVG (and optional `.toml`) per shape, in `classic/`, `family/`, `whimsical/` |
| `boards/` | Which shapes go where on each board |
| `mold.toml` | Every mold dimension |
| `cad/mcjingles/` | The Python that turns drawings into printable models, and builds the site |
| `site/` | The website: pages (including the recipe and bake log), templates, scripts |
| `investigation/` | The script that un-tilts the box photo |
| `docs/` | Design notes, the shape-drawing guide, pictures |

## Licence

Code is MIT ([LICENSE](LICENSE)), including the site's templates and scripts.
Shape drawings, generated models, docs, the site's words and the recipe are
CC BY-SA 4.0 ([LICENSE-designs.md](LICENSE-designs.md)).
