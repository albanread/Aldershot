# !ModulaIDE

`!ModulaIDE` is where Modula-2 programs of more than one module are written, run and corrected. It is in `Apps.Languages`, beside `!Modula2`, which the desktop must have seen first, so open the directory once. This chapter takes you through a first program, a class, and an application with a window that you draw. Most of the steps are also performed by its test, `modulaidetest`.

## A first program

1. Double-click `!ModulaIDE`. Its icon appears on the icon bar and its window opens. The first time, there is no project.
2. Press MENU over the window and choose *New project...* from the Project menu. Give it the name `Demo`, choose *A program, its output here*, and click *Make*.
3. The project is created in `Home.projects.modula2.Demo` and opened. Its program module, `main`, is shown in the middle of the window. The files are on the left. `Greet` is a module of the project's own, with a definition and an implementation.
4. Press `F5`. Every file is saved, the program is compiled and run, and its output appears in the Output tab at the foot:

```text
Hello, world! This is Demo.
```

### A mistake

Change `Greet.Hello` to `Greet.Helo` and stop typing. After a moment a row appears in Problems, with a mark under the place:

```text
the module 'Greet' has no 'Helo'
```

You did not have to compile, because the compiler reads the program as you type. `F8` moves to the next problem, and `F9` compiles every module without running anything.

Now delete `Helo` and type the dot again. A list opens of what `Greet` exports, with each one's heading. Up and Down choose a name, Return inserts it and Escape closes the list. Typing three letters of any name lists the names that match.

`F1` on a name describes it, with the comment beside its declaration. `F4` goes to its declaration, in your modules or in the library, which is shown read-only. `Shift-F4` lists every place that uses it, in Found, and `F2` gives it a new name in all of them.

### A module of your own

*New module...*, on the Project menu, asks a name and writes the first lines of a definition module and its implementation. When you have added a procedure to the definition, the compiler reports that the implementation lacks it. Place the caret there and press `Ctrl-F8`, *Quick fix*, and the procedure is written, with an empty body.

*Quick fix* can also import a name that a library module has. Type `WriteCard(6, 1)` in a program with no import for it, and press `Ctrl-F8` on the name.

## A class

[Classes](../language/10-classes.md) describes what a class is. Here you write two, and let the IDE do part of the typing.

1. Replace the text of `main` with this:

```modula2
MODULE main;
FROM STextIO IMPORT WriteString, WriteLn;

ABSTRACT CLASS Animal;
  VAR name: ARRAY [0..19] OF CHAR;
  ABSTRACT PROCEDURE Speak;
END Animal;

BEGIN
  WriteString("Pets"); WriteLn
END main.
```

2. Click the *Classes* tab on the right. It shows `Animal (abstract)`, and what it has.
3. Choose *New class...* from the Project menu. Give it the name `Dog`, choose `Animal` under *It extends*, and click *Write it*.
4. The class is written before the module's `BEGIN`. In *Classes* it appears under `Animal`, with a row *to write: Speak*, because `Dog` must have a body for each abstract procedure that it inherits. The compiler says the same in Problems.
5. Press `Ctrl-F8`. The procedure is written. Put this in its body:

```modula2 not
    WriteString(name); WriteString(": Woof!"); WriteLn
```

6. Declare a variable after the classes, and use it in the module's body:

```modula2 not
VAR rex: Dog;

BEGIN
  CREATE(rex); rex.name := "Rex";
  rex.Speak;
  DESTROY(rex)
END main.
```

7. Press `F5`. Output shows `Rex: Woof!`.

A class in a definition module has two parts, which must agree. *New class* writes both.

![The Classes tab, with Dog under Animal and the procedure that Quick fix has written](../pictures/modulaide-classes.jpg)

## An application with a window

1. Choose *New project...* again. Give it the name `Hello` (nine letters at most, as it is an application) and choose *An application with a window*.
2. It is created as `!Hello` in `Home.projects.modula2.Hello`. The tree on the left shows its files in three groups:
   - *Program*: `Main`, which is yours, and `MainLayout`.
   - *Windows*: `Layout`, the window, with its event `greet` under it.
   - *Other files*: `!Run`, `!Help` and the other files that make it an application.
3. Press `F5`. A window opens with a field and a button. Type a name and click *Greet*. A greeting appears below. Close the window.

The window was not written as code. It was drawn in `!Glazier`, and `Layout` is the drawing. `MainLayout` is generated from it. It has a class, `Page`, with a variable for each control and a procedure for each event. `Main` has your class, which inherits that one and overrides the procedures:

