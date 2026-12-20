+++
title = "Shape Lab"
nav = "Shape Lab"
kicker = "Try it"
summary = "Draw a cookie with your finger or mouse and see it in 3D, as a cookie and as the mold that would press it."
status = "A first version. It shows you the shape; the real print files still come from the builder."
scripts = ["lab"]
wide = true
+++

<div class="lab">
<div class="lab-panel">
<h2>1. Draw</h2>
<div class="pad-wrap"><canvas id="lab-pad" aria-label="Drawing pad. Each square of the grid is 10 millimetres."></canvas></div>
<div class="tools">
<div class="seg" role="group" aria-label="Drawing tool">
<button type="button" data-tool="dough" aria-pressed="true"><span class="swatch" style="background:#e9cd8c"></span>Dough</button>
<button type="button" data-tool="ridge" aria-pressed="false"><span class="swatch" style="background:#b5282c"></span>Ridge</button>
<button type="button" data-tool="erase" aria-pressed="false">Eraser</button>
</div>
<button type="button" class="btn" id="lab-undo">Undo</button>
<button type="button" class="btn" id="lab-clear">Clear</button>
</div>
<div class="sliders">
<label for="lab-brush">Brush</label><input type="range" id="lab-brush" min="1" max="16" step="0.5" value="9"><output id="lab-brush-out">9.0 mm</output>
</div>
<div class="tools">
<label for="lab-start">Start from</label>
<select id="lab-start">
<option value="">choose…</option>
<option value="circle">A plain round cookie</option>
<option value="blank">Nothing</option>
</select>
</div>
</div>
<div class="lab-panel">
<h2>2. Look</h2>
<div class="viewer" id="lab-view"></div>
<div class="sliders">
<label for="lab-depth">Thickness</label><input type="range" id="lab-depth" min="3" max="10" step="0.5" value="8"><output id="lab-depth-out"></output>
<label for="lab-relief">Ridge height</label><input type="range" id="lab-relief" min="0" max="2" step="0.1" value="1.2"><output id="lab-relief-out"></output>
<label for="lab-style">Ridges are</label><select id="lab-style"><option value="raised">raised</option><option value="pressed">pressed in</option></select><span></span>
</div>
<div class="readout" id="lab-readout" aria-live="polite"><p>Loading…</p></div>
<div class="tools">
<button type="button" class="btn primary" id="lab-save">Save my drawing</button>
<a class="btn" href="{{ site.repo }}/issues/new?template=shape-suggestion.yml">Send it in</a>
</div>
</div>
</div>

## How to use it

- **Dough** paints the cookie itself. Scribble a fat shape; it does not need to be neat.
- **Ridge** draws raised lines on top. These are what catch the sugar.
- **Eraser** removes both.
- Each square on the pad is 10 mm. The cookies from the box were about 45 mm across.
- Flip the 3D view between **Cookie** and **Mold** with the buttons in its corner.

When you like it, **Save my drawing** and attach the picture to a
[shape suggestion]({{ site.repo }}/issues/new?template=shape-suggestion.yml).
I will turn it into a real mold file. Your drawing stays in your own browser
until you send it.

## What it is doing

The lab measures how far every point of your drawing is from the edge, and
turns that distance into a wall that leans, rounds over and then goes flat.
Ridges are added on top wherever the cookie has reached full height. That is
why a thin scribble comes out as a low hump rather than a tall fin: there is
not enough width for the walls to finish climbing.

It is a rougher copy of what [the real builder]({{ root }}mold/#from-a-drawing-to-a-mold)
does, so treat the picture as a preview.

## Coming: a sugar simulator

The whole reason the wreath was the best cookie is that its pattern held more
sugar. So the next experiment here is to drop virtual sanding sugar onto a
design and watch where it ends up: what stays on the flat top, what rolls into
the pockets between ridges, and what slides off the edge. Then you could tune
a design to catch more, or less.

Not built yet. For now the sugar in the 3D views is scattered evenly at random,
which is exactly what real sugar does not do.
