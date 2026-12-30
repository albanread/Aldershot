# The Window Manager on ROSLIN

## Introduction and Overview

This volume describes the Window Manager, or Wimp, as ROSLIN provides it. It is intended for a programmer writing a desktop program for ROSLIN in C or C++, or porting a program written for RISC OS to it.

On RISC OS the Wimp is a module in the operating system. Every desktop program is a task that the Wimp runs co-operatively, one at a time, in the same address space as the others. ROSLIN's Wimp has evolved from RISC OS 5.30's into a compositing window manager. It is a Linux program, `wimpd`, and each task is an ordinary Linux process. Linux schedules the tasks pre-emptively and protects each task's memory from the others. A task that loops, sleeps or faults does not affect the other tasks.

A task uses the Wimp's calls with their usual meanings. It joins the desktop with `wimp_initialise()`, creates windows and icons, and waits in `wimp_poll()` for events in the order in which the Wimp delivers them. The calls are C functions in the library libriscos, declared in `libriscos/riscos_wimp.h`. A program written for RISC OS calls the Wimp's SWIs with RISC OS's register conventions and blocks, and libriscos converts each SWI into the same C calls. Both kinds of program reach `wimpd` in the same way.

The chapters of this volume are:

| Chapter | Subject |
|---|---|
| *wimpd* | The window server: the stack, the pointer, the caret, the furniture, the order of events and how the screen is composed |
| *The Wimp protocol* | The socket, the packets, the event ring, the mirror and the window surfaces; the `WD_` requests |
| *The Wimp calls* | Every call of `riscos_wimp.h`, the event codes and the block types |
| *The Wimp SWIs and VDU* | The Wimp's SWIs as ROSLIN implements them, and the VDU a program draws with in a redraw |
| *Messages* | The Wimp messages ROSLIN uses: data transfer, quitting, help, mode change and others |
| *Declaritive* | Windows declared in JSON, and the library's calls |
| *The Filer* | The Filer and its messages |
| *Desktop tasks* | The icon bar tasks: the Task Manager, the Pinboard and others |
| *Interactive help* | !Help and the help messages |
| *TaskWindow and Throwback* | Command-line programs in a window, and errors sent to an editor |
| *Gadgets* | The ColourPicker, the line editor and other gadgets |

## Overview

### Tasks are processes

A *task* is a process that has called `wimp_initialise()`. libriscos connects it to `wimpd` over a Unix stream socket, and `wimpd` allocates it a task handle. A process can hold only one task. When the process ends, for any reason, `wimpd` detects that the socket has closed and removes the task, its windows, its icon bar icons and its menus.

Each task has its own memory. There is no shared application space, so a task cannot write into another task's memory. Where the Wimp passes data between tasks by address (for example Wimp_TransferBlock), ROSLIN passes it through `wimpd` instead. The chapter *Messages* describes how.

### What wimpd does and what a task does

`wimpd` keeps the state that the desktop shares: the window stack, the pointer, the caret, the open menus, the icon bar, drags, the keyboard buffer, the messages in transit and the system variables. It draws the window furniture and composes the screen.

In a Filer viewer, for example, the title bar, the scroll bar and the other furniture are drawn by `wimpd`, whereas the icons inside the viewer are drawn by the Filer, which is a task.

A task does its own drawing. It draws each window's work area, icons included, into shared memory that `wimpd` composes onto the screen. `wimpd` never sees a task's icons, because libriscos keeps them in the task, draws them and works out which one a click hits. This is the largest difference that a RISC OS programmer will meet, and it has these consequences:

- An icon handle has meaning only inside the task that created it. Another task that asks what is under the pointer over your window is given icon -1.
- A redraw is one event carrying all its rectangles. `wimp_redraw()` clears the area, calls the task's painter, draws the icons and hands the picture back. There is no Wimp_GetRectangle loop in the C interface. (The SWI layer still provides the loop to a RISC OS program, with one rectangle.)
- Writable icons are edited by libriscos in the task.

### What a task can read without asking

`wimpd` publishes its state in a block of shared memory that every task maps read-only, the *mirror*. Calls such as `wimp_get_window_state()`, `wimp_get_pointer_info()` and `wimp_get_caret_position()` read the mirror and do not wait for `wimpd`, unless the task has just sent something that could change the answer.

