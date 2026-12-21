# Adding a shape

A cookie shape is **one SVG drawing**. No 3D software needed. Draw the cookie
the way it should look face-up on the plate, save it into `shapes/`, and the
mold is generated from it.

If you would rather not draw, [open a shape suggestion](../../../issues/new?template=shape-suggestion.yml)
with a description or a photo of a sketch and someone else will draw it.

## The short version

1. Draw in any vector app (Inkscape is free). The page size does not matter;
   the drawing is scaled to the cookie size automatically.
2. Make a layer called **`outline`** and draw the cookie's footprint in it as a
   filled shape. Several overlapping shapes are fine; they are merged.
3. Optionally make a layer called **`detail`** for the surface pattern: filled
   shapes, or plain lines with a stroke width.
4. Optionally make a layer called **`hole`** for anything cut right through
   (the middle of a wreath).
5. Save as plain SVG in the right folder:
   - `shapes/classic/` for the original lineup
   - `shapes/family/` for our own additions
   - `shapes/whimsical/` for the funny, quirky and satirical ones
6. Run `uv run mcjingles check your-shape` and fix anything it warns about.
7. Run `uv run mcjingles preview your-shape` and look at `docs/previews/your-shape.png`.

The file name is the shape's name: `snowman.svg` becomes `snowman`. Names must
be unique across all three folders.

## What makes a good cookie shape

The cookie is about 42 mm across, so think bold and chunky.

- **Fat parts only.** Anything narrower than about 4.5 mm (legs, antlers,
  tails, pointy tips) comes out thin and snaps off. Aim for 6 mm or more.
- **One piece.** Everything in the outline must touch or overlap.
- **Detail can run right to the edge.** The stamp presses it there and the
  cutter wall finishes it off. Anything drawn outside the outline is cut off.
- **Detail lines at least 1.2 mm thick**, and 2 mm is safer. Fine lines vanish
  in the oven.
- **A few big features beat many small ones.** Sugar goes on top of all of it.
- **Sharp corners are rounded for you**, inside and out.
- **It gets mirrored for you.** Draw text and anything that faces one way
  exactly as you want it on the finished cookie.

## A minimal example

This is a complete shape: a round cookie with a smile.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">
  <g id="outline">
    <circle cx="50" cy="50" r="45"/>
  </g>
  <g id="detail">
    <circle cx="35" cy="40" r="5"/>
    <circle cx="65" cy="40" r="5"/>
    <path d="M 30 60 Q 50 78 70 60" fill="none" stroke="black" stroke-width="5"/>
  </g>
</svg>
```

Notes on how drawings are read:

- A layer is a group whose `id` or Inkscape layer name is `outline`, `detail`
  or `hole`.
- If the drawing has no such layers, the biggest shape is taken as the outline
  and everything else as detail.
- A shape with a fill is used as drawn. A shape with no fill but a stroke becomes
  a line as thick as its stroke width, with rounded ends.
- Colours are ignored. Use whatever helps you see what you are doing.
- Text must be converted to paths first (in Inkscape: Path, then Object to Path).

## Optional settings

Put a `.toml` file with the same name next to the drawing:

```toml
title = "Snowman"
credit = "Aunt Carol"
notes = "Three stacked balls and a hat."

detail = "raised"     # or "engraved" to press the pattern into the cookie
border_mm = 2.3       # adds a ridge right round the edge, and round any hole

[mold]                # override any setting from mold.toml for this shape only
size_mm = 46
```

## Putting it on a board

Boards are listed in `boards/`. Each is a grid of shape names:

```toml
title = "Sampler six"
rows = [
  ["ornament", "wreath", "bell"],
  ["tree", "star", "reindeer"],
]
```

Use `""` to leave a cell empty. Then `uv run mcjingles build --boards sampler`.
The build tells you if the board is too big for the printer bed.
