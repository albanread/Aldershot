# Other modules

The shared library also contains a text-screen model, a small scripting language, sound synthesis, music notation and path handling. Some of these modules were written for the compiler's Windows and macOS builds. This chapter states, for each module, what works on ROSLIN.

| Module | On ROSLIN |
|---|---|
| `Terminal` | Works. It is a model of a text screen held in memory, and draws nothing itself. |
| `Ptcl` | Works. |
| `Audio` | Works. It computes sound samples in memory, but does not play them. |
| `Abc` | Works. It converts music notation into a list of timed events. |
| `WavFile` | Does not compile, because its implementation imports the module `Proc`, which the ROSLIN library does not contain. |
| `SmfFile` | Does not compile, for the same reason. |
| `PathStr` | Works, but handles Windows paths with `\` and drive letters, not RISC OS names. |

## Terminal

`Terminal` holds a grid of character cells, each with a character and 24-bit foreground and background colours, together with a cursor, a menu bar along the top row with drop-down menus, a status bar along the bottom row, text windows and one-line input fields. A program changes the model, reads the cells back, and draws them in any way it likes, for example with `GamePane.Text`. Colours are `0RRGGBBH` values, and coordinates are a column and a row counted from 0 at the top left.

Several independent models can exist. The procedures without an `Instance` parameter work on the current model, which `Use` selects. A default model exists from the start.

### Terminal colour constants

| Constant | Value | Constant | Value |
|---|---|---|---|
| `Black` | 000000H | `Gray` | 808080H |
| `Maroon` | 800000H | `Red` | 0FF0000H |
| `Green` | 008000H | `Lime` | 00FF00H |
| `Olive` | 808000H | `Yellow` | 0FFFF00H |
| `Navy` | 000080H | `Blue` | 0000FFH |
| `Purple` | 800080H | `Fuchsia` | 0FF00FFH |
| `Teal` | 008080H | `Aqua` | 00FFFFH |
| `Silver` | 0C0C0C0H | `White` | 0FFFFFFH |

### Terminal.Create

```
PROCEDURE Create (cols, rows: CARDINAL): Instance;
```

Creates a new model of the given size. It does not become current.

### Terminal.Use

```
PROCEDURE Use (i: Instance);
```

Makes `i` the current model. `NIL` selects the default model.

### Terminal.Free

```
PROCEDURE Free (VAR i: Instance);
```

Frees a model and sets `i` to `NIL`. The default model is never freed.

### Terminal.CellCharOf

```
PROCEDURE CellCharOf (i: Instance; col, row: CARDINAL): CHAR;
```

The character of a cell of model `i`.

### Terminal.CellFgOf

```
PROCEDURE CellFgOf (i: Instance; col, row: CARDINAL): Colour;
```

The foreground colour of a cell of model `i`.

### Terminal.CellBgOf

```
PROCEDURE CellBgOf (i: Instance; col, row: CARDINAL): Colour;
```

The background colour of a cell of model `i`.

### Terminal.Init

```
PROCEDURE Init (cols, rows: CARDINAL);
```

Sets the size of the current model and clears it.

### Terminal.SetSize

```
PROCEDURE SetSize (cols, rows: CARDINAL);
```

Changes the size without clearing the cells. Cells that a larger size exposes are blank.

### Terminal.Cols

```
PROCEDURE Cols (): CARDINAL;
```

The number of columns.

### Terminal.Rows

```
PROCEDURE Rows (): CARDINAL;
```

The number of rows.

### Terminal.Clear

```
PROCEDURE Clear;
```

Fills the grid with spaces in the current colours and moves the cursor to the top left.

### Terminal.SetColour

```
PROCEDURE SetColour (fg, bg: Colour);
```

Sets the colours for later output.

### Terminal.Fg

```
PROCEDURE Fg (): Colour;
```

The current foreground colour.

### Terminal.Bg

```
PROCEDURE Bg (): Colour;
```

The current background colour.

### Terminal.GotoXY

```
PROCEDURE GotoXY (col, row: CARDINAL);
```

Moves the cursor.

### Terminal.WhereX

```
PROCEDURE WhereX (): CARDINAL;
```

The cursor's column.

### Terminal.WhereY

```
PROCEDURE WhereY (): CARDINAL;
```

The cursor's row.

### Terminal.Put

```
PROCEDURE Put (ch: CHAR);
```

Writes a character at the cursor and advances the cursor, wrapping at the right edge and scrolling at the bottom. `CHR(10)` starts a new line and `CHR(13)` returns to the left edge.

### Terminal.Write

```
PROCEDURE Write (s: ARRAY OF CHAR);
```

Writes a string as `Put` does.

### Terminal.WriteAt

```
PROCEDURE WriteAt (col, row: CARDINAL; s: ARRAY OF CHAR);
```

Writes a string at a position.

### Terminal.WriteColAt

```
PROCEDURE WriteColAt (col, row: CARDINAL; fg, bg: Colour; s: ARRAY OF CHAR);
```

Writes a string at a position in the given colours.

### Terminal.Fill

```
PROCEDURE Fill (col, row, w, h: CARDINAL; ch: CHAR; fg, bg: Colour);
```

Fills a rectangle of cells.

### Terminal.HLine

```
PROCEDURE HLine (col, row, len: CARDINAL; ch: CHAR; fg, bg: Colour);
```

Fills a horizontal run of cells.

### Terminal.VLine

```
PROCEDURE VLine (col, row, len: CARDINAL; ch: CHAR; fg, bg: Colour);
```

Fills a vertical run of cells.

### Terminal.Box

```
PROCEDURE Box (col, row, w, h: CARDINAL; fg, bg: Colour);
```

Draws a border of line-drawing characters.

### Terminal.CellChar

```
PROCEDURE CellChar (col, row: CARDINAL): CHAR;
```

The character of a cell of the current model.

### Terminal.CellFg

```
PROCEDURE CellFg (col, row: CARDINAL): Colour;
```

The foreground colour of a cell.

### Terminal.CellBg

```
PROCEDURE CellBg (col, row: CARDINAL): Colour;
```

The background colour of a cell.

### Terminal.SetStatus

```
PROCEDURE SetStatus (s: ARRAY OF CHAR);
```

Writes the status bar on the bottom row, white on navy.

### Terminal.SetStatusColour

```
PROCEDURE SetStatusColour (s: ARRAY OF CHAR; fg, bg: Colour);
```

Writes the status bar in the given colours.

### Terminal.MenuClear

```
PROCEDURE MenuClear;
```

Removes every menu from the menu bar.

### Terminal.MenuAdd

```
PROCEDURE MenuAdd (title: ARRAY OF CHAR);
```

Adds a menu title to the bar.

### Terminal.MenuCount

```
PROCEDURE MenuCount (): CARDINAL;
```

The number of menus.

### Terminal.MenuRender

```
PROCEDURE MenuRender;
```

Draws the menu bar, and the open drop-down menu if there is one, into the cells.

### Terminal.MenuSetFocus

```
PROCEDURE MenuSetFocus (on: BOOLEAN);
```

Sets whether the selected title is shown highlighted.

### Terminal.MenuSelect

```
PROCEDURE MenuSelect (index: CARDINAL);
```

Selects a menu.

### Terminal.MenuSelected

```
PROCEDURE MenuSelected (): CARDINAL;
```

The selected menu.

### Terminal.MenuNext

```
PROCEDURE MenuNext (): BOOLEAN;
```

Moves the selection right to the next enabled menu. Returns `TRUE` if it moved.

### Terminal.MenuPrev

```
PROCEDURE MenuPrev (): BOOLEAN;
```

Moves the selection left. Returns `TRUE` if it moved.

### Terminal.MenuTitle

```
PROCEDURE MenuTitle (index: CARDINAL; VAR s: ARRAY OF CHAR);
```

The title of a menu.

### Terminal.MenuSetTitle

```
PROCEDURE MenuSetTitle (index: CARDINAL; title: ARRAY OF CHAR);
```

Changes the title of a menu.

### Terminal.MenuInsert

```
PROCEDURE MenuInsert (index: CARDINAL; title: ARRAY OF CHAR);
```

Inserts a menu before `index`.

### Terminal.MenuRemove

```
PROCEDURE MenuRemove (index: CARDINAL);
```

Removes a menu.

### Terminal.MenuEnable

```
PROCEDURE MenuEnable (index: CARDINAL; on: BOOLEAN);
```

Enables or disables a menu. A disabled menu is dimmed and skipped.

### Terminal.MenuEnabled

```
PROCEDURE MenuEnabled (index: CARDINAL): BOOLEAN;
```

Whether a menu is enabled.

### Terminal.MenuAddItem

```
PROCEDURE MenuAddItem (menu: CARDINAL; text: ARRAY OF CHAR);
```

Adds an item to a menu's drop-down list.

### Terminal.MenuItemCount

```
PROCEDURE MenuItemCount (menu: CARDINAL): CARDINAL;
```

The number of items in a menu.

### Terminal.MenuItemText

```
PROCEDURE MenuItemText (menu, item: CARDINAL; VAR s: ARRAY OF CHAR);
```

The text of an item.

### Terminal.MenuSetItem

```
PROCEDURE MenuSetItem (menu, item: CARDINAL; text: ARRAY OF CHAR);
```

Changes the text of an item.

### Terminal.MenuClearItems

```
PROCEDURE MenuClearItems (menu: CARDINAL);
```

Removes every item from a menu.

### Terminal.MenuOpen

```
PROCEDURE MenuOpen;
```

Opens the selected menu's drop-down list. The cells beneath are saved.

### Terminal.MenuClose

```
PROCEDURE MenuClose;
```

Closes the drop-down list and restores the cells beneath.

### Terminal.MenuIsOpen

```
PROCEDURE MenuIsOpen (): BOOLEAN;
```

Whether a drop-down list is open.

### Terminal.MenuItemSelected

```
PROCEDURE MenuItemSelected (): CARDINAL;
```

The highlighted item of the open list.

### Terminal.MenuItemSelect

```
PROCEDURE MenuItemSelect (item: CARDINAL);
```

Highlights an item.

### Terminal.MenuItemNext

```
PROCEDURE MenuItemNext (): BOOLEAN;
```

Moves the highlight down.

### Terminal.MenuItemPrev

```
PROCEDURE MenuItemPrev (): BOOLEAN;
```

Moves the highlight up.

### Terminal.MenuBarHit

```
PROCEDURE MenuBarHit (col: CARDINAL): CARDINAL;
```

The menu whose title is at column `col` of the top row, or `MAX(CARDINAL)`.

### Terminal.MenuPopupHit

```
PROCEDURE MenuPopupHit (col, row: CARDINAL): CARDINAL;
```

The item of the open list at a cell, or `MAX(CARDINAL)`.

### Terminal.Event

```
TYPE EventKind = (EvNone, EvMenuMove, EvMenuOpen, EvMenuClose, EvMenuItem,
                  EvFieldChange, EvSubmit, EvCancel, EvKey);
     Event = RECORD kind: EventKind; menu, item: CARDINAL; ch: CHAR END;
