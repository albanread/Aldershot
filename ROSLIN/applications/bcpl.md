# !BCPL

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!BCPL**

BCPL was designed at Cambridge in the 1960s, and B and then C came from it. It is a small language: a value is simply a word of memory. !BCPL has a modern dialect of it, with our own compiler, and adds floating point, lists and classes.

![!BCPL: a program for prime numbers, and its output below](pictures/bcpl.jpg)

## How to start

1. Open !BCPL from the Languages tab of !Launch. The first time, a small program is there already.
2. Press F5. It is compiled and run, and its greeting appears in the lower pane.
3. Choose `File > New`, type this, and press F5.

```bcpl
LET factorial(n) = VALOF $(
    LET f = 1
    FOR i = 2 TO n DO f := f * i
    RESULTIS f
$)

LET START() BE
    FOR n = 0 TO 10 DO WRITEF("%d! = %d*N", n, factorial(n))
```

`START` is where every program begins. `$(` and `$)` hold statements together, and `*N` is a new line.

## Run a program that draws

1. Choose `File > Examples > Lines`.
2. Press F7 until the bar at the top says GraphTask.
3. Press F5. Moving lines are drawn in a window of their own for about ten seconds.

Bat is a game. Choose GamePane for it in the same way.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | check, and run nothing |
| F8, Shift-F8 | the next error, the one before |
| F7 | the next place to run in |
| F6 | build a program file for that place |
| F1 | help on the routine at the caret |
| Ctrl-F, F3, F4 | find, find the next, replace |

## Files

Programs are BCPL files. A double-click runs one in a task window, and Shift with a double-click edits it here. A program that F6 builds runs without !BCPL.

## Advice

- **Use `:=` to set and `=` to compare.** Only `LET`, `FOR` and the like take `=` when they give a name its first value.
- **Write special characters with a star.** `*N` is a new line and `*"` is a quote. A backslash is only a backslash.
- **Mind the two marks for store.** `v!i` is a word of the vector `v`, and `v%i` is a byte. The compiler cannot tell which you meant.
- **Free what you take.** `GETVEC` needs its `FREEVEC`. With objects, `USING d = NEW Dog() DO` frees the object for you at the end.
- **Leave out `GET` for our library.** A call of `gamepane_rect` or `riscos_time` brings its module in by itself.
- **Read Shapes, then Pond.** Both are in Examples. The first shows classes in plain text, and the second uses the same idea for fish and ducks that swim.

## More

- [The BCPL book](../ROSLINLANG/bcpl/README.md) has a tutorial, the language, and windows and games from BCPL.
- [The article](../languages/BCPL/README.md) tells the story from BCPL to C.
- [!GraphTask](graphtask.md) shows the drawings, and [!Code](code.md) knows BCPL too.
