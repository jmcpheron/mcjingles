+++
title = "The cookies I remember"
nav = "The cookies"
kicker = "Detective work"
summary = "What were Jingles, exactly? I have a memory, one photo of a box, and no cookie to measure. So I un-tilted the photo."
status = "Shapes measured from the box photo. The wreath has been redrawn and the ornament partly; the other three have not yet."
wide = false
+++

## What they were

Jingles were small anise-flavored cookies sold at Christmas, pressed into
holiday shapes and sprinkled with coarse red and green sugar. Mine came by mail
from my grandma in Chicago, which fits: Salerno, a Chicago cookie maker, sold
an anise Jingles.

The name has a tangled history. Food writer Carolyn Wyman went looking for the
same cookies and [wrote it up for New England Today][wyman]. As she tells it,
the Jingles of her childhood were made by Burry (and before that sold as
Educator Noel cookies); Keebler picked up the Jingles name in the 1990s, during
a short spell owning Salerno, and put it on a plain sugar cookie with no anise;
and Salerno's anise cookie carried on as **Santa's Favorites**, which still
turns up in some stores around the holidays.

So the cookie I'm chasing is the anise one, whatever the box said that year.

## What I remember

Five shapes:

- an **ornament**, with a wide strip across the middle
- a **wreath**, with a detailed pattern that held far more of the sugar than the others
- a **bell**, a **tree** and a **star**, all plainer

That is the whole specification. No measurements, no cookie in a drawer.

## The only picture

The best picture I could find is the front of a Jingles box from the Keebler
years, with a plate of all five shapes.

<figure>
<img src="{{ root }}img/box/pile.jpg" alt="Five sugar-topped cookies piled on a plate: a wreath, a star, a round ornament, a bell and a tree, photographed from a low angle." width="1100" height="506">
<figcaption>Cut out of a photo of the box. Left to right at the back: star, bell. At the front: wreath, ornament, tree.</figcaption>
</figure>

It matches my memory, which was a relief. But it is a terrible drawing to build
a mold from. The cookies are photographed from a low angle, so every shape is
squashed; they overlap; and the ones at the back are propped up to face the
camera. A circle in this picture is not a circle.

## Un-tilting a cookie

A flat circle seen from an angle looks like an ellipse. It keeps its full
width, and its height shrinks by an amount that depends only on how low the
camera is. Measure the ellipse, and you know the angle. Stretch the picture
back by the same amount, and you are looking straight down.

<figure>
<svg viewBox="0 0 720 230" role="img" aria-label="Diagram: an ellipse as the camera sees it, stretched vertically back into a circle." style="width:100%;height:auto;background:#fffdf8;border:1px solid #e7dcc6;border-radius:.7rem">
  <g font-family="system-ui, sans-serif" font-size="15" fill="#2b2521">
    <ellipse cx="170" cy="120" rx="120" ry="66" fill="#edd69c" stroke="#c9a35c" stroke-width="2"/>
    <line x1="50" y1="120" x2="290" y2="120" stroke="#1e5a43" stroke-width="2"/>
    <line x1="170" y1="54" x2="170" y2="186" stroke="#b5282c" stroke-width="2"/>
    <text x="200" y="112" fill="#1e5a43">full width</text>
    <text x="178" y="172" fill="#b5282c">0.55 of it</text>
    <text x="170" y="218" text-anchor="middle">what the camera sees</text>
    <path d="M318 120 H400" stroke="#2b2521" stroke-width="2" fill="none"/>
    <path d="M400 120 l-12 -7 v14 z"/>
    <text x="359" y="104" text-anchor="middle">stretch</text>
    <text x="359" y="146" text-anchor="middle">× 1.8</text>
    <circle cx="550" cy="108" r="96" fill="#edd69c" stroke="#c9a35c" stroke-width="2"/>
    <line x1="454" y1="108" x2="646" y2="108" stroke="#1e5a43" stroke-width="2"/>
    <line x1="550" y1="12" x2="550" y2="204" stroke="#b5282c" stroke-width="2"/>
    <text x="550" y="224" text-anchor="middle">looking straight down</text>
  </g>
</svg>
<figcaption>The ornament and the wreath measure about 0.55 as tall as they are wide, which puts the camera roughly 33 degrees above the table.</figcaption>
</figure>

