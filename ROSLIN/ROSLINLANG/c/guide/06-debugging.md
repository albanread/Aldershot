# Debugging

This chapter describes how to find what is wrong with a C or C++ program on ROSLIN: the debugger in `!Code`, what happens when a program faults, and the logs and traces that ROSLIN's libraries keep.

## The debugger in !Code

`!Code` debugs C and C++ programs with lldb, LLVM's debugger. It drives `lldb-dap`, lldb's debug adapter, which the SDK includes with `lldb-server`, the part that runs and stops the program. The keys and the Debug pane are the same for every language `!Code` debugs.

1. Press F9 on a line, or click in its margin, to set a breakpoint there. A red mark shows it.
2. Press F5. `!Code` builds the program for debugging, with `-g -O0`, and starts it where Run runs it, under the debugger.
3. When the program reaches a breakpoint it stops. The file opens at the line, with an arrow in the margin, and the Debug pane shows the call stack and the variables of the chosen frame.
4. Step with F10 (over a line), F11 (into a call) and Shift-F11 (out of the function). F5 continues to the next breakpoint. F6 pauses a running program. Shift-F5 stops debugging.
5. F1 on a name shows its value in the frame.

The program's own output is sent to the Output tab, which also reports when it ends.

### The Debug pane

The Debug pane has the program's state (running, or stopped and where), the buttons Continue, Step over, Step into, Step out, Pause and Stop, the call stack, and the chosen frame's variables. Choose a frame to see its place and its variables. A structure is shown one level deep, as `{x=3, y=4}`. C++ containers are shown through lldb's formatters, so a `std::vector` shows its size and its elements, and a `std::string` shows its text.

### Conditions and watches

The Debug menu has these:

| Item | Action |
|---|---|
| Breakpoint condition... | Sets a condition on the breakpoint on the caret's line, a C expression such as `i == 3`. The program stops there only when it is true |
| Watch... | Adds an expression to the watch list, which is evaluated at each stop and shown under Watch. Given the same expression again, it removes it |
| Clear breakpoints | Removes every breakpoint |
| Attach to a program... | Debugs a program that is already running |

A watch in backquotes is an lldb command, which is run in lldb's own console with its output shown as the value. For example, `` `frame variable -T ic` `` shows a variable with its type.

### Where the program runs

F5 debugs a program where Run would run it.

| Program | How it is debugged |
|---|---|
| A command | Started under the debugger in `!Code`'s task window |
| A desktop program | Built as an application, as Build for the desktop makes it, and started as a double-click starts it, through its `!Boot` and `!Run`. The debugger attaches before `main` |
| A GraphTask or game pane program | Passed to `!GraphTask` or `!GamePane` as Run passes it. The debugger attaches before `main` |
| A project with a Makefile | Built again with `make -B` and `ROSLIN_DEBUG_BUILD` set, so every object has `-g -O0`. The program is the Makefile's first target, or the one named in the project's `.box/code-debug` |

For the second and third, `!Code` links the program with its own small object, which holds it before `main` until the debugger has attached. A breakpoint early in `main` is therefore reached however the program is started.

A desktop program stopped at a breakpoint is still a task. Its windows stay on the screen and the rest of the desktop continues, because ROSLIN's tasks are separate processes.

### Attaching to a running program

Debug, Attach to a program... lists your programs that are running and takes a name or a process number. The debugger stops the program. Set breakpoints and press F5 to let it continue. Shift-F5 then leaves it running, as it was. A program not built with `-g` can be attached to, but its stack has function names and no lines or variables.

### Stopping on a fault

A program that writes through a null pointer, or causes any other fault, stops in the debugger at the line, and the state reads `stopped at fault.c:7 (signal SIGSEGV: ...)`. The stack shows how it got there. A C++ exception does not stop the program unless it is never caught.

### What lldb-dap is not

`lldb-dap` has no prompt, so `!Code`'s Debug pane is its front end. A watch in backquotes reaches lldb's commands when one is needed. lldb's own command line is in the SDK too, for a task window. Run it by its path, `/roslin/sdk/usr/bin/lldb`, with the program's name after it.

## The sanitizers

clang's *sanitizers* add checks to a program, which report a mistake as it happens. Reports are written to standard error.

| Option | Finds | Linked |
|---|---|---|
| `-fsanitize=undefined` | Undefined behaviour: overflow, bad shifts, null and misaligned pointers. The report has the file and line, and the program continues | Statically, as usual |
| `-fsanitize=undefined -fsanitize-trap=undefined` | The same, stopping the program at the first | Statically |
| `-fsanitize=address` | Reads and writes outside an array or a block, use after `free`, and memory never freed | Dynamically |
| `-fsanitize=leak` | Memory never freed, alone | Dynamically |
| `-fsanitize=thread` | Data races between threads | Dynamically |
| `-fsanitize=memory` | Uninitialised memory read. Everything the program links must be compiled with it, so it is for C | Dynamically |

