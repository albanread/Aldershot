# Declaritive

Declaritive is ROSLIN's library for desktop windows described as data. A program gives Declaritive a window's *spec*, a JSON text that describes what the window contains: fields, buttons, lists, tables, a canvas, a menu, an icon bar icon. Declaritive creates the window, lays it out, draws it, answers the Wimp, and passes the program each *event* that matters to it, by name. The program sets and reads the nodes' properties by their ids. This chapter describes Declaritive's C binding, `declaritive.h`, from C and from C++. [Declaritive specs](08-declaritive-specs.md) lists what a spec can contain.

## The header

```c
#include "declaritive.h"
```

The whole C binding is in this one header. Its functions are `static`, and a program uses those it needs. They call Declaritive's SWIs (`Declaritive_Initialise`, `Declaritive_Create`, `Declaritive_Dispatch` and the rest) through `_swix`, so the header includes `kernel.h` and `swis.h`, and a program that includes it is a desktop program, linked with `libroslin.a`. It compiles as C and as C++.

## A program

```c
#include "declaritive.h"

static dk_window win;

static void greet(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    dk_set(win, "msg", "text", "Hello there");
}

int main(void)
{
    dk_init("Hello");
    win = dk_window_spec(
        "{'type':'window','title':'Hello','body':{'type':'stack','children':["
        "  {'type':'text','id':'msg','text':'Press the button'},"
        "  {'type':'button','text':'Greet','event':'greet','default':true}]}}");
    dk_on("greet", greet, NULL);
    return dk_run();
}
```

Every Declaritive program has these parts: `dk_init()` makes it a task, `dk_window_spec()` creates each window, `dk_on()` names a function for each event, and `dk_run()` polls until the program ends.

## Setting up

| Call | Does |
|---|---|
| `int dk_init(const char *task_name)` | Makes the program a Wimp task with this name, and returns its handle. Ends the program, after an error box, if it cannot |
| `dk_window dk_window_spec(const char *spec)` | Creates a window from a spec, and opens it unless the spec says `'open':false`. Returns its handle. Ends the program, after an error box saying what is wrong and where, if the spec is not valid |
| `dk_window dk_load(const char *filename, const char *id)` | Creates a window from a file of layouts (type Glazier, &A8B), a RISC OS name such as `"<MyApp$Dir>.Layout"` or a Linux one. `id` names the window wanted in the file, and NULL selects its only or first window |
| `dk_window dk_window_file(const char *filename)` | `dk_load()` of the file's only or first window |
| `void dk_open(dk_window w)` | Opens a window, or brings it to the front |
| `void dk_close(dk_window w)` | Closes it |
| `void dk_update(dk_window w, const char *spec)` | Replaces the window's contents with a new spec |

`dk_window` is an `int`, Declaritive's handle for the window.

## Properties

Each node of a window has an `id`, and properties, which the program sets and reads by name. Every value is a string.

| Call | Does |
|---|---|
| `void dk_set(dk_window w, const char *id, const char *prop, const char *value)` | Sets a property |
| `void dk_setf(dk_window w, const char *id, const char *prop, const char *fmt, ...)` | Sets it to a `printf` format's result, up to 1023 characters |
| `void dk_set_number(dk_window w, const char *id, const char *prop, double v)` | Sets it to a number |
| `const char *dk_get(dk_window w, const char *id, const char *prop)` | Reads a property. The string belongs to Declaritive and is valid until the next `dk_get`, so copy it to keep it |
| `double dk_get_number(dk_window w, const char *id, const char *prop)` | Reads it as a number |
| `int dk_get_checked(dk_window w, const char *id)` | 1 if an option button is on |
| `void dk_patch(dk_window w, const char *json)` | Sets many at once: `{"id": {"prop": value, ...}, ...}` |
| `void dk_model_set(dk_window w, const char *name, const char *value, int flags)` | Sets a model's value; `DK_QUIET` in `flags` sends no model event for it |
| `const char *dk_model_get(dk_window w, const char *name)` | Reads a model's value |

