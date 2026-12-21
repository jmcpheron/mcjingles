+++
title = "The mold"
nav = "The mold"
kicker = "3D printing"
summary = "Take two: a cutter for the outline and a stamp for the pattern, with a handle that slides on. Take one, a one-piece press board, is further down the page."
status = "The press board wasn't working, so the plan changed. The cutter and stamp files build and pass their checks; they have not been printed yet."
scripts = ["models"]
+++

## Take two: a cutter and a stamp

My first idea was one mold that did everything: outline, thickness and
pattern in a single pocket. It wasn't working, so I split the job in two.

- A **cutter** gives the outline, like any cookie cutter.
- A **stamp** drops down inside the cutter and presses the pattern in.
- A **handle** slides into a slot on the stamp's back. One handle fits every stamp.

<figure>
<img src="{{ root }}img/renders/assembly-wreath.jpg" alt="Three red printed parts stacked apart: a petal-shaped cookie cutter at the bottom, a matching stamp above it with a slot across its back, and a rounded handle above that, lined up with the slot." width="1400" height="933">
<figcaption>The wreath set, pulled apart. The handle slides into the slot; the stamp goes down inside the cutter.</figcaption>
</figure>

Two things make the pair work together:

- **The cutter holds the dough in.** Press a stamp into loose dough and the
  dough just squashes outward. Inside the cutter it has nowhere to go except up
  into the pattern.
- **The stamp stops itself.** Its back plate is wider than the cutter and lands
  on the cutter's rim. At that point the stamp's face is exactly
  {{ params.cookie_mm | round(1) }} mm above the table, so every cookie comes out the same thickness.

<div class="viewer" data-shape="wreath" data-mode="mold"></div>
<p class="caption">The wreath stamp the way it prints: back down, pattern up. Drag to turn it, and switch to <strong>Cookie</strong> to see what it presses.</p>

Grooves in the stamp become ridges on the cookie, and the post makes the hole.
The ridge round the edge is not a groove but a **step**, open to the side: the
cutter wall is the ridge's outer face, so the ridge stands right at the edge of
the cookie.

<figure>
<img src="{{ root }}img/renders/stamp-wreath.jpg" alt="The wreath stamp as it is printed: a wide back plate flat on the bed, a raised petal-shaped block on top of it with a step cut round its rim, short grooves scattered across its top face, and a small post in the middle." width="1400" height="933">
<figcaption>The same stamp, rendered from the print file.</figcaption>
</figure>

## How you use it

<ol class="steps">
<li><strong>Roll</strong> chilled dough on parchment, a little thicker than the cookie: about {{ (params.cookie_mm + 1) | round(0) | int }} mm.</li>
<li><strong>Cut</strong> straight down with the cutter, and leave it there.</li>
<li><strong>Flour</strong> the face of the stamp and tap off the extra.</li>
<li><strong>Press</strong> the stamp down inside the cutter until its plate lands on the rim.</li>
<li><strong>Lift</strong> the stamp straight up, then the cutter.</li>
<li><strong>Clear</strong> the scrap dough away, and poke out the wreath's hole.</li>
<li><strong>Sugar</strong> the tops with red and green sanding sugar.</li>
<li><strong>Chill, then bake</strong> from cold, so the pattern sets before it slumps.</li>
</ol>

You can also skip the rolling: weigh a ball of dough, drop it into the cutter
and press. This is how much each shape takes.

<div class="table-wrap" markdown="1">

| Shape | Dough for one cookie |
| --- | --- |
{% for s in press %}
| {{ s.title }} | about {{ s.dough_g | round(0) | int }} g |
{% endfor %}

</div>

