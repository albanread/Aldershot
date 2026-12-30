# !CppIDE: desktop programs whose windows you draw

`!CppIDE` makes desktop applications in C++. You draw the window and write the handlers, and the IDE writes the code that loads the window and calls them. The window and the code are in one program, so a change to either appears in the other immediately. A control renamed in the window is renamed in the code, a new button's handler appears in your file, and a click on a control shows the code that handles it. It complements `!Code` rather than replacing it. `!Code` is for any C or C++ program, and `!CppIDE` is for a desktop application with Declaritive windows.

`!CppIDE` is in the Languages folder of Apps. When you double-click it, its icon appears on the icon bar and its window opens on the project you used last (on Home, the first time). *Open project...*, on the window's menu and the icon's, lists the projects in Home's `projects.cpp`, with the most recently used first. Dragging a project's directory to the icon or the window also opens it. When you close the window you are asked about any unsaved changes, and CppIDE stays on the icon bar. Click the icon to show the project again. *Quit* is on the icon's menu.

## A new project

Choose *New project...* from the window's menu. Choose the kind of project (the first, a desktop application whose window is drawn, is selected initially), give it a name, such as `Tally`, and press Return. The project is created in Home's `projects.cpp.Tally`, from the template `cpp-glazier`, and opened:

| File | What it is |
|---|---|
| `!Tally` | The application: what the user double-clicks. |
| `!Tally.Layout` | Its window, as Declaritive's layout file. You draw it; you do not have to type it. |
| `!Tally.TallyLayout.hpp` | Generated from the layout: a `struct tally` with a member for each named control, and the code that loads the window and calls your handlers. It is regenerated whenever the window is saved, so do not edit it. |
| `!Tally.Tally.cpp` | Yours: `main`, and a handler for each event of the window. |
| `Makefile` | Builds `!Tally.!RunImage` with the SDK. |

Press F5. The project is saved, built and run, and its window opens, with a field for a name and a *Greet* button that responds.

**Other kinds of project.** New project lists the kinds that `!CppIDE` makes, and F5 builds and runs each:

| Kind | Made from | F5 |
|---|---|---|
| A desktop application whose window is drawn | `cpp-glazier` | builds it and starts it, as a double-click does |
| A desktop application on the icon bar, with no window | `cpp-iconbar`. Its icon and the icon's menu are in its Layout, drawn as a window is, and a click on the icon is counted | builds it, and its icon appears on the icon bar |
| A program for the command line | `cpp-cli`, which counts words with its own class | builds it and runs `make run`, and its output appears in the Output window |
| A library | `cpp-lib`: `libNAME.a`, what a list of numbers says, and `test`, which tests it | builds both and runs the test |
| A web service | `cpp-service`: a page on port 8086, on Boost.Asio, for `!Services` | builds it and runs it until it is stopped |

Each kind is a folder in `!CppIDE.Templates`, a template of the `project` tool (its `template.conf` gives the summary the list shows, and `order`, its place in the list). If you add another folder there, New project lists another kind. *In* is where the project is created, which is Home's `projects.cpp`, or a directory typed there or dropped on the dialogue. A program run by `make run` is stopped by Esc, by Shift-F5, or by *Stop the program* on the menu.

**The samples.** *Samples*, on the window's menu, lists example projects that come with `!CppIDE`, each with its window drawn and its code written:

| Sample | What it shows |
|---|---|
| `Converter` | Units converted (miles, Celsius, pounds, pints) and a list of those done: a field read and checked, a choice, a table whose rows are clicked, and the program's own data kept beside its window (`converter_own`). |
| `Stopwatch` | Started, stopped and laps timed: the window's tick, handled in `main` beside the handlers that are made, buttons whose words change, and `std::chrono`. |
| `Tasks` | A list of things to do, ticked off with a click and kept between runs in Home's `Choices.Tasks`: Return adds, a menu item and a button that share a handler, and a file read and written. |

