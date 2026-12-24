# !Purlin

!Purlin provides 88 standard engineering calculations for beams, columns, cables, trusses, soil, water, surveying, concrete, steel and timber, and for costs and loans. You type your numbers and it shows the answer, a drawing, and an explanation that uses those numbers. It works without a network.

**It is for learning and checking only.** The answers omit much that a real design must have, such as safety factors, unusual loads and what the law requires. A real design needs a qualified engineer and the current code.

## The first five minutes

1. Open `Apps.Tools` and double-click !Purlin. Its window opens showing the first calculation in the list.
2. Type `sag` in Find. The list now shows the calculations about things that sag.
3. Click on **Beam with an even load**. The form contains example numbers, and the results are below.
4. Change the span from 5 to 10. The moment becomes four times as large, and the sag sixteen times.
5. Scroll down the explanation. It shows why, with your numbers in every step.

![A calculation, with its form, its drawing, its results and the start of its explanation](../pictures/purlin-01.jpg)

## Common tasks

### Finding a calculation

The list has every calculation under the heading of its category. Click on a heading, such as **Water (9)**, to see that category alone, or choose it from Category. **All categories** restores the whole list.

If you know what you are looking for, type one or more words in Find. Each word must begin a word in the calculation's name, its category, the sentence that describes it, or a list of other words for the same thing. For example, `retaining wall`, `manning` and `rebar` all find what you would expect. The calculations with your words in their names come first. Press Return to open the first one.

### Typing your numbers

Use a point for decimals, and no commas: `4.5`, `12000`, `1.2E6`. When a number cannot be used, a few words beside the field explain why, and no answer is shown until you correct it.

**Example values** restores the example. Each calculation keeps the numbers you gave it until you quit.

### Working in feet and pounds

Choose **US customary** from Units. Your numbers are converted, and so are the results. The steps in the explanation stay in SI units, with your numbers converted for them.

### Reading the explanation

Each explanation has four parts:

- **What it is for**
- **Where the formula comes from**, from the principle, with every letter explained
- **With your numbers**, one step at a time
- **What it assumes**, and where it stops being true

Read the last part before you use an answer. Blue words lead to another calculation, for example from a beam's moment to the stress in its section.

### Looking up a strength or a load

!Purlin contains no tables from design codes or manufacturers. When a calculation needs such a value, it asks you for it, and the explanation states who can supply it: the mill certificate, the timber's grade, the current loading code.

### Keeping a calculation

Press Menu over the window and go to **Save sheet**. The file contains your numbers, the results and the working. It is a Markdown file, so [!Draft](draft.md) can open and print it.

### Adding one of your own

A calculation is a single text file, and nothing needs to be compiled. Open the application's directory (hold Shift and double-click !Purlin) and read `Adding`. It contains a complete example that you can copy.

Put your file in `Purlin.Calcs` in your Choices, and start !Purlin again.

A formula in a file can do arithmetic and nothing else, so a calculation from somebody else cannot harm your files. Its answers may still be wrong, however, so check them.

## The calculations

