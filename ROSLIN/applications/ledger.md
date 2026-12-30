# !Ledger

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Ledger**

A spreadsheet, for budgets, accounts, lists, and any table of figures that must add itself up. It reads and writes Excel workbooks (`.xlsx`) and CSV files, and helps you to write a formula as you type it.

![!Ledger: a month's budget, with a chart beside the figures](pictures/ledger.jpg)

## How to start

1. Open !Ledger from the Office tab of !Launch. A sample budget opens, with a chart beside it.
2. Click cell C5, the budget for rent. Type `1900` and press Return. The total and the chart change at once.
3. Click cell B18 and type `=su`. A list of functions opens. Press Tab to take SUM.
4. Drag over the figures from C5 to C14, and press Return. The cell shows their sum.
5. Click SELECT on the icon bar icon for an empty workbook of your own.

## Common jobs

| To do this | Do this |
| --- | --- |
| Add up a column | click the cell below it, then Sheet > Sum |
| Copy a formula down | select it and the cells under it, then Sheet > Fill down |
| Show money or percentages | Format > Currency, Format > Percent |
| Make a chart | select the figures, then Make the chart, in the Data part of the properties pane at the right |
| See only some rows | tick Filter in the Data part, and click a heading's arrow |
| Keep the headings in view | Keep in view in the Sheet part of the pane |
| Total a list by kind | Make a pivot table, in the Data part |

## Keys

| Key | What it does |
| --- | --- |
| Return, Tab | enter, and go down or go right |
| F2 | change what is in the cell |
| F4 | in a formula, fix the reference: `C5`, `$C$5`, `C$5`, `$C5` |
| F1 | in a formula, the function's entry in the book |
| Ctrl and an arrow | go to the edge of the figures |
| Ctrl-Page Up, Ctrl-Page Down | the sheet before, the next sheet |
| Ctrl-F, Ctrl-G | find, find again |

## Advice

- **Put each number in one cell only.** If the tax rate is in a cell of its own and the formulas refer to it, you change it once.
- **Press F4 before you copy a formula.** A reference moves as the formula is copied. `$C$5` stays where it is, which is what a rate or a total needs.
- **Fill a row with Tab, and end it with Return.** The caret then goes to the start of the next row, ready to go on.
- **Point, do not type.** Click a cell while you write a formula, and its address goes in. Each reference has a colour, and so has its cell on the sheet, so a wrong one is easy to see.
- **Read the answer before you press Return.** It shows under the entry box, at the top of the window, when you stop typing for a moment.
- **Save the workbook even if you want a CSV.** A CSV file has the figures of one sheet, without formulas, formats or charts.
- **Leave space under a list.** New rows can then go at its end, with nothing in their way.

## More

- [The full guide to !Ledger](../ROSLINLANG/rosapps/apps/ledger.md), and [every function with an example](../ROSLINLANG/rosapps/apps/ledger-functions.md).
- `Documents.Samples.Data.Accounts`, in Home, is a year's accounts to look into. `Planets`, beside it, is a CSV file.
- [!PipeDream](pipedream.md) and [!Fireworkz](fireworkz.md) are Colton Software's spreadsheets from RISC OS. For data in linked tables, see [!DataExplorer](dataexplorer.md).
- !Ledger is built on the open source engine gridcraft: see [our licences page](../../LICENSES/README.md).