```

An event that the key handlers post: the menu selection moved, a list opened or closed, an item was chosen, a field changed, Return or Escape in a field, or a key that nothing used.

### Terminal key codes

```
CONST KeyNone = 0; KeyChar = 1; KeyEnter = 2; KeyEsc = 3; KeyTab = 4; KeyBack = 5; KeyDelete = 6;
      KeyLeft = 7; KeyRight = 8; KeyUp = 9; KeyDown = 10; KeyHome = 11; KeyEnd = 12;
```

The key codes that `HandleKey` and `FieldHandleKey` accept. `KeyChar` is a printable character, passed in `ch`.

### Terminal.PostEvent

```
PROCEDURE PostEvent (kind: EventKind; menu, item: CARDINAL; ch: CHAR);
```

Adds an event to the queue.

### Terminal.NextEvent

```
PROCEDURE NextEvent (VAR e: Event): BOOLEAN;
```

Removes the next event from the queue. Returns `FALSE`, with `e.kind` = `EvNone`, if the queue is empty.

### Terminal.HasEvent

```
PROCEDURE HasEvent (): BOOLEAN;
```

Whether the queue contains an event.

### Terminal.ClearEvents

```
PROCEDURE ClearEvents;
```

Empties the queue.

### Terminal.HandleKey

```
PROCEDURE HandleKey (key: CARDINAL; ch: CHAR): BOOLEAN;
```

Moves the menu bar or the open list according to a key, and posts events. Returns `TRUE` if the key was used. Otherwise, pass the key to the field that has the focus.

### Terminal.TextWin

```
TYPE TextWin = RECORD x, y, w, h: CARDINAL; cx, cy: CARDINAL; fg, bg: Colour END;
```

A text window, which is a rectangle of the grid with its own cursor and colours.

### Terminal.WinOpen

```
PROCEDURE WinOpen (VAR tw: TextWin; x, y, w, h: CARDINAL; fg, bg: Colour);
```

Sets up a text window.

### Terminal.WinClear

```
PROCEDURE WinClear (VAR tw: TextWin);
```

Clears the window.

### Terminal.WinBox

```
PROCEDURE WinBox (VAR tw: TextWin);
```

Draws a border on the window's edge.

### Terminal.WinGotoXY

```
PROCEDURE WinGotoXY (VAR tw: TextWin; col, row: CARDINAL);
```

Moves the window's cursor, relative to the window.

### Terminal.WinPut

```
PROCEDURE WinPut (VAR tw: TextWin; ch: CHAR);
```

Writes a character in the window, wrapping inside it.

### Terminal.WinWrite

```
PROCEDURE WinWrite (VAR tw: TextWin; s: ARRAY OF CHAR);
```

Writes a string in the window.

### Terminal.Field

```
TYPE Field = RECORD x, y, width: CARDINAL; buf: ARRAY [0..255] OF CHAR; len, caret: CARDINAL; fg, bg: Colour END;
```

A one-line input field of up to 256 characters.

### Terminal.FieldInit

```
PROCEDURE FieldInit (VAR f: Field; x, y, width: CARDINAL; fg, bg: Colour);
```

Sets up an empty field.

### Terminal.FieldSet

```
PROCEDURE FieldSet (VAR f: Field; s: ARRAY OF CHAR);
```

Sets the field's text.

### Terminal.FieldKey

```
PROCEDURE FieldKey (VAR f: Field; ch: CHAR): BOOLEAN;
```

Passes a character to the field. `CHR(8)` deletes backwards. Returns `TRUE` if the field used it.

### Terminal.FieldText

```
PROCEDURE FieldText (f: Field; VAR s: ARRAY OF CHAR);
```

The field's text.

### Terminal.FieldRender

```
PROCEDURE FieldRender (VAR f: Field);
```

Draws the field and its caret into the grid.

### Terminal.FieldLeft

```
PROCEDURE FieldLeft (VAR f: Field): BOOLEAN;
```

Moves the caret left.

### Terminal.FieldRight

```
PROCEDURE FieldRight (VAR f: Field): BOOLEAN;
```

Moves the caret right.

### Terminal.FieldHome

```
PROCEDURE FieldHome (VAR f: Field);
```

Moves the caret to the start.

### Terminal.FieldEnd

```
PROCEDURE FieldEnd (VAR f: Field);
```

Moves the caret to the end.

### Terminal.FieldDelete

```
PROCEDURE FieldDelete (VAR f: Field): BOOLEAN;
```

Deletes the character at the caret.

### Terminal.FieldClear

```
PROCEDURE FieldClear (VAR f: Field);
```

Empties the field.

### Terminal.FieldCaret

```
PROCEDURE FieldCaret (f: Field): CARDINAL;
```

The caret's position.

### Terminal.FieldLen

```
PROCEDURE FieldLen (f: Field): CARDINAL;
```

The length of the text.

### Terminal.FieldHandleKey

```
PROCEDURE FieldHandleKey (VAR f: Field; key: CARDINAL; ch: CHAR): BOOLEAN;
```

Applies a key code to the field and posts `EvFieldChange`, `EvSubmit` or `EvCancel`. Returns `TRUE` if the field changed or used the key.

```modula2
Terminal.Init(40, 12);
Terminal.SetColour(Terminal.White, Terminal.Navy); Terminal.Clear;
Terminal.MenuAdd("File"); Terminal.MenuAdd("Edit"); Terminal.MenuRender;
Terminal.WriteAt(2, 3, "Hello");
Terminal.SetStatus("Ready");
c := Terminal.CellChar(2, 3)        (* "H" *)
```

## Ptcl

`Ptcl` is a small command language in the manner of Tcl. A script is a sequence of commands, one to a line, and each is a command name followed by words. `$name` substitutes a variable, `[command]` the result of a command, `"..."` a string with substitutions and `{...}` a string without them. Everything is a string.

The language has the commands `set`, `puts`, `incr`, `expr`, `if`, `while` and `proc`. The program adds its own commands with `Register`. The limits are 64 variables, 48 commands, 24 procedures, 16 words to a command, names of 47 characters and values of 1023 characters. A `while` loop stops after 1000000 iterations.

### Ptcl.CmdProc

```
TYPE CmdProc = PROCEDURE (): BOOLEAN;
```

A command supplied by the program. It reads its words with `Arg` and `ArgInt`, sets its result with `Result`, and returns `FALSE` after `Fail` on an error.

### Ptcl.Reset

```
PROCEDURE Reset;
```

Discards every variable and procedure. Registered commands remain.

### Ptcl.Register

```
PROCEDURE Register (name: ARRAY OF CHAR; proc: CmdProc);
```

Adds a command, or replaces one of the same name.

### Ptcl.Argc

```
PROCEDURE Argc (): CARDINAL;
```

Inside a command, the number of words, including the command's name.

### Ptcl.Arg

```
PROCEDURE Arg (i: CARDINAL; VAR s: ARRAY OF CHAR);
```

Inside a command, word `i`. Word 0 is the command's name.

### Ptcl.ArgInt

```
PROCEDURE ArgInt (i: CARDINAL): INTEGER;
```

Inside a command, word `i` as a whole number, or 0.

### Ptcl.Result

```
PROCEDURE Result (s: ARRAY OF CHAR);
```

Sets the command's result.

### Ptcl.Fail

```
PROCEDURE Fail (msg: ARRAY OF CHAR);
```

Sets an error message. The command then returns `FALSE`.

### Ptcl.SetVar

```
PROCEDURE SetVar (name, val: ARRAY OF CHAR);
```

Sets a variable.

### Ptcl.GetVar

```
PROCEDURE GetVar (name: ARRAY OF CHAR; VAR val: ARRAY OF CHAR): BOOLEAN;
```

Supplies a variable's value, or returns `FALSE` if there is no such variable.

### Ptcl.Eval

```
PROCEDURE Eval (script: ARRAY OF CHAR; VAR out: ARRAY OF CHAR): BOOLEAN;
```

Runs a script. `out` receives the result of the last command, or the error message. Returns `FALSE` at the first command that fails.

```modula2
PROCEDURE Twice (): BOOLEAN;
VAR s: ARRAY [0..31] OF CHAR;
BEGIN
  WholeStr.IntToStr(2 * Ptcl.ArgInt(1), s); Ptcl.Result(s); RETURN TRUE
