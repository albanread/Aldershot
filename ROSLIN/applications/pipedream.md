# !PipeDream

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!PipeDream**

A spreadsheet in which every cell can hold words, so tables, sums and letters share one sheet. It is Colton Software's PipeDream, which many people used for years on RISC OS, and it opens the documents they made with it. It suits household accounts, mark books, lists and labels.

![!PipeDream: a document in PipeDream's grid of cells, with its two rows of buttons](pictures/pipedream.jpg)

## How to start

1. Open !PipeDream from the Office tab of !Launch, and click its icon on the icon bar with SELECT. A small box offers one template at a time.
2. Click its arrows until it shows **Numbers**, then click **Create**. An empty sheet opens.
3. Click cell A1, type `12` and press the down arrow key. What you type appears in the line above the sheet, and the arrow key enters it.
4. Type `30` and press the down arrow key, then `8` and the same again.
5. In A4, type `sum(A1A3)` and press Return. The cell shows 50.00.
6. Change A1 to `20`. The total changes with it.
7. Press F3 and drag the icon to a Filer window.

## Common tasks

| To do this | Do this |
| --- | --- |
| Mark a block of cells | Drag over them with SELECT. ADJUST moves its end |
| Put a cell into a formula | Click the cell while you are writing the formula |
| Copy a formula down a column | Mark the block with the formula at its top, and click the replicate down tool |
| Draw a chart | Mark the figures with their labels, and click the chart tool |
| Turn numbers into text, or back | Mark them, and use the make text or make number tool |
| Write a letter | Choose the Text template in step 2 |

## Keys

| Key | What it does |
| --- | --- |
| F2 | edit the formula in this cell |
| Tab, Shift-Tab | next column, previous column |
| Ctrl-C, Ctrl-X, Ctrl-V | copy, delete and paste a marked block |
| Ctrl-F7, Ctrl-F8 | insert a row, delete a row |
| Shift-F7, Shift-F8 | insert a column, delete a column |
| F4, F6 | search, next match |
| F1 | help |

## Files

It opens and saves PipeDream documents and charts, and reads and writes comma separated (CSV) and tab separated (TSV) lists. Drop a list on the icon to open it as a sheet of its own.

## Advice

- **Write a range without a colon.** It is `sum(B2B4)`, not `sum(B2:B4)`. If you drag over the cells as you write the formula, you need not remember.
- **Do not press Ctrl-Z to go back.** Here it only takes the mark off a block. A block that you deleted is on the paste list, so Paste brings it back.
- **Save before you sort.** The file on the disc is then your way back.
- **Hold down Ctrl or Shift as you click a cell for a formula.** Ctrl fixes its column and Shift its row, so that the reference stays the same when you copy the formula.
- **Drop a file on the icon, not in the sheet, to open it.** In the sheet, it goes in at the caret.
- **Add a word to the spelling list with care.** The list is shared, so every program on the desktop learns it.

## More

- `Documents.Samples.PipeDream`, in Home, has charts, labels, functions and a tutorial. Begin with `Tutorial.MarkBook`.
- [!Fireworkz](fireworkz.md), from the same makers, opens PipeDream files and has more for the look of the page.
- [!Ledger](ledger.md) is ROSLIN's own spreadsheet.
