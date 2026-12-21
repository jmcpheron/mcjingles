+++
title = "Shapes"
nav = "Shapes"
kicker = "The lineup"
summary = "The five from the box, plus whatever my family comes up with. Every one can be turned around, and flipped between the cookie and the stamp that presses it."
status = "Six shapes. The wreath has been redrawn and the ornament partly; the bell, tree and star are still first drafts."
scripts = ["models"]
wide = true
+++

<div class="shape-grid">
{% for s in shapes %}
<div class="shape-card">
<div class="viewer" data-shape="{{ s.name }}"></div>
<h3>{{ s.title }}<span class="tag">{{ s.category }}</span></h3>
<p>{{ s.notes }}</p>
<p class="facts">{{ s.width_mm }} × {{ s.height_mm }} mm, {{ s.thickness_mm }} mm thick, about {{ s.dough_g | round(0) | int }} g of dough · <a href="{{ site.repo }}/blob/main/{{ s.drawing }}">drawing</a></p>
</div>
{% endfor %}
</div>

The models above are drawn from the same numbers the print files are made
from. The sugar is only sprinkled on at random for now; working out where it
would really land is [a job for later]({{ root }}lab/#coming-a-sugar-simulator).

## Three sets

- **Classic**: the five I remember from the box. These were drawn from memory
  and are being redone now that I have [measured the box photo]({{ root }}cookies/).
- **Family**: our own additions. The reindeer is the first. Red sugar on the nose makes it Rudolph.
- **Whimsical**: the funny, odd and satirical ones. Empty so far, which is where you come in.

## Add one

Anything that would make someone laugh when it comes out of the tin is a good
idea. There are three ways in, easiest first.

1. **Just ask.** [Open a shape suggestion]({{ site.repo }}/issues/new?template=shape-suggestion.yml)
   and describe it. A photo of a napkin sketch is fine.
2. **Draw it in the [Shape Lab]({{ root }}lab/)**, see it in 3D, save the
   picture and attach it to a suggestion.
3. **Draw the real file.** A shape is one SVG drawing with a layer for the
   outline and a layer for the detail. The
   [drawing guide]({{ site.repo }}/blob/main/docs/adding-a-shape.md) has the rules.

## What makes a shape work

- **Chunky beats delicate.** Thin legs, tails and antlers bake faster than the rest and snap off. Aim for nothing narrower than a pencil.
- **One piece.** A cavity makes one cookie.
- **It must read from the outline alone**, like a shadow puppet. Sugar hides fine detail.
- **Ridges are for sugar.** Lines and pockets on top are what make a shape hold more of it.
- **Facing matters.** Letters and anything that points one way are mirrored in the cutter and stamp automatically, so draw them the way you want the cookie to look.
