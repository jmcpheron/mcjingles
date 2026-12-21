# Mold concept

> **This is the first plan, and it has been set aside.** The one-piece press
> board described here wasn't working. The current plan is a cutter and a stamp
> for each shape, described on [the mold page](../site/content/mold.md) and in
> the README. The notes on what we are copying, the drawings, baking and food
> safety still apply.

How the mold is meant to work, why it is shaped the way it is, and what we need
to find out by printing and baking. Nothing here has been tested yet; the
numbers are starting points.

## What we are copying

Jingles were small anise shortbread cookies sold at Christmas, pressed into
holiday shapes and covered in coarse red and green sugar. Salerno later sold the
anise version as Santa's Favorites; current listings for those name bells, stars
and trees.

The lineup as the family remembers it from the Jingles box:

- **Ornament**: round, with a wide strip across the middle.
- **Wreath**: the most detailed one. Its pattern held a lot more of the sugar.
- **Bell**, **tree**, **star**: plainer. The bell may have had an outline.

In the box art the cookies look flat and fairly thin, with shallow pressed
lines rather than deep sculpting, and the sugar does most of the decorating.
The shapes in `shapes/classic/` follow that: three plain shapes, an ornament
with a strip, and a wreath with ridges that fence in the sugar.

We do not have a real cookie to measure. If a bag turns up, photograph a few on
a ruler, flat and edge-on, and update `size_mm` and `depth_mm` in `mold.toml`.

**Since this was written, the box photo has been measured.** The originals were
rounder, fatter and thinner than these first drawings: about 45 mm across and
5.5 mm thick, with a plain round ornament and a finely crimped wreath. The
write-up is [site/content/cookies.md](../site/content/cookies.md). The wreath
has been redrawn (with big petals, from memory, rather than the photo's fine
crimp); the other four drawings and `mold.toml` have not been changed yet.

## The press board

A plate with a grid of shallow cavities, one per cookie, the same idea as a
carved speculaas board.

![Sampler board](renders/board-sampler.jpg)

Why this and not a cutter or a stamp:

- It sets the **outline, the thickness and the surface pattern** in one press, so
  every cookie comes out the same size and bakes evenly.
- Factory shortbread with a pressed pattern is normally made the same way
  (dough pressed into a mold, then released), which gives that soft-edged look.
- It prints flat with no supports.

### Cavity dimensions

All of these are settings in `mold.toml`.

| Setting | Value | Why |
| --- | --- | --- |
| `size_mm` | 42 | Longest side of the cookie. A guess at the original; to be measured |
| `depth_mm` | 8 | Cookie thickness before baking. Possibly too thick; first thing to test |
| `draft_deg` | 10 | Walls lean out toward the opening so the dough lets go |
| `floor_fillet_mm` | 1.0 | Rounds the cookie's top edge; sharp inside corners grab dough |
| `corner_round_mm` | 0.6 | Rounds every corner of the outline, for the same reason |
| `relief_mm` | 1.2 | Height of the surface pattern |
| `relief_ramp_mm` | 0.6 | Pattern edges slope rather than drop, so they release and print cleanly |
| `base_mm` | 2.4 | Plastic left under the deepest point |
| `gap_mm` | 5 | Wall between neighbouring cavities |

The slope and the rounding together mean the cookie only reaches full thickness
about 2.3 mm in from its edge. Anything narrower than about 4.5 mm (a thin
antler, a sharp star tip) ends up shallower, which is what you want: those parts
would break off a full-height cookie anyway. `mcjingles check` warns when a
shape has too much of this.

### Mirroring

A shape's drawing shows the cookie **face-up on the plate**. The cavity is cut as
its mirror image, so the cookie reads the right way round when it drops out.
This matters for letters and anything that faces one way. The positive master is
not mirrored, because the silicone poured over it does the mirroring.

### Why the models are meshes, not CAD solids

The cavity is built as a height map: for every point, how deep the mold is
there. A height map cannot contain an overhang, which is the one rule a press
mold must never break, so a drawing cannot produce a mold that traps the dough.
It also means any drawing works, however odd. The cost is that the outputs are
STL and 3MF meshes with no STEP file, so you change the mold by editing the
drawing or `mold.toml`, not by opening it in CAD.

