# !DylanIDE

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!DylanIDE**

!DylanIDE shows a [Dylan](dylan.md) program as its classes and functions, whichever files they are in. You can change one of them while the program runs, and the next call uses the new one. It is written in Dylan itself, and uses the compiler in !Dylan.

![!DylanIDE: the classes of a small library, and the source of one below](pictures/dylanide.jpg)

## How to start

1. Open !DylanIDE from the Languages tab of !Launch. The Projects window opens. Later, your last project opens instead.
2. Type `Garden` beside Name and click **Make**. A project is made in `Home.projects.dylan`, with a small program.
3. Press F5. The program runs in a task window: it says hello, and squares three numbers.
4. Press F6 for the listener. Type `square(12)` and press Return. The first time, the program is compiled. The answer is 144.

## Change it while it runs

1. In the project's window, open **Functions** and double-click `square`. Its source opens in a window.
2. Change `n * n` to `n * n * n`.
3. Press Ctrl-F9. The running program has the new function, and nothing is written to the file yet.
4. In the listener, press Up and Return. The answer is now 1728.
5. Press F3 in the function's window to save it, or change it back.

This works while a program's own windows are open. Type `main()` in the listener to open them, and go on changing.

## Find your way

| To do this | Do this |
| --- | --- |
| Find a definition by its name | Ctrl-F |
| See what uses it, and what it uses | Shift-F4 |
| See a class's slots, methods and relations | double-click the class |
| See which method a call would choose | open the generic function, and type the classes in Apply to |
| Look inside a value | **Inspect**, in the listener |
| See all that is wrong | F8 |

## Keys

| Key | What it does |
| --- | --- |
| F5 | run the program in a task window |
| F6 | the listener |
| F8 | the errors of the whole project |
| F9 | read the files again |
| Ctrl-F9 | compile the definition into the running program |
| F3 | save the definition |

## Files

A project is a library, with a `.lid` file, or one Dylan program. Drop either on the icon bar icon. The files stay ordinary text for any editor.

## Advice

- **Save what you have compiled.** A `+` marks a definition that the running program has and the file has not. Restart goes back to the files.
- **Use Restart and replay for a clean run.** It starts from the files and evaluates your entries again, in order.
- **Choose Forget values before you change a class.** A class cannot change while an object of it is held, and the listener holds its answers.
- **Turn on Stop at errors in the listener.** An error then holds the program where it is, and shows the calls that led there.
- **Press F9 after you use another editor.** !DylanIDE does not write over a file that has changed since it was read.
- **Begin from an example.** The Projects window lists the samples. Double-click one for a copy of your own.

## More

- The book has a chapter on [projects](../ROSLINLANG/dylan/guide/05-dylanide-projects.md), one on [the browsers](../ROSLINLANG/dylan/guide/06-dylanide-browsers.md) and one on [the listener](../ROSLINLANG/dylan/guide/07-dylanide-listener.md).
- [The Dylan book](../ROSLINLANG/dylan/README.md) teaches the language.
- [!LispIDE](lispide.md) works in the same way for Common Lisp.
