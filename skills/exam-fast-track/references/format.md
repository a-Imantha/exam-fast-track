# The course file

Plain text in one or more `.md` files in the work folder. They are joined in name order, so name them `00-course.md`, `01-first-part.md`, `02-...`. Files that start with `_` are your notes and are skipped. Write one idea per line: a paragraph is one line.

## Settings, at the top of the first file

```
---
title: The science of sleep
course: 4 lectures, 48 slides
hours: 8
exam: 30 multiple-choice questions and 1 open question, 60 minutes
missing: Lecture 5 was not in the folder
scene: body
idea: The whole course sits on one sleeping student. Learn the places in order.
line: **The eyes** catch the light and set the clock.
line: **The mouth** drinks coffee, which hides the pressure to sleep.
source: L1 = Lecture 1, Two forces
source: L2 = Lecture 2, The night
notice: A study aid, not medical advice.
---
```

| Setting | Meaning |
|---|---|
| `title` | needed. The name of the course |
| `hours` | study hours of the whole guide. All `minutes` plus 10 for the map should add up to it |
| `course` | one line about what it was made from |
| `exam` | what is known about the exam. Repeat the line for more facts. Leave out if nothing is known |
| `missing` | what the notes do not cover. Repeat if needed |
| `scene` | the picture: `road`, `body`, `house`, `wheel`, `none` or `custom` |
| `idea` | one or two sentences that say how the picture holds the course |
| `line` | the story in short, one line per part |
| `source` | what L1, L2, ... stand for |
| `fasttime` | how long the fast track takes, if the page's own guess is off |
| `lang`, `dir` | language code such as `it`, and `rtl` for Arabic or Hebrew |
| `label` | change a word of the page: `label: Must know = Da sapere` |
| `notice` | a line at the end of the page |
| `credit` | `no` takes away the small link to this project |

## Places on the pictures

- **body**: brain, eyes, ear, nose, mouth, teeth, throat, neck, thyroid, shoulder, lungs, heart, liver, stomach, kidneys, pancreas, spine, gut, belly, bladder, womb, hip, arm, elbow, hand, blood, skin, bone, thigh, muscle, leg, knee, foot, toes
- **house**: chimney, attic, roof, bedroom, bathroom, living room, kitchen, hall, door, cellar, garden
- **road** and **wheel**: any word. Add `icon:` with one emoji per part
- **custom**: a `::: scene` block with your own SVG, for a map, a machine or a cell

## A part

```
# The clock
place: eyes
minutes: 60
from: Lecture 1
words: two processes, SCN, light
story: Maya studies at her laptop until 2:00 and cannot fall asleep. Late light tells her clock that it is still day.
asks: The two-process model. How light resets the clock. Why flying east is hard.
```

`story` and `asks` are one line each. `words` are the 3 or 4 words under the title on the picture. `label:` shows another name than the place, such as `label: The mouth`. The last part can be a review: give it `type: review` and it gets no place.

## A section

```
## Light resets it
cue: melanopsin, blue 480 nm, straight to the SCN
short: Light

Text, with **key words** and ==numbers to learn==. [[L1:8]]

- a list item
- another one
```

Sections get their number from the page. `cue` is needed and goes to the memory map. `short` is a shorter title for the map, if the title is long.

