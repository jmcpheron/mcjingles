+++
title = "The recipe"
nav = "The recipe"
kicker = "Dough"
summary = "There is no family recipe for a factory cookie. So I am assembling one from other people's attempts, the label on the box, and what a pressed cookie needs."
status = "Two test doughs chosen. Neither has been baked yet."
+++

## What I'm aiming for

A small, thin, crisp cookie that tastes of anise, holds a pressed pattern, and
does not spread. I always thought of them as shortbread. The label suggests
that is not quite right.

## What the label says

Today's Santa's Favorites, as listed by retailers, start with: enriched flour,
sugar, palm oil, high fructose corn syrup, salt, baking soda, ammonium
bicarbonate, nutmeg, then the sugar topping, colours, soy lecithin and anise
oil. Three things stand out.

- **No butter and no egg.** The fat is palm oil.
- **Nutmeg.** I would never have guessed, but it is there next to the anise.
- **Two leaveners**, baking soda and ammonium bicarbonate. The second is
  "baker's ammonia", the old-fashioned leavener that makes thin cookies crisp
  and light. Springerle bakers still use it.

The nutrition panel gives 6 g of fat in a 32 g serving. So the cookie is about
**19% fat**. That number is the useful one, because it can be compared with
recipes.

<div class="note" markdown="1">

**I have not read the box myself.** The ingredient list comes from a
retailer's page as reported by a search, and the nutrition figures from
grocery and calorie-tracking listings. If you have a box, check it.

</div>

## What other people bake

Five recipes, reduced to proportions. Each number is that ingredient's weight
as a percentage of the flour, which is how bakers compare doughs. The last
column is my rough estimate of how much of the baked cookie is fat.

<div class="table-wrap" markdown="1">

| Recipe | Butter | Sugar | Egg | Leavening | Fat in the cookie |
| --- | --- | --- | --- | --- | --- |
| [Shugary Sweets: Homemade Jingles][shugary], the well-known copycat | 108 | 40 | none | none | about 38% |
| [King Arthur: Good Molding Shortbread][molding], made for cookie molds | 94 | 32 | none | none | about 36% |
| [King Arthur: Shortbread][kashort] | 95 | 47 | none | none | about 34% |
| [King Arthur: Springerle Shortbread][springerle], rolled and pressed | 63 | 32 | 14 | none | about 28% |
| [My Baking Addiction: No-Spread Sugar Cookies][nospread], for cut-outs | 54 | 59 | 24 | none | about 22% |
| **The label** | | | none | soda and ammonia | **about 19%** |

</div>

The cookie on the label is leaner than every shortbread here, and closest to
a plain cut-out sugar cookie. That matches what people say in the comments on
the copycat recipe: lovely, but the real ones were a bit crisper.

It also explains my memory. A lean, crisp, pressed cookie with coarse sugar on
top eats a lot like shortbread, without being one.

Worth noticing: every one of these home recipes leaves the leavening out, and
two say why. Anything that makes the dough puff blurs a pressed pattern.

## What a pressed cookie needs

- **Little or no leavening**, for the reason above.
- **Cold dough and a cold tray.** Warm fat spreads before the edges set.
- **A firm dough, not a sticky one**, so it lets go of the mold. More fat helps release; egg and extra moisture make it stickier.
- **Don't beat in air.** King Arthur's molding recipe warns that overmixing makes the cookies puff and lose the shape.
- **Plain flour, not a softened one.** Bakers who use molds advise against cornstarch or rice flour, which make the cookie too tender to keep its shape.

## Two doughs to test

Rather than invent a recipe, I am starting from two published ones, each
halved, with the anise and nutmeg added. One is rich, one is lean. The mold
and the oven will pick the winner, and the loser's good ideas get folded in.

<div class="note warn" markdown="1">

**Untested.** These are starting points. Oven times are guesses for a cookie
about 5 to 6 mm thick, which is thinner than either source recipe assumes.

</div>

### Dough A: the copycat shortbread

