# Command-line programs

A command-line program takes its arguments, reads standard input, writes standard output and standard error, and ends with an exit status. On ROSLIN it runs in a task window, which is a desktop window that contains a command line, like a terminal on other systems. This chapter describes the task window, how a program is started in one, and the same small program in several languages.

## The task window

A task window is the program `taskwindow`. It is two Linux processes. One is a desktop task that owns the window, or that passes the text to an editor such as StrongED or Edit. The other runs a `*` command line on a pseudo-terminal, a Linux device that behaves as a terminal for the programs that use it. A program run from that command line has the pseudo-terminal as its standard input, standard output and standard error.

```mermaid
flowchart LR
    U["Keys typed"] --> W["taskwindow, the desktop task"]
    W --> P["Pseudo-terminal"]
    P --> S["The * command line"]
    S -->|"runs and waits"| Prog["The program"]
    Prog -->|"standard output and error"| P
    P --> W
```

`*TaskWindow` opens a task window with a `*` prompt. In a task window the `*` before a command can be omitted.

A task window's own window is a terminal of 80 columns by 25 rows at first, which follows the window's size and obeys the cursor and clearing codes of a `vt100`. A task window shown in an editor's window is a `dumb` terminal, in which the editor holds each line until Return is pressed.

Only text is shown in a task window. A program that writes VDU graphics codes should run in [GraphTask](../graphtask/01-what-graphtask-is.md) instead.

## Starting a program

| Way | What happens |
|---|---|
| Its command at a `*` prompt | The command line runs the program in the foreground and waits for it. Each language has its command, such as `*Python3 file` or `*LuaJIT file`. BBC BASIC is different: at the Task window's prompt, `*BASIC -quit file` runs the program in a `!BASIC` window, and the prompt returns immediately |
| A double-click on its file | The file type's [run action](03-applications-and-file-types.md#run-actions) runs it. For Python and Tcl files that is a new task window |
| `!Code`'s Run, Ctrl-F5 | `!Code` runs it in its own task window, whose text is in the Output tab |
| An Obey file | Each line is a `*` command, run in turn |

A command-line program in C, C++, Mojo or another compiled language is an ordinary executable file. Typing its name or its path at the `*` prompt runs it. `make run` in a project created by [!Code](04-projects-in-code.md) builds the program and runs it.

## Exit status and errors

A program's exit status is 0 for success and any other number for a failure. The command line keeps the status of the last program in the system variable `Sys$ReturnCode`, or 128 plus the signal's number for a program ended by a signal. An Obey file stops at the first line that fails.

A compiler or checker that is run with throwback sends each error, with its file and line, to the editor that has asked for them, so that the editor lists them and opens each file at its line. `!Code` does this for the languages it builds.

Escape typed in a task window is sent to the running program as the terminal's interrupt character, so it interrupts the program as it does on RISC OS.

## The same program in five languages

Each of these prints a greeting and the squares of 1 to 5.

BBC BASIC, run with `*BASIC -quit Squares`:

```basic
PRINT "Hello from BBC BASIC"
FOR n% = 1 TO 5
  PRINT n%; " squared is "; n% * n%
NEXT
```

Python, `*Python3 squares.py`:

```python
print("Hello from Python")
for n in range(1, 6):
    print(n, "squared is", n * n)
```

Lua, `*LuaJIT squares.lua`:

```lua
print("Hello from Lua")
for n = 1, 5 do
  print(n .. " squared is " .. n * n)
end
```

Tcl, `*Tclsh squares.tcl`:

```tcl
puts "Hello from Tcl"
for {set n 1} {$n <= 5} {incr n} {
    puts "$n squared is [expr {$n * $n}]"
}
```

C, built by `make` in a project of the type `c-cli`:

```c
#include <stdio.h>

int main(void)
{
    printf("Hello from C\n");
    for (int n = 1; n <= 5; n++)
        printf("%d squared is %d\n", n, n * n);
    return 0;
}
```

## Arguments and input

Words after the program's name are its arguments, as on any Linux system. RISC OS file names in arguments, such as `Home.Documents.data`, reach the program as typed. Each language manual describes how its programs turn a RISC OS name into a Linux path, and back.

Standard input is the task window's keyboard. A line is passed to the program when Return is pressed. A program run by a double-click with no task window, such as a Lua file, has no keyboard, which suits programs that open their own windows.

## See also

- [The kinds of program](01-kinds-of-program.md)
- [Application directories and file types](03-applications-and-file-types.md)
- The task window chapter of each language's manual, listed in [Targets by language](../languages/01-targets-by-language.md#command-line-programs)
