# Other libraries

Besides the Wimp and the files, `libroslin.a` has libraries for Tk windows, throwback, task windows, starting programs, worker threads, sound and music, printing, the colour picker, a line editor and spelling, each with a header in the SDK's `roslin/include`. This chapter explains what each is for and where to start. The header itself describes every call. It ends with services, which a C or C++ program writes with the C library's sockets.

## Tk

Tk is the toolkit of Tcl, with windows of buttons, entries, lists, canvases and text, laid out by `grid` and `pack`. On ROSLIN its windows are desktop windows in the desktop's own look. A C program uses Tk through `roslin_tk.h`, in the SDK's `roslin/include/tk`, and writes its windows in Tcl, calling back into C for its own commands:

```c
/* A Tk window from C: a label, a field and a button. */
#include <roslin_tk.h>

static int greet(void *cd, Tcl_Interp *interp, int objc, Tcl_Obj *const objv[])
{
    (void)cd;
    if (objc != 2) {
        Tcl_WrongNumArgs(interp, 1, objv, "name");
        return TCL_ERROR;
    }
    Tcl_SetObjResult(interp, Tcl_ObjPrintf("Hello, %s, from C", Tcl_GetString(objv[1])));
    return TCL_OK;
}

static int init(Tcl_Interp *interp)
{
    if (Roslin_TkInit(interp) != TCL_OK) return TCL_ERROR;
    Tcl_CreateObjCommand(interp, "greet", greet, NULL, NULL);
    return Tcl_EvalEx(interp,
                      "wm title . {Greeter}\n"
                      "ttk::entry .e -textvariable who\n"
                      "ttk::label .out -textvariable said\n"
                      "ttk::button .go -text Greet -command {set said [greet $who]}\n"
                      "grid .e .go -padx 6 -pady 6\n"
                      "grid .out - -padx 6 -sticky w\n"
                      "set who ROSLIN\n",
                      -1, TCL_EVAL_GLOBAL);
}

int main(int argc, char **argv)
{
    Roslin_TkMain(argc, argv, init);
    return 0;
}
```

`*CC` and `!Code` build a source that includes `roslin_tk.h`, `tk.h` or `tcl.h` with Tk's headers and libraries (`-ltkroslin -ltk9.1 -ltcl9.1`, with `-Wl,-u,roslin_tk_sdk`, before the desktop's). The program finds Tcl's and Tk's scripts through `Tcl$Dir`, so `!Tcl` must have been seen by the Filer before it runs. The SDK's example `tkhello.c` is such a program. The Tcl manual on this shelf describes Tk's widgets.

## Throwback

`riscos_throwback.h` sends a list of errors, each with its file and line, to the editor that has registered for them (`!Code`, StrongED), as RISC OS's DDEUtils module does. Your own tool that checks files can use it:

```c
#include "riscos_throwback.h"

void report_errors(void)
{
    if (ro_throwback_start() != 0) return;          /* no editor is listening */
    ro_throwback_send(THROWBACK_ERROR, "/home/projects/c/Tea/main.c", 12, THROWBACK_ERR, "a missing semicolon");
    ro_throwback_send(THROWBACK_ERROR, "/home/projects/c/Tea/main.c", 30, THROWBACK_WARNING, "an unused variable");
    ro_throwback_end();
}
```

The SDK's `throwback` program does this for any compiler. For example, `throwback make` runs `make` and throws back the errors in its output.

## Task windows

`riscos_taskwindow.h` starts a task window running a command (`taskwindow_start`), sends it input, and, for an editor, handles the TaskWindow messages that RISC OS's Edit and StrongED use. `taskwindow_in_task_window()` tells a program whether it is running in one.

## Starting programs

`riscos_spawn.h`'s `ros_spawn()` starts a program in its own session, with its output captured if requested, and always reaps it. `ros_spawn_wait()` waits for it to end and `ros_spawn_end()` stops it. `!Code` starts the programs it runs in this way. For a plain child process, the C library's `posix_spawn()` is enough (see [Linux calls](../library/05-linux-calls.md#running-other-programs)).

## Workers

`riscos_workers.h` runs computing jobs on the processor's other cores, as RISC OS's Worker module does. `worker_submit_fn()` supplies a function and up to 16 argument words, and the pool runs it on one of the program's own threads. A finished job adds one to a poll word, so a desktop program waiting in `wimp_poll()` is woken with `WR_POLLWORD`, and collects the results with `worker_completed()` and `worker_result()`. C and C++ programs can also use threads directly. See [C++ concurrency](../library/11-cpp-concurrency.md).

## Sound and music

| Header | For |
|---|---|
| `riscos_sound.h` | Playing a WAV file (`sound_play`), streaming sound from a shared ring, and the system beep (`sound_beep`), through the sound service |
| `riscos_synth.h` | Music: ABC tunes and MIDI files, played by the music service on the chip synthesiser or on General MIDI (`synth_load_file`, `synth_play`, `synth_stop`) |
| `riscos_gamepane.h` | A game's tunes and its five sound effects (see [the game pane](10-graphtask-and-the-game-pane.md#the-game-pane)) |

A tune continues after the program that started it has ended, until it is stopped.

## Printing

`riscos_pdriver.h` is RISC OS's printer driver for ROSLIN programs. It provides the printer's details, the page's size, and the printing of a page by drawing it with the same painting calls as a redraw. The SWIs `PDriver_*` are answered by the same code, for a program written for RISC OS.

## The colour picker

`riscos_colourpicker.h` opens RISC OS's colour picker dialogue for the task with `colourpicker_open_dialogue()`, and the colour chosen arrives as Message_ColourPickerColourChoice. A Declaritive program uses a `colour` node instead.

## A line editor

`riscos_lineedit.h` gives a command-line program the task window prompt's line editor, with editing anywhere in the line, and recall of earlier lines with Up and Down. `lineedit_read()` reads a line. When the program is not in a task window, it reports immediately that it cannot, and the program then reads its line as usual.

## Spelling, archives and Draw files

`riscos_lang.h` checks spelling and grammar in the English that the user chose in `!Language`, and `riscos_spell.h` provides the calls of RISC OS's ImpressionSpell. A program that includes either is linked with `-lroslin_lang` after `-lroslin`.

`riscos_drawfile.h` draws a Draw file inside a painting function (`drawfile_bbox` returns its size), and needs no other library.

`riscos_archive.h` is for ROSLIN's own programs. The SDK has its calls without the archive formats, so in a program built with the SDK `ro_archive_available()` returns 0 and no archive can be read.

## Services

A service is a program that the service manager starts, keeps running and restarts if it fails, such as a web page, a data store or a network game. A C or C++ service is an ordinary program that listens on a socket. Its directory contains the program and a `!Service` file, which specifies how to run it. The manager binds its port and passes it the socket, so the program does not need privileges. Programming for ROSLIN's Services part describes the `!Service` file, the ports, the firewall and a C service step by step.

The `cpp-service` template is a web service in C++ that uses Boost.Asio and Boost.Beast, with each connection a C++20 coroutine, and includes its `!Service`. A C service uses the C library's sockets directly. See [Linux calls](../library/05-linux-calls.md#sockets).

## See also

- [How a program reaches RISC OS](01-how-a-program-reaches-riscos.md#the-headers)
- [Boost and OpenSSL](../library/12-boost-and-openssl.md)
