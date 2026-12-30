# The program's files

**Make files for**, on the editor's menu, creates two files beside the layout, for the chosen language (WimpBASIC needs only the second):

- *The made file* loads the window, names its controls, and calls a handler for each event. It is rewritten completely each time. Do not edit it.
- *Your file* is written once, with an empty handler for each event and the few lines that start the program. After that it is yours.

The names are derived from the window's **Name**, so give a new window its name first. For a window named `shopping`:

| Language | The made file | Your file |
|---|---|---|
| BBC BASIC | `ShoppingLayout` (&FFB, a library) | `Shopping` (&FD1, text) |
| Beef | `ShoppingLayout` (&A8D) | `Shopping` (&A8D) |
| C++ | `ShoppingLayout.hpp` | `Shopping.cpp` |
| Lisp, and Lisp with classes | `shopping-layout.lisp` | `shopping.lisp` |
| Logo | `ShoppingLayout` (&A72) | `Shopping` (&A72) |
| Modula-2 | `ShoppingLayout` (two files, &A7C and &A7B) | `Shopping` (&A7B) |
| Oberon | `ShoppingLayout` (&A8A) | `Shopping` (&A8A) |
| Python | `shopping_layout.py` | `shopping.py` |
| WimpBASIC | none | `Shopping` (&FD1, text) |

## What is never changed

`!Glazier` removes nothing from your file, and changes nothing in it. When the window has an event for which your file has no handler, it asks, and adds an empty handler in one place, which is at the end of the file or after the last handler.

![The question before a handler is added](../pictures/glazier-ask.png)

If your file is open in an editor, save it there before you click **Add**, and load it again afterwards. `!Glazier` cannot see what is in another program's window.

- A handler that the window has stopped using stays in your file, and the line at the foot reports that it is not used.
- If you change a handler's name in `!Glazier`, the new name is given an empty handler, and the old handler stays. Move its contents to the new one.
- A handler that is written in an unusual way may not be found. An empty one is then added beside it, and the compiler reports that there are two. Keep yours.

## Quit

Quit in the window's menu, or in the icon's, ends the program without a handler. If the program may have unsaved work, give that menu item the **Handler** `quit`. Your file then has a handler for it, which is also called when the desktop is shut down or the Task Manager asks the program to quit. [Work that is not saved](../guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved) explains what the handler should do. An Oberon program has no such handler, and nor has Lisp with classes, because their libraries ask the user themselves.

## Names

A handler takes its name from **Handler** in the control's properties. This follows the control's **Name** until you give it a different one. Two controls, or a button and a menu item, may have the same handler.

Keep names to letters, digits and hyphens or underscores, with a letter first. Each language writes them in its own way. Here the control's name is `what` and the handler's is `add`:

| Language | The handler | Reading the control | Setting it |
|---|---|---|---|
| BBC BASIC | `PROCshopping_add(id$,value$)` | `FNshopping("what")` | `PROCshopping_set("what","")` |
| Beef | `Add(Event e)` | `GetValue("what", into)` | `SetValue("what", "")` |
| C++ | `shopping_add(shopping &w, const decl_result &e)` | `w.what.get("value")` | `w.what.set("value", "")` |
| Lisp | `(on-add)` | `(value "what")` | `(setf (value "what") "")` |
| Lisp, with classes | `(command shopping :add)` | `(shopping-what w)` | `(setf (shopping-what w) "")` |
| Logo | `shopping.add` | `shopping.get "what` | `shopping.set "what "` |
| Modula-2 | `DoAdd` | `what.GetValue(s)` | `what.SetValue("")` |
| Oberon | `p.DoAdd` | `p.what.Get(s)` | `p.what.Put("")` |
| Python | `self.add(event)` | `self["what"]` | `self["what"] = ""` |
| WimpBASIC | `PROCshopping_add` | `TEXT$("what")` | `TEXT$("what") = ""` |

Where a name is a keyword of the language, as `new` and `delete` are in C++, it is followed by `_`: `shopping_delete_`.

## A handler in each language

This is the handler for the **Add** button of [the first window](02-a-first-window.md), which takes the contents of the field and then empties the field.

BBC BASIC:

```bbcbasic
DEF PROCshopping_add(id$,value$)
LOCAL what$
what$=FNshopping("what")
PROCshopping_set("what","")
ENDPROC
```

Beef:

```beef
	public override void Add(Event e) {
		let what = scope String();
		GetValue("what", what);
		SetValue("what", "");
	}
```

C++:

```cpp
void shopping_add(shopping &w, const decl_result &e)
{
    std::string what = w.what.get("value");
    w.what.set("value", "");
}
```

Lisp:

```lisp
(defun on-add ()
  "button add"
  (let ((what (value "what")))
    (setf (value "what") "")
    (print what))
  nil)
```

Lisp, with classes:

```lisp
(defmethod command ((w shopping) (name (eql :add)))
  "button add"
  (let ((what (shopping-what w)))
    (setf (shopping-what w) "")
    (print what)))
```

Logo:

```logo
to shopping.add
  local "what
  make "what shopping.get "what
  shopping.set "what "
end
```

Modula-2:

```modula2 not
  OVERRIDE PROCEDURE DoAdd (VAR e: Wimp.Event);
  VAR s: Wimp.Text;
  BEGIN
    what.GetValue(s);
    what.SetValue("")
  END DoAdd;
```

Oberon:

```oberon
PROCEDURE (p: Page) DoAdd;
	VAR what: ARRAY 64 OF CHAR;
BEGIN
	p.what.Get(what);
	p.what.Put("")
END DoAdd;
```

Python:

```python more
class Shopping(ShoppingLayout):
    def add(self, event):
        what = self["what"]
        self["what"] = ""
```

WimpBASIC:

```bbcbasic
DEF PROCshopping_add
LOCAL what$
what$ = TEXT$("what")
TEXT$("what") = ""
ENDPROC
```

## What each language needs

| Language | To know |
|---|---|
| BBC BASIC | Your file contains the poll loop, in which `FNshopping_poll` waits for one event and calls its handler. The program finds the library and the layout through `<Shopping$Dir>`, which an application's `!Run` sets |
| Beef | Your class `ShoppingWindow` is derived from `ShoppingLayout`, and a handler is a method that overrides one of the same name there. `!BeefIDE` creates and runs [such applications](../../beef/guide/04-beefide.md#an-application-with-a-window) |
| C++ | The layout is also found through `<Shopping$Dir>`. Each control with a name is a member of `shopping`. Your own data for the window is kept in `struct shopping_own`, which you define, and `w.own` points to it. `!CppIDE` starts a project of this kind from *New project...* |
| Lisp | The handlers take no arguments. `declaritive:event-value` has the event's value. A handler that returns `:quit` ends the program |
| Lisp, with classes | The window is a class, `shopping`, for the package `desktop`, which [the Lisp book](../../lisp/guide/09-objects-and-windows.md) teaches. A handler is a method: `command` for a button or a menu item, `changed` for a control with a value, `part-event` for a piece of a control. The package asks about work not saved itself, so Quit has no handler |
| Logo | The procedures are placed before the lines that start the program. `!LogoIDE` creates and runs such applications |
| Oberon | A window that holds a document has `Read` and `Write` in your module, for its file. Untick **Holds a document** for one that does not, such as a dialogue box. A control that is missing from the layout, or that has a different type, stops the program when the window is created, with a message that names the control |
| Python | `self.window` is the window, for calls other than reading and setting a value. The layout is found beside the program |
| WimpBASIC | There is only one file, the program, because its compiler reads the layout and no second file is needed. The procedure for the event `add` of the window `shopping` is `PROCshopping_add`, with no parameters. `!WimpBASIC` creates and runs such applications |

In Oberon a control with no **Handler** passes its changes to the window's `Edited`.

## From a command line

```text
*Run <Glazier$Dir>.!RunImage --make LANGUAGE FILE
```

does the same without asking, for use in a Makefile. LANGUAGE is `bbcbasic`, `beef`, `cplusplus`, `lisp`, `lispclasses`, `logo`, `modula2`, `oberon`, `python` or `wimpbasic`. If FILE contains several windows, files are created for each.

## Programs in other languages

The layout is loaded with one call, and the program is written by hand. [The calls in each language](../reference/01-the-calls-in-each-language.md) gives the call's name for each language.

A language is defined by one text file in `!Glazier`'s `Languages` directory. The file specifies how a handler is found, and contains the text of each file with places for the names. To add a language, put a file there, using the existing files as examples. `!Glazier` lists the languages it finds.

## See also

- [A first window in !Glazier](02-a-first-window.md#the-programs-files)
- [The calls in each language](../reference/01-the-calls-in-each-language.md)