Half of [Shugary Sweets' Homemade Jingles][shugary]. Rich and tender.

- 113 g (½ cup) unsalted butter, soft
- 43 g (6 tablespoons) powdered sugar
- 105 g (¾ cup plus 2 tablespoons) plain flour
- ⅛ teaspoon salt
- ⅛ teaspoon ground nutmeg
- ¾ teaspoon anise extract

Beat the butter and sugar just until smooth, then mix in the rest until it
comes together. Start at 325 °F (165 °C) and look at 15 minutes: the edges
should be pale gold.

### Dough B: the lean, crisp one

Half of [My Baking Addiction's No-Spread Sugar Cookies][nospread], with anise
in place of the vanilla. Close to the label's fat level.

- 113 g (½ cup) unsalted butter, soft
- 124 g (⅔ cup less 2 teaspoons) granulated sugar
- 1 large egg
- 210 g (1¾ cups) plain flour
- a pinch of salt
- ⅛ teaspoon ground nutmeg
- ¾ teaspoon anise extract

Cream the butter and sugar, beat in the egg and anise, then mix in the dry
ingredients. Start at 375 °F (190 °C) and look at 9 minutes: the edges should
have barely coloured.

### For both

- **Topping:** coarse red and green sanding sugar, pressed lightly onto the
  cookie after it comes out of the mold and before it bakes.
- **Anise:** start at ¾ teaspoon of extract. Several people who made the
  copycat found the full recipe's 1½ teaspoons too mild, and one doubled it.
  Anise *oil* is far stronger than extract (King Arthur suggests ⅛ to ¼
  teaspoon for a batch three times this size), so do not swap them one for one.
- **Shaping:** see [how the mold is used]({{ root }}mold/#how-you-use-it).

### Later experiments

- Dough B without the egg, bound with a spoonful of milk or corn syrup instead, to get closer to the label.
- A pinch of baker's ammonia in Dough B, for the crispness.
- Part of the butter swapped for shortening, since the real thing uses palm oil.

## How much dough

Worked out from the print files, assuming dough weighs {{ params.dough_g_per_ml }} g per mL.

<div class="table-wrap" markdown="1">

| Shape | Dough per cookie |
| --- | --- |
{% for s in shapes | sort(attribute="dough_g") %}
| {{ s.title }} | about {{ s.dough_g | round(0) | int }} g |
{% endfor %}

</div>

These are for the current {{ params.depth_mm | round(0) | int }} mm deep mold and will drop by about a third when it
goes down to 5.5 mm. Either test dough makes far more than a first trial needs.

## Bake log

One row per test. Change one thing at a time.

<div class="table-wrap" markdown="1">

| Date | Dough | Mold (shape, depth) | Chill | Oven, time | Released cleanly? | Spread | Pattern held? | Taste and crunch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | | *nothing baked yet* |

</div>

## Sources

- [Shugary Sweets: Homemade Jingles Cookies][shugary]. I could not open the page itself, so the quantities are as quoted in search results.
- [King Arthur Baking: Springerle Shortbread][springerle]
- [King Arthur Baking: Shortbread][kashort]
- [Good Molding Shortbread][molding], a King Arthur recipe as reprinted in the Peninsula Clarion
- [My Baking Addiction: No-Spread Sugar Cookies][nospread]
- [Food52 hotline: stoneware cookie molds](https://food52.com/hotline/30205-hartstone-and-other-stoneware-cookie-molds), for the advice on flour
- Label details from the [Walmart](https://www.walmart.com/ip/Salerno-Santa-s-Favorites-Holiday-Original-Recipe-Anise-Cookies-10-Oz/45794314) and [Kroger](https://www.kroger.com/p/salerno-santa-s-favorites-holiday-original-recipe-anise-cookies/0001470009500) listings and [Eat This Much](https://www.eatthismuch.com/calories/santas-favorites-anise-flavored-cookies-anise-506292)

Cup-to-gram conversions use King Arthur's weights: 120 g for a cup of flour,
113 g for a cup of powdered sugar, 198 g for a cup of granulated sugar.

[shugary]: https://www.shugarysweets.com/homemade-jingles-cookies/
[molding]: https://peninsulaclarion.com/life/good-molding-shortbread
[kashort]: https://www.kingarthurbaking.com/recipes/shortbread-recipe
[springerle]: https://www.kingarthurbaking.com/recipes/springerle-shortbread-recipe
[nospread]: https://www.mybakingaddiction.com/no-spread-sugar-cookies/
