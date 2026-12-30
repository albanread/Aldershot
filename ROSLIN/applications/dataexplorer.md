# !DataExplorer

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!DataExplorer**

Opens SQLite databases, the kind that a great many programs keep their data in. It shows the tables, lets you change them, runs SQL, and makes forms for one record at a time. Nothing is written to the file until you commit it, so it is a safe place to look and try.

![!DataExplorer: a table of moons and their diameters, from a database of planets](pictures/dataexplorer.jpg)

## How to start

1. In a Filer window, open Documents.Samples.Data, in Home, and double-click PlanetsDB. !DataExplorer starts, and shows a table of eleven moons.
2. Click a column's heading to sort by it.
3. Click the first button under the arrow in the palette, at the left. An SQL console opens. Type this, and press Ctrl-Return:

   ```
   SELECT planet, count(*) AS moons FROM moons
   GROUP BY planet ORDER BY moons DESC;
   ```

4. Jupiter comes first, with four moons.
5. Choose Data > Browse. The moons are in a list, and the one you choose is shown as a form under it.

You can also open !DataExplorer from the Office tab of !Launch, and drop a database on its window.

## Common jobs

| To do this | Do this |
| --- | --- |
| Change a cell | click it, type, and press Return |
| Add a row | type in the last line, marked `*` |
| Show only some rows | click a column, set the Condition in the properties pane at the right, and click Apply filter |
| Keep your changes | Data > Commit, or Ctrl-S |
| Throw them away | Data > Rollback |
| Bring in a CSV file | drop it on the window of an open database, then click Into a new table in the pane |
| Send out a table | File > Export CSV..., or Export SQL... |
| Make a form | Data > New form |

## Keys

| Key | What it does |
| --- | --- |
| Ctrl-Return | run the statement at the caret, or the text you selected |
| Shift-Ctrl-Return | run them all |
| Alt-Up, Alt-Down | statements you ran before |
| F2 | change what is in the cell |
| Escape | leave the cell as it was, or stop a slow statement |

## Advice

- **Watch for cream cells.** They are changes that are not yet committed.
- **Commit or roll back before you leave it.** While a change waits, other programs can read the file but not write to it.
- **Copy a file that matters before you change it.** A commit cannot be undone.
- **Try the SELECT before the DELETE.** Run it with the same WHERE and look at the rows. Then change the word. !DataExplorer asks before a DELETE or UPDATE that has no WHERE.
- **Look in the History tab for a statement that worked last week.** It keeps each one with the time it took, and puts it back into a console.
- **Practise a CSV import on PlanetsDB.** Drop `Planets`, from the same directory, on its window, and click Into a new table. Rollback takes it out again.
- **Think before you let a stranger's form run its code.** !DataExplorer asks first. Say yes only if you know where it came from.

## More

- [The full guide to !DataExplorer](../ROSLINLANG/rosapps/apps/dataexplorer.md) has forms, records that refer to each other, and the import.
- For figures that you add up yourself, use [!Ledger](ledger.md).
