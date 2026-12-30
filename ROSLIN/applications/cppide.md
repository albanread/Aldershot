# !CppIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!CppIDE**

!CppIDE makes desktop applications in C++. You draw the window with the mouse and write only what its buttons do. The window and the code stay together: a new button gets its function, and a control renamed in one is renamed in the other. It also makes programs for the command line, libraries and small web services.

![!CppIDE: the Abacus sample, with its sources at the left and its types at the right](pictures/cppide.jpg)

## How to start

1. Open !CppIDE from the Languages tab of !Launch.
2. Click MENU and choose `New project`. Keep the first kind, a desktop application whose window you draw, and call it Hello. Click "Make it".
3. Press F5. It is saved, built and run. Type a name in its window and click Greet.
4. Close it. In !CppIDE, click the window under Windows, at the left. It opens with its parts and their properties beside it.
5. Drag a button in. Give it the name `shout`, and press F3. An empty function for it is added to your program.
6. Double-click the button to go there, and fill it in.

```cpp
void hello_shout(hello &w, const decl_result &e)
{
    const std::string who = w.name.get("value");
    w.said.set("text", "HELLO, " + who + "!");
}
```

7. Press F3, and then F5.

`w` is the window, and each control that has a name is a part of it.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | build and run, stop |
| Ctrl-F9 | build only |
| F8, Shift-F8 | the next problem, the one before |
| F1, F4 | what the name at the caret is, where it is defined |
| Shift-F4, F2 | where it is used, rename it everywhere |
| Ctrl-F4 | from a source to its header, and back |
| Ctrl-F8 | lay the file out neatly |
| Ctrl-F5, F10, F11 | debug, the next line, into a function |

## Files

Projects are in `projects.cpp` in Home, each with a Makefile, so `make` in a task window builds them too.

## Advice

- **Name a control before you write code for it.** Its name becomes `w.name` in the program. Renaming later works, but a good name from the start reads better.
- **Rename a control in its window, not with F2.** The code follows. F2 is for your own names.
- **Never edit the file that ends in Layout.hpp.** It is made from the window each time you save that.
- **Use `try_int` for what people type.** `get_int` gives 0 for "ten", and you cannot tell that from a real nought.
- **Click in the margin and press Ctrl-F5 when a program falls over.** It stops at the line, with its variables, rather than ending.
- **Copy a sample.** `Samples` has Converter, Stopwatch and Tasks. Tasks shows how to keep data between one run and the next.

## More

- [The chapter on !CppIDE](../ROSLINLANG/c/guide/09-cppide.md) has every part of it, in [the C and C++ book](../ROSLINLANG/c/README.md).
- [!Code](code.md) is for C and C++ programs of every other kind.
- [!Glazier](glazier.md) is the window editor on its own.
