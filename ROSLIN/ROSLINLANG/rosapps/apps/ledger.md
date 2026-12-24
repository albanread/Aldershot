# !Ledger

!Ledger is the spreadsheet, for budgets, accounts, lists and any table of figures that adds itself up. It reads and writes Excel workbooks (`.xlsx`), opens CSV files, and exports CSV and HTML. A workbook can have many sheets.

## The first five minutes

1. Double-click `Apps.!Ledger`. Its sample, a monthly budget, opens, with a chart beside the figures.
2. Click cell C5 (Rent's budget). The formula bar above the grid shows its contents, and the box at its left shows its address, C5.
3. Type `1900` and press Return. The cell changes, and so do the Difference, the % Used and the Total that depend on it, and the chart.
4. Click cell C15, the Total. The formula bar shows its formula, `=SUM(C5:C14)`.
5. Click Select on !Ledger's icon on the icon bar for a new, empty workbook.

![!Ledger with its sample budget](../pictures/ledger-01.jpg)

## Common tasks

### Typing in a cell

1. Click the cell, or move to it with the arrow keys, Tab or Return.
2. Type a number, a date, some text, or a formula starting with `=`. What you type appears in the formula bar.
3. Press Return to enter it in the cell, or Escape to leave the cell unchanged.

To change part of a cell's contents, click the cell and then click in the formula bar.

### Formulas

A formula starts with `=` and can use cells by their addresses: `=C5-D5`, `=SUM(C5:C14)`, `=AVERAGE(B2:B20)`. A range is two corners with a colon between them. The functions include SUM, AVERAGE, COUNT, COUNTA, MIN, MAX, ROUND, IF, SUMIF, COUNTIF, VLOOKUP, TODAY, CONCAT and TEXT. Sheet > Sum inserts a `SUM` of the figures next to the current cell, as in the sample's Total row.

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

- **The formula bar**, under the toolbar: the address of the current cell on the left, and its contents.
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
