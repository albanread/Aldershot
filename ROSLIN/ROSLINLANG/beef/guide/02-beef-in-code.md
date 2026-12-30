# Beef in !Code

`!Code` is ROSLIN's editor for programs, and Beef is one of its languages.

## A project

In `!Code`, choose *New project...* from the Project menu and then the Beef program. In a task window, this command creates the same project:

```
*project new beef Demo
```

A project is a directory in `Home.projects.beef`. It contains `main.bf`, which is the program, and a `README`. The program is small. It has a class `Greeter`, with a constructor and a method, and a `Main` that keeps some squares in a `List`. With the name Demo it writes:

```
Hello, world! This is Demo.
1 squared is 1
2 squared is 4
3 squared is 9
their sum is 14
```

## The keys

| Key | What it does |
|---|---|
| `Ctrl-Shift-B` | Build: compiles the program and runs nothing (`*Beef -c`) |
| `Ctrl-F5` | Run: compiles it in memory and runs it (`*Beef`), with its output in the Output tab |
| `F5` | Debug: builds the program with debug information and runs it under the debugger, or continues it |
| `F9` | puts a breakpoint on the line, or removes it |
| `F10`, `F11`, `Shift-F11` | steps over, into and out of a method |
| `F7` | Run in: the task window, or the desktop, where it runs as if double-clicked |
| `F8` | the next problem |
| `F1` | describes the name at the caret |
| `F4` | goes to its declaration |
| `Shift-F4` | lists every place where it is used |
| `F2` | renames it everywhere |
| `Ctrl-F8` | fixes the problem at the caret, where `!Code` knows how |

Build does not leave a program behind. To create one, use `*Beef -build` in a task window (see [Running Beef](01-running-beef.md#building-a-program)).

A program of several files needs a `BeefProj.toml` in its folder, and its files in a folder `src` beside that (see [Running Beef](01-running-beef.md)). Build and Run then pass the whole project to `*Beef`, whichever of its files you are editing. Without that file they pass a single file, the one with the `Main`.

They pass no arguments to the program. To run a program that needs arguments, use `*Beef` in a task window.

Every error is shown as a problem at its line, whether it is a syntax error, such as a missing bracket, or a wrong name or type. Warnings are shown in the same way. The [messages](01-running-beef.md#checking) appear in the output too.

A program stopped by [the memory guard](03-the-memory-guard.md) is also shown as a problem. For freed memory it is placed at the line that *made* the object, because that is the line the guard's report names. For an index or a cast it is placed at the line where the fault occurred.

## What it knows of Beef

It colours Beef: comments, strings, numbers, attributes, the reserved words and the library's types.

For everything else it asks the compiler, which reads your program as you type:

- A mistake is marked when you stop typing for a moment, with the same message that Build gives.
- After a dot it offers the members of the object, the type or the namespace. `Ctrl-Space` offers the names that can be used where the caret is. A short `.Name` is offered too where an enum is wanted.
- After `(` it shows the method's parameters.
- `F1` shows how the name is declared, and the `///` comment above its declaration. If you write such comments, they are available when you need them.
- `F4` goes to the declaration in any file of the project. The library's own source can be opened too, but only for reading.
- `F2` changes a name in every file that uses it, and asks you to save them. It explains why when it cannot do so, which is when the new name is already used, when the name belongs to the library, or when the program has an error that hides what is meant.
- `Ctrl-F8` writes the members that an interface requires, and the cases that a `switch` omits.

It reads all the files of the project when there is one, and otherwise the single file.

Beef cannot be run in GraphTask or the game pane, and `!Code` explains why. A Beef program draws in its own windows instead (see [Windows](../riscos/02-windows.md)).
