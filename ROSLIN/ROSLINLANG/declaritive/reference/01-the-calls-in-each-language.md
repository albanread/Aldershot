# The calls in each language

Every language on ROSLIN with a desktop uses the same Declaritive, and the descriptions are the same. The calls differ in name, and in how a program receives events. This chapter shows the main calls side by side. Each language's own book describes them in full.

## Making windows

| Language | Starting | A window from a description | A window from a layout |
|---|---|---|---|
| BBC BASIC, FasterBASIC | `SYS "Declaritive_Initialise"` | `SYS "Declaritive_Create"` | `SYS "Declaritive_Load"` |
| BCPL | `declaritive_init(name)` | `declaritive_add(text)`, then `declaritive_create()` | `declaritive_load(file, id)` |
| Beef | `Desktop.Start(name)` | a class derived from `Window`, with `base(spec)` | the same, with `base(file, id)` |
| C | `dk_init(name)` | `dk_window_spec(spec)` | `dk_load(file, id)` |
| C++ | `riscos::decl::app a(name)` | `a.window(spec)` | `a.load(file, id)` |
| Dylan | `dk-start(name)` | `make(<my-window>, spec: s)` | `make(<my-window>, file: f, layout: id)` |
| Forth | `decl-init` | `decl-create` | `decl-load` |
| Lisp | `(declaritive:task name ...)` | `(declaritive:window spec)` | `(declaritive:load-window file id)` |
| Logo | `desktop "Name` | (a layout) | `loadwindow "Layout "id` |
| Lua | `ui.app(name)` | `app:window{...}` | `app:load(file, id)` |
| Modula-2 | `Declaritive.Init(name)` | `Declaritive.Add(text)`, then `Create()` | `Declaritive.Load(file, id)` |
| Mojo | `App(name)` | `app.window(spec)` | `app.load(file, id)` |
| Oberon | `app.Run(name, purpose, type)` | `p.Build`, with a call for each control | `p.Layout(file, id)` |
| Python | `App(name)` | `app.window(spec)`, or nodes made by `ui.stack(...)` and the others | `app.load(file, id)` |
| Scheme | (none) | `(decl-window spec handler)` | `(decl-load file id handler)` |
| Smalltalk | (none) | an `AppSpec`, which is turned into a description | (none) |
| Tcl | `declaritive::task name` | `declaritive::window spec` | `declaritive::load file id` |

With no `id`, or an empty one, a layout's only window is loaded, or its first.

BBC BASIC also has a form with words for windows, such as `WINDOW`, `BUTTON` and `LOAD WINDOW`, in place of the SWIs. `!WimpBASIC` and `*RosBas` compile it. [Windows in BASIC](../../bbcbasic/guide/07-windows-in-basic.md) describes it.

## Hearing of events

| Language | A handler | Waiting |
|---|---|---|
| BBC BASIC, FasterBASIC | `CASE` on the name that `Declaritive_Dispatch` returns | your own loop with `Wimp_Poll` |
| BCPL | a test of the name in the event | a loop with `declaritive_poll(ev)` |
| Beef | a method of the window's class that overrides `OnClick`, `OnChange` or another | `Desktop.Run()` |
| C | `dk_on("add", function, ctx)` | `dk_run()` |
| C++ | `a.on("add", [&](const decl_result &e) { ... })` | `a.run()` |
| Dylan | a method of `handle-event` for a class of window and of event | `run-desktop()` |
| Forth | a test of the id, after `decl-dispatch` | a loop with `decl-poll` |
| Lisp | `(declaritive:on win "add" function)`, or `bind` for a control's id | `(declaritive:run)` |
| Logo | `when "add [...]` | `eventloop` |
| Lua | `app:on("add", function(e) ... end)` | `app:run()` |
| Modula-2 | a test with `Declaritive.Is(e.name, "add")` | a loop with `Declaritive.Poll(e)` |
| Mojo | a test of `ev.name` | a loop with `app.poll()` while `app.running` |
| Oberon | the window's `Do(command)` | `app.Run` does it |
| Python | `@app.on("add")` before a function | `app.run()` |
| Scheme | the window's one handler, called with the event | the IDE does it |
| Smalltalk | a block for the window, called with the event | the world does it |
| Tcl | `declaritive::bind win id script` | Tcl's own event loop |

## Keeping the program from a quit

The handler of a **quit** or a **close** makes this call when there is [work that is not saved](../guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved). The loop then continues.

