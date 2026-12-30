# !Dylan

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Dylan**

Dylan was designed at Apple in the 1990s. It has the objects of Lisp in a syntax that reads like an ordinary language: everything is an object, and the classes of all a function's arguments choose which body of it runs. !Dylan is an editor with a Run key, and our own compiler, which turns the program into machine code each time you run it.

![!Dylan: a program and the window that it opens](pictures/dylan.jpg)

## How to start

1. Open !Dylan from the Languages tab of !Launch. The first time, a small program is there already. Later, your last one is.
2. Press F5. It is compiled and run, and its output appears below it.
3. Choose `File > New`, type this, and press F5.

```dylan
Module: animals

define class <animal> (<object>)
  constant slot name :: <string>, required-init-keyword: name:;
end class;

define class <dog> (<animal>) end class;

define method speak (a :: <animal>) => ()
  format-out("%s says nothing\n", a.name);
end method;

define method speak (d :: <dog>) => ()
  format-out("%s says woof\n", d.name);
end method;

define function main () => ()
  speak(make(<animal>, name: "Tortoise"));
  speak(make(<dog>, name: "Rex"));
end function main;
```

The first line names the module, and the blank line after it is needed. `main` is where a program starts.

## Open a window

1. Choose `File > Examples > Window` and press F5.
2. A window opens with a field and a button. A Dylan object answers the button.

There are 19 more programs in `Documents.Samples.Languages.dylan`, in Home. Each has a README.

## Keys

| Key | What it does |
| --- | --- |
| F5, Escape | run, stop |
| F9 | compile, and run nothing |
| F8, Shift-F8 | the next error, the one before |
| F6 | build a program file beside the source |
| Ctrl-F, F3, F4 | find, find the next, replace |
| Ctrl-G | go to a line |

## Files

Programs are Dylan files. A double-click runs one in a task window. Drop one on the window to edit it. In a task window, `*Dylan file` runs a program, and `*Dylan` alone takes an expression at a time.

## Advice

- **Mend the first error, then press F9.** One mistake often causes several, and the others may go with it.
- **Write spaces round operators.** A name in Dylan may contain a minus sign, so `a-b` is one name and `a - b` is a sum.
- **Give types where you know them.** A wrong value is then caught where it arrives, and the program is faster.
- **Say `required-init-keyword:` for what an object must have.** `make` then complains at once if you leave it out.
- **Catch what may go wrong.** `block () ... exception (e :: <error>) ... end` goes on after an error. Without it the program ends there, with the message.
- **Move to [!DylanIDE](dylanide.md) when the program grows.** It changes one function while the rest runs.

## More

- [The Dylan book](../ROSLINLANG/dylan/README.md) has [a tutorial](../ROSLINLANG/dylan/guide/04-tutorial.md), the language and its library.
- [The article](../languages/Dylan/README.md) tells where Dylan came from.
- [Windows from Dylan](../ROSLINLANG/dylan/riscos/02-windows.md) goes on from the Window example.
- [!Code](code.md) knows Dylan too.
