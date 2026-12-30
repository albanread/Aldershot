# Windows

A Beef program creates its windows with Declaritive, ROSLIN's library for windows. A window is described by a JSON text, which states what it contains and how it is laid out. The program defines what is to happen with methods of the window's class. All of this is in the library `RiscOs`.

## A window

This is `!Beef`'s `Examples.Window`:

```beef not
using System;
using RiscOs;

class HelloWindow : Window {
	int clicks;

	public this() : base("""
		{'type':'window','id':'hello','title':'Hello from Beef','body':{'type':'stack','children':[
		{'type':'text','id':'msg','text':'Type a name and press Greet'},
		{'type':'field','id':'name','value':'ROSLIN'},
		{'type':'button','id':'greet','text':'Greet','event':'greet','default':true}]}}
		""") {
	}

	public override void OnClick(Event e) {
		if (e.Name != "greet")
			return;
		this.clicks++;
		let name = scope String();
		GetValue("name", name);
		let text = scope String();
		text.AppendF("Hello, {}! (click {})", name, this.clicks);
		SetText("msg", text);
		Console.WriteLine(text);
	}
}

class Program {
	public static void Main() {
		Desktop.Start("Hello from Beef");
		let w = scope HelloWindow();
		w.Open();
		Desktop.Run();
	}
}
```

![The window after a click on Greet](../pictures/hello-window.jpg)

1. `using RiscOs;` brings in the classes of this chapter.
2. The description gives an `id` to each part that the program will need. JSON has double quotes around its strings, but in a description they may be single quotes, which are easier to write in a Beef string. A string between `"""` and `"""` may span several lines.
3. The window's class is derived from `Window`, and passes its description to `base`. It can have its own fields, for whatever belongs to the window.
4. An overridden method such as `OnClick` is called when that event occurs in the window.
5. `Desktop.Start` names the program to the desktop. `Open` opens the window. `Desktop.Run` waits for events and passes each to its window's method. It returns when the last window is closed, or when the program quits.

Run it with `*Beef`, or by double-clicking it. In `!Code`, F7 runs it in the desktop. `*Beef -build` builds a program from it that runs by itself.

## Descriptions

Declaritive's book, [Declaritive](../../declaritive/README.md), describes every kind of part with an example, and how to arrange them in stacks, rows, grids, tabs, panes and menus. `!Glazier` draws a window and writes its description, which a program can pass to `Window` unchanged. In `!BeefIDE` an application's window is drawn in this way, and its Beef code is generated for you: a class for the window, and a method in your class for each event ([!BeefIDE](../guide/04-beefide.md#an-application-with-a-window)).

A description can also be kept in a separate file, which may contain several windows. `new Window(file, id)` creates the window with that `id`.

## Parts of a window

A window reads and changes its parts by their `id`:

| Method | What it does |
|---|---|
| `GetText(id, into)`, `SetText(id, text)` | what a label or a button shows |
| `GetValue(id, into)`, `SetValue(id, value)` | the contents of a field, or the selected choice |
| `Get(id, property, into)`, `Set(id, property, value)` | any property that the description can give |
| `GetModel(name, into)`, `SetModel(name, value)` | a model, which is a named value that parts can be bound to |
| `Patch(json)` | several changes at once, as JSON |
| `Update(description)` | redraws the window from another description |
| `Open()`, `Close()` | shows and removes the window |

The value read is appended to the string `into`, as with the library's own methods.

## Events

`Desktop.Run` passes each event to the window it occurred in, by calling its method `OnEvent`. That method calls the method for the event's kind, and a window overrides those it needs:

| Method | When |
|---|---|
| `OnClick` | a button, or another part with an `event`, is clicked; `e.Name` is its event |
| `OnChange` | a field, a choice or a check box changes; `e.Value` is its new value |
| `OnSubmit` | Return is pressed in a field |
| `OnMenu` | a menu entry is chosen; `e.Name` is its event |
| `OnClose` | the window is closed |
| `OnKey` | a key is pressed that the window did not use; `e.Number` is its code |
| `OnDrop` | a file is dropped on the window; `e.Value` is its name, `e.Number` its type |
| `OnTick` | time passes (see below) |
| `OnOther` | anything else |

The `Event` also has `e.Id`, the part's `id`, and `e.Window`, the window. It belongs to the desktop and is reused for the next event, so a method that needs to keep any of it must copy it.

Events that belong to no window, such as a click on the program's icon on the icon bar, are sent to `Desktop.OnOther`, if the program sets it:

```beef not
Desktop.OnOther = new (e) => {
	if (e.Kind == .IconBar)
		Console.WriteLine("clicked on the icon bar");
};
```

### Doing something from time to time

`Desktop.Brisk(50)` makes the desktop send each window an `OnTick` at least every half second (50 hundredths), even when nothing else happens. `Desktop.Brisk(0)` stops it.

## Quitting

`Desktop.Run` returns when the last window closes, when the Task Manager quits the program, or when the program calls `Desktop.Quit()`. A program with unsaved work can ask about it first:

```beef not
public override void OnClose(Event e) {
	if (this.changed && Desktop.AskUnsaved("Notes", 1) == 2)
		Desktop.Stay();
}
```

`AskUnsaved` returns 1 for Discard, 2 for Cancel and 3 for Save. `Desktop.Stay()` refuses the quit that has just been requested.

## Reporting a message

`Desktop.Report(text)` shows a message in an error box of its own.

## Testing a program with windows

`Press(id)` presses a part of the window as if the user had done so, and its `OnClick` arrives through `Desktop.Run`. A program can test itself in this way, as the tests of `!Beef` do.

## See also

- [SWIs and the desktop](01-swis-and-the-desktop.md): SWIs and `*` commands from Beef
- [Declaritive](../../declaritive/README.md): every part of a window with an example, and windows that are drawn instead of typed