Events reach a task through a ring in shared memory that `wimpd` writes and the task reads. A poll that finds an event in the ring, or that returns a null event, makes no request to `wimpd` at all.

### Calls that do not wait

Many requests are sent to `wimpd` without waiting for an answer: opening and closing windows, forcing a redraw, setting the extent, the title or the caret, and sending messages. libriscos checks their handles first, against its own windows and against the mirror. If one fails later in `wimpd`, because the object it named has since been removed, the error is reported at the task's next poll as a *late error*. The chapter *The Wimp calls* describes `wimp_set_error_handler()`, which receives them.

## Technical details

### The units

Coordinates are OS units, with y upwards, as on RISC OS. A pixel of the desktop is two OS units square. Colours given to the painting calls are words of the form &BBGGRR00. Times given to RISC OS calls are in centiseconds. The C calls of libriscos use milliseconds where this is stated.

### The order of events

A task receives its events in the Wimp's order: events queued for it first, then redraws, then a poll word, then a null event. `wimpd` writes queued events into the ring as they happen. A redraw is not queued. Instead, `wimpd` notes in the ring that one is due, and the task fetches it with a request when it has read everything before it. Null events are generated by libriscos in the task, so a task polling for null events makes no request to `wimpd`.

### Threads

libriscos holds one task per process and keeps its state without locks. Every Wimp call must be made from the thread that called `wimp_initialise()`. A program may run other threads for its own work, but they must not call the Wimp. A thread that has work for the Wimp thread can wake it with a poll word (see `wimp_poll_word()` in the chapter *The Wimp calls*).

### When wimpd goes

If `wimpd` ends, because it failed or the desktop was shut down, a task cannot continue. libriscos detects this at the task's next call that needs `wimpd`, writes a line naming the task to standard error and ends the process with exit status 71 (`WIMP_EXIT_DESKTOP_GONE`). A program that must outlive `wimpd` can ask to be called instead, with `wimp_on_desktop_gone()`.

### Starting a program

`wimp_start_task()` (Wimp_StartTask) runs a command as a new process. `wimpd` runs it with its own environment, adding `ROSLIN_WIMPD` (the path of its socket) and `ROSLIN_START_TOKEN`, by which it recognises the child when it calls `wimp_initialise()`. The child also has the `Obey$Dir` of the task that started it. The parent receives the child's task handle at the child's first poll. It receives 0 if the command could not be run, or if the child does not become a task. The chapter *wimpd* gives the timeouts.

### Programs written for RISC OS

A program that calls the Wimp's SWIs, such as a RISC OS C program compiled for ROSLIN or a BBC BASIC program, uses the SWI layer of libriscos. It unpacks RISC OS's blocks at their byte offsets, calls the C calls of `riscos_wimp.h`, and writes the results back. It keeps what the C calls cannot hold, such as the program's own icon data words and menu block addresses, so that the program sees its own addresses again. The chapter *The Wimp SWIs and VDU* describes each SWI.

## Application notes

### A first program

The smallest useful task creates a window, opens it, redraws it and quits when its close icon is clicked or when it is sent Message_Quit. The chapter *The Wimp calls* has the program in full. Its outline is:

1. `wimp_initialise()` with the task's name.
2. `wimp_create_window()` with a `wimp_window` block, then `wimp_open_window()`.
3. A loop round `wimp_poll()`: for `WR_REDRAW`, `wimp_redraw()` with a painter; for `WR_OPEN`, `wimp_open_window()` with the block from the event; for `WR_CLOSE`, close the window or quit; for a message with action 0 (Message_Quit), quit.
4. `wimp_close_down()`.

A program with several windows, menus and dialogue boxes is usually written with Declaritive, which lays out a window from a JSON description and turns the poll's events into named events (see the chapter *Declaritive*).

### Moving a RISC OS program to the C calls

- Replace the Wimp_RedrawWindow and Wimp_GetRectangle loop with one call of `wimp_redraw()` and a painter that draws with the `wimp_paint_` calls.
- Do not rely on reading another task's icons. Ask that task with a message instead.
- Replace Wimp_TransferBlock to an address with `wimp_ram_fetch()` and `wimp_ram_transmit()`.
- File names in messages reach a C task as Linux paths. `wimp_poll_given()` returns them as they were sent.
- A task's memory is that of its process, so Wimp_SlotSize changes nothing.
