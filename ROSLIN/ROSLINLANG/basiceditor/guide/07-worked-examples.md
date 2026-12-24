# Worked examples

Each example starts with a new program. In `!BASIC`'s window choose **Program**, **New program in the editor**, or in an editor choose **File**, **New program**. Type the program at the left, exactly as shown.

## 1. Drawing, and a key

```basic
CLS
FOR r% = 400 TO 80 STEP -80
  GCOL r% DIV 2, 0, 255 - r% DIV 2
  CIRCLE FILL 640, 512, r%
NEXT
PRINT "Press a key"
k% = GET
PRINT "You pressed "; CHR$(k%)
```

1. As you type `CIRCLE`, the line of help shows `CIRCLE x, y, radius`, with the argument you are typing in bold.
2. Press F5. Five circles are drawn on the screen, from red at the outside to blue at the middle, and the program waits.
3. Press a key. The screen has the input focus while the program runs. The program prints the key and ends, and the `>` prompt returns.
4. Click in the program and press F6, and the screen fills the window. Choose **View**, **Editor and screen** to show both again.

## 2. Mending an error

```basic
total% = 0
FOR i% = 1 TO 5
  total% = total% + i%
NEXT
PRINT "The total is "; totl%
```

1. Stop typing for a moment. A note appears under the last line, because `totl%` is used only once. The editor is suggesting that the name is wrong.
2. Press F5 anyway. The program stops at the last line, with BASIC's message `No such variable` under it in red, and the caret is on that line.
3. Type `PRINT total%` at the `>` prompt on the screen. It prints `15`, so the loop worked and only the last line is wrong.
4. Click in the program, change `totl%` to `total%`, and press F5. It prints `The total is 15`.

## 3. Procedures, completion and notes

```basic
PROCgreet("Ann")
PROCgreet("Bob")
END
DEF PROCgreet(who$)
  PRINT "Hello, "; who$
ENDPROC
```

1. Put the caret at the end of `PROCgreet("Bob")`, press Return, and type `PROCgr`. The list offers `PROCgreet(who$)`. Press Return, and the caret is placed between the brackets. Type `"Cara"`.
2. Now add a second argument by changing the line to `PROCgreet("Cara", 2)`. A note reports that `PROCgreet` has the wrong number of arguments. Delete the `, 2` again.
3. Choose **Procedures** from the menu. It lists `PROCgreet`. Choose it to move to its `DEF`.
4. Hold Ctrl and click on `PROCgreet` in the first line. The caret moves to the `DEF` again.
5. Press F5. It prints three greetings.

## 4. Arguments

```basic
SYS "OS_GetEnv" TO env$
PRINT env$
```

1. Save the program first, with F3, so that the editor can keep its arguments.
2. Choose **Arguments...**, type `red green`, and click **Keep**. The status line shows `The program is given: red green`.
3. Press F5. The program prints the command line that started it, which ends with `red green`.
4. Close the window and open the program again by holding Shift and double-clicking it. Its arguments are still `red green`.

## 5. Watching a loop in the debugger

```basic
n% = 27
steps% = 0
WHILE n% <> 1
  IF n% MOD 2 = 0 THEN n% = n% DIV 2 ELSE n% = 3 * n% + 1
  steps% += 1
ENDWHILE
PRINT "Steps: "; steps%
```

1. Click in the margin beside line 5, `steps% += 1`.
2. Press Ctrl-F5. The program stops there. The variables read `n% = 82    steps% = 0`.
3. Press F5 a few times, and watch `n%` and `steps%` change.
4. Press F10 to step a line at a time instead, from line 5 to line 6 and round the loop again.
5. Press Escape. The program stops, and the `>` prompt has its variables, so type `PRINT n%, steps%`.
6. Click the mark to remove it, and press F5. The program prints `Steps: 111`.
