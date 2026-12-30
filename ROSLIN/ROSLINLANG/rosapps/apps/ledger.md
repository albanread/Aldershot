# !Ledger

!Ledger is the spreadsheet, for budgets, accounts, lists and any table of figures that adds itself up. It reads and writes Excel workbooks (`.xlsx`), opens CSV files, and exports CSV and HTML. A workbook can have many sheets.

## The first five minutes

1. Open `Apps.Office` and double-click !Ledger. Its sample, a monthly budget, opens, with a chart beside the figures.
2. Click cell C5 (Rent's budget). The formula bar above the grid shows its contents, and the box at its left shows its address, C5.
3. Type `1900` and press Return. The cell changes, and so do the Difference, the % Used and the Total that depend on it, and the chart.
4. Click cell C15, the Total. The formula bar shows its formula, `=SUM(C5:C14)`.
5. Click Select on !Ledger's icon on the icon bar for a new, empty workbook.

![!Ledger with its sample budget](../pictures/ledger-01.jpg)

## Common tasks

### Typing in a cell

1. Click the cell, or move to it with the arrow keys, Tab or Return.
2. Type a number, a date, some text, or a formula starting with `=`. What you type appears in the entry box, which is in the formula bar above the grid, and in the cell.
3. Press Return to enter it in the cell and go down, or Tab to enter it and go right. After a row filled in with Tab, Return goes to the start of the next row. With Shift, Return goes up and Tab goes left. Escape leaves the cell as it was.

To change part of a cell's contents, double-click the cell, or press F2, or click in the entry box. The keys do the same in the cell and in the entry box:

| Key | What it does |
| --- | --- |
| Left, Right | Move the caret; with Shift, select; with Ctrl, a word at a time |
| Home, End | Go to the start or the end |
| Backspace, Delete | Delete backwards or forwards |
| Ctrl-Z, Ctrl-Y | Undo and redo what you typed in this entry |
| Ctrl-X, Ctrl-C, Ctrl-V | Cut, copy and paste |
| Ctrl-A | Select all of it |
| Ctrl-U | Clear it |

A long entry goes on to more rows, and the entry box grows to show up to six.

### Formulas

A formula starts with `=` and can use cells by their addresses: `=C5-D5`, `=SUM(C5:C14)`, `=AVERAGE(B2:B20)`. A range is two corners with a colon between them. There are more than 500 functions: [the next chapter](ledger-functions.md) has them all. Sheet > Sum inserts a `SUM` of the figures next to the current cell, as in the sample's Total row.

### Writing a formula

!Ledger helps you as you type. This adds up the budget, with no address typed:

1. Click cell B18, and type `=su`. A list opens of the functions that begin so, with what each does.
2. Press Tab to take the first, SUM. The Up and Down keys choose another, or you can click one. If you do not want any of them, go on typing, or press Escape to put the list away.
3. Drag over the figures from C5 to C14. Their range goes into the formula.
4. Press Return. You need not type the last bracket: it shows in grey until then.

![Choosing cells for a formula](../pictures/ledger-02.jpg)

**Colours.** Each reference has a colour, and its cells have an outline in that colour on the sheet. Functions, numbers and text have colours of their own. With the caret beside a bracket, that bracket and its partner are marked.

**Choosing cells.** Wherever a value can go, after a `=`, a `(`, a comma or a `+` for example, a click on a cell puts in its address, and a drag puts in a range. Click another cell, and it goes in place of the first. A click on a column's letter or a row's number takes all of it, and a click with Ctrl adds another reference after a comma. Where a value cannot go, a click finishes the entry, as it does when you type a number.

**By the keyboard.** The arrow keys choose cells in the same way: in `=SUM(`, press Up to point at the cell above, and hold Shift to stretch the range. With Ctrl, an arrow key goes to the end of the figures. In a formula that you came back to change, the arrow keys move the caret. F2 changes between the two.

**Another sheet.** Go to it in the middle of a formula, with Ctrl-PageDown or the Sheet menu, and choose the cells there. The sheet's name goes in with them. Return takes you back.

**Changing a reference.** Put the caret in it, then choose other cells. Or drag its outline on the sheet: an edge moves it, and a corner makes it larger or smaller.

**F4** fixes the reference at the caret, so that it stays the same when you copy the formula to other cells. It goes round `C5`, `$C$5`, `C$5` and `$C5`.

**Help.** Inside a function's brackets you see its form, with the argument that you are typing marked, what goes there and an example. F1 opens the function's entry in this book. If the help is over a cell that you want, move the pointer to it, and it goes to the foot of the sheet.

**The answer so far** shows under the entry box when you stop typing for a moment, if the formula can be worked out as it is.

### When a formula is wrong

If you press Return and something is wrong, !Ledger says what and underlines it, and the formula stays as you typed it, with the caret at the place. Where there is an obvious mend, such as taking out a `+` with nothing after it, a button does it. Nothing is changed unless you click it.

![A mistake, and its mend](../pictures/ledger-03.jpg)

Some mistakes a cell can hold, such as a function that !Ledger does not know. Press Return again to enter those as they are. The cell then shows an error, such as `#NAME?`.

### Formatting cells

1. Select the cells by clicking one or dragging over several. Click a column's letter or a row's number to select the whole column or row.
2. Use the Format menu: Bold, Italic, Underline; Align left, Centre, Align right; General, Number, Currency, Percent; More decimals and Fewer decimals; Wrap text.
3. The properties pane's Cell part has the rest: the size and colour of the text, the cell's Fill colour, its horizontal and vertical alignment, its indent and its borders. Clear formats removes the formatting.

Format > Fit column width makes a column as wide as its contents.

### Rows, columns and sorting

The Sheet menu inserts and deletes rows and columns at the selection, sorts the selected rows (Sort ascending, Sort descending), and fills a selection down or right with the contents of its first cell (Fill down, Fill right).

### Sheets

- Sheet > New sheet adds a sheet, and Delete sheet deletes the front sheet.
- Sheet > Next sheet and Previous sheet, or Ctrl-PageDown and Ctrl-PageUp, move between them.
- Sheet > Rename sheet... names the front sheet.
- Sheet > Gridlines and Headings show and hide the grid's lines and its letters and numbers.

### Colours and gradients in cells

The Cell part of the properties pane ends with **Cell fill**, which sets what the selected cells have behind their figures.

- Kind chooses None, Flat (one colour), or a Linear, Radial, Conical or Diamond gradient. Ready made offers gradients to start from.
- The strip shows the gradient's colours. Click a stop to change its colour, or drag it along the strip. Add stop adds another.
- Angle, Size, Across and Down position it. Dragging a slider is one step for Undo.
- Each cell shows the whole gradient. For one gradient across several cells, choose Merge and centre first.

An `.xlsx` file keeps them all. Excel shows linear gradients unchanged, radial ones as boxes and a conical one as a single colour. !Ledger reads its own files back exactly.

### Cell styles

A cell style is a complete appearance under a name: the figures' format, the type, the fill and the borders. The Style menu lists them, and they are stored in the workbook.

- Apply style applies one to the selected cells: Good, Bad, Heading 1, Total, or one of your own.
- New style... creates one from the current cell.
- Change style updates a style to match the current cell. The cells that looked exactly as it did change too.
- Copy style and Paste style copy an appearance from one cell to others, in any workbook.
- Clear style makes the cells plain. Keep the gradient... adds the cell's gradient to the ready-made ones, for every application.
- Fill, Borders and Theme colour set one property of the cells quickly.

### Finding

Sheet > Find..., or the properties pane's Find part, finds a cell by its contents.

### Sharing figures

Export CSV (File > Export CSV...) for another program that reads figures, or HTML for a web page. Save the workbook itself for someone with Excel.

## The window

- **The formula bar**, under the toolbar: the address of the current cell on the left, and the entry box with its contents.
- **The grid**: the sheet, with the column letters across the top and the row numbers down the left.
- **The properties pane** has four parts. Cell: how the number is shown, the text's size, style and colour, and the cell's alignment, indent, borders and fill. Sheet, Data and Find hold the sheet's settings, its data's and the search.
- **The inspector** shows the sheet's name, the current cell, its contents ("A formula: 4265") and how it is shown ("Shown as currency: $ 4,265.00").

## The menus

| Menu | Items |
| --- | --- |
| Format | Bold, Italic, Underline; Align left, Centre, Align right; General, Number, Currency, Percent, More decimals, Fewer decimals; Wrap text, Fit column width |
| Sheet | Insert rows, Delete rows, Insert columns, Delete columns; Sort ascending, Sort descending; Fill down, Fill right; Clear formats; Sum; Next sheet, Previous sheet, New sheet, Delete sheet; Gridlines, Headings; Find..., Rename sheet... |
| Style | Apply style, New style..., Change style, Delete style; Copy style, Paste style; Clear style, Keep the gradient...; Fill, Borders, Theme colour |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| ExcelX (&A7F), `.xlsx` | yes | saved: !Ledger's own type |
| CSV (&DFE) | yes | File > Export CSV... |
| HTML (&FAF) | | File > Export HTML... |

## Tips

- A CSV file holds only the figures of one sheet, with no formulas or formatting, so keep the workbook too.
- A field in a CSV file that starts with `=` is read as text, not as a formula, so that a file from elsewhere cannot run its own formula.
- Ctrl with the arrow keys moves to the edge of the figures.
- `Documents.Samples.Data.Accounts` is another workbook to try, and `Planets` a CSV file.