That needs something in the picture known to be round. Three things I tried:

- **The plate.** It should be the perfect reference, but its ellipse says the
  camera was at 19 degrees and the cookies say 33. The plate looks painted in
  afterwards, so it is no use.
- **The ornament and the wreath.** Both are plainly round cookies, and they
  agree with each other. These became the yardstick: everything else is
  measured in "disc widths".
- **The star.** A five-point star has its own built-in ruler. If it is a
  regular star, three of its tips are enough to work out exactly how it is
  tilted, and the notches between the arms then check the answer. They landed
  within about a tenth of where a regular star puts them. The star turned out
  to be propped up much more steeply than the cookies in front of it.

The bell and the tree have nothing to pin them down, and half of each is
hidden. They get the same stretch as the wreath, which assumes they lie just
as flat. Treat those two as sketches.

## What came out

On the left of each pair, the cookie from the box, un-tilted. On the right, my
first-draft drawing, made from memory before any of this. The dashed lines are
the geometry that was fitted, not part of the cookie.

<div class="pairs">

<div class="pair">
<div class="two">
<div><img src="{{ root }}img/box/untilted-ornament.jpg" alt="The ornament cookie seen from above: a plain round disc with two long grooves and two short dashes between them."><span>From the box</span></div>
<div><img src="{{ root }}img/first-drafts/ornament.png" alt="My first drawing of the ornament, with a cap on top and a raised strip."><span>My first draft</span></div>
</div>
<h3>Ornament</h3>
<ul>
<li>A plain round disc. No cap, no hanger.</li>
<li>Two long lines about 0.37 of the width apart, with two short dashes between them. That is the "strip" I remembered.</li>
<li>The lines look cut in rather than raised, but I can't be sure.</li>
</ul>
<p class="confidence">Confidence: high.</p>
<div class="redo">
<img src="{{ root }}img/previews/ornament.png" alt="The ornament, partly redrawn: a ridge right round the edge, and a band across the middle that sags in a gentle curve and meets the ridge at both ends.">
<p><strong>Partly redrawn.</strong> A ridge right round the edge, and the band now curves the way a stripe round a ball does. The cap is still there, so this one follows my memory more than the photo.</p>
</div>
</div>

<div class="pair">
<div class="two">
<div><img src="{{ root }}img/box/untilted-wreath.jpg" alt="The wreath cookie seen from above: round with a finely crimped edge, a small centre hole and a net of ridges."><span>From the box</span></div>
<div><img src="{{ root }}img/first-drafts/wreath.png" alt="My first drawing of the wreath, with twelve large scallops and a big hole."><span>My first draft</span></div>
</div>
<h3>Wreath</h3>
<ul>
<li>Round, with a fine crimped edge: roughly 40 to 50 small flutes that run right down the side, like a tart crust.</li>
<li>A small hole sitting in a dimple, about a sixth of the width in all. My first draft's was twice too big.</li>
<li>The face is a criss-cross net of ridges with little diamond pockets. That is what held the sugar.</li>
</ul>
<p class="confidence">Confidence: high for the outline, low for the exact pattern.</p>
<div class="redo">
<img src="{{ root }}img/previews/wreath.png" alt="The redrawn wreath: eight big rounded petals, a ridge right round their edge, a ridge round a tiny centre hole, and short scattered marks between the two.">
<p><strong>Redrawn.</strong> Eight big petals and a tiny hole. A ridge right at the edge and another round the hole fence the sugar in, with scattered marks between them for greenery. Here I went with what I remember over the photo: big petals rather than a fine crimp, and marks rather than a net of ridges.</p>
</div>
</div>

<div class="pair">
<div class="two">
<div><img src="{{ root }}img/box/untilted-star.jpg" alt="The star cookie seen from above, with three fat rounded arms visible and a dashed star outline fitted over it."><span>From the box</span></div>
<div><img src="{{ root }}img/previews/star.png" alt="My first drawing of the star, with sharper points."><span>My first draft</span></div>
</div>
<h3>Star</h3>
<ul>
<li>Five fat arms with fully rounded tips.</li>
<li>The notches sit at about 0.7 of the way out to the tips. A classic sharp star is 0.38, and my draft is 0.53: too pointy.</li>
<li>Plain face.</li>
</ul>
<p class="confidence">Confidence: medium. Two arms are hidden.</p>
</div>