When you choose one, a copy of it is created in Home's `projects.cpp` and opened, ready for F5. You can change the copy freely. The one in `!CppIDE` is unchanged, so the sample can be copied again (the next copy is `Converter2`, and so on). If the open project has unsaved changes, you are asked about them first.

The IDE's window has the project's files on the left, the code in the middle, and the program's types and functions on the right. The bars between them can be dragged, and the IDE remembers their positions. Below are the messages from the compiler and clangd, and a line that reports what has just happened.

## Drawing the window

Click the window under *Windows* on the left. It opens as the program will show it, with `!Glazier`'s editor beside it, showing its parts, the tree of the window's contents, and the properties of the selected item. `!Glazier`'s own Help explains how to draw with it. In short, drag a part to the window, or double-click it to add it to the selected item, and type its properties on the right.

![!CppIDE with the window drawn beside it, and its editor](../pictures/cppide-design.png)

Each control that does something has a *Handler*, under *What it does*. It follows the control's name until you give it its own name. When you save the window (F3 in its editor), two things happen: `TallyLayout.hpp` is regenerated, and any handler missing from your file is added to it, empty, as an unsaved change:

```cpp
void tally_addone(tally &w, const decl_result &e)
{
}
```

The IDE never changes or removes what you wrote in `Tally.cpp`. It only adds a handler that the window needs. *Go to the code*, in a control's properties, shows its handler, and a double-click on the control does the same. Under the window on the left, each control with a handler is listed, and a click goes to it.

## Reading and setting the controls

A handler receives `w`, the window, with a member for each named control. Each control has `get` and `set`, with a property's name. A value is text, a number or a truth value:

```cpp
void tally_addone(tally &w, const decl_result &e)
{
    const long n = w.count.get_int() + 1;
    w.count.set("value", n);
    w.said.set("text", n == 10 ? "Ten!" : "");
    w.addone.set("enabled", n < 99);
}
```

`get` returns the value as text. `get_int` returns it as a whole number, or 0 if it is not one. In that case `try_int` returns nothing, as a `std::optional<long>`, for a program that must know. `get_number` and `try_number` do the same for numbers with a decimal point. A number-input's whole number is the control's own, not its text read again. `value` is the content of a field, a number, an option or a choice, `text` is the wording of a text or a button, and `enabled` and `hidden` are truth values. The properties are those that `!Glazier` shows for the control. `e` describes what happened. For a list or a table, `e.value` is the row chosen.

## The code side

Return after a line that ends with `{`, `(` or `[` indents the next line by one tab stop, and `}`, `)` or `]` typed alone on a line moves it back out to the indent of its partner's line. clangd, C++'s language server, reads the code as you type. Problems are marked under their lines a moment after you stop typing, and counted at the top.

After `.`, `->` or `::` a list of possible completions opens under the caret, and it follows as you type the word. Up and Down choose an entry, and Return replaces the word begun with the chosen one. Any other key closes it.

On the right are the program's types, with their members, and then its functions, each where it is defined. A click on one goes to its line.

