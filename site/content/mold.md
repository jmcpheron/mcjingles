+++
title = "The mold"
nav = "The mold"
kicker = "3D printing"
summary = "A printed press board, like a carved speculaas board: press the dough in, knock the cookies out. The plastic never goes in the oven."
status = "The mold files build and pass their checks. None has been printed yet."
scripts = ["models"]
+++

## The idea

Factory cookies like these are not cut out with cutters. Dough is pressed into
shaped pockets and knocked back out, which sets the outline, the thickness and
the pattern on top all at once. That is why every cookie in the box was the
same, and why the edges looked soft rather than sliced.

The home version of that is a **press board**: a flat plate with a shallow
cavity for each cookie. Dutch speculaas and German springerle have been made
this way for centuries, in carved wood. Mine is printed.

<div class="viewer" data-shape="wreath" data-mode="mold"></div>
<p class="caption">A one-cookie test mold for the wreath. Drag to turn it, and switch to <strong>Cookie</strong> to see what comes out.</p>

Notice the cavity is a mirror image. Flip the cookie out and it reads the
right way round.

## How you use it

<ol class="steps">
<li><strong>Chill</strong> the dough until it is firm but still pressable.</li>
<li><strong>Dust</strong> the cavity with a little flour and tap out the extra.</li>
<li><strong>Press</strong> dough in, slightly more than fills it, into every corner.</li>
<li><strong>Scrape</strong> it flush with a bench scraper.</li>
<li><strong>Freeze</strong> the filled board for 10 to 15 minutes.</li>
<li><strong>Knock out</strong> the cookies: turn the board over and rap an edge on the counter.</li>
<li><strong>Sugar</strong> the tops with red and green sanding sugar.</li>
<li><strong>Bake</strong> from cold, so the edges set before the pattern slumps.</li>
</ol>

Every one of those steps is a guess until I have done it. What actually
happens goes in the [bake log]({{ root }}recipe/#bake-log).

## The shape of a cavity

A mold has one rule it must never break: nothing may overhang, or the dough
is trapped. Everything else is about making the dough let go.

<div class="table-wrap" markdown="1">

| Setting | Now | Why |
| --- | --- | --- |
| Cookie size | {{ params.size_mm | round(0) | int }} mm | Longest side. The [box photo]({{ root }}cookies/) says about 45 |
| Depth | {{ params.depth_mm }} mm | The cookie's thickness. The box photo says about 5.5, so this is coming down |
| Wall lean | {{ params.draft_deg | round(0) | int }}° | Walls lean outward toward the opening so the cookie slides out |
| Rounded top edge | {{ params.floor_fillet_mm }} mm | Sharp inside corners grab dough |
| Pattern height | {{ params.relief_mm }} mm | How far ridges stand up from the cookie |
| Pattern slope | {{ params.relief_ramp_mm }} mm | Ridges get sloped sides, not cliffs, so they release and print cleanly |
| Plastic under the cavity | {{ params.base_mm }} mm | Enough to stay stiff when you rap it on the counter |

</div>

The lean and the rounding mean a cookie only reaches its full thickness about
{{ "%.1f" | format(params.flat_inset_mm) }} mm in from its edge. Anything narrower than twice that, such as a thin antler or a
sharp star tip, comes out thinner. That is a feature: a full-height sliver
would snap off anyway. The builder warns when a drawing has too much of it.

All of these numbers live in one small file,
[`mold.toml`]({{ site.repo }}/blob/main/mold.toml). Change one, rebuild, reprint.

## From a drawing to a mold

Each shape starts as a flat drawing with up to three layers: the **outline**,
any **holes**, and the **detail** (ridges or grooves). The builder turns that
into a height map, which is just a grid of numbers saying how tall the cookie
is at each point:

1. Measure how far each point is from the edge of the outline.
2. Turn that distance into a wall: leaning, then rounding over, then flat.
3. Add the detail on top, with sloped sides.
4. Flip the whole thing upside down and mirror it, and cut it into a plate.

A height map cannot describe an overhang, so no drawing, however strange, can
produce a mold that traps the dough. The [Shape Lab]({{ root }}lab/) runs the
same four steps in your browser as you draw.

<figure>
<img src="{{ root }}img/renders/board-classic.jpg" alt="A red rectangular board with twelve cookie-shaped cavities in a three by four grid." width="1400" height="1050">
<figcaption>The twelve-cavity board, rendered from the print file. It is 194 × 147 mm and fits a 256 mm printer bed.</figcaption>
</figure>

## What gets printed first

Not the big board. A **test coupon** is one cavity in a small plate, about 25 mL
of plastic. The plan:

1. Print the star coupon. Does a plain cookie release? Does it keep its shape in the oven?
2. Print the wreath coupon. Does the pattern release, survive baking and hold sugar? This is the hard one.
3. Change one number at a time and reprint: depth, wall lean, pattern height.
4. Measure the baked cookies against the cavity to learn how much the dough spreads.
5. Only then print a full board.

Starting print settings, also untested: cavity facing up, no supports, PETG,
0.4 mm nozzle, 0.12 mm layers, 3 walls, 15% infill.

{% if downloads %}
## Download the files

Built from the drawings every time this site is published. They are 3MF files,
which most slicers open directly. **Untested prints**: start with a coupon.

<div class="table-wrap" markdown="1">

| File | What | Size | Download |
| --- | --- | --- | --- |
{% for f in downloads %}
| {{ f.title }} | {{ f.what }} | {{ f.size }} | [{{ f.file }}]({{ root }}{{ f.href }}) ({{ f.megabytes }} MB) |
{% endfor %}

</div>
{% else %}
## Get the files

The print files are built from the drawings rather than stored. With
[uv](https://docs.astral.sh/uv/) installed, `uv run mcjingles build` in a copy
of [the repository]({{ site.repo }}) writes them all to `out/`.
{% endif %}

## Food safety

A 3D print is not a certified food-contact item. These are the usual
precautions, not a guarantee.

<div class="note warn" markdown="1">

**Never in the oven, and never with warm dough.** PETG softens at roughly
80 to 85 °C and PLA at 55 to 60 °C. The mold only ever touches cold dough, briefly.

</div>

- **Layer lines trap food.** Wash by hand in cool soapy water soon after use, scrub the cavities with a soft brush, and dry fully. No dishwasher.
- **Choose the filament on purpose.** Use one whose maker says it is suitable for food contact. Approvals cover the raw plastic, not the printed part, and pigments vary by brand.
- **A stainless steel nozzle** is commonly recommended over brass for anything that touches food.
- **Plastic wrap laid in the cavity** keeps dough off the plastic entirely, at some cost in detail.

The printed board is the prototype. The long-term answer is **silicone**: the
builder also makes each cookie as a raised "master" on a plate. Pour food-grade
silicone over that and you get a flexible, washable mold with no layer lines.

<figure>
<img src="{{ root }}img/renders/master-ornament.jpg" alt="A grey plate with a raised cookie shape standing on it." width="1400" height="1050">
<figcaption>A master for casting silicone. This is the first-draft ornament; the cap is coming off.</figcaption>
</figure>

## Sources

- [QIDI: Is PETG food safe?](https://qidi3d.com/blogs/print-lab/is-petg-food-safe-cookie-cutters) for softening temperatures, layer lines and washing
- [All3DP: How to 3D print cookie cutters](https://all3dp.com/2/how-to-3d-print-cookie-cutters/) for filament choice
- The longer design notes are in [`docs/mold-concept.md`]({{ site.repo }}/blob/main/docs/mold-concept.md)
