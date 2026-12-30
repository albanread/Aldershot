# !DataExplorer

!DataExplorer opens SQLite databases. It shows their tables, lets you change their rows, runs SQL in a console, browses a table's records with the records of other tables that refer to them, and creates forms for viewing and editing one record at a time. Every change is held in a transaction until you commit it. It imports CSV files as tables, and exports a table as CSV or the database as SQL.

## The first five minutes

1. Double-click `Documents.Samples.Data.PlanetsDB`. !DataExplorer starts and shows its first table, `moons`, in a grid. There are eleven moons, each with its planet and its diameter.
2. Click a cell. The formula bar above the grid shows its column's name and its value.
3. Click the first button under the palette's tools (a console). A console tab, SQL 1, opens. Type

   ```
   SELECT planet, count(*) AS moons FROM moons GROUP BY planet ORDER BY moons DESC;
   ```

   and press Ctrl-Return. The result appears under the statement, and shows that Jupiter has four moons in this database.
4. Click the palette's Browse button. The tables are listed on the left, the moons in a list at the top, and the moon chosen there in a form under it. Choose another moon in the list and the form changes to show it.
5. Close the window. Nothing was changed, so no question is asked.

![A table of the sample database](../pictures/dataexplorer-02.jpg)

When started on its own (`Apps.Office.!DataExplorer`), it opens a window that says "Nothing is open". Drop a database on it, or on the icon bar icon.

## Common tasks

### Looking at a table

- The tabs along the top of the page belong to the database: Schema (always first), a tab for each table opened, the consoles, History and Browse. Click a tab to bring it to the front, or click the `×` on it to close it.
- The properties pane's Contents lists the tables (and views, indexes and triggers). Click one to open it.
- Click a column's heading to sort by it, or use the pane's A to Z and Z to A. Data > No sort restores the rows to their original order.
- To see only some rows, choose a column, set the pane's Condition and Compared with, and click Apply filter. Data > Clear all filters shows them all again.
- Data > Go to row... goes to a row by its number.

### Changing a row

1. Click the cell and type, or press F2 to edit its contents. What you type appears in the formula bar.
2. Press Return to enter it, or Escape to leave the cell unchanged. A value of the wrong type for its column (a letter in a number) is rejected at the cell.
3. A cell that has been changed but not committed is drawn in cream. The window's title shows that the document has changed, and the palette's Commit and Rollback become available.

To add a row, type in the last line of the grid, which is marked `*`. To delete rows, select them and press Delete. !DataExplorer asks first. An empty formula bar, or the pane's Make NULL, sets the cell to NULL.

### Committing and rolling back

The first change opens a transaction, which stays open until you end it:

- **Commit** (the palette's button, Data > Commit, or Ctrl-S) writes the changes to the file.
- **Rollback** (the palette's button or Data > Rollback) discards them. It asks first.

While the transaction is open, other programs can read the file but not write to it. Data > Autocommit, or the pane's Autocommit button, writes each change immediately instead. Ctrl-Z undoes the last change while the transaction is open.

### The SQL console

![A console, with its result](../pictures/dataexplorer-03.jpg)

- The palette's console button, the strip's `+ SQL` or Data > New console opens one.
- Type statements in its text. **Ctrl-Return** runs the statement at the caret, or the selected text, and **Shift-Ctrl-Return** runs them all. The bar above the text has Run, Run all and Stop.
- **Alt-Up** and **Alt-Down** recall the statements run previously, newest first.
- The band between the text and the result shows what the run did (how many rows, and how long it took), or shows the error and its line in red. Its Copy, CSV and SQL buttons copy the result or save it.
- Escape, or Stop, stops a statement that is taking too long.
- !DataExplorer asks for confirmation before it runs a DELETE or UPDATE with no WHERE, or a DROP.

Every statement run is kept in the History tab (Data > History), with when it ran, how long it took and what it did. An entry can be returned to a console to be run again.

### Browsing records

![The browser: the moons, and one of them as a form](../pictures/dataexplorer-04.jpg)

Click the palette's Browse button, or choose Data > Browse, or Browse in a table's pane.

- The **tables** are listed at the left. Choose one.
- Its **records** are in a list at the top. The record chosen there is the current record.
- The current record is shown as a **form** under the list, for reading and editing. Type into a field directly. Return saves the record, Escape puts back what was typed, and Tab moves to the next field.
- Beside the form are the rows of up to four other tables that **name this record** by a foreign key, for example an order's lines beside its order. Double-click one to go to it.
- A field that names a record of another table has a **link** (an arrow) to it.
- **Back**, or Alt-Left, goes back the way you came. The bar has New, Save, Delete and As a form.

### Forms

The palette's form button (or Data > New form, or the pane's Make a form) creates a form for the front table. It shows one record at a time, with its fields laid out by their types: a tick box for a flag, a date field for a date, and numbers to the right. A date is checked as YYYY-MM-DD before it is stored, and any error is shown in red beside the field. The record bar moves between records and adds and deletes them.

A form can be stored in the database, and has its own code (Lua) for what its buttons do. Data > Run the code runs it. A form that comes from someone else asks before its code is run.

### Bringing in and sending out

- Drop a CSV or text file on the page of a database's window to import it. An Import tab shows its first rows. The pane shows whether the first row is names or data and what separates the fields, and puts the rows into a new table or an existing one. They stay in the transaction until you commit.
- File > Export CSV... writes the front table as a CSV file. File > Export SQL... (or Data > Export the schema) writes SQL that recreates the database.
- Data > Check the file checks that the database file is sound.

## The window

- **The palette** has the selection tool, then the buttons: a new console, Browse, a form for the front table, Commit and Rollback (shaded while no change is waiting), and Stop.
- **The formula bar** shows the column and the value of the current cell, which can be edited there.
- **The properties pane** has Contents (the Schema, History and Browse buttons, Autocommit, the tables), then whatever suits the front tab: for a table, its column's type, sorting, the filter and Make NULL; for a console, Run, Run all and History.
- **The inspector** shows how many rows the tab has, which is the current row, and whether a change is waiting for Commit.

## The menus

| Menu | Items |
| --- | --- |
| Data | No sort, Clear all filters; Go to row...; Check the file; Commit, Rollback; Autocommit, New console, History; New form; Run the code; Export the schema; Browse |

## Files

| Type | Opened | Saved or exported |
| --- | --- | --- |
| SQLiteDB (&A70), `.db`, `.sqlite` | yes | Commit writes it; Save is Commit |
| DataApp (&A92) | yes: a database kept with its forms | |
| CSV (&DFE), TSV (&F0D), Text (&FFF) | dropped on a database's page: imported as rows | CSV: File > Export CSV...; Text: File > Export SQL... |
| Data (&FFD) | a database file without its type | |

## Tips

- A transaction left open locks the file against other writers, so commit or roll back before leaving the window for long.
- Each database has its own window, with its own transaction. A second database dropped on the icon opens in a new window.
- Drop `Documents.Samples.Data.Planets`, a CSV file, on PlanetsDB's window to see a file imported. Rollback removes it again.
