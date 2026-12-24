# The unit Crt

`Crt` is for text that does more than scroll past. It moves the cursor, sets colours and reads single keys. Write `uses Crt;` to use it.

## Where it works

| Where | What it does |
|---|---|
| a task window (double-click the program) | all of this chapter |
| `!GraphTask` | all but `InsLine` and `DelLine`. The screen is 80 columns by 60 lines |
| the editor's lower part, and a file | the text is written, without colours or positioning |

Keys work in all of them. `WhereX` and `WhereY` keep count everywhere, so the program behaves the same in each.

```pascal
program Corner;
uses Crt;
begin
  ClrScr;
  GotoXY(10, 3);
  TextColor(Yellow);
  Write('here');
  NormVideo;
  Writeln(' ', WhereX, ',', WhereY)
end.
```

In a file this is only:

```text
here 15,3
```

and in a task window the words are in the third line, the first of them in yellow.

## The screen

The top left corner is 1, 1.

| Call | Does |
|---|---|
| `ClrScr` | clears the screen, and moves to 1, 1 |
| `ClrEol` | clears to the end of the line |
| `ClrEos` | clears to the end of the screen |
| `GotoXY(X, Y)` | moves to column X in line Y. If that is outside the screen, the cursor does not move |
| `WhereX`, `WhereY` | are the cursor's position |
| `InsLine`, `DelLine` | insert an empty line here, and delete the line |
| `WindMax` | is the last column, plus 256 times the last line, both counted from 0 |
| `WindMin` | is 0 |

There is no `Window`, so the whole screen is always used.

## Colours

`TextColor(C)` and `TextBackground(C)` set the colours of what is written next.

| | | | |
|---|---|---|---|
| 0 `Black` | 4 `Red` | 8 `DarkGray` | 12 `LightRed` |
| 1 `Blue` | 5 `Magenta` | 9 `LightBlue` | 13 `LightMagenta` |
| 2 `Green` | 6 `Brown` | 10 `LightGreen` | 14 `Yellow` |
| 3 `Cyan` | 7 `LightGray` | 11 `LightCyan` | 15 `White` |

In `!GraphTask` a program that uses `Crt` starts with an empty screen, which is the one [Graph](../riscos/02-graphics.md) uses. The background accepts only the first eight colours. `Blink`, which is added to a colour, has no effect.

`HighVideo` and `LowVideo` make the text brighter and darker, and `NormVideo` restores the colours.

## Keys

`ReadKey` waits for a key and returns its character. The key is not shown, and Return is not needed. `KeyPressed` reports whether a key has been pressed, and does not wait.

```pascal reads
program Keys;
uses Crt;
var c: Char;
begin
  repeat
    c := ReadKey;
    if c <> 'q' then Write('[', c, ']')
  until c = 'q';
  Writeln
end.
```

With the keys `a`, `b` and `q`:

```text
abq
```

it writes:

```text
[a][b]
```

Return is `#13` in `!GraphTask` and `#10` in a task window, so test for both. A cursor key arrives as three characters in a task window, the first of which is `#27`. `!GraphTask` does not pass cursor keys on. At the end of the input `ReadKey` returns `#26`.

Do not use `Readln` and `ReadKey` together. `Readln` may consume keys intended for `ReadKey`.

## Waiting

`Delay(N)` waits for N thousandths of a second, at most 65535.

`AssignCrt(F)` makes F a file that writes to the screen, or reads what is typed.

`Sound` and `NoSound` are not provided.
