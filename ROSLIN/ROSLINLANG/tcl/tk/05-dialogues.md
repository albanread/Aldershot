# Dialogues, the clipboard and drag and drop

On ROSLIN, Tk's standard dialogues are the desktop's own: its error box, its colour picker, a RISC OS save box, and a drop box in place of an open dialogue, since RISC OS opens files by dragging them from the Filer. The clipboard is the desktop's, and files dragged from the Filer reach a Tk window through the `tkdnd` package. Each command returns what it returns on any Tk, so a Tk program written elsewhere needs no change. However, the user answers each dialogue in the RISC OS way.

| Command | On ROSLIN | Returns |
|---|---|---|
| `tk_messageBox` | The desktop's error box | The button chosen: `ok`, `cancel`, `yes`, `no`, `retry`, `abort` or `ignore` |
| `tk_chooseColor` | The desktop's colour picker | `#rrggbb`, or an empty string |
| `tk_getSaveFile` | A save box | A path, or an empty string |
| `tk_getOpenFile` | A drop box for a file | A path, or a list of paths with `-multiple 1`, or an empty string |
| `tk_chooseDirectory` | A drop box for a directory | A path, or an empty string |
| `tk_dialog` | Tk's own dialogue, in Tk's widgets | The number of the button chosen |

A path is the file's Linux name, with its file type after a comma, as in `/home/ada/Notes,fff`, as every ROSLIN program sees it. [riscos::name](../riscos/02-the-riscos-package.md#riscosname) converts it to a RISC OS name.

## tk_messageBox

```tcl
set r [tk_messageBox -type yesnocancel -icon question -title Notes \
           -message "Save the changes to Notes?" \
           -detail "They are lost if they are not saved."]
switch $r { yes save_file  no exit  cancel {} }
```

The box is the Wimp's error box, drawn by the desktop's look. Its parts are taken from the options:

| Option | In the box |
|---|---|
| `-icon` | Its kind: `error`, `info`, `warning` or `question` |
| `-type ok`, `-type okcancel` | The Wimp's own OK and Cancel. Return chooses OK and Escape chooses Cancel |
| The other `-type`s | Their buttons, such as Yes, No and Cancel, as the box's buttons |
| `-message` and `-detail` | The text, the detail after a blank line |
| `-title` | The box's title |

The box waits for an answer, and the program's other windows are still redrawn meanwhile.

## tk_chooseColor

```tcl
set c [tk_chooseColor -initialcolor #3060c0 -title "Line colour"]
if {$c ne ""} { .c itemconfigure line -fill $c }
```

The desktop's colour picker opens at the pointer, with the colour given, in its RGB, CMYK and HSV forms. It returns the colour chosen as `#rrggbb`, or an empty string if it is closed or None is chosen.

## tk_getSaveFile: the save box

```tcl
set f [tk_getSaveFile -initialfile Notes -title "Save the text"]
if {$f ne ""} {
    set h [open $f w]
    puts -nonewline $h [.t get 1.0 end-1c]
    close $h
}
```

A small window opens with the file's icon, its name in a writable field, and Save and Cancel, as a RISC OS program's save box has them. The icon is the desktop's for the file's type, which comes from its name's extension through ROSLIN's table of extensions, as `.txt` or `.png`, or from `-defaultextension`. To save:

- drag the icon to a directory's window in the Filer, which returns the path there with the name in the field;
- or type a full name, whose directory exists, and click Save or press Return.

The program then writes the file, as Tk programs do. Dragging the icon to another program's window does not save, and returns nothing. `-initialdir` inserts that directory before the name in the field. `-confirmoverwrite` is ignored, because dragging to the Filer is the RISC OS way of choosing a place.

## tk_getOpenFile and tk_chooseDirectory: the drop box

```tcl
set f [tk_getOpenFile -title "Open a text file" \
           -filetypes {{"Text files" {.txt}} {"All files" *}}]
if {$f ne ""} { load $f }
```

RISC OS has no open dialogue, because a file is opened by dragging it from the Filer to a program. `tk_getOpenFile` therefore opens a drop box, which contains "Drag a file here", the kinds of file asked for in words, a writable field, and Open and Cancel. A file dragged from a Filer window onto the box, or onto any of the program's windows while the box is open, fills the field, and Open returns it. A name may also be typed or pasted into the field.

| Option | In the drop box |
|---|---|
| `-filetypes` | Its kinds are listed in words. A dropped file without one of their extensions is refused with a line of text. |
| `-multiple 1` | Each file dropped is added to the field, and Open returns the list |
| `-initialdir` | That directory is opened in the Filer beside the box, which is the RISC OS way of showing where to start |
| `-title` | The box's title |

`tk_chooseDirectory` is the same box, asking for a directory dragged from the Filer.

Tk's own file chooser, a window that lists directories and files, is still available. It is used instead when `::tk::roslin::fileDialog` is set to `chooser`:

```tcl
set ::tk::roslin::fileDialog chooser
```

## The clipboard

Tk's clipboard is the desktop's. `clipboard append`, or `<<Copy>>` and `<<Cut>>`, which Ctrl-C and Ctrl-X generate in Tk's fields and text widgets, claims the clipboard for the program. Another program's paste then receives the text through the desktop's data transfer. `clipboard get`, or `<<Paste>>` with Ctrl-V, fetches another program's text, and waits at most three seconds for it.

```tcl
clipboard clear
clipboard append "Copied from Tk"
set got [clipboard get]
```

| | |
|---|---|
| Text sent to another program | Latin-1, with `?` for each character Latin-1 lacks, as the desktop's programs read it |
| Text taken from another program | Read as UTF-8 if it is valid UTF-8 with a character above 127, otherwise as Latin-1 |
| Other types of data | Not carried, because the desktop's clipboard holds only text for Tk |
| `PRIMARY`, X's selection | Kept inside the program, as on Windows. Selecting text does not offer it to other programs, and the middle button does not paste. |

## Files dropped on a window

```tcl
package require tkdnd
tkdnd::drop_target register .t DND_Files
bind .t <<Drop:DND_Files>> {load [lindex %D 0]}
```

`tkdnd` is ROSLIN's own package, with the drop side of TkDND's interface, the common Tk extension for drag and drop. A file dragged from the Filer onto a registered window, or onto a widget inside it, is passed to its binding.

| Code | In the `<<Drop:DND_Files>>` or `<<Drop>>` binding |
|---|---|
| `%D` | A list of the files' paths |
| `%W` | The window registered |
| `%T` | `DND_Files` |
| `%A` | `copy` |
| `%X`, `%Y` | Where the pointer was, on the screen |

When no registered window takes a dropped file, it is passed to `::tk::roslin::OpenDocument` with the file's path, if the program has that procedure, as macOS's Tk has `::tk::mac::OpenDocument`:

```tcl
proc ::tk::roslin::OpenDocument {path} { load $path }
```

These are not implemented: dragging out of Tk to another program (`tkdnd::drag_source` is an error), text saved from another program onto a Tk window, and a file of the program's type double-clicked in the Filer.

## See also

- [Windows and menus](04-windows-and-menus.md)
- [A Tk application](07-tkapp.md)
- [Names, files and variables](../riscos/03-names-files-variables.md)