Text can hold `**bold**`, `==highlight==`, `*italic*`, `H~2~O`, `x^2^`, `` `code` ``, `[text](https://...)`, lists with `-` or `1.`, tables with `|` and a `|---|---|` line, `###` small headings, and ``` code. `[[L1:8]]` is the slide. Readers see it only after a tap on "Show slide numbers".

## Boxes

```
::: def
**Sleep** is a state of little movement that can be reversed.
:::
```

`def` definition, `trap` easy to mix up, `remember` one line to keep, `example` a case or a calculation. Use two per section at most.

## Diagrams

A diagram stands inside a section, or right under the lines of a part while that part has no sections yet.

Each line is one item: `Title: detail`. Start a line with `! ` for bad, `+ ` for good, `~ ` for caution. Every diagram needs a `caption:`. Write `::: flow fast` to show that diagram on the fast track too, one per part.

```
::: flow
Light reaches the eye: blue works best
> tells the clock
SCN | Pupil: gets smaller
+ Melatonin stops
caption: One signal, two effects.
:::
```
`flow`: one line per level, ` | ` puts boxes side by side, `> ` writes on the arrow.

```
::: steps
Collect: all files
Read: every slide
Choose: what will be asked
caption: Choosing is the step most people skip.
:::
```
`steps`, `pyramid` (top first), `stairs` (lowest first) and `layers` (top first) are plain lists.

```
::: loop
center: All night long
He falls asleep
Throat muscles relax
! Airway closes
A short waking
caption: He does not remember the wakings.
:::
```
`loop`: 3 to 6 steps, in order.

```
::: scale
+ under 5 = Normal
~ 5–14 = Mild: no sleepiness yet
! 30 or more = Severe
caption: Learn the limits 5, 15, 30.
:::
```
`scale`, `split`, `bars` and `timeline` use `value = Title: detail`. `split` needs percentages that make 100. `bars` needs numbers of the same unit.

```
::: versus
Arteries: carry blood away; thick wall; high pressure
Veins: carry blood back; thin wall; valves
caption: Away and back.
:::
```
`versus`: 2 to 4 columns, points split by `;`. Keep the points in the same order.

```
::: balance
center: Blood pressure
up: Raises it: salt; stress; alcohol
down: Lowers it: movement; weight loss
caption: Two sides of one value.
:::
```

```
::: matrix
x: urgent
y: important
Plan it: important, not urgent
+ Do it now: both
Drop it: neither
~ Give it away: urgent only
caption: Two questions make four boxes.
:::
```
`matrix`: top left, top right, bottom left, bottom right.

```
::: hub
center: The cell
Nucleus: holds DNA
Membrane: the border
caption: Parts of one whole.
:::
```

```
::: curve
x: temperature (°C)
y: enzyme activity
ticks: 0; 20; 37 = body; 60
line = 0,5 20,40 37,100 48,45 60,0
zone 30 to 42 = Works best
mark 37,100 = Optimum: body temperature
caption: Rises slowly, falls fast.
:::
```
`curve`: points are `x,y` with spaces between them. Name lines if there are two: `line Supply = ...`.

```
::: svg
<svg viewBox="0 0 300 120">...</svg>
caption: What to notice.
:::
```
`svg`: no scripts and no outside links. Text at least 15 units high in a 300 wide viewBox.

## Cards, for the fast track

```
::: card must
Where is the master clock, and how is it reset?
- In the **SCN**, in the hypothalamus.
- **Light** resets it, through melanopsin cells.
! Evening light makes it later, not earlier.
:::
```

`must` or `likely`. The first line is the question. A `! ` line is the warning in red. A card belongs to the part it stands in.

## Questions

```
::: check
Q: What resets the SCN every morning?
A: Light.
:::

::: mcq 1
Light late in the evening moves the body clock
- earlier
* later
- not at all
why: Evening light tells the SCN that the day is longer.
:::

::: open 1
Explain why a student with a bright screen sleeps badly.
- Start with the two-process model.
- Evening light makes the clock later.
- Say what she can change.
:::
```

`check` closes a part, with 3 to 5 pairs. `mcq` and `open` go to the end of the last file. The number is the part the question belongs to, so that the page can say which parts to study again. `*` marks the one right option. The page mixes the order.

## What the checker says

- **ERROR** stops the build and names the file and line.
- **CHECK** does not stop it, but points at something that makes notes weaker: too many words, a number on a card that the guide does not have, a part without a diagram, sections without a slide number, test questions whose right answer is the longest.

How big the notes should be depends on the hours. The table is in step 4 of SKILL.md.
