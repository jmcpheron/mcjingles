+++
title = "Built with AI"
nav = "Built with AI"
kicker = "How it's made"
summary = "I am building this with an AI coding assistant, mostly by talking to it. Each part of the project turned out to be a different kind of problem, so here is what was asked, what came back, and what went wrong."
status = "Six jobs so far. The sugar simulator is next."
+++

## How I'm working

I describe what I want in plain language, usually by voice, to
[Claude Code](https://claude.com/claude-code). It proposes a plan, I correct
it, and it writes the code, runs it, and checks its own work. I am the one who
remembers the cookies. It is the one who knows how to fit a star to three
points.

Two rules have kept this honest:

- **Anything that can be checked by a program, is.** The mold builder has
  tests that every model is a sealed solid, fits the printer, and has the
  depth it claims.
- **Anything that can't be checked yet says so.** Every page here says which
  parts are guesses.

What follows is a log of the jobs, because they were more different from each
other than I expected.

## 1. Finding out what the cookies were

**The ask.** "Santa's Favorite, I think they're called?" and a description
from memory.

**What happened.** It searched, found the Jingles and Santa's Favorites
history, and drew a first set of shapes.

**What went wrong.** The first lineup was a confident guess and it was wrong:
decorated bells, stars and trees, with the wreath filed under "our own
additions". It took my memory and a photo of the box to fix it.

**Lesson.** Research gets you the public record. It does not get you what was
in my grandma's box.

## 2. Turning a drawing into a printable mold

**The ask.** A 3D-printable mold, generated from simple drawings, so that
family can add shapes without learning CAD.

**What happened.** The first attempt used a proper CAD library: extrude the
outline, lean the walls, round the edges. It failed on real shapes. Lean the
walls of a thin antler inward and they meet before reaching full height, and
the CAD operation simply collapses.

The second attempt threw CAD out and described the cookie as a height map: a
grid of numbers. A height map cannot overhang and cannot collapse, and any
drawing works. There is more on [the mold page]({{ root }}mold/#from-a-drawing-to-a-mold).

**What went wrong.** Besides the CAD dead end: the first tool used to thin out
the triangle count produced models with tiny holes in them, which a slicer
would reject. A test caught it, and a different library fixed it.

**Lesson.** The clever tool was the wrong one. The answer was a simpler way of
describing the problem.

## 3. Ridges that hold sugar

**The ask.** The wreath should have a pattern that catches the sugar, like the
original.

**What happened.** Drawings got a second layer for detail. Lines become ridges
(or grooves) with sloped sides, kept a little way back from the cookie's edge.
The builder warns when a detail is too thin to print or gets trimmed away.

**What went wrong.** Those warnings fired on its own first drawings: the
tree's garlands and the reindeer's antlers were too fine and had to be redrawn
fatter.

**Lesson.** Build the checker before the content. It will catch you first.

**Second go.** After the photo was measured I asked for the wreath again, in
one spoken sentence: a ridge round the outside, a ridge round a tiny hole,
scattered hash marks between. It laid out six versions of the scatter, showed
them side by side, and picked the one whose marks were spread most evenly. The
ridges are grooves in the mold, so they stand up on the cookie and fence the
sugar in.

**Third go.** It had also given the wreath the fine crimped edge from the
photo, which I hadn't asked for. I said no: six to eight big petals. That was
one more sentence and one more round of side-by-side pictures.

## 4. Reading shapes off a tilted photo

**The ask.** "These are at an angle, so do whatever you can to figure out the
geometries."

**What happened.** This is the whole [detective story]({{ root }}cookies/). Round
cookies became rulers, the star checked itself, and the nutrition label turned
proportions into millimetres.

**What went wrong.** Automatic outlining was not going to be reliable, because the cookies are the
same gold as the banner behind them, so the key points were picked by eye from
enlarged crops. The plate turned out to be painted at a different angle from
the cookies and had to be thrown out as a reference. The tree came out
sideways the first time.

**Lesson.** The useful output was not the pictures. It was the list of what
could and could not be known, with a confidence against each.

## 5. A recipe from other people's recipes

**The ask.** Compile a recipe from other sites and standard sugar cookie
recipes, in whatever form suits the mold.

**What happened.** It reduced five published recipes to bakers' percentages
and set them beside the nutrition label. The label won the argument: the real
cookie is much leaner than shortbread. See [the recipe page]({{ root }}recipe/).

**What went wrong.** Two of the sites it wanted, including the main copycat
recipe, refused to load for it. Those numbers come second-hand from search
results, and the page says so.

**Lesson.** It did not invent a recipe, which I think was right. It picked two
real ones to test.

## 6. This website

**The ask.** A friendly, public site: the story, the mold, the recipe, a way
for family to design shapes and see them in 3D.

**What happened.** The site is built by the same program that builds the
molds, so the 3D models on the [shapes page]({{ root }}shapes/) come from the
exact numbers the print files do. The [Shape Lab]({{ root }}lab/) redoes the
height-map trick in the browser as you draw.

**What to check.** Whether my family can actually use the lab on a phone.

## 7. Changing the plan

**The ask.** The press mold wasn't working. I described a different tool out
loud instead: a cookie cutter for the outline, a stamp that presses the
pattern, printed face up, with a notch on the back for a handle to slide into.

**What happened.** It kept the drawings and threw away the mold. The same
height map that used to become a cavity now becomes the face of a stamp, and
the outline becomes a cutter wall. It added two things I hadn't asked for: the
stamp's back plate lands on the cutter's rim, so every cookie is the same
thickness, and one handle fits every stamp.

**What went wrong.** The first stamp had spikes round its edge. Tidying up the
outline had left slivers that the code took for holes, and it dutifully grew a
post in each one. It only showed in the rendered picture.

**Then a correction.** The ridge round the wreath sat a couple of millimetres
in from the edge, a leftover from the press mold, where the sloped wall needed
that room. I asked for it right at the edge: the stamp just steps down at its
rim, and the cutter wall becomes the ridge's outer face. The ornament got the
same ridge and a band with a curve in it.

**Lesson.** Because every shape is a drawing and not a 3D model, changing the
whole approach meant changing the builder once, not redrawing six cookies.

## Next

- **A sugar simulator.** Drop virtual sugar on a design and see where it
  stays. This is a physics problem, a different kind again.
- **Print the cutter and stamp**, and find out what the fits should really be.
- **Redraw the rest of the classic five** to the measured proportions.
- **Print a coupon, bake a cookie**, and find out how wrong all of this is.

Everything, including the false starts, is in
[the repository]({{ site.repo }}).