| Category | Calculations |
|---|---|
| Beams | Beam with an even load; Beam with one load; Cantilever; Stress in a rectangular beam; Beam over three supports; Beam built in at both ends; Two wheels on a bridge; Beam with a triangular load; Wooden beam with steel plates; Beam that runs on past its support; Beam on soft ground all along |
| Columns | Buckling of a slender column; Load collected by a column; Column pushed and bent at once; Base plate under a column; Column loaded off both centre lines; Short concrete column with its steel; Post held at its foot only |
| Cables and frames | Hanging cable; Cable with one heavy load; Simple roof truss; Arch with three hinges; Portal frame pushed sideways; Guy ropes of a mast |
| Soil and foundations | Pressure under a base; Push of soil on a wall; Pressure deep in the ground; Will a long slope slide?; Settlement of clay; Will a retaining wall stand?; Pressure below a loaded area; How fast clay settles; Water rising through sand; Load shared by a group of piles; What is in a soil sample; Sheet pile wall held by the ground; Will a trench in clay stay open?; Wall with water behind it |
| Water | Flow in an open channel; Water against a gate; Rain running off land; Drain that runs part full; Flow over a weir; Jump in a fast stream; Well in sand; Power from a falling stream; Flow through a culvert under a road |
| Pipes and tanks | Friction in a full pipe; Power to pump water; Pipe that narrows and rises; Time to empty a tank; Two pipes side by side; Knock in a pipe when a valve shuts; Three tanks joined by pipes |
| Surveying and earthworks | Setting out a road curve; Distance and bearing; Height from an angle; Volume of a cutting; Road over a hill or through a dip; Area of a plot from its sides; Four sides that should close; Earth from a cutting to a bank; Water in a reservoir, from contours; Height carried by levelling |
| Concrete | Quantities for a concrete mix; Reinforced concrete beam; Area and weight of steel bars; Steel that a concrete beam needs; T-shaped concrete beam; Prestressed concrete beam; Floor slab held on four sides |
| Steel | Flat steel tie; Movement with temperature; Bolts in shear; Stiffness of an I-shaped section; Weld with its load to one side; Twist of a shaft or tube; Pipe or tank under pressure; When a steel beam gives way for good; Spring wound from a wire |
| Timber | Timber floor joist; Timber on its support; Purlin on a sloping roof; Timber post; Beam of boards nailed together |
| Money | Cheaper to buy, or cheaper to run?; Repaying a loan; When does a saving pay for itself? |

Each calculation was tested against answers obtained by a second method.

### Which one do I need?

| Your question | Calculations to use, in order |
|---|---|
| Is this steel beam strong and stiff enough? | Stiffness of an I-shaped section, then Beam with an even load |
| How do I design a small retaining wall? | Push of soil on a wall, then Will a retaining wall stand?, then Steel that a concrete beam needs |
| What will heavy rain do to my wall? | Push of soil on a wall, then Wall with water behind it |
| Will this road flood? | Rain running off land, then Flow through a culvert under a road |
| How thick must this floor be, and where does its steel go? | Floor slab held on four sides, then Steel that a concrete beam needs |
| How large must a drain be? | Rain running off land, then Drain that runs part full |
| Will this post carry a load on a bracket at its side? | Buckling of a slender column, then Column pushed and bent at once |
| What does a pitched roof need? | Purlin on a sloping roof, then Simple roof truss, then Timber post for each part that is pushed |
| How far will a building sink into soft clay? | Pressure deep in the ground, then Pressure below a loaded area, then Settlement of clay |
| How long will it go on sinking? | Settlement of clay, then How fast clay settles |
| Is it safe to dig below the water level? | Water rising through sand, then Well in sand to lower the water |
| How thick must the post of a sluice gate be? | Water against a gate, then Beam with a triangular load, then Stiffness of an I-shaped section |
| How much water does this stream carry? | Flow over a weir |
| How large is this field? | Area of a plot from its sides |
| Is the better pump worth its price? | Power to pump water for each pump, then Cheaper to buy, or cheaper to run? |
| How do I make an old floor beam stiffer? | Timber floor joist, then Wooden beam with steel plates |
| What are the weights of this soil? | What is in a soil sample, then Pressure deep in the ground |
| Was this plot measured well? | Four sides that should close |
| How much power would this stream give me, and is it worth it? | Flow over a weir, then Power from a falling stream, then When does a saving pay for itself? |
| How do I hold up the side of a pit? | Push of soil on a wall, then Sheet pile wall held by the ground |
| How long will the water behind a dam last? | Water in a reservoir, from contours |
| What will this loan cost me? | Repaying a loan |

## If something goes wrong

- **"These numbers have no answer."** Each number is valid, but together they produce a result that is impossible or too large to work with. Look for a number in the wrong unit, such as metres where the form says mm.
- **"There is a mistake in this calculation's file."** The file is one that you or somebody else wrote. The message reports what was not understood.
- **"More than this drain can carry", "It tips over" and similar words beside a field.** The numbers describe something that would fail, so there is no answer to show. Change that number.
- **Your calculation is not in the list.** It needs a `title` line. If its title is the same as one already in the list, the first is kept.
