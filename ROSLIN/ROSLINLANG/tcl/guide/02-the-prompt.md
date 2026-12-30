# The prompt

Tcl's prompt is ROSLIN's shell. You type a command, and Tcl runs it and prints its result. At the same prompt, RISC OS's `*` commands work as they are typed. This chapter describes how to use the prompt. What the shell adds to the language is described in [The shell](../riscos/01-the-shell.md).

## Starting and leaving

Double-click `!Tcl` in the Languages folder of `Apps`, or type `*Tcl` at a task window's `*` prompt. A task window is a window in which a text program runs, as in a terminal. The prompt appears:

```text
HostFS::Home.$ % 
```

To leave, type `exit`, or `Quit` in any case, or press Ctrl-D on an empty line. If the window was opened by double-clicking `!Tcl`, it closes.

## The prompt's text

The prompt is the current directory's RISC OS name, followed by ` % `. A name longer than 48 characters is shortened to `..` followed by its last parts. When a command is not yet complete, because a brace, bracket or quote is still open, the next line's prompt is `> `.

```text
HostFS::Home.$ % Dir Work
HostFS::Home.$.Work % proc greet {name} {
> return "Hello, $name"
> }
HostFS::Home.$.Work % greet Ada
Hello, Ada
```

To change the prompt, redefine [roshell::prompt](../riscos/01-the-shell.md#roshellprompt), which returns the prompt's text. You can also set `tcl_prompt1` and `tcl_prompt2`, as in any Tcl, but then the line editor described below is not used.

## What you can type

| You type | What happens |
|---|---|
| A Tcl command: `set x 5` | Tcl runs it and prints its result, if it is not empty |
| A `*` command as a word: `Cat`, `Copy a b` | The shell runs it, after Tcl has substituted any variables and commands in it |
| A line that starts with `*`: `*Echo <Sys$Time>` | The line is passed to the command line exactly as typed. Tcl does not read it. |
| The name of a program or a file to run | It runs, as at the `*` prompt |
| `!!`, `!3`, `^old^new` | A command from the history |

A result is printed on its own line. An error prints only its message, and the full stack trace is in `$errorInfo`.

```text
% expr {6 * 7}
42
% set files [star Cat]
% llength [split $files \n]
5
% nosuchcommand
invalid command name "nosuchcommand"
```

Where a name is both a Tcl command and a `*` command, the lower-case spelling is Tcl's, so `set` is Tcl's and `Set` is `*Set`. See [The rule for names that clash](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

In a line whose first word is a `*` command, a `$` immediately after a letter, a digit or `_` belongs to the RISC OS name, so `Set Alias$Up Dir ^` works as typed. See [Dollar signs in a command line](../riscos/01-the-shell.md#dollar-signs-in-a-command-line).

## The keys

The line is typed with the same line editor as a task window's `*` prompt. You can move within the line and edit it anywhere.

| Key | Action |
|---|---|
| Left, Right | Move one character |
| Shift-Left, Shift-Right | Move one word |
| Ctrl-Left, Ctrl-Right | Move to the start or the end of the line |
| Home, End | Move to the start or the end of the line. End is the Copy key. |
| Backspace | Delete the character before the cursor |
| Delete | Delete the character at the cursor or, at the end of the line, the one before it |
| Shift-Copy | Delete the word at the cursor |
| Ctrl-Copy | Delete to the end of the line |
| Ctrl-U | Clear the line |
| Insert | Switch between inserting and replacing |
| Up, Down | Recall the previous or next line in the history |
| Ctrl-Up, Ctrl-Down | Recall the oldest line, or return to the line being typed |
| Return | Enter the line, wherever the cursor is |
| Escape | Abandon the line |
| Ctrl-D | On an empty line, end the input and leave |
| Tab | Insert a tab in the line. Names are not completed. |

Shift-Up and Shift-Down, which are Page Up and Page Down, act as Up and Down. A character is a whole UTF-8 sequence, so the cursor moves over it in one step.

The line editor keeps its own history of up to 200 lines typed at this prompt, omitting empty lines and any line identical to the previous one. The history lasts while this Tcl runs. Tcl's [history](../library/11-introspection.md#history) command keeps whole commands separately.

Keys typed while a command is running are held until the next prompt.

When the input is not a task window, as when Tcl reads from a pipe, the line editor is not used, and lines are read whole.

In a task window that a text editor shows, such as one opened from `!Code`, only characters can be drawn. In such a window the line can be typed and deleted only at its end, Ctrl-U clears it, and Up and Down recall lines if the editor passes those keys on.

## Escape

Escape at an idle prompt abandons the line being typed, and the prompt appears again on a new line.

Escape while a command runs ends that command with the error `Escape`, and the prompt returns. This also works for a command that is waiting in the event loop, such as `vwait`, or a loop of `update`. The error code is `RISCOS 0x11 Escape`.

```text
% while 1 {}
Escape
% 
```

## Windows from the prompt

You can open a window from the prompt with the [declaritive package](../riscos/05-windows.md). While it is open, the prompt waits for keys inside Tcl's event loop, so the window responds to clicks while you type, and its bound scripts run. See [The one loop](../riscos/10-the-event-loop.md#at-the-prompt).

```text
% package require declaritive
1.1
% set w [declaritive::window {type window title Test children {{type button id b text Click}}}]
% declaritive::bind $w b { puts clicked }
```

## The start-up file

When the prompt starts, the shell reads the first of these files that exists, in `<Choices$Write>.Tcl`:

1. `Startup` of type Tcl, `Startup,a6d` as a Linux name
2. `Startup` with no type
3. `.tclshrc`

The file is run as a Tcl script at the global level. An error in it is printed with the file's name, and the prompt still starts. Use it for procedures, aliases and settings that you want at every prompt:

```tcl
# <Choices$Write>.Tcl.Startup
proc ll {} { star Cat }
proc roshell::prompt {} { return "tcl [file tail [pwd]] % " }
lappend auto_path [file join [roshell::home] lib]
```

The start-up file is read only by the prompt, not when a script runs.

## See also

- [The shell](../riscos/01-the-shell.md)
- [Running programs](03-running-programs.md)
- [A first session](04-tutorial.md)
