# Programs that stand alone

F6 in the editor, or `*Oberon build Name -O -o Program`, builds a program. It is a Linux program of the type &FE6, so double-clicking runs it, and so does typing its name in a task window. It contains the modules that it uses, and does not need `!Oberon`.

| A program that | is about |
|---|---|
| prints one line | 0.5 MB |
| creates objects, and so includes the collector | 1.2 MB |

## For the other kind of computer

Either kind of computer can build for both. `-target aarch64` is for Arm, and `-target x86_64` is for Intel.

## Its library

A program that uses `Files`, or calls ROSLIN's own library, is linked to that library when it starts. The library is on every ROSLIN. With `-static` a program does not need it, but then accepts only Linux file names.

## Its licences

A built program contains part of the runtime. `!Oberon.rt.NOTICES` contains the licences for that part, to accompany a program that you distribute.

## An application

Ctrl-F6 in the editor, or `*Oberon app First`, builds a complete application, beside the module:

```text
!Expenses
  !Boot, !Run, !Build         made each time
  !Help, !Sprites             made once, and yours to change
  !RunImage-aarch64           the program for an Arm computer
  !RunImage-x86_64            and for an Intel one
  Source                      your modules
```

It runs on either kind of computer, and does not need `!Oberon`. `!Build` builds it again from its `Source`.

The program describes itself in three constants that its own module exports. None of them is required.

| | |
|---|---|
| `Name*` | the application's name, which is `!` and its first nine letters and digits. Without it, the module's name is used |
| `Purpose*` | what it is for, in a few words |
| `Type*` | the type of its files, if it has any. Double-clicking on one then starts it |

A file of layouts that the program loads, such as `<Expenses$Dir>.Layout`, is copied into the application from beside its modules.

`-o` names the directory in which it is created, and `-target` builds it for one kind of computer only.
