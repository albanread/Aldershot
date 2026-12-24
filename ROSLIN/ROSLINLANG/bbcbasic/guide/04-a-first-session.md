# A first session

This chapter follows a short session in a `!BASIC` window. You type some immediate statements, write a small program, run it, find and correct a mistake, save it, and then extend it with graphics. Each step names the chapter where the feature is described in full.

## 1. Start BASIC

Double-click `!BASIC`. The window opens at BASIC's `>` prompt.

Type a statement and press Return:

```basic
>PRINT 6*7
        42
```

`PRINT` prints a number in a field ten characters wide, which is why the answer appears on the right. Try a few more:

```basic
>PRINT "Six times seven is "; 6*7
Six times seven is 42
>PRINT 10/4, 2^10
       2.5      1024
>PRINT 7 DIV 2, 7 MOD 2, 7/2
         3         1       3.5
>PRINT SQR 2; " "; PI
1.41421356 3.14159265
```

The semicolon joins items with nothing between them. The comma moves to the next column of ten, and a number after a comma is padded on the left to fill its column. A number of ten characters, such as `1.41421356`, fills its column completely, so put a space between such numbers yourself. `DIV` and `MOD` are whole-number division and remainder. [Text output](../library/04-text-output.md) describes `PRINT`, and [expressions and operators](../language/05-expressions-and-operators.md) describes the operators.

## 2. Use variables

A variable name ending in `%` holds a 32-bit integer, one ending in `$` holds a string, and a name with neither holds a real number:

```basic
>count% = 3
>name$ = "Ada"
>rate = 1.5
>PRINT name$; " has "; count% * rate
Ada has 4.5
```

Variables keep their values until you run a program or type `CLEAR`. [Values and types](../language/02-values-and-types.md) and [variables](../language/03-variables.md) explain the kinds of value.

## 3. Write a program

Type these lines. Each starts with a line number, so BASIC stores it instead of carrying it out:

```basic
>10 REM > Scores
>20 DIM name$(4), score%(4)
>30 FOR i% = 0 TO 4
>40   READ name$(i%), score%(i%)
>50 NEXT i%
>60 FOR i% = 0 TO 4
>70   PRINT name$(i%); TAB(10); score%(i%)
>80 NEXT i%
>90 END
>100 DATA Ann, 71, Bob, 64, Cara, 88, Dev, 59, Eve, 80
```

`DIM` creates two arrays of five elements, numbered 0 to 4. `READ` takes values from the `DATA` line in turn. `TAB(10)` moves to column 10.

Type `LIST` to see the program, and `RUN` to run it:

```basic
>RUN
Ann       71
Bob       64
Cara      88
Dev       59
Eve       80
```

## 4. Add a function and a procedure

Programs are easier to read in named parts. A procedure is defined with `DEF PROC` and ends with `ENDPROC`. A function is defined with `DEF FN` and returns a value with `=`. Add these lines:

```basic
>60 PROCtable
>70 PRINT "Best: "; name$(FNbest)
>80 PRINT "Average: "; SUM score%() / 5
>200 DEF PROCtable
>210 LOCAL i%
>220 FOR i% = 0 TO 4
>230   PRINT name$(i%); TAB(10); score%(i%)
>240 NEXT i%
>250 ENDPROC
>300 DEF FNbest
>310 LOCAL i%, b%
>320 FOR i% = 1 TO 4
>330   IF score%(i%) > score%(b%) THEN b% = i%
>340 NEXT i%
>350 = b%
```

The new line 60 replaces the old one, and line 70 and line 80 replace the old loop's end. `LOCAL` gives the procedure and the function their own `i%`, so they do not disturb a variable of the same name elsewhere. `SUM` adds up every element of an array. [Procedures and functions](../language/07-procedures-and-functions.md) describes `DEF`, parameters and `LOCAL`.

Run it again:

```basic
>RUN
Ann       71
Bob       64
Cara      88
Dev       59
Eve       80
Best: Cara
Average: 72.4
```

## 5. Find a mistake

Suppose you had typed line 330 as `IF score%(i%) > score%(c%) THEN b% = i%`. The program would stop with an error:

```basic
Unknown or missing variable at line 330
```

BASIC names the error and the line. The variables keep their values after the error, so you can look at them at the prompt:

```basic
>PRINT i%, b%
         1         0
```

Correct the line by typing it again with its number. `LIST 300,350` lists only the lines of the function. [Errors](../language/09-errors.md) lists what can go wrong and shows how a program can catch its own errors.

## 6. Save the program

Because the first line is `REM > Scores`, `SAVE` with no name saves the program under the name `Scores`, in the current directory. Give a full name to save it somewhere else:

```basic
>SAVE "HostFS::home.$.Documents.Scores"
```

The file has the type &FFB. A double-click on it in the filer runs it in `!BASIC`. To save the program as text instead, for a text editor or for version control, use `TEXTSAVE`. [Files and RISC OS names](../riscos/03-files-and-names.md) explains names such as `HostFS::home.$.Documents.Scores`.

## 7. Draw a chart

BBC BASIC has its own graphics statements. Add a procedure that draws the scores as bars:

```basic
>90 PROCchart
>100 END
>110 DATA Ann, 71, Bob, 64, Cara, 88, Dev, 59, Eve, 80
>400 DEF PROCchart
>410 LOCAL i%
>420 MODE 28
>430 GCOL 0, 0, 0 : RECTANGLE FILL 0, 0, 1280, 960
>440 FOR i% = 0 TO 4
>450   GCOL 80 + i% * 40, 120, 255 - i% * 40
>460   RECTANGLE FILL 100 + i% * 220, 100, 160, score%(i%) * 8
>470   GCOL 255, 255, 255
>480   MOVE 100 + i% * 220, 80 : VDU 5 : PRINT name$(i%) : VDU 4
>490 NEXT i%
>500 ENDPROC
```

`MODE 28` selects a screen of 640 by 480 pixels in 256 colours, which BASIC addresses as 1280 by 960 [OS units](../glossary.md#o). `GCOL` with three numbers chooses a colour by its red, green and blue parts, from 0 to 255. `RECTANGLE FILL` draws a filled rectangle from its bottom left corner, its width and its height. `VDU 5` makes `PRINT` write at the graphics position, so the names appear under the bars. [Drawing](../library/09-drawing.md) and [screen modes and colours](../library/08-screen-modes-and-colour.md) describe these statements.

## 8. Run it from the filer

Save the program again, close the window, and double-click the saved file. `!BASIC` opens a window for it, runs it, and leaves the chart on the screen when it ends. Press any key to get BASIC's prompt back under the chart.

## Where to go next

- [The editor](06-the-editor.md) does the same work in a window. Hold Shift and double-click `Scores` to see it there, run it with F5, and stop it at a line to see its variables.
- [Program text](../language/01-program-text.md) and the rest of the language reference describe the language itself.
- [Keyboard input](../library/05-keyboard-input.md) shows how a program reads keys and lines.
- [Desktop programs](../riscos/04-wimp-programs.md) and [Declaritive](../riscos/05-declaritive.md) show how a BASIC program opens its own desktop windows.