![The types and functions on the right: the window's struct, with a member for each control](../pictures/cppide-classes.png)

**A control renamed.** Rename `button1` to `addone` in the window, and clangd renames it in your code: the member, `w.button1` to `w.addone`, wherever it is used, and the handler, `tally_button1` to `tally_addone`, if it still had the control's name. The changes are made in your files but not yet saved, and the line at the foot reports how many there are and where. If clangd cannot rename something (for example, because the code does not compile), the line at the foot tells you. Rename it by hand before you save the window, otherwise the window's new handler is added beside the old one. A handler given another name by hand, under *Handler*, is a new handler, and the old one stays in your file. A control whose name is removed, or that is removed from the window, while your code still uses it is named in the foot when the window is saved. Change the code, or the build fails.

## The Code menu

*Code*, on the window's menu, asks clangd about the code at the caret. An item that needs a name is greyed out when the caret is not on one, and all of them are while clangd is not running (or the file shown is not a source).

| Item | Key | What it does |
|---|---|---|
| Go to definition | F4 | Goes to where the name is defined. A library's header (such as `<cstdio>`) is also shown, for reading only. |
| Go to declaration | | Goes to where it is declared, most often a header. |
| Find references | Shift-F4 | Lists every place that uses it, with its line. A click on one goes there. |
| Rename symbol... | F2 | Gives it a new name, wherever the project uses it, as unsaved changes. A control's member, such as `w.said`, is named in the file made from the window, so it is renamed in the window instead. Give the control its new name there, and the code follows. |
| Show info | F1 | Shows in the foot what the name is, with its type and its comment. |
| Complete | | Opens the list of what can come next, as `.` does. |
| Format document | Ctrl-F8 | Lays the file out according to the project's `.clang-format`. A project with none is given one (4 spaces, a function's brace on its own line, lines left at their existing length), which you can change as you like. |
| Format selection | Ctrl-Shift-F8 | Lays out only the selected lines. |
| Next problem, Previous problem | F8, Shift-F8 | Go to the next error or warning after the caret, or the one before, from clangd or the last build, wrapping round to the first. |
| Problems... | F7 | Lists them all. A click goes to one. |
| Symbols in this file... | F6 | Lists the file's types, functions and members, each with the type it is in. A click goes to one. |
| Header or source | Ctrl-F4 | Goes from a source to its header and back, for example from `Tally.cpp` to `TallyLayout.hpp`, the header it includes. |

The keys are those that ROSLIN's IDEs share, so F4 and Shift-F4, F2, F1, F8 and Shift-F8 do the same in each.

Format changes the text in the editor, so Undo (Ctrl-Z) reverses it, and nothing is written until you save. The same is true of Rename, whose changes are in your files but not yet saved.

## Editing, and what is kept

*Edit*, on the window's menu, has Undo (Ctrl-Z), Redo (Ctrl-Y), Find (Ctrl-F), Find next (Ctrl-G) and Go to line (Ctrl-J).

The IDE keeps a copy of the changes that are not saved, and writes it again about once a minute while you work. If the IDE is stopped by a fault, or the power goes, it shows you those changes when you next start it. *Open* opens the project with the changes, which are still not saved, *Later* keeps the copy for the next time, and *Discard* removes it.

*C++ manual*, on the window's menu, opens this manual in `!Books`. *Class picture* shows the project's types as boxes, with a line from a member to the type it holds. A click on a name goes to its line, and a box can be dragged.

## Building, running and debugging

| Key | What it does |
|---|---|
| F3 | Save the project's changed files |
| Ctrl-F9 | Build: make, in the project |
| F5 | Save, build and run; while debugging, continue |
| Ctrl-F5 | Save, build and run under the debugger |
| Shift-F5 | Stop the program being debugged, or run |
| Esc | Stop the program run |
| F10, F11, Shift-F11 | Step over a line, into a function, out of it |

Messages from make are shown under the lines they concern, and in the list at the foot, where a click goes to the line. A program run with F5 is run as its `!Run` would run it, and the foot reports when it ends. If it fails, for example by writing through a null pointer, the foot reports what it did, and Debug shows where.

Click in the margin, left of the line numbers, to set a breakpoint there, and click again to remove it. Ctrl-F5 builds the program (the template's Makefile builds with `-g -O0`, for the debugger) and runs it under lldb-dap. When it reaches a breakpoint, or does something that is not allowed, it stops. The line is marked with an arrow, and the foot shows the calls that led there and the function's variables. A `+` before a variable means it has parts, and a click on it shows them. Click a call to see its line. When it stops, the IDE comes to the front so that the keys reach it. F5 sends it back behind the program's window, so that you see what the program does next.

![Stopped at a breakpoint in a handler: the calls and the variables at the foot](../pictures/cppide-stopped.png)

## !CppIDE and !Code

`!Code` is the IDE for any C or C++ program: one file, a project with a Makefile or CMake, a command, a service. `!CppIDE` is for one kind of program, a desktop application whose windows are drawn, and it understands that program's two halves, the window and the code. A project made in `!CppIDE` is an ordinary project with a Makefile, so it can also be opened in `!Code` (*Open in !Code*, on the menu) and built with `make` in a task window.