## Fill and bake

To be tested and corrected as we go. Record every attempt in
[the bake log](../site/content/recipe.md#bake-log).

1. **Chill the dough** until firm but pressable.
2. **Dust the cavity** lightly with flour and tap out the excess.
3. **Press dough in**, a little more than fills the cavity, working it into the corners.
4. **Scrape flush** with a bench scraper or the back of a knife.
5. **Freeze the filled board** for 10 to 15 minutes.
6. **Knock the cookies out** onto parchment: turn the board over and rap one edge on the counter.
7. **Sugar the tops** with red and green sanding sugar.
8. **Bake from cold** so the edges set before the pattern slumps.

Things to try both ways:

- **Sugar before or after.** Sprinkle sugar into the empty cavity so it presses
  into the face, or sprinkle onto the cookie after it is out (a light brush of
  water or egg white helps it stick). The original's sugar looks sprinkled on.
- **Flour, or a sheet of plastic wrap** laid in the cavity. Wrap releases
  easily and keeps dough off the plastic, but it softens fine detail.
- **Chill time** before knocking out.

## Test plan

Print single coupons before any board. A coupon is about 22 mL of plastic.

1. **Star coupon, as designed.** Does a plain 8 mm cookie release? Does it hold its points in the oven?
2. **Wreath coupon.** Does the rope pattern release, survive baking, and hold sugar? This is the hardest shape.
3. **Change one number at a time** and reprint: `depth_mm` 6 and 7, `draft_deg` 8 and 15, `relief_mm` 0.8 and 1.6.
4. **Measure the baked cookies** against the cavity to learn how much the dough spreads, then adjust `size_mm`.
5. **Print the sampler board** once one coupon works, then the classic twelve.

## Food safety

A 3D print is not a certified food-contact item. These are the usual
precautions, not a guarantee:

- **Never in the oven, never with warm dough.** PETG softens at roughly
  80 to 85 °C and PLA at 55 to 60 °C. The mold only touches cold dough, briefly.
- **Layer lines trap food.** Wash by hand in cool soapy water soon after use,
  scrub the cavities with a soft brush, and dry fully. No dishwasher.
- **Choose the filament deliberately.** Use one whose maker states it is suitable
  for food contact. Approvals cover the raw plastic, not the printed part, and
  pigments and additives vary by brand.
- **A stainless steel nozzle** is commonly recommended over brass for anything
  that touches food.
- **Plastic wrap in the cavity** keeps dough off the plastic entirely.
- **Treat the printed board as the prototype.** The long-term answer is silicone.

### The silicone route

`master-<shape>` is the cookie itself standing on a plate. Build a wall around
it, pour food-grade platinum-cure silicone over it, and the cured silicone is a
flexible, washable mold with no layer lines against the dough. A casting box to
go with the masters is not designed yet.

![Ornament master](renders/master-ornament.jpg)

## Open questions

- Real cookie size and thickness.
- Whether detail should stand up from the cookie (as now) or be pressed into it.
  Set `detail = "engraved"` in a shape's `.toml` to try the other way.
- Whether the bell gets an outline. Uncomment `border_mm` in `shapes/classic/bell.toml`.
- How much the dough spreads, which depends on the recipe.

## Sources

- [Kroger listing for Salerno Santa's Favorites](https://www.kroger.com/p/salerno-santa-s-favorites-holiday-original-recipe-anise-cookies/0001470009500): shapes named on the pack
- [New England Today: Searching for Jingles Cookies](https://newengland.com/today/food/desserts/cookies-bars/jingles-anise-holiday-cookies): the Jingles and Santa's Favorites history
- [QIDI: Is PETG food safe?](https://qidi3d.com/blogs/print-lab/is-petg-food-safe-cookie-cutters): softening temperatures, layer lines, washing
- [All3DP: How to 3D print cookie cutters](https://all3dp.com/2/how-to-3d-print-cookie-cutters/): filament choice
