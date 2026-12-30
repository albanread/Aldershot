# A Tk application: !TkApp

`!TkApp` is a small Tk program built as a RISC OS application, intended to be copied. It is in the Samples directory, as `Examples.Tcl.!TkApp`, beside `!Jotter`. When double-clicked, it opens a window with a text area and the desktop's scroll bar, a menu on the Menu button, Open as the drop box, Save as the save box, files dropped from the Filer, and Iconise, which puts an icon on the icon bar. This chapter describes its files and its program, and then explains how to make your own application from it.

## Its files

| File | What it is |
|---|---|
| `!Boot` | An Obey file the Filer runs when it first sees `!TkApp`. It sets `TkApp$Dir` and gives the desktop its icons |
| `!Run` | An Obey file run when `!TkApp` is double-clicked. It checks that `!Tcl` has been seen, and runs the program in `wish` |
| `!RunImage` | The program, a Tk script of type TkScript, &A6B |
| `!Sprites` | Its icons, `!tkapp` and `sm!tkapp` |
| `!Help` | A text file that describes what `!TkApp` shows and how to rename it |

`!Boot`:

```text
| !TkApp's !Boot: run when the Filer first sees it. Its icon, and where it is.
Set TkApp$Dir <Obey$Dir>
IconSprites <Obey$Dir>.!Sprites
```

`!Run`:

```text
If "<Tcl$Dir>" = "" Then Error !Tcl has not been seen: open the directory that holds it (Apps), then run !TkApp again
Set TkApp$Dir <Obey$Dir>
IconSprites <Obey$Dir>.!Sprites
Wish <TkApp$Dir>.!RunImage -name TkApp
```

`*Wish` runs `!RunImage` in `wish`, with no task window. `-name TkApp` names the task, which the Task Manager shows. It follows the script's name, as Tk's options do. See [*Wish](../guide/05-wish.md#wish-1).

## The program

`!RunImage` begins by requiring Tk and `tkdnd`, ROSLIN's package for files dropped on a window:

```tcl
package require Tk
package require tkdnd

wm title . "TkApp"
set ::file ""
```

`::file` holds the path of the file shown, or an empty string.

### The window

```tcl
ttk::frame .f
text .f.t -width 50 -height 16 -wrap word -yscrollcommand {.f.sb set}
ttk::scrollbar .f.sb -command {.f.t yview}
pack .f.sb -side right -fill y
pack .f.t -side left -fill both -expand 1
ttk::label .status -text "Drop a text file here, or use the Menu button"
pack .f -fill both -expand 1 -padx 4 -pady 4
pack .status -fill x -padx 6 -pady 2
.f.t insert end "A Tk application on ROSLIN.\n\nPress Menu over this window for its menu.\n"
```

A text widget and a ttk scroll bar are linked in the usual Tk way. The text's `-yscrollcommand` moves the bar, and the bar's `-command` scrolls the text. The scroll bar is the desktop's, in the theme's style. `pack` places the bar at the right and lets the text fill the rest, so when the window's size icon is dragged, the text grows and the bar keeps its width. A status line is placed below. See [Widgets and geometry managers](02-widgets.md).

### The menu

```tcl
menu .m -title TkApp
.m add command -label "Open..." -command open_file
.m add command -label "Save..." -command save_file
.m add separator
.m add command -label "Iconise" -command {wm iconify .}
.m add command -label "Quit" -command exit
. configure -menu .m
```

On other systems `-menu` is a menu bar. On ROSLIN it is the window's menu on the Menu button, as RISC OS programs have it, so `!TkApp` puts its commands at the first level, with no File cascade. The menu's `-title` is the Wimp menu's title. Iconise closes the window and puts an icon on the icon bar, and a click on the icon opens the window again. See [Windows and menus](04-windows-and-menus.md).

### Open

```tcl
proc open_file {} {
    set f [tk_getOpenFile -title "Open a text file"]
    if {$f ne ""} { load $f }
}
proc load {f} {
    if {[catch {set h [open $f]; set data [read $h]; close $h} err]} {
        tk_messageBox -icon error -message "$f could not be read" -detail $err
        return
    }
    .f.t delete 1.0 end
    .f.t insert end $data
    set ::file $f
    .status configure -text [file tail $f]
}
```

`tk_getOpenFile` is the drop box. A file dragged onto it from the Filer, or onto `!TkApp`'s window while the box is open, becomes its result. `load` reads the file and shows it. If it cannot be read, `tk_messageBox` reports the error in the desktop's error box. See [Dialogues](05-dialogues.md).

### Save

```tcl
proc save_file {} {
    set name [expr {$::file eq "" ? "Notes" : [file tail $::file]}]
    set f [tk_getSaveFile -initialfile $name -title "Save the text"]
    if {$f eq ""} return
    set h [open $f w]
    puts -nonewline $h [.f.t get 1.0 end-1c]
    close $h
    set ::file $f
    .status configure -text "Saved: [file tail $f]"
}
```

`tk_getSaveFile` is the save box. The file's icon is dragged to a directory in the Filer, and the box returns the path there. The program then writes the file itself. `end-1c` omits the newline that a text widget always has at its end.

### Files dropped on the window

```tcl
tkdnd::drop_target register . DND_Files
bind . <<Drop:DND_Files>> {load [lindex %D 0]}
```

Registering `.` accepts files dropped anywhere in the window, because a drop on a widget is passed to the nearest registered window that contains it. `%D` is the list of the files' paths, and `!TkApp` loads the first.

### How it ends

Quit on the menu calls `exit`. The window's close icon destroys `.`, which ends `wish`, since `!TkApp` sets no `WM_DELETE_WINDOW` protocol. The desktop's Quit, from the Task Manager or at shutdown, ends it too. The program does not ask to save the text first. Your own program may add that with `wm protocol`, as [How a Tk program ends](../guide/05-wish.md#how-a-tk-program-ends) shows.

## Making an application of your own

1. Copy `!TkApp` and rename the copy, for example to `!Notes`.
2. In `!Boot` and `!Run`, change `TkApp` to `Notes`: the variable `Notes$Dir`, the name in the error message, and `-name Notes`.
3. Rename the sprites in `!Sprites` to `!notes` and `sm!notes`, and draw your own icons.
4. Write the program in `!RunImage`, keeping its type, TkScript.
5. Change `!Help` to describe what it does.

Within the script, `[file dirname [info script]]` is the application's directory, as a Linux path, for finding files kept inside it.

## A longer example: !Weather

`!Weather`, in the Internet folder of `Apps`, is a longer Tk program written to be read. Given a place, it shows the weather there now and for the next seven days, from Open-Meteo's forecast service, with a symbol for the weather drawn on a canvas. Its `!RunImage`, one TkScript in commented parts, uses Tcl's `http` package to query the service, reads the JSON reply with its own small reader, keeps its choices in `<Choices$Write>`, and puts its menu on the Menu button. Shift and double-click `!Weather` to open it, and load `!RunImage` into an editor to follow it.

## See also

- [wish, the windowing shell](../guide/05-wish.md)
- [Running programs](../guide/03-running-programs.md#making-an-application), for a Tcl application without Tk
- [Windows and menus](04-windows-and-menus.md)