Every one of those steps is a guess until I have done it. What actually
happens goes in the [bake log]({{ root }}recipe/#bake-log).

<figure>
<img src="{{ root }}img/renders/stamped-wreath.jpg" alt="A model of the finished wreath cookie: eight petals, straight cut sides, a raised ridge right round the edge, another round a small hole in a dimple, and scattered marks between them." width="1400" height="933">
<figcaption>What should come out: straight cut sides, {{ params.cookie_mm | round(1) }} mm thick, with the pattern and the edge ridge standing {{ params.relief_mm }} mm above that.</figcaption>
</figure>

## Printing the three parts

Each part prints flat on the bed with no supports.

- **Cutter:** rim down, sharp edge up.
- **Stamp:** back plate down, pattern up, so the pattern gets the printer's
  best detail. The roof of the handle slot is a short bridge.
- **Handle:** lying on its side.

Both the cutter and the stamp are mirror images of the cookie, because each is
turned over to be used. The builder does that for you.

<div class="table-wrap" markdown="1">

| Setting | Now | Why |
| --- | --- | --- |
| Cookie thickness | {{ params.cookie_mm }} mm | Where the stamp stops. The [box photo]({{ root }}cookies/) says about 5.5 |
| Cutter height | {{ params.cutter_height_mm | round(0) | int }} mm | Tall enough that the stamp is inside it before it touches the dough |
| Cutter wall | {{ params.cutter_wall_mm }} mm, thinning to {{ params.cutter_edge_mm }} mm | Three passes of a 0.4 mm nozzle, down to one at the cutting edge |
| Cutter rim | {{ params.cutter_rim_mm | round(0) | int }} mm wide | Something to press on, and where the stamp lands |
| Play between stamp and cutter | {{ params.stamp_gap_mm }} mm each side | Loose enough to slide, tight enough to keep the dough in |
| Stamp back plate | {{ params.stamp_plate_mm | round(0) | int }} mm thick | Room for the handle slot with plastic left above it |
| Handle slot | {{ params.slot_width_mm | round(0) | int }} mm wide, {{ params.slot_depth_mm | round(0) | int }} mm deep | A dovetail: wider inside than at the surface, so the handle slides in from the side and can't pull straight out |
| Play in the slot | {{ params.slot_fit_mm }} mm each side | If the handle is too tight or too loose, this is the number to change |

</div>

All of these numbers live in one small file,
[`mold.toml`]({{ site.repo }}/blob/main/mold.toml). Change one, rebuild, reprint.

Starting print settings, untested: PETG, 0.4 mm nozzle, 0.2 mm layers for the
cutter and handle, 0.12 mm for the stamp, 3 walls, 15% infill.

Things I expect to have to tune:

- The fit of the handle in its slot, and of the stamp in the cutter.
- Whether dough fills the small grooves or traps air in them.
- Whether the cookie stays on the parchment when the stamp lifts.
- Whether a hole this small survives the oven.

{% if downloads %}
## Download the files

Built from the drawings every time this site is published. They are 3MF files,
which most slicers open directly. **Untested prints**: start with one shape's
cutter and stamp, plus the handle.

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

## Take one: the press board

This was the first plan. It is kept here because the drawings, the checks and
the reasoning carry over, and because a notebook should show the attempts that
didn't work. (The [Shape Lab]({{ root }}lab/) still draws its molds this way.)

### The idea

Factory cookies like these are not cut out with cutters. Dough is pressed into
shaped pockets and knocked back out, which sets the outline, the thickness and
the pattern on top all at once. That is why every cookie in the box was the
same, and why the edges looked soft rather than sliced.

The home version of that is a **press board**: a flat plate with a shallow
cavity for each cookie. Dutch speculaas and German springerle have been made
this way for centuries, in carved wood. Mine is printed.

<figure>
<img src="{{ root }}img/renders/coupon-wreath.jpg" alt="A red square block with a wreath-shaped pocket in it: sloping sides, a pattern in the floor and a post in the middle." width="1400" height="933">
<figcaption>A one-cookie test mold for the wreath.</figcaption>
</figure>

Notice the cavity is a mirror image. Flip the cookie out and it reads the
right way round.

### How it was meant to work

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

### The shape of a cavity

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

### From a drawing to a mold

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

### What was going to be printed first

Not the big board. A **test coupon** is one cavity in a small plate, about 25 mL
of plastic. The plan:

1. Print the star coupon. Does a plain cookie release? Does it keep its shape in the oven?
2. Print the wreath coupon. Does the pattern release, survive baking and hold sugar? This is the hard one.
3. Change one number at a time and reprint: depth, wall lean, pattern height.
4. Measure the baked cookies against the cavity to learn how much the dough spreads.
5. Only then print a full board.

The board and coupon files can still be built: `uv run mcjingles build --kinds coupon --boards`.

## Food safety

A 3D print is not a certified food-contact item. These are the usual
precautions, not a guarantee.

<div class="note warn" markdown="1">

**Never in the oven, and never with warm dough.** PETG softens at roughly
80 to 85 °C and PLA at 55 to 60 °C. The printed parts only ever touch cold dough, briefly.

</div>

- **Layer lines trap food.** Wash by hand in cool soapy water soon after use, scrub the pattern with a soft brush, and dry fully. No dishwasher.
- **Choose the filament on purpose.** Use one whose maker says it is suitable for food contact. Approvals cover the raw plastic, not the printed part, and pigments vary by brand.
- **A stainless steel nozzle** is commonly recommended over brass for anything that touches food.
- **Plastic wrap between stamp and dough** keeps dough off the plastic entirely, at some cost in detail.

If printed parts turn out to be the wrong material for this, the fallback is
**silicone**: the builder can also make each cookie as a raised "master" on a
plate, to pour food-grade silicone over.

<figure>
<img src="{{ root }}img/renders/master-ornament.jpg" alt="A grey plate with a raised cookie shape standing on it." width="1400" height="1050">
<figcaption>A master for casting silicone. This is the first-draft ornament; the cap is coming off.</figcaption>
</figure>

## Sources

- [QIDI: Is PETG food safe?](https://qidi3d.com/blogs/print-lab/is-petg-food-safe-cookie-cutters) for softening temperatures, layer lines and washing
- [All3DP: How to 3D print cookie cutters](https://all3dp.com/2/how-to-3d-print-cookie-cutters/) for filament choice
- The longer design notes are in [`docs/mold-concept.md`]({{ site.repo }}/blob/main/docs/mold-concept.md)
