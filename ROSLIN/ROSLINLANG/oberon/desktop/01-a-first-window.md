# A first window

A desktop program has an icon on the icon bar and windows that contain controls. The module `Wimp` does most of the work. The program defines what is in its window, and what happens when the user does something.

## Counter

```oberon
MODULE Counter;
  IMPORT Wimp;

  CONST Name* = "Counter"; Purpose* = "Counts things";

  TYPE
    App = POINTER TO RECORD (Wimp.Application) END;
    Main = POINTER TO RECORD (Wimp.Window)
      n: INTEGER;
      total: Wimp.Label
    END;

  VAR app: App;

  (* What is in the window *)
  PROCEDURE (w: Main) Build;
  BEGIN
    w.SetTitle("Counter");
    w.total := w.Label("0");
    w.Row; w.Button("Add one", "add"); w.Button("Start again", "clear"); w.End
  END Build;

  (* A button was pressed *)
  PROCEDURE (w: Main) Do (IN command: ARRAY OF CHAR);
  BEGIN
    IF command = "add" THEN INC(w.n)
    ELSIF command = "clear" THEN w.n := 0
    END
  END Do;

  (* What the window must now show *)
  PROCEDURE (w: Main) Update;
  BEGIN
    w.total.PutInt(w.n); w.Enable("clear", w.n > 0)
  END Update;

  (* The program begins *)
  PROCEDURE (a: App) Start;
    VAR w: Main;
  BEGIN
    NEW(w); w.Open
  END Start;

BEGIN
  NEW(app); app.Run(Name, Purpose, 0)
END Counter.
```

Press F5 to run it. Ctrl-F6 builds the application `!Counter`, which runs without `!Oberon`.

`Main` is the program's own window. It [extends](../language/08-extending-records.md) `Wimp.Window`, so it is a window that also has the program's `n` and `total`. `Wimp.Window` has procedures that do nothing, and `Main` replaces three of them. `Wimp` calls them when they are needed.

| | Is called |
|---|---|
| `Build` | once, when the window is opened for the first time |
| `Do` | for each command |
| `Update` | after anything has happened in the window |

**A command is a word.** `w.Button("Add one", "add")` creates a button with the text "Add one" that sends the command `add`. A menu entry can send the same command, and so can a key.

**`Update` is the one place that says what is shown.** `Do` changes `n` and nothing else. `Update` then shows `n` in the window, and shades "Start again" when there is nothing to clear. Because it is called every time, it cannot be forgotten. Setting a control to the value it already has does nothing, so the window does not flicker.

`Run` starts the program, and returns when the user chooses Quit from its icon's menu. If the window is closed, clicking on the icon opens it again.

## Fields

This program converts degrees as they are typed. It needs no command. `Update` is enough, because typing in a field is an event in the window.

```oberon
MODULE Degrees;
  IMPORT Wimp;

  CONST Name* = "Degrees"; Purpose* = "Celsius and Fahrenheit";

  TYPE
    App = POINTER TO RECORD (Wimp.Application) END;
    Main = POINTER TO RECORD (Wimp.Window)
      degrees: Wimp.Field;
      from: Wimp.Choice;
      answer: Wimp.Label
    END;

  VAR app: App;

  PROCEDURE (w: Main) Build;
  BEGIN
    w.SetTitle("Degrees");
    w.Form;
      w.degrees := w.Field("Degrees", 10); w.from := w.Choice("From", "Celsius|Fahrenheit");
    w.End;
    w.answer := w.Label("")
  END Build;

  PROCEDURE (w: Main) Update;
    VAR x: REAL; ok: BOOLEAN;
  BEGIN
    w.degrees.GetReal(x, ok);
    IF ~ok THEN w.answer.Put("Type a number")
    ELSIF w.from.Index() = 0 THEN w.answer.PutReal(x * 9 / 5 + 32, 1)
    ELSE w.answer.PutReal((x - 32) * 5 / 9, 1)
    END
  END Update;

  PROCEDURE (a: App) Start;
    VAR w: Main;
  BEGIN
    NEW(w); w.Open
  END Start;

BEGIN
  NEW(app); app.Run(Name, Purpose, 0)
END Degrees.
```

`GetReal` returns a number, and `ok` is `FALSE` if the field does not contain one. The user can type anything, so a program must always check `ok`.

[Documents](02-documents.md) continues from here. [Controls](04-controls.md) describes all the controls.