END Twice;
...
Ptcl.Register("twice", Twice);
Ptcl.SetVar("x", "21");
IF Ptcl.Eval("twice $x", out) THEN WriteString(out) END      (* 42 *)
```

## Audio

`Audio` computes sound effects and tones as sample buffers in memory, but plays nothing. The buffers are stereo, at 44100 samples a second, with values from -1 to 1. Its noise comes from a seeded generator, so the same seed always produces the same sound.

### Audio constants

```
CONST SampleRate = 44100; MaxSamples = 882000;
TYPE Waveform = (WSine, WSquare, WSaw, WTriangle, WNoise, WPulse);
```

`MaxSamples` is 10 seconds of stereo.

### Audio.Sound

```
TYPE Sound = RECORD sampleRate, channels, count: CARDINAL; duration: REAL; samples: PSampleBuf END;
```

A buffer of samples. `samples^[i]` for `i` from 0 to `count - 1` are the samples, with the two channels interleaved.

### Audio.InitEngine

```
PROCEDURE InitEngine (seed: CARDINAL);
```

Sets the seed of the noise generator. The default is 12345.

### Audio.NoteToFrequency

```
PROCEDURE NoteToFrequency (midi: INTEGER): REAL;
```

The frequency of a MIDI note number. Note 69 is 440 Hz.

### Audio.FreeSound

```
PROCEDURE FreeSound (VAR s: Sound);
```

Frees a sound's samples.

### Audio.Beep

```
PROCEDURE Beep (VAR s: Sound; freq, dur: REAL);
```

A beep of `freq` Hz lasting `dur` seconds. Each procedure below creates a new sound in `s`, which is freed later with `FreeSound`.

### Audio.Coin

```
PROCEDURE Coin (VAR s: Sound; dur: REAL);
```

A coin sound.

### Audio.Jump

```
PROCEDURE Jump (VAR s: Sound; dur: REAL);
```

A jump sound.

### Audio.Zap

```
PROCEDURE Zap (VAR s: Sound; dur: REAL);
```

A zap.

### Audio.Shoot

```
PROCEDURE Shoot (VAR s: Sound; dur: REAL);
```

A shot.

### Audio.Explode

```
PROCEDURE Explode (VAR s: Sound; size, dur: REAL);
```

An explosion of the given size.

### Audio.Powerup

```
PROCEDURE Powerup (VAR s: Sound; dur: REAL);
```

A power-up sound.

### Audio.Hurt

```
PROCEDURE Hurt (VAR s: Sound; dur: REAL);
```

A hurt sound.

### Audio.Click

```
PROCEDURE Click (VAR s: Sound; dur: REAL);
```

A click.

### Audio.Bang

```
PROCEDURE Bang (VAR s: Sound; dur: REAL);
```

A bang.

### Audio.Blip

```
PROCEDURE Blip (VAR s: Sound; pitch, dur: REAL);
```

A blip of the given pitch.

### Audio.Tone

```
PROCEDURE Tone (VAR s: Sound; freq, dur: REAL; wave: Waveform);
```

One oscillator of the given waveform with a default envelope. `WPulse` has a duty of 25%.

### Audio.Noise

```
PROCEDURE Noise (VAR s: Sound; kind: CARDINAL; dur: REAL);
```

Noise. A `kind` of 0 is white, 1 is pink and 2 is brown.

```modula2
Audio.InitEngine(1);
Audio.Coin(snd, 0.4);
WriteCard(snd.count, 1);          (* the number of samples *)
Audio.FreeSound(snd)
```

## Abc

`Abc` reads music in ABC notation and converts it into a list of MIDI events with times in milliseconds. It understands notes, octaves, accidentals, key signatures, note lengths, broken rhythm, ties, chords, tuplets, rests, bar lines, repeats, tempo, metre, inline fields and `%%MIDI program`. Unknown constructs are skipped. An upper-case `C` is MIDI note 48 and a lower-case `c` is note 60.

The game pane can play ABC tunes itself through the `GamePane_Tune` and `GamePane_Music` SWIs. See [The game pane](../riscos/04-gamepane.md#sound).

### Abc.Tune

```
CONST MaxEvents = 16384;
TYPE MidiEvent = RECORD timeMs: CARDINAL; status, chan, d1, d2: CARDINAL END;
     Tune = RECORD ev: ARRAY [0..MaxEvents-1] OF MidiEvent; count, bpm, endMs: CARDINAL END;