```modula2 not
CLASS Page;
  INHERIT MainLayout.Page;

  OVERRIDE PROCEDURE DoGreet (VAR e: Wimp.Event);
  VAR who, answer: Wimp.Text;
  BEGIN
    name_.GetValue(who);
    Concat("Hello, ", who, answer); Append("!", answer);
    said.SetText(answer)
  END DoGreet;

END Page;
```

`name_` is the field. It has a `_` because a window has a variable `name` already.

### Drawing the window

Press `Ctrl-E`, or choose *Draw the window* from the window's menu. `!Glazier`'s editor opens on `Layout`, here in `!ModulaIDE`, with the window beside it as it will appear.

![Layout drawn beside Main, with a button chosen](../pictures/modulaide-drawn.jpg)

Add a button that empties the field:

1. Click `greet` in the tree to select it, and double-click *Button* in *Controls*. The new button is placed after `greet`, in the same row.
2. In its properties, give it the name `clear` and the text `Clear`.
3. Under *What it does*, give *Handler* the name `clear`.
4. Press `F3`. The window is saved, and `MainLayout` is generated again. The line at the foot shows that `DoClear` was added to `Main`.
5. Click *Go to the code* in the properties, or click `clear: clear` under `Layout` in the tree. The caret is placed in `DoClear`. Complete it:

```modula2 not
  OVERRIDE PROCEDURE DoClear (VAR e: Wimp.Event);
  BEGIN
    name_.SetValue(""); said.SetText("")
  END DoClear;
```

6. Press `F5`, type a name, click *Greet* and then *Clear*.

A procedure's name is `Do` and the event's name. For example, `say hello` calls `DoSayHello`. When you rename an event, a procedure for its new name is added, and the old one stays where it is, with your code in it. `!ModulaIDE` reports that no event calls it now. Move the code you want to keep, and delete the old procedure.

### Running it by itself

The application is a directory like any other on the desktop. Double-click `!Hello` and it runs as it does with `F5`. `Ctrl-F9` builds a program from it that runs without `!Modula2`. That needs the SDK, `System:sdk`.

## The samples

*Samples...*, on the Project menu, has a picture for each sample. *Open and run* copies the one that you choose into `Home.projects.modula2`, opens it and runs it. The copy is yours to change.

| Sample | What to read it for |
|---|---|
| Aquarium | [Traced classes](../language/10-classes.md) that inherit one abstract class: a list of creatures, each moved and drawn by its own procedures |
| Contacts | A window from `!Glazier`, a table that is searched as you type, and a file |
| Lanterns | A game whose rules are a class that knows nothing of its window |
| Savings | A form that checks what is typed, a table and a chart |
| Sketchpad | Shapes that show and save themselves, dragged with the mouse, and the question about work that is not saved |

## Finding a fault

The debugger stops the program at a line that you choose, and shows the values of its variables. It needs the SDK.

1. Open the project `Demo`, and click in the margin, left of a line's number. A mark appears, which is a *breakpoint*.
2. Press `Ctrl-F5`. The program is built with debug information and started. It stops when it reaches the line, before it is executed.
3. The *Debug* tab shows the procedure in which it stopped, its parameters and variables, the module's variables, and the calls that led there. Click a record or an object that has a `+` to see what is in it.
4. `F10` runs one line. `F11` goes into the procedure that the line calls, and `Shift-F11` runs to the end of the present one. `F5` continues to the next breakpoint, and `Shift-F5` stops debugging.

`Shift-F9` shows the value of the name at the caret on the line at the foot.

## The keys

| Key | What it does |
|---|---|
| `F5` | saves every file and runs the program; `Esc` stops it |
| `F9` | compiles every module without running anything |
| `Ctrl-F9` | builds a program that runs by itself |
| `Ctrl-F5` | builds the program and debugs it |
| `F8`, `Shift-F8` | the next problem, the previous one |
| `Ctrl-F8` | corrects the problem at the caret, where it can |
| `F1` | describes the name at the caret |
| `F2` | renames it everywhere |
| `F4`, `Shift-F4` | goes to its declaration, lists its uses |
| `F3` | saves every file, and the drawn window |
| `Ctrl-E` | draws the application's window |
| `Ctrl-F`, `Ctrl-G`, `Ctrl-J` | find, find the next, go to a line |
| `Ctrl-F7` | hides or shows the tabs at the foot |

`!ModulaIDE`'s own help, *Help...* on its icon bar menu, lists them too.

## See also

- [Classes](../language/10-classes.md)
- [Applications and the Wimp library](10-applications-and-the-wimp-library.md)
- [Modula-2 in Code and Make](07-code-and-make.md)
