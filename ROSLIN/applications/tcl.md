# !Tcl

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Tcl**

Tcl is a small language for joining programs together. On ROSLIN it is also a command shell: at its prompt you can type the desktop's `*` commands, keep what they answer, and use it in a program. It suits jobs that you would otherwise do by hand again and again.

![!Tcl: lists and strings at the prompt](pictures/tcl.jpg)

## How to start

1. Open !Tcl from the Languages tab of !Launch. A task window opens. The prompt shows the folder you are in.
2. Type `expr {6 * 7}` and press Return. The answer is `42`.
3. Type `Cat`. It is a `*` command, and lists the files in the folder.
4. Type these lines. While a brace is open, the prompt is `>`.

```tcl
proc greet {name} {
    return "Hello, $name"
}
greet Ada
```

5. Type `exit` to leave.

## Make a script

1. Open [!Edit](edit.md) and press MENU on its icon bar icon. Go to `Create`, type `Tcl` in the last entry, and press Return.
2. Type this.

```tcl
puts "The time is [riscos::var get {Sys$Time}]"
foreach f [riscos::file list [pwd]] {
    puts "  $f"
}
```

3. Press F3, name it `Look`, and drag the icon to a Filer window. Double-click the file to run it.

## Commands at the prompt

| You type | What happens |
| --- | --- |
| `Copy a b` | the `*` command runs |
| `set text [star Cat]` | its answer is kept in `text` |
| `*Echo <Sys$Time>` | the line goes to the command line as it stands |
| `!!` | the last command again |

## Keys

| Key | What it does |
| --- | --- |
| Up, Down | bring back earlier lines |
| Ctrl-Left, Ctrl-Right | the start and the end of the line |
| Ctrl-U | clear the line |
| Escape | leave the line, or stop a command |

## Files

A Tcl file runs in a task window. A TkScript file is for programs with Tk's windows, and runs without one: see [!Wish](wish.md).

## Advice

- **Put braces round every sum.** `expr {$a + $b}` is quicker and safer than `expr $a + $b`, as Tcl then reads the values only once.
- **Mind the capital letter.** `set` is Tcl's, and `Set` is the `*` command. Tcl's own words are always in lower case.
- **Leave a space before each `{`.** `if {$n > 3}{` is an error. Tcl splits a line into words at the spaces.
- **Keep your own commands in a start-up file.** The prompt reads the file `Startup`, in `Tcl` in your Choices, each time it opens.
- **Record a job before you write it.** [!Workflows](workflows.md) records work on the desktop as steps in Tcl, which you can then change.

## More

- [The Tcl book](../ROSLINLANG/tcl/README.md) has the language, the shell and Tk.
- [The prompt](../ROSLINLANG/tcl/guide/02-the-prompt.md) describes the shell in full.
- [Tcl on ROSLIN](../languages/Tcl/README.md) is a short article.
- [!TaskWin](taskwin.md) is the window for `*` commands alone.