```

A tune, with its events in order of time, their number, the tempo in beats a minute and the time at which the last note ends. `status` is 90H for a note on, 80H for a note off, 0C0H for a program change and 0B0H for a control change.

### Abc.ParseTune

```
PROCEDURE ParseTune (text: ARRAY OF CHAR; VAR t: Tune): BOOLEAN;
```

Reads the ABC text into `t`. Returns `FALSE` only if the text has no notes.

```modula2
VAR t: Abc.Tune;
IF Abc.ParseTune("CDEF GABc|", t) THEN
  WriteCard(t.count, 1)
END
```

`Tune` is a large record, about 640 KB, so declare it as a module variable or allocate it with `NEW`, not as a local variable of a procedure that is called deeply.

## WavFile

`WavFile` reads and writes `Audio.Sound` buffers as WAV files. Its implementation imports the module `Proc`, which exists only in the macOS build, so a program that imports `WavFile` stops with `module "Proc" not found in search path`. It declares:

### WavFile.WriteWav

```
PROCEDURE WriteWav (path: ARRAY OF CHAR; VAR s: Sound; volume: REAL): BOOLEAN;
```

Would write `s` as 16-bit PCM.

### WavFile.ReadWav

```
PROCEDURE ReadWav (path: ARRAY OF CHAR; VAR s: Sound): BOOLEAN;
```

Would read a PCM WAV file.

## SmfFile

`SmfFile` writes an `Abc.Tune` as a Standard MIDI File. Like `WavFile`, its implementation needs the module `Proc`, so it does not compile on ROSLIN.

### SmfFile.WriteSmf

```
PROCEDURE WriteSmf (path: ARRAY OF CHAR; VAR t: Tune): BOOLEAN;
```

Would write `t` as a format 0 MIDI file with 480 ticks to a quarter note.

## PathStr

`PathStr` handles Windows path names as strings, without accessing the file system. It accepts `\` and `/` as separators and joins with `\`. RISC OS names use `.`, so this module is not suitable for them.

### PathStr.Join

```
PROCEDURE Join (a, b: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

`a`, `\` and `b`.

### PathStr.DirName

```
PROCEDURE DirName (path: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

The path up to its last separator, or the empty string.

### PathStr.BaseName

```
PROCEDURE BaseName (path: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

The last part of the path.

### PathStr.Ext

```
PROCEDURE Ext (path: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

The extension with its dot, or the empty string.

### PathStr.StripExt

```
PROCEDURE StripExt (path: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

The path without its extension.

### PathStr.ChangeExt

```
PROCEDURE ChangeExt (path, newExt: ARRAY OF CHAR; VAR out: ARRAY OF CHAR);
```

The path with its extension replaced.

### PathStr.IsSep

```
PROCEDURE IsSep (c: CHAR): BOOLEAN;
```

`TRUE` for `\` and `/`.

### PathStr.IsAbsolute

```
PROCEDURE IsAbsolute (path: ARRAY OF CHAR): BOOLEAN;
```

`TRUE` for a path with a drive letter, a network path that starts with `\\`, or a path that starts with `\`.

## See also

- [Data utilities](11-data-utilities.md)
- [The game pane](../riscos/04-gamepane.md)