| Language | The call |
|---|---|
| BBC BASIC | `PROCmain_stay`, for a window `main` whose program `!Glazier` created, and whose menu's Quit has the Handler `quit` |
| Beef | `Desktop.Stay()` |
| C | `dk_stay()` |
| C++ | `a.stay()` |
| Dylan | `dk-stay()` |
| Lisp | `(declaritive:stay)` |
| Logo | `stay` |
| Lua | `app:stay()` |
| Mojo | `app.stay()` |
| Oberon | none is needed. `Wimp` asks the user itself, according to the window's `Unsaved` |
| Python | `app.stay()` |
| Tcl | `declaritive::stay` |

A program with its own loop, as in BCPL, Modula-2 or Forth, continues round the loop.

## 3D views

| Language | A scene | OpenGL ES 3.0 |
|---|---|---|
| C | `decl_scene_open` and the rest of `decl_3d_scene.h` | `decl_3d_open`, in `decl_3d.h` |
| C++ | `riscos::decl::scene`, in `decl_3d.hpp` | `riscos::decl::view3d` |
| Lisp | `(scene3d:open-scene win id)` | |
| Lua | `scene3d.open(win, id)` | |
| Python | `scene3d.Scene(win, id)` | |
| Tcl | `scene3d::open win id` | |
| BCPL, Modula-2, Forth, Beef, Mojo and FasterBASIC | the SWI `View3D_Open`, and `View3D_Do` with [words](../controls/13-3d-views.md#a-scene-in-words) | |

A window can also name a scene file, with the property `scene`, and needs no call.

## Reading and setting

| Language | Get | Set | A model |
|---|---|---|---|
| BBC BASIC, FasterBASIC | `SYS "Declaritive_Get"` | `SYS "Declaritive_Set"` | `SYS "Declaritive_ModelGet"`, `"Declaritive_ModelSet"` |
| BCPL | `declaritive_get(w, id, prop)` | `declaritive_set(w, id, prop, v)` | `declaritive_model_get`, `declaritive_model_set` |
| Beef | `w.Get(id, prop, into)` | `w.Set(id, prop, v)` | `w.GetModel(name, into)`, `w.SetModel(name, v)` |
| C | `dk_get(w, id, prop)` | `dk_set(w, id, prop, v)` | `dk_model_get`, `dk_model_set` |
| C++ | `w.get(id, prop)` | `w.set(id, prop, v)` | `w.model(name)`, `w.model_set(name, v)` |
| Dylan | `control-property(control(w, id), prop)` | the same with `:=` | `dk-model-get`, `dk-model-set`, by the window's number |
| Forth | `Declaritive_Get`, by its SWI | `decl-set` | `decl-model-get`, `decl-model-set` |
| Lisp | `(declaritive:get win id prop)` | `(declaritive:set win id prop v)` | `(declaritive:model win name)`, and `setf` of it |
| Logo | `property win "id "prop` | `setproperty win "id "prop v` | |
| Lua | `win:get(id, prop)` | `win:set(id, prop, v)` | `win:model(name)`, `win:model_set(name, v)` |
| Modula-2 | `Declaritive.Get(w, id, prop, v)` | `Declaritive.Set(w, id, prop, v)` | `ModelGet`, `ModelSet` |
| Mojo | `win.get(id, prop)` | `win.set(id, prop, v)` | `win.model(name)`, `win.model_set(name, v)` |
| Oberon | `p.what.Get(s)` and others for each control | `p.what.Put(s)` | |
| Python | `win.get(id, prop)`, `win[id]` | `win.set(id, prop, v)`, `win[id] = v` | `win.model(name)`, `win.model_set(name, v)` |
| Scheme | `(decl-get w id prop)` | `(decl-set w id prop v)` | `(decl-model w name)`, `(decl-model-set w name v)` |
| Tcl | `declaritive::get win id prop` | `declaritive::set win id prop v` | `declaritive::model` |

Where a language has no specific call for a property, it has one that takes the property's name. Everything that this book describes for [the tree](../controls/04-the-tree.md), [rich text](../controls/05-rich-text.md), [source code](../controls/06-source-code.md) and [drawings](../controls/07-drawings.md) can be done with Get and Set alone. C++, Mojo, Python and Tcl have further calls for trees, rich texts and drawings, such as C++'s `riscos::decl::tree`, whose names are those of the properties.

## The same program in C++

This is the Greeter of [the first chapter](../guide/01-a-first-window.md#the-program):

```cpp
#include "decl_app.hpp"

int main()
{
    riscos::decl::app a("Greeter");
    auto w = a.window(R"(
{ 'type': 'window', 'id': 'greeting', 'title': 'Greeter',
  'body': { 'type': 'stack', 'children': [
    { 'type': 'input', 'id': 'name', 'label': 'Your name', 'value': 'World' },
    { 'type': 'button', 'id': 'greet', 'text': 'Greet', 'event': 'greet', 'default': true },
    { 'type': 'text', 'id': 'said', 'text': 'Nothing said yet' } ] } }
)");
    a.on("greet", [&](const decl_result &) { w.set("said", "text", "Hello, " + w.get("name")); });
    return a.run();
}
```

Numbers need care in C++, because a value arrives as text. `riscos::decl::control c{w, "size"}` is one control, and has `c.get_int()`, `c.try_int()`, `c.get_number()` and `c.try_number()`. Those that begin with `try` return nothing when the text is not a number.

## The same in BBC BASIC

Here the greeting is shown in the title, to keep the description short.

```bbcbasic program greeter
REM Greeter
DIM blk% 255
spec$ = "{'type':'window','id':'greeting','title':'Greeter','body':{'type':'stack','children':["
spec$ += "{'type':'input','id':'name','label':'Your name','value':'World'},"
spec$ += "{'type':'button','id':'greet','text':'Greet','event':'greet','default':true}]}}"
SYS "Declaritive_Initialise", 1, "Greeter" TO task%, mask%, pw%
SYS "Declaritive_Create", 0, spec$ TO win%
next% = 0
REPEAT
  IF next% THEN
    SYS "Wimp_PollIdle", mask%, blk%, next%, pw% TO reason%
  ELSE
    SYS "Wimp_Poll", mask%, blk%, , pw% TO reason%
  ENDIF
  SYS "Declaritive_Dispatch", reason%, blk% TO kind%, , name$, , , , , mask%, next%
  IF name$ = "greet" THEN
    SYS "Declaritive_Get", win%, "name", "value" TO who$
    SYS "Declaritive_Set", win%, "", "title", "Hello, " + who$
  ENDIF
UNTIL kind% = 7 OR kind% = 5
SYS "Declaritive_CloseDown"
END
```

A BBC BASIC string holds at most 255 characters, so a window of any size is better kept in a layout and loaded with `Declaritive_Load`. `!Glazier` creates such a program.

## The SWIs

| SWI | Number | What it does |
|---|---|---|
| `Declaritive_Initialise` | &C0380 | Starts the task |
| `Declaritive_CloseDown` | &C0381 | Ends it |
| `Declaritive_Create` | &C0382 | Creates a window from a description |
| `Declaritive_Delete` | &C0383 | Deletes one |
| `Declaritive_Open`, `Declaritive_Close` | &C0384, &C0385 | Shows and hides it |
| `Declaritive_Dispatch` | &C0386 | Takes what `Wimp_Poll` returned, and returns an event |
| `Declaritive_Set`, `Declaritive_Get` | &C0387, &C0388 | A property |
| `Declaritive_Update` | &C0389 | Gives the window a new description, and keeps what is unchanged |
| `Declaritive_Patch` | &C038A | Sets many properties at once |
| `Declaritive_Validate` | &C038B | Checks a description |
| `Declaritive_Handles` | &C038C | The Wimp's handles for a control |
| `Declaritive_ModelSet`, `Declaritive_ModelGet` | &C0390, &C0391 | A model |
| `Declaritive_Load` | &C0392 | Creates a window from a layout |

Volume 2 of ROSLIN's Programmer's Reference Manual describes their registers.

## Scripts and tests

A program's windows can be read and operated from another program, which is how our tests work. Send the program the Wimp message &53D10, with fields that each end in a zero byte. The reply is the message &53D11, which begins with `ok` or `error`.

| Fields | What it does |
|---|---|
| `press`, window, control, value | Does what the user's click or choice would do |
| `get`, window, control, property | Reads a property |
| `set`, window, control, property, value | Sets one |
| `mget`, window, model | Reads a model |
| `mset`, window, model, value | Sets one |
| `links`, window, (empty) | Lists the window's links and models |

A window is identified by its `id`. Python's `declaritive.Window` has `press` for a program's own windows.

## See also

- [A first window](../guide/01-a-first-window.md)
- [The program's files](../glazier/06-the-programs-files.md), for the same handler in the languages of `!Glazier`
