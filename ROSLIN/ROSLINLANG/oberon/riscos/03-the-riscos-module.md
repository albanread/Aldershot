# The RiscOS module

`Wimp` and `Files` do what most programs need. The module `RiscOS` has ROSLIN's own calls beneath them: commands, system variables, file types, and text as the desktop holds it. A program that imports it is linked to ROSLIN's library, as [Programs that stand alone](01-programs-that-stand-alone.md#its-library) says.

## Commands and files

| | |
|---|---|
| `Command(command, error)` | obeys a command, as at the * prompt. `error` is empty if it was done |
| `Expand(s, to)` | replaces the system variables in `s`, as in `"<Choices$Write>.Cards"` |
| `Path(name, path)` | gives Linux's name for a file, from its RISC OS name or its Linux name |
| `FileType(name)` | returns the file's type, or a number below 0 if it has none |
| `SetFileType(name, type, error)` | gives the file a type. `error` is empty if it was done |

`error`, `to` and `path` are arrays of `CHAR` that the call fills. This procedure makes a file into Text:

```
PROCEDURE MakeText (IN name: ARRAY OF CHAR);
  VAR error: ARRAY 256 OF CHAR;
BEGIN
  IF RiscOS.FileType(name) # 0FFFH THEN
    RiscOS.SetFileType(name, 0FFFH, error);
    IF error # "" THEN Out.String(error); Out.Ln END
  END
END MakeText;
```

## Text for C

C's text is made of bytes, with a zero byte at the end. These turn Oberon's text into it and back, for a procedure declared with [`[ccall]`](02-calling-c.md).

| | |
|---|---|
| `Utf8(s)` | returns `s` as UTF-8, for file names and for text that is drawn |
| `Latin1(s)` | returns `s` in the desktop's alphabet, for titles, menus, buttons and fields |
| `ToText(p)` | returns the text that C gave, as a `Text` of any length |
| `GetText(p, s)` | the same into an array. What does not fit is left out |

`Utf8` and `Latin1` return `Bytes`, which can be passed as an `ARRAY OF SHORTCHAR`. C's text has the type `CString`, and what a call returns is good until the next call. Copy it with `ToText` first.

## The desktop

| | |
|---|---|
| `Report(message, title, buttons)` | shows the error box. `buttons` is `ok`, `cancel` or `ok + cancel`, and it returns the one chosen |
| `PassKey(key)` | passes on a key for which the program has no use, so that F12 still works. `Wimp` does this itself |

## Drawing

A [`Wimp.View`](../desktop/03-drawing.md) draws with its `Canvas`. A program that uses `Declaritive` itself, without `Wimp`, draws with these, and only inside its `Painter`. Positions are in OS units, with y increasing upwards.

| | |
|---|---|
| `RGB(red, green, blue)` | returns a colour, each part from 0 to 255. `black` and `white` are two |
| `PaintRect(x0, y0, x1, y1, colour)` | a filled rectangle, up to `x1` and `y1` and not including them |
| `PaintLine(x0, y0, x1, y1, colour)` | a line |
| `PaintTriangle(x0, y0, x1, y1, x2, y2, colour)` | filled |
| `PaintCircle(x, y, radius, colour, filled)` | filled if `filled` is `TRUE`, or the outline |
| `PaintText(x, y, s, font, colour)` | text, with the left end of its line at that position |
| `PaintSprite(name, x, y)` | one of the desktop's sprites, with its bottom left at that position |
| `Font(name, size)` | returns a font by its name and its size in points, as in `Font("Trinity.Medium", 12)`. 0 is the desktop's font |
| `TextWidth(s, font)` | returns the width that the text would have |

## Declaritive

`Wimp` is written with the module `Declaritive`, which has [Declaritive's own calls](../../declaritive/reference/01-the-calls-in-each-language.md). A program may use it in place of `Wimp`. A window is then a description in JSON, and the program has its own loop:

```
Declaritive.Start("Greeting");
w := Declaritive.Create(spec);
REPEAT
  Declaritive.Poll(e);
  IF (e.kind = Declaritive.click) & (e.id = "greet") THEN
    Declaritive.Set(w, "said", "text", "Hello")
  END
UNTIL (Declaritive.error # "") OR (e.kind = Declaritive.quit)
  OR (e.kind = Declaritive.close);
Declaritive.Stop
```

`e` is a `Declaritive.Event`, with the fields `kind`, `window`, `name`, `id`, `value`, `number`, `x` and `y`. After any call `Declaritive.error` says why it could not be done, and is empty if it was.

| | |
|---|---|
| `Load(file, id)` | returns the description of a window in a file of layouts, for `Create` |
| `Open(w, how)`, `Close(w)`, `Delete(w)` | `how` is 0, `centred`, `atPointer` or `asMenu` |
| `Set(w, id, property, value)` | sets a property. `SetUtf8` is for rich text, drawings and JSON, and `SetQuiet` sets one that no link hears of |
| `Get(w, id, property)`, `GetInt(w, id, property)` | return a property, as text and as a number |
| `Update(w, spec)`, `Patch(w, json)` | give the window a new description, and set many properties at once |
| `SetModel(w, name, value)`, `GetModel(w, name)` | a model's value |
| `Focus(w, id)` | puts the caret in a field |
| `SetPainter(name, p, context)` | names a procedure that draws a surface or a picture |

## See also

- [Calling C and RISC OS](02-calling-c.md), for calls that are in neither module
- [Declaritive and !Glazier](../../declaritive/README.md): every control, with an example