The id `""` names the window itself. For example, `dk_set(win, "", "title", "Notes")` sets its title and `dk_set(win, "", "tick", "100")` gives it a tick event each second. The properties of each kind of node are listed in [Declaritive specs](08-declaritive-specs.md#properties-at-run-time).

```c
#include "declaritive.h"

static dk_window win;

static void show_total(double total, int items)
{
    dk_setf(win, "total", "text", "%d items, %.2f in all", items, total);
    dk_set(win, "pay", "enabled", items ? "1" : "0");
    dk_set_number(win, "spent", "value", total);
}
```

## Events

```c
typedef struct dk_event {
    int kind;                           /* DK_CLICK, DK_CHANGE ... */
    dk_window window;                   /* the window it came from */
    const char *name;                   /* the event's name */
    const char *id;                     /* the node's id */
    const char *value;                  /* its value: a field's text, a choice, a file's name */
    int number;                         /* a number: a choice's index, a file's type, a key, the buttons */
    int x, y;                           /* a canvas click; a surface's pointer, or its new size */
    int flags;                          /* DK_LINKED: made by a link, not the user */
} dk_event;

typedef void dk_handler(dk_event *ev, void *ctx);
void dk_on(const char *name, dk_handler *fn, void *ctx);
```

An event's name is the node's `event` property, or, for a node without one, the kind's name (`click`, `change`, `submit`), or a menu item's id. `dk_on(name, fn, ctx)` names the function for it, and `ctx` is passed back to the function, for the program's own data. `dk_run()` finds the function for each event in this order:

1. the function given for the event's name;
2. the function given for its kind's name, such as `"canvas"` or `"drop"`;
3. the function given for `"*"`, which receives every event that no other function handled.

An event with no function is discarded.

| Kind | Name | Comes from | `value`, `number`, `x`, `y` |
|---|---|---|---|
| `DK_CLICK` | `click` | A button, a link, a tile, a tool button, a double-click in a list | the button's or link's value |
| `DK_CHANGE` | `change` | A field, an option, a radio group, a slider, a select, a list, a table | the new value; for a list, the index in `number` |
| `DK_SUBMIT` | `submit` | Return in a field | the field's text |
| `DK_MENU` | `menu` | A menu item: the event's name is the item's id | |
| `DK_CLOSE` | `close` | A window's close icon | |
| `DK_ICONBAR` | `iconbar` | A click on the icon bar icon | |
| `DK_QUIT` | `quit` | Message_Quit, or a menu item called `quit` | |
| `DK_DROP` | `drop` | A file dropped on a window or the icon | the file's Linux path; its type in `number` |
| `DK_TICK` | `tick` | The window's `tick` | |
| `DK_KEY` | `key` | A key that no field used, with the window's `keys` on | the key's code in `number` |
| `DK_CANVAS` | `canvas` | A click on a canvas | `x`, `y` from its top left; the buttons in `number` (4 Select, 1 Adjust) |
| `DK_POINTER` | `pointer` | The pointer on a surface | `press X,Y`, `drag X,Y`, `move X,Y`, `release X,Y`; buttons in `number` |
| `DK_RESIZE` | `resize` | A surface laid out at a new size | `size W,H` |
| `DK_SAVE` | `save` | A save box: the pathname to save to | the pathname; the receiver's size estimate in `number` |
| `DK_PASTE` | `paste` | The clipboard's text, asked for by `dk_paste()` | the text; its length in `number` |
| `DK_MODEL` | `model` | A model's change | the model's name in `id`, its value |

An event's strings belong to Declaritive and are valid until the next poll, so copy any that the program keeps.

## The poll loop

| Call | Does |
|---|---|
| `int dk_run(void)` | Polls and calls the event functions until the program is to end, then ends the task and returns 0 |
| `void dk_quit(void)` | Makes `dk_run()` return after the current event |
| `void dk_stay(void)` | In the function for a `quit` or a `close`: `dk_run()` continues, because the program has work that is not saved |
| `int dk_poll(dk_event *ev)` | One poll: returns 1 with an event in `ev`, or 0 if there was none for the program. For a program's own loop |

`dk_run()` ends on a `quit` event (Message_Quit, which a task must obey, or a menu item called `quit`), on `dk_quit()`, or when the last open window is closed and the program has no icon bar icon. A function for `quit` may call `dk_stay()` and ask the user first. See [Work that is not saved](../../declaritive/guide/06-menus-save-boxes-and-files.md#work-that-is-not-saved). Message_Quit itself cannot be refused.

A window with `tick` set produces `tick` events. Between them, and between the user's actions, the program does not run. Declaritive polls with Wimp_PollIdle for the next tick, so a waiting program uses no processor time.

## Errors and messages

| Call | Does |
|---|---|
| `void dk_report(const char *text)` | Shows text in an error box, and waits for OK |
| `int dk_check(_kernel_oserror *e)` | Shows a SWI's error, if there is one; returns 1 if there was |
| `void dk_fatal(_kernel_oserror *e)` | Shows the error, if there is one, and ends the program |

Every call in the header shows its own errors with `dk_check`, so a program does not need to check them.

## Files

A file dropped on a window or the icon bar icon arrives as a `drop` event, with its Linux path in `value` and its type in `number`. To save, a spec has a save box, a node of type `save-as`, opened from a menu item whose `dialog` is the box's id, or at the pointer by `Declaritive_Open` with flag 4. When the user drags its icon to a directory, or types a whole name and clicks OK, the program receives a `save` event with the pathname to write. It writes the file, then sets the box's `saved` property so that the box closes and the receiver is told:

```c
#include <stdio.h>

#include "declaritive.h"
#include "riscos_os.h"

static dk_window savebox;

static void on_save(dk_event *ev, void *ctx)
{
    (void)ctx;
    char path[1024];
    ro_host_path(ev->value, path, sizeof path);     /* a typed name may be a RISC OS name */
    FILE *f = fopen(path, "w");
    if (!f) { dk_report("The file could not be saved"); return; }
    fputs("A line of the document\n", f);
    fclose(f);
    dk_saved(savebox, ev->value);
}
```

The C sample `Notes` loads and saves this way, and sets a saved file's type with `ro_set_type()`.

## The clipboard

| Call | Does |
|---|---|
| `void dk_clipboard(dk_window w, const char *text)` | Copies text to the desktop's clipboard |
| `void dk_paste(dk_window w)` | Asks for the clipboard's text, which arrives as a `paste` event |

## A canvas

A `canvas` node is drawn from a list of commands, which the program sets as JSON whenever the picture changes. Coordinates are from the canvas's top left, with y counting down. A click on the canvas produces a `canvas` event, with `x` and `y` in the event:

```c
#include <stdio.h>

#include "declaritive.h"

static dk_window win;
static int dots, dot_x[50], dot_y[50];

static void draw(void)
{
    static char cmds[8192];
    size_t n = (size_t)snprintf(cmds, sizeof cmds, "[{'op':'clear','colour':'#FFFFFF'}");
    for (int i = 0; i < dots && n < sizeof cmds; i++)
        n += (size_t)snprintf(cmds + n, sizeof cmds - n, ",{'op':'disc','x':%d,'y':%d,'r':12,'colour':'#C8402E'}",
                              dot_x[i], dot_y[i]);
    if (n < sizeof cmds) snprintf(cmds + n, sizeof cmds - n, "]");
    dk_set(win, "pic", "commands", cmds);
}

static void on_canvas(dk_event *ev, void *ctx)
{
    (void)ctx;
    if (dots < 50) dot_x[dots] = ev->x, dot_y[dots] = ev->y, dots++;
    draw();
}

int main(void)
{
    dk_init("Dots");
    win = dk_window_spec("{'type':'window','title':'Dots','body':"
                         "{'type':'canvas','id':'pic','width':600,'height':400,'commands':[]}}");
    dk_on("canvas", on_canvas, NULL);
    draw();
    return dk_run();
}
```

The C sample `Mines` draws its field this way. For a picture the program draws a pixel at a time, a `surface` node provides a child window to draw in or to bind an engine's picture to. See [surfaces](08-declaritive-specs.md#surfaces).

## 3D views

A `view3d` node is a place for a 3D picture, still or moving, that the graphics chip draws. The simplest way to fill it is a scene, from `decl_3d_scene.h`. The program describes the objects and their positions, and they are drawn with light and shadows.

```c
#include "declaritive.h"
#include "decl_3d_scene.h"

static dk_window win;
static decl_scene *scene;
static decl_3d_orbit eye = {.turn = 25, .tilt = 25, .distance = 4.5};
static int cube;

static void step(void *ctx, decl_scene *s, const decl_3d_frame *f)
{
    decl_scene_turn(s, cube, f->time * dk_get_number(win, "speed", "value"), 0, 1, 0);
}

int main(void)
{
    dk_init("Cube");
    win = dk_window_spec(
        "{'type':'window','title':'Cube','body':{'type':'stack','grow':1,'children':["
        "  {'type':'view3d','id':'view','width':640,'height':480,'grow':1},"
        "  {'type':'slider','id':'speed','min':0,'max':180,'value':40}]}}");
    decl_error *e = decl_scene_open(win, "view", step, NULL, &scene);
    if (e) dk_report(e->errmess);
    cube = decl_scene_box(scene, 0, 1, 1, 1);
    decl_scene_colour(scene, cube, 0.75, 0.12, 0.06);
    decl_scene_orbit(scene, &eye, 40);
    decl_3d_animate(decl_scene_view(scene), 1);
    return dk_run();
}
```

`decl_scene_open` opens the view, and calls `step` before each frame, from inside `dk_run()`. Objects are identified by numbers. With `decl_3d_animate`, frames are drawn continuously. Without it, a frame is drawn only when something in the scene has changed.

To draw with OpenGL ES 3.0, use `decl_3d_open` from `decl_3d.h`, with a function that makes the program's shaders and buffers and one that draws a frame. The `gl` functions are the ordinary ones, from `<GLES3/gl3.h>`, which the SDK includes. Both headers describe each function.

The samples Teapot (a scene), Gears, Vase and Fells (OpenGL) are complete applications, made by New from sample in `!Code`. They use Declaritive's lower layer, with `decl_poll`, because `decl_3d_orbit_event`, which turns the camera with the mouse, takes that layer's events. [3D views](../../declaritive/controls/13-3d-views.md) in the Declaritive book has pictures and explains scenes.

## From C++

`declaritive.h` is the same from C++. A handler is a plain function pointer, so a lambda that captures nothing can be used, and the program's state is passed as the context:

```cpp
#include <cstdio>
#include <string>

#include "declaritive.h"

struct App {
    dk_window win{};
    int count = 0;

    void pressed()
    {
        ++count;
        std::string s = "Pressed " + std::to_string(count) + (count == 1 ? " time" : " times");
        dk_set(win, "count", "text", s.c_str());
    }
};

int main()
{
    static App app;
    dk_init("Presser");
    app.win = dk_window_spec(
        "{'type':'window','id':'presser','title':'Presser','body':{'type':'stack','children':["
        "{'type':'text','id':'count','text':'Not pressed yet'},"
        "{'type':'button','id':'press','text':'Press me','event':'press','default':true}]}}");
    dk_on("press", [](dk_event *, void *ctx) { static_cast<App *>(ctx)->pressed(); }, &app);
    return dk_run();
}
```

An exception that leaves a handler leaves `dk_run()` too, and the task is not closed down properly. An exception that nothing catches ends the program. Catch inside a handler whatever it may throw.

The `cpp-wimp` template and the SDK's example `window.cpp` are written this way.

## Limits

| Limit | Value |
|---|---|
| Event names with a function (`dk_on`) | 64 |
| Windows the binding tracks as open | 16 |
| `dk_setf`'s text | 1023 characters |
| A spec's own limits | See [Declaritive specs](08-declaritive-specs.md) |

## Declaritive's other layer

`decl.h` (with `json.h`) is Declaritive's lower layer, which ROSLIN's own programs and the other languages' bindings are built on. A C program does not need it, because `declaritive.h` provides the same through the SWIs. Both are in the SDK.

## Driving a window from another task

Another task can press a Declaritive window's buttons and set and read its properties by sending it a Wimp message, &53D10, whose data is text fields separated by zero bytes: `press`, `get` or `set`, then the window (its id or handle), the node's id, and the property or value. The program sees a press as the event a real click would produce. ROSLIN's tests drive the desktop's programs this way, and the message is described in ROSLIN's specification of Declaritive.

## See also

- [Declaritive and !Glazier](../../declaritive/README.md): every control with an example, and windows drawn rather than typed
- [Declaritive specs](08-declaritive-specs.md)
- [Tutorial: a desktop application](../guide/07-tutorial.md)
- [The Wimp from C](05-the-wimp-from-c.md)
