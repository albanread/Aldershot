# !BeefIDE

`!BeefIDE` is where Beef programs are written, run and corrected on ROSLIN. It is in `Apps.Languages`, beside `!Beef`, which the desktop must have seen first, so open the directory once. This chapter takes you through a first program and then an application with a window that you draw. Every step is also performed by the test of `!BeefIDE`, `beefidetest`.

## A first program

1. Double-click `!BeefIDE`. Its icon appears on the icon bar and its window opens. The first time, there is no project.
2. Choose *New project...* from the Project menu. Give it the name `Demo`, choose *A program, its output here*, and click *Make*.
3. The project is created in `Home.projects.beef.Demo` and opened. Its program, `main.bf`, is shown in the middle of the window. It is the same program that `!Code` creates ([Beef in !Code](02-beef-in-code.md#a-project)).
4. Press `F5`. Every file is saved, the program is compiled and run, and its output appears in the Output tab at the foot:

```text
Hello, world! This is Demo.
1 squared is 1
2 squared is 4
3 squared is 9
their sum is 14
```

### A mistake

Change `g.Greet("world");` to `g.Gret("world");` and stop typing. After a moment a row appears in Problems, with a mark under the line:

```text
`Greeter` has no method `Gret`
```

You did not have to compile, because the compiler reads the program as you type. `F8` moves to the next problem, and `F9` compiles every file without running anything.

`!BeefIDE` can correct some mistakes itself. Place the caret on the name and press `Ctrl-F8`, or choose *Quick fix* from the window's menu. For a method, a field, a constructor or a case that you use before you have written it, it writes one into its class, with the types that you used. For a type that two of your `using`s both provide, it writes the one you choose in full, and it removes a `using` that nothing needs. Where there is more than one fix, it lists them. Here, however, `Gret` is a typing slip, and a fix would write a method `Gret`, so correct it by hand.

Now delete the `Gret` and type `g.` again. A list of the members of a `Greeter` opens: `Greet` and `greeting`. Up and Down choose a name, Return inserts it and Escape closes the list. Typing three letters of any name lists the names that match.

`F1` on a name describes it, with the `///` comment above its declaration. `F4` goes to its declaration, in your files or in Beef's library, which is shown read-only.

### Memory

Beef has no garbage collector, so what `new` creates, `delete` must free. Move the line `delete g;` up, so that it immediately follows `Greeter g = new Greeter("Hello");`, and press `F5`. The program is stopped when `g.Greet` uses the deleted object. The problem is placed at the line that *made* it, `new Greeter`, because that is the object you have to manage. [The memory guard](03-the-memory-guard.md) explains more, and [Ownership](../language/06-ownership.md) is the chapter on `new`, `delete`, `scope` and `defer`.

## An application with a window

1. Choose *New project...* again. Give it the name `Hello` (nine letters at most, as it is an application) and choose *An application with a window*.
2. It is created as `!Hello` in `Home.projects.beef`. The tree on the left shows its files in three groups:
   - *Program*: `Main`, which is yours, and `MainLayout`.
   - *Windows*: `Layout`, the window, with its event `greet` under it.
   - *Other files*: `!Run`, `!Help` and the other files that make it an application.
3. Press `F5`. A window opens, *Hello from Hello, in Beef*, with a field and a button. Type a name and click *Greet*. The line below them shows a greeting and counts the clicks. Close the window.

The window was not written as code. It was drawn in `!Glazier`, and `Layout` is the drawing. `MainLayout` is generated from it, and passes each of the window's events to a method of the same name. `Main` is your class, `MainWindow`, derived from `MainLayout`, with a method for each event:

```beef not
class MainWindow : MainLayout {
	int clicks;

	/// Greet pressed: the name in the field, said in the line below it
	public override void Greet(Event e) {
		this.clicks++;
		let name = scope String();
		GetValue("name", name);
		let text = scope String();
		text.AppendF("Hello, {}! (click {})", name, this.clicks);
		SetText("said", text);
	}
}
```

`GetValue` reads a part of the window by its name, and `SetText` changes one. [Windows](../riscos/02-windows.md#parts-of-a-window) lists them all.

### Drawing the window

Press `Ctrl-E`, or choose *Draw the window* from the window's menu. `!Glazier`'s editor opens on `Layout`, here in `!BeefIDE`:

- the parts you can add, at the left: *Arrange*, *Controls* and *Lists*
- the window's tree: the window, and each part in it
- the chosen part's properties
- and the window itself, as it will appear, beside your code

![Layout drawn beside Main, with the button greet chosen](../pictures/beefide-drawn.jpg)

Add a button that empties the field:

1. Click `greet` in the tree to select it, and double-click *Button* in *Controls*. The new button is placed after `greet`, in the same row. (A part can instead be dragged to the required place in the window or the tree.)
2. In its properties, give it the name `clear` and the text `Clear`.
3. Under *What it does*, give *Handler* the name `clear`.
4. Press `F3`. The window is saved, and its Beef code is generated. The line at the foot shows *Added to !Hello/Main: Clear*.

`Main` now has a method `Clear`, at the top of `MainWindow`. Nothing else in your file is changed. `MainLayout` is generated again, and is shown read-only, because any change to it would be lost the next time the window is saved.

5. Click *Go to the code* in the properties, or click `clear` under `Layout` in the tree. The caret is placed in `Clear`. Write this in it:

```beef not
	public override void Clear(Event e) {
		SetValue("name", "");
		SetText("said", "Type a name, and press Greet.");
	}
```

6. Press `F5`, type a name, click *Greet* and then *Clear*.

A handler's name is derived from the event's name. For example, `clear` calls `Clear`, and `say hello` would call `SayHello`.

### An event renamed or taken away

When you rename an event, the method for its new name is added, and the old one stays where it is, with your code in it. Nothing calls it now, and `!BeefIDE` reports this: *no event calls Greet now*. `MainLayout` keeps a method of that name while yours has one, so that the program still compiles. Move the code you want to keep into the new method and delete the old one. The next time the window is saved, `MainLayout` omits it too.

### Debugging

Click in the margin, left of a line's number, to put a breakpoint there. Then press `Ctrl-F5`, or choose *Debug* from the window's menu. The program is built with debug information, runs, and stops when it reaches the line. The *Debug* tab at the foot shows where it stopped, the calls that led there and the variables with their values. Click a struct or an object to see what it contains. Debugging needs ROSLIN's SDK (`System:sdk`), which contains the debugger.

`F10` goes to the next line, `F11` into the call on this line and `Shift-F11` out of the method. `F5` continues to the next breakpoint or the end, and `Shift-F5` stops debugging.

### Running it by itself

The application is a directory like any other on the desktop. Double-click `!Hello` and it runs as it does with `F5`. `Ctrl-F9` builds a program from it that runs without `!Beef`.

## The keys

| Key | What it does |
|---|---|
| `F5` | saves every file and runs the program; `Esc` stops it |
| `F9` | compiles every file without running anything |
| `Ctrl-F9` | builds a program that runs by itself |
| `Ctrl-F5`, `Shift-F5` | starts [debugging](#debugging), stops it |
| `F10`, `F11`, `Shift-F11` | while debugging: the next line, into a call, out of a method |
| `Shift-F9` | while debugging: the value of the name at the caret |
| `Ctrl-F7` | hides the tabs at the foot, or shows them |
| `F8`, `Shift-F8` | the next problem, the previous one |
| `Ctrl-F8` | corrects the problem at the caret, where it can |
| `F1` | describes the name at the caret |
| `F4` | goes to the name's declaration |
| `F3` | saves every file, and the drawn window |
| `Ctrl-E` | draws the application's window |
| `Ctrl-F`, `Ctrl-G`, `Ctrl-J` | find, find the next, go to a line |
| `Ctrl-Z`, `Ctrl-Y` | undo, redo |
| `Ctrl-F2` | closes the window. The project stays open, and the icon opens the window again |

*Samples*, in the Project menu, copies a sample into `Home.projects.beef` and opens it. `Shapes` prints, and `Lengths` is an application with a window.

`!BeefIDE` keeps a copy of your unsaved changes while you work, about once a minute. After a fault or a power cut, it offers them when you next start it. *Open* opens the project with the changes in it, not yet saved, and *Later* keeps the copy for the next time.

`!BeefIDE`'s own help, *Help...* on its icon bar menu, lists them too. *Beef manual*, on the window's menu, opens this book.
