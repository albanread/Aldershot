# !Pascal

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Pascal**

Pascal was designed for teaching, and it is still a clear first language. !Pascal compiles the kind that Turbo Pascal and HighSpeed Pascal had in the 1980s and 1990s, so programs from old books and magazines often work. It compiles to machine code and runs the program at once, and it can draw in sixteen colours.

![!Pascal: the eight queens program, and the last of its 92 answers below](pictures/pascal.jpg)

## How to start

1. Open !Pascal from the Languages tab of !Launch. The first time, a small program is there already.
2. Press F5. Its greeting appears in the lower pane.
3. Choose `File > New` and type this.

```pascal
program Star;
uses Graph;
var
  driver, mode, i: Integer;
  angle: Real;
begin
  driver := Detect;
  InitGraph(driver, mode, '');
  SetColor(LightCyan);
  MoveTo(320 + 200, 240);
  for i := 1 to 9 do begin
    angle := i * 160 * Pi / 180;
    LineTo(320 + Round(200 * Cos(angle)), 240 - Round(200 * Sin(angle)))
  end;
  CloseGraph
end.
```

4. Press F7. The bar at the top now says GraphTask, which is where drawings go.
5. Press F5. A star of nine points is drawn in a window of its own.

Press F7 again to go back to the lower pane, for programs that write text.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | compile, and run nothing |
| F7 | run in the lower pane, or in GraphTask |
| F6 | build a program that runs without !Pascal |
| Ctrl-F, F3, F4 | find, find the next, replace |
| Ctrl-G, Ctrl-K | go to a line, delete the line |

## Files

Programs are Pascal files. A double-click runs one in a task window, and Shift with a double-click edits it here. A unit is a file with the unit's own name, saved beside the program that uses it.

## Advice

- **Mend one mistake and press F9 again.** The compiler stops at the first error, so the next one shows only when that is gone.
- **Look at the line above.** A missing semicolon is often reported where the next statement begins.
- **Test `GraphResult` after `InitGraph`.** Run anywhere but in GraphTask, a program that draws goes on and shows nothing. The test lets it say why.
- **Try an old listing as it is.** Text, files, records, units, `Crt` and `Graph` are here. The book has a chapter on what differs.
- **Double-click a program that uses `Crt`.** The lower pane shows its text only. The task window shows its colours, with each word in its place.
- **Look at Queens.** It is in `File > Examples`, and it shows a procedure that calls itself in a few lines.

## More

- [The Pascal book](../ROSLINLANG/pascal/README.md) has a tutorial, the language, the units and [all the graphics](../ROSLINLANG/pascal/riscos/02-graphics.md).
- [!GraphTask](graphtask.md) is the window that shows the drawings.
- [!Modula2](modula2.md) is the nearest language that opens windows of the desktop.