<div class="pair">
<div class="two">
<div><img src="{{ root }}img/box/untilted-bell.jpg" alt="The bell cookie seen from above: a rounded crown and gently flaring sides, with its mouth hidden under other cookies."><span>From the box</span></div>
<div><img src="{{ root }}img/previews/bell.png" alt="My first drawing of the bell, squat with a knob and clapper."><span>My first draft</span></div>
</div>
<h3>Bell</h3>
<ul>
<li>A rounded crown about 0.6 of a disc wide, sides that flare gently, and a rounded lip about 0.85 wide.</li>
<li>Taller than I drew it: 1.1 to 1.25 disc widths.</li>
<li>No raised outline on the face, which settles something I wasn't sure about. The mouth and clapper are hidden.</li>
</ul>
<p class="confidence">Confidence: low. Half of it is under the tree.</p>
</div>

<div class="pair">
<div class="two">
<div><img src="{{ root }}img/box/untilted-tree.jpg" alt="The tree cookie seen from above: a blunt rounded top and four rounded tiers down one side."><span>From the box</span></div>
<div><img src="{{ root }}img/previews/tree.png" alt="My first drawing of the tree, with three pointed tiers and a trunk."><span>My first draft</span></div>
</div>
<h3>Tree</h3>
<ul>
<li>A blunt rounded top and four rounded tiers a side. Mine has three pointed ones.</li>
<li>The tiers widen from about 0.5 to 0.8 of a disc width.</li>
<li>About 1.1 to 1.2 disc widths tall. The bottom, and any trunk, is hidden.</li>
</ul>
<p class="confidence">Confidence: low.</p>
</div>

</div>

Two things hold for all five. The cookies are **thin**: the side wall that
shows on the tree and the wreath works out at about an eighth of the width.
And nothing is sharp. The edges are soft and rounded, and the sides are close
to vertical.

## How big, in millimetres

A photo gives proportions, not sizes. The size comes from somewhere else: the
nutrition label. Today's Santa's Favorites list a serving as 7 cookies
weighing 32 grams, so each cookie weighs about **4.6 g**.

A disc an eighth as thick as it is wide, weighing 4.6 g, at the density of a
typical crisp cookie, comes out at:

<div class="table-wrap" markdown="1">

| If the cookie's density is | Round cookies are | And this thick |
| --- | --- | --- |
| 0.50 g per mL (light) | 47 mm across | 5.9 mm |
| 0.57 g per mL | 45 mm across | 5.6 mm |
| 0.65 g per mL (dense) | 43 mm across | 5.4 mm |

</div>

So: **about 45 mm across and 5.5 mm thick**, with the tree and bell a little
over 50 mm long. My first guess for the mold was 42 mm across, which was close,
and 8 mm deep, which was much too deep.

## What I can't tell from this

- Whether the ornament's lines are grooves or ridges.
- The wreath's pattern, line for line. The picture is too coarse.
- The hidden halves of the bell and the tree. Their lengths could be off by 15 to 20 percent.
- Whether today's Santa's Favorites are the same size as the cookies I ate. The size estimate assumes they are, and the density is my assumption too.

If you have a box, or a photo of these cookies lying flat next to a ruler, I
would love to see it. [Open an issue]({{ site.repo }}/issues) and tell me.

## What happens next

The five classic drawings get redone to these proportions, and the mold gets
shallower. The first drafts stay on this page as the "before".

The wreath is done first, and the ornament has its ridge and curved band. The bell, tree and star are still to come.

## Try it yourself

The un-tilting is one short script,
[`investigation/untilt.py`]({{ site.repo }}/blob/main/investigation/untilt.py).
The photo is not in the repository, because the box art is not mine to share
whole; the pictures above are cropped to the cookies, to study their shapes.

## Sources

- Carolyn Wyman, [Searching for Jingles Cookies][wyman], New England Today
- [Kroger's listing for Salerno Santa's Favorites](https://www.kroger.com/p/salerno-santa-s-favorites-holiday-original-recipe-anise-cookies/0001470009500), for the serving size

[wyman]: https://newengland.com/food/desserts/jingles-anise-holiday-cookies
