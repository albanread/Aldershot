# A tutorial

This chapter presents four small programs. The first prints text, the second reads input and uses procedures, the third splits a program into modules and handles an exception, and the fourth opens a desktop window. Each step can be typed into the IDE and run with F5.

## Step 1: a program that prints

Double-click `!Modula2`. The IDE opens with a short program. Replace it with this one:

```modula2
MODULE Table;
(* Prints a multiplication table *)
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteCard;

CONST Size = 6;
VAR row, col: CARDINAL;

BEGIN
  WriteString("Multiplication table"); WriteLn;
  FOR row := 1 TO Size DO
    FOR col := 1 TO Size DO
      WriteCard(row * col, 4)
    END;
    WriteLn
  END
END Table.
```

Press F5. The output pane shows six rows of numbers, and the status line shows `Finished`.

The parts of the program are:

- `MODULE Table;` starts a [program module](../glossary.md#p). The name after `END` at the bottom must be the same, and the module ends with a full stop.
- `(* ... *)` is a comment. Comments may be nested.
- `FROM STextIO IMPORT WriteString, WriteLn;` makes two procedures of the library module `STextIO` available by their plain names.
- `CONST`, `VAR` and the statements between `BEGIN` and `END` are the module's declarations and its body.
- `WriteCard(row * col, 4)` writes a [`CARDINAL`](../language/03-types.md#cardinal) right-aligned in a field of 4 characters.

Reserved words such as `MODULE`, `BEGIN` and `FOR` are written in capitals. Modula-2 is case-sensitive, so `begin` is an ordinary identifier, not the word `BEGIN`.

Change `Size` to `12` and press F5 again. Then make a mistake on purpose: delete the semicolon after `WriteLn` in the inner loop's line. F5 now reports an error, moves the caret to its line, and shows `Error at line N` on the status line.

## Step 2: input and procedures

This program asks for numbers and prints their total and average. It shows a procedure with a `VAR` parameter, a function procedure, a `LOOP` with `EXIT`, and the read result.

```modula2
MODULE Average;
FROM STextIO IMPORT WriteString, WriteLn, SkipLine;
FROM SWholeIO IMPORT ReadInt, WriteInt;
FROM SRealIO IMPORT WriteFixed;
IMPORT SIOResult, IOConsts;

PROCEDURE ReadNumber (VAR n: INTEGER): BOOLEAN;
(* reads a number on a line of its own; FALSE at an empty line *)
BEGIN
  ReadInt(n);
  IF SIOResult.ReadResult() = IOConsts.allRight THEN
    SkipLine; RETURN TRUE
  END;
  SkipLine; RETURN FALSE
END ReadNumber;

PROCEDURE Mean (total, count: INTEGER): REAL;
BEGIN
  RETURN FLOAT(total) / FLOAT(count)
END Mean;

VAR n, total, count: INTEGER;

BEGIN
  total := 0; count := 0;
  WriteString("Type numbers, one to a line, and an empty line to finish."); WriteLn;
  LOOP
    WriteString("> ");
    IF NOT ReadNumber(n) THEN EXIT END;
    INC(total, n); INC(count)
  END;
  IF count > 0 THEN
    WriteString("Total "); WriteInt(total, 1); WriteLn;
    WriteString("Average "); WriteFixed(Mean(total, count), 2, 1); WriteLn
  END
END Average.
```

Press F5 and type numbers into the output pane, pressing Return after each. An empty line ends the input.

Points to notice:

- The procedures are declared before the body that calls them.
- `ReadNumber` returns a `BOOLEAN` and returns the number through its `VAR` parameter `n`.
- `FLOAT` converts an `INTEGER` to a `REAL`. Standard Modula-2 does not mix whole and real numbers in one expression. This compiler converts a whole operand to `REAL` when the other is real, but an explicit `FLOAT` keeps the program portable and clear.
- `INC(total, n)` adds `n` to `total`.

## Step 3: a module of your own and an exception

Large programs are split into modules. A module of your own has two files: a definition module, which lists what other modules may use, and an implementation module, which contains the code.

Create a directory for the program, for example `$.Programs.Stack`, with two subdirectories, `def` and `mod`. Save the following three files there.

`def.Stacks` (type &A7C):

```modula2
DEFINITION MODULE Stacks;
(* A stack of whole numbers. Pop on an empty stack raises an exception. *)

TYPE Stack;                     (* opaque: its contents are hidden *)

PROCEDURE New (): Stack;
PROCEDURE Push (s: Stack; n: INTEGER);
PROCEDURE Pop (s: Stack): INTEGER;
PROCEDURE IsEmptyError (): BOOLEAN;

END Stacks.
```

`mod.Stacks` (type &A7B):

```modula2
IMPLEMENTATION MODULE Stacks;
IMPORT EXCEPTIONS;

CONST Max = 100;
TYPE Stack = POINTER TO RECORD
       items: ARRAY [1..Max] OF INTEGER;
       top: CARDINAL
     END;

VAR empty: EXCEPTIONS.ExceptionSource;

PROCEDURE New (): Stack;
VAR s: Stack;
BEGIN
  NEW(s); s^.top := 0; RETURN s
END New;

PROCEDURE Push (s: Stack; n: INTEGER);
BEGIN
  INC(s^.top); s^.items[s^.top] := n
END Push;

PROCEDURE Pop (s: Stack): INTEGER;
BEGIN
  IF s^.top = 0 THEN
    EXCEPTIONS.RAISE(empty, 1, "Stacks.Pop: the stack is empty")
  END;
  DEC(s^.top);
  RETURN s^.items[s^.top + 1]
END Pop;

PROCEDURE IsEmptyError (): BOOLEAN;
BEGIN
  RETURN EXCEPTIONS.IsCurrentSource(empty)
END IsEmptyError;

BEGIN
  EXCEPTIONS.AllocateSource(empty)
END Stacks.
```

`Reverse` (type &A7B), the program:

```modula2
MODULE Reverse;
IMPORT Stacks, EXCEPTIONS;
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteInt;

VAR s: Stacks.Stack; i: INTEGER;

PROCEDURE Drain;
VAR msg: ARRAY [0..79] OF CHAR;
BEGIN
  LOOP WriteInt(Stacks.Pop(s), 4) END
EXCEPT
  WriteLn;
  IF Stacks.IsEmptyError() THEN
    EXCEPTIONS.GetMessage(msg);
    WriteString("Stopped: "); WriteString(msg); WriteLn
  END;
  RETURN
END Drain;

BEGIN
  s := Stacks.New();
  FOR i := 1 TO 5 DO Stacks.Push(s, i * 10) END;
  Drain
END Reverse.
```

Open `Reverse` in the IDE and press F5. The output is:

```
  50  40  30  20  10
Stopped: Stacks.Pop: the stack is empty
```

How it works:

1. The compiler finds `Stacks` in the program's directory as `def.Stacks` and `mod.Stacks`. [Source files and the search path](03-source-files.md) lists the other layouts it accepts.
2. `TYPE Stack;` in the definition module is an [opaque type](../glossary.md#o). Programs can hold and pass a `Stack` but cannot see inside it. The implementation module declares it as a pointer.
3. The body of `Stacks` runs before the program's body, and allocates the module's [exception source](../glossary.md#e).
4. `Drain` loops until `Pop` raises the exception. The `EXCEPT` part of `Drain` handles it, and `RETURN` ends `Drain` normally.

Remove the `EXCEPT` part and run the program again. The exception is now unhandled, so the run-time system reports it and the program ends with exit status 1. The source number in the report depends on how many exception sources the program's modules have allocated:

```
unhandled exception in Reverse: source 3 number 1: Stacks.Pop: the stack is empty
Modula-2: the program stopped with an error
```

## Step 4: a desktop window

The `Declaritive` module creates desktop windows from a description in JSON. This program shows a window with a field and two buttons, and counts the clicks.

```modula2
MODULE Clicker;
IMPORT Declaritive;
FROM Declaritive IMPORT Event, Is;
FROM WholeStr IMPORT IntToStr;

VAR w: Declaritive.Window; e: Event; done: BOOLEAN;
    clicks: INTEGER; n: ARRAY [0..63] OF CHAR;

BEGIN
  Declaritive.Init("Clicker");
  Declaritive.Add("{'type':'window','id':'main','title':'Clicker','body':");
  Declaritive.Add("{'type':'form','children':[");
  Declaritive.Add("{'type':'text','id':'count','label':'Clicks','text':'0'},");
  Declaritive.Add("{'type':'row','children':[");
  Declaritive.Add("{'type':'button','id':'more','text':'Click me'},");
  Declaritive.Add("{'type':'button','id':'quit','text':'Quit'}]}]}}");
  w := Declaritive.Create();
  clicks := 0; done := FALSE;
  WHILE NOT done DO
    IF Declaritive.Poll(e) THEN
      CASE e.kind OF
        Declaritive.Click:
          IF Is(e.id, "more") THEN
            INC(clicks); IntToStr(clicks, n);
            Declaritive.Set(w, "count", "text", n)
          ELSIF Is(e.id, "quit") THEN
            done := TRUE
          END
      | Declaritive.Close, Declaritive.Quit:
          done := TRUE
      ELSE
      END
    END
  END;
  Declaritive.CloseDown
END Clicker.
```

Run it with F5. The window opens on the desktop. Each click on Click me updates the count, and Quit or the close icon ends the program.

The program becomes a [Wimp task](../glossary.md#w) when it calls `Declaritive.Init`. From then on it must call `Declaritive.Poll` regularly, because the desktop waits for it. [Declaritive windows](../riscos/03-declaritive.md) describes the module and the events.

## Where to go next

- [The example programs](09-examples.md) shows more complete programs.
- [Statements](../language/06-statements.md) and [Types](../language/03-types.md) describe the language.
- [Text input and output](../library/03-text-io.md) and [Strings and conversions](../library/06-strings-and-conversions.md) describe the library modules that most programs use.
- [SWIs](../riscos/01-swis.md) shows how to call RISC OS directly.
