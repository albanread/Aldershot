# Starting

## Opening the editor

Double-clicking a BASIC program runs it, as on RISC OS. To open the editor, use one of these methods:

| To | Do this |
|---|---|
| Start a new program | Double-click `!BASIC`. Click MENU on its window and choose **Program**, **New program in the editor** |
| Edit a program in the filer | Hold Shift and double-click it |
| Edit the program that a `!BASIC` window runs | Choose **Program**, **Edit this program** from that window's menu |
| Start another new program from the editor | Choose **File**, **New program** |

Each program has its own editor window and its own BASIC, so two editors never share variables or a screen.

## A first program

1. Open a new program, as above. The window's status line shows `A new program. F5 runs it; F3 saves it`.
2. Type these lines at the left:

   ```basic
   INPUT "What is your name"; name$
   FOR i% = 1 TO 3
     PRINT "Hello, "; name$
   NEXT
   ```

   Keywords, strings and numbers are each coloured differently as you type. After two letters of a keyword a list offers it. Carry on typing, or press Return to accept it.
3. Press F5. The program runs on the screen at the right, which now has the input focus. Type your name there and press Return. The program prints three lines.
4. The program has ended, and BASIC's `>` prompt is on the screen. Type `PRINT i%` there and press Return. It prints `4`, the value the loop left.
5. Press F3. The save box opens, because the program has no name yet. Type a name, such as `Hello`, and press Return, or drag the icon to a filer window.

The window's title now shows the program's name. A `*` after it means that there are unsaved changes.

## Next

[The window](02-the-window.md) describes each part of the window and its menu. [Worked examples](07-worked-examples.md) has five more programs to try.
