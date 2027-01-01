# !Purlin

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Purlin**

!Purlin has 198 engineering calculations in rr38, 218 in rr40 and 228 in rr41: beams, columns, soil, water, surveying, concrete, steel, timber and money. You type your numbers. It gives the answer, a drawing, and an explanation that works through the formula with those numbers.

**It is for learning and checking only.** A real design needs a qualified engineer and the current code.

![!Purlin: a beam built in at both ends, with its loads, its drawing and the answers](pictures/purlin.jpg)

## How to start

1. Open !Purlin from Tools in !Launch.
2. Type `sag` in **Find**.
3. Click **Beam with an even load**. The form has example numbers, and the answer is below them.
4. Change the span from 5 to 10. The bending becomes four times as large, and the sag sixteen times.
5. Scroll down the explanation. It shows why.

## Find the right calculation

- **Type what you see, not what it is called.** Find knows other words for the same thing. `sag` and `deflection` both lead to the beams, and `mortgage` to the loan.
- **Press Return** to open the first in the list.
- **Click a heading** in the list to see its calculations alone.
- **Follow the blue words** in an explanation to the next step, for example from the bending of a beam to the stress in its section.

The full guide has a long table of questions, such as "Will this road flood?", with the calculations that answer each.

## Some to try

| Calculation | What it tells you |
| --- | --- |
| Shelf that sags more each year | why a bookshelf hangs |
| Plank on two trestles | where to put the trestles |
| Repaying a loan | what paying a little extra each month saves |
| How long until a car stops? | the distance, for your speed |
| Is a battery at home worth it? | after how many years it has paid for itself |
| Which way is north, by the sun? | north without a compass |

And some of the twenty that came with rr40:

| Calculation | What it tells you |
| --- | --- |
| Rope wound round a post | how many turns hold a boat |
| Swimming pool that floats up | whether an empty pool rises out of the ground |
| Garden wall of loose stones | how high it may be |
| Height of a tree by its shadow | how tall it is, on a slope as well |
| Ticket for the year, or single ones? | which of them pays |

## Files

Menu > Save sheet writes your numbers, the results and the working as a Markdown file. [!Draft](draft.md) opens and prints it.

## Advice

- **Read "What it assumes" before you use an answer.** It is the last part of every explanation, and says where the formula stops being true.
- **Change one number at a time.** Watching which number matters most teaches more than the answer does.
- **Save the sheet before you quit.** Each calculation keeps your numbers only until then.
- **Get strengths from their source.** !Purlin asks you for them and says who can tell you: the timber's grade, the mill certificate or the code.
- **Choose US customary for feet and pounds.** Your numbers are converted. The working stays in SI units.
- **Add your own.** A calculation is one text file. Shift and double-click !Purlin, read `Adding`, and put your file in `Purlin.Calcs` in your Choices. Then start !Purlin again.

## More

- [The full guide to !Purlin](../ROSLINLANG/rosapps/apps/purlin.md), with every calculation listed
- [!Units](units.md) and [!Graph](graph.md), for smaller sums
- [!Ledger](ledger.md), for a table of quantities and costs