The last four need a [dynamically linked program](../riscos/12-libroslin-and-linking.md#a-dynamically-linked-program), so build with the SDK's settings for one (for C++, add `-stdlib=libc++`):

```
clang --no-default-config \
    --config=/roslin/sdk/usr/bin/roslin-shared.cfg \
    -fsanitize=address -g -O1 prog.c -o prog
```

`!Code`'s own builds are linked statically, so build these at the prompt or in a Makefile. The addresses in a report's list of calls are the program's own, and lldb gives the function and line of one:

```
/roslin/sdk/usr/bin/lldb -b -o "image lookup -a 0x32818c" prog
```

## When a program faults

A program that faults outside the debugger ends. What it leaves behind depends on its kind.

- **A command** run in a task window ends with the signal. The task window's command line reports it, and `Sys$ReturnCode` is 128 plus the signal's number (139 for SIGSEGV).
- **A desktop program** writes a line to its standard error naming the signal and the program counter, before it ends. The task disappears from the Task Manager.
- **A RISC_OSLib program**, or any program linked with `lowmem.o`, shows RISC OS's error box, such as `Internal error: abort on data transfer at &<address>`, as RISC OS's C library does. See [RISC_OSLib](../riscos/09-risc-oslib.md#faults).

To find the place, run the program again under the debugger with F5, and it stops at the fault.

## Printing as you go

The oldest way to debug is still often the quickest: print what the program is doing. A command's output goes to its task window or the Output tab. A desktop program's standard output and standard error go to where it was started from, which is the Output tab when `!Code` started it and nowhere when the Filer did. A desktop program is therefore best started from `!Code` while you debug it.

Write to `stderr`, which is not buffered, so that the last line before a fault is seen:

```c
#include <stdio.h>

void trace_value(const char *name, int value)
{
    fprintf(stderr, "%s = %d\n", name, value);
}
```

`printf` to `stdout` is buffered when the output is not a terminal, so call `fflush(stdout)` after a line that must be seen immediately. The templates' desktop programs do this after their first line.

`assert` (`assert.h`) stops the program with the file, line and expression when a condition that must hold does not. It is compiled out with `-DNDEBUG`.

## Errors a desktop program reports

A desktop program reports an error to the user in an error box, with `Wimp_ReportError` (`wimp_report_error()` in `riscos_wimp.h`, `dk_report()` in Declaritive). Declaritive shows each SWI error in such a box by itself, and ends the program if `dk_init()` or `dk_window_spec()` fails. A window spec with a mistake is reported with what is wrong and where.

## The log of missing SWIs

Every program that calls SWIs through libriscos records each SWI it calls that ROSLIN does not have, or has only in part, in a text file, `SWILogs.<program>` in your home (`$ROSLIN_HOME/SWILogs/<program>,fff`). Each line names the SWI, its reason code, how many times it was called, the registers of the first call and the function that called it. Open the file in an editor. A SWI that ROSLIN does not know returns RISC OS's own error, `SWI &<number> not known` (&1E6).

`ROSLIN_SWILOG=<directory>` in the environment writes the logs there instead, and `ROSLIN_SWILOG=off` turns them off.

## Tracing SWIs

`ROSLIN_SWI_TRACE=1` in a program's environment writes every SWI it calls, with its ten registers in and out, to standard error, and `ROSLIN_SWI_TRACE=/path` writes them to `/path.<process number>`. It shows exactly what a program asked of RISC OS and what was returned.

## Common mistakes

| Symptom | Likely cause |
|---|---|
| The program prints nothing in GraphTask until a key is pressed | Its output is waiting in `stdout`'s buffer. Call `fflush(stdout)` after drawing |
| A window's title, or a menu's submenu, is wrong or the program faults in a Wimp call | An address put into a RISC OS block is above 4 GB, such as a block on the stack or memory from `malloc`. Keep blocks, and what they point at, in static data. See [32-bit words in blocks](../riscos/02-calling-swis.md#32-bit-words-in-blocks) |
| `undefined reference to 'wimp_poll'` (or any `dk_`, `ro_`, `_swix`) | The program was linked without `libroslin.a`. A Makefile must name the desktop's libraries |
| `undefined reference to 'operator new'` or `__cxa_` names | A C++ program, or a desktop program, linked without libc++. Add `-lc++ -lc++abi -lunwind` |
| The desktop program starts but its icon bar icon has no picture | It was run by its `!RunImage`, not its `!Run`, so `IconSprites` did not load its sprites |
| A program reading its input ends immediately in `!Code` | The Output tab gives it no input. Run it in a task window |
| A variable shows as `<optimized out>` | The program was built with optimisation. Debug a `-O0` build (F5 makes one) |

## See also

- [!Code](05-code-ide.md)
- [Error messages](../appendix/01-error-messages.md)
- [Calling SWIs](../riscos/02-calling-swis.md)
