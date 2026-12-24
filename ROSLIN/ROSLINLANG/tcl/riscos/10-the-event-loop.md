# The one loop

A Wimp task, RISC OS's kind of desktop program, must keep calling `Wimp_Poll` to receive its events, or its windows stop responding. Tcl has its own event loop, which waits for timers and channels. On ROSLIN the two are combined, and Tcl's event loop waits inside the Wimp's poll. This chapter explains what that means for a script.

## What waits where

ROSLIN's `tclsh` replaces Tcl's notifier, the part of Tcl that waits for events, before Tcl starts. There is then one wait in the process.

| The program | Tcl waits in |
|---|---|
| Not a Wimp task: the shell, or a script with no windows | `poll()` on the channels' descriptors, for the time until the next timer, as standard Tcl does |
| A Wimp task created by the [declaritive package](05-windows.md) | The Wimp's poll, with Tcl's time as the time until a null event. Each channel that a readable handler watches, and Tcl's wake-up pipe, are watched inside the Wimp's poll. |

```mermaid
flowchart TD
    A["Tcl's event loop: vwait, update, the prompt, the main loop"] --> B{"Is the program a Wimp task with windows?"}
    B -->|"no"| C["poll() on channels and the wake-up pipe"]
    B -->|"yes"| D["Wimp_Poll, with Tcl's time"]
    D --> E["Declaritive's filters see each Wimp event"]
    E --> F["An event for the program is queued for Tcl"]
    C --> G["Channel and timer events are queued"]
    F --> H["Tcl runs the bound script"]
    G --> H
```

Declaritive receives its events through filters that libriscos runs on every Wimp event of every poll the process makes. A filter does not run Tcl code. It queues a Tcl event and wakes the notifier. Tcl runs the bound script once the wait has returned. Therefore:

- no script runs inside `Wimp_Poll`;
- a bound script may itself call `update` or `vwait`;
- every wait in Tcl serves the windows: `vwait`, `update`, the prompt waiting for a line, the main loop that runs after a script ends, and an error box's own wait.

A handler that waits for a channel to become writable, such as a socket being connected, is checked before each wait, and the wait is then at most 20 ms.

Only the thread that created the task waits in the Wimp's poll. Other threads use `poll()`.

## At the prompt

While a package has windows open, it stores its name in the array [roshell::eventloop](01-the-shell.md#roshelleventloop), and the prompt then waits for each key in the event loop. A window opened from the prompt therefore responds while the prompt waits, and while a line is being typed. The line keeps its editing keys.

Output from a window's script while a line is half typed appears in the middle of the line. The line is not redrawn until the next key that changes it, which redraws it from where the prompt was.

When the desktop asks the task to quit, or `declaritive::quit` is called, the task ends and the prompt continues as before.

## A script of your own

To keep windows working:

- Wait with [vwait](../language/12-events.md#vwait). Do not wait with `after ms` alone, which sleeps without handling events.
- In a long calculation, call [update](../language/12-events.md#update) from time to time.
- Read a channel with [fileevent](../library/07-channels.md#fileevent), not with a blocking `gets`.
- Use [timer](../language/12-events.md#timer) or [after](../language/12-events.md#after) with a script for things that happen later.

```tcl
proc tick {} {
    global w
    declaritive::set $w clock text [clock format [clock seconds] -format %H:%M:%S]
    after 1000 tick
}
tick
```

A script that makes itself a Wimp task some other way, by calling `Wimp_Initialise` with [riscos::swi](02-the-riscos-package.md#riscosswi), polls for itself, because the notifier does not receive that task's events.

## Escape in the loop

Escape, pressed while a command typed at the prompt waits in the event loop, cancels the command. Tcl ends the wait with the error `Escape` and the error code `RISCOS 0x11 Escape`. The notifier wakes for it both in `poll()` and inside the Wimp's poll.

## See also

- [The event loop](../language/12-events.md)
- [Windows](05-windows.md)
- [The prompt](../guide/02-the-prompt.md)
