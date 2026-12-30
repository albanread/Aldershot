# Tutorial: a desktop application

This tutorial builds one desktop application in C, a tea timer called Tea, a step at a time. It starts from `!Code`'s `c-wimp` template, which is already a working application with a window and a button, and ends as an application with an icon on the icon bar, a menu, an Info window and a timer, which a double-click starts. It uses Declaritive, in which a window is described as data and the program answers its events. [Declaritive](../riscos/07-declaritive.md) describes the library in full.

You need only `!Code`, which is in the Editors folder of Apps, and the SDK, which every ROSLIN machine has.

## Step 1: make the project

In `!Code`, open the window's menu and choose Project, New, `c-wimp`, and give the name `Tea`. Alternatively, in a task window, type:

```
*Project new c-wimp Tea
```

Either way the project is created in `Home.projects.c.Tea`:

| File | What it is |
|---|---|
| `main.c` | The program |
| `Makefile` | How it is built: `main.c` into `!Tea.!RunImage`, with ROSLIN's libraries |
| `!Tea` | The application: `!Boot`, `!Run` and `!Sprites`. The program, once built, is its `!RunImage` |
| `README` | What each file is |

The name of a desktop application is at most nine characters, because the Wimp finds its small icon by the sprite name `sm!tea`, and a sprite's name has at most twelve.

## Step 2: build it and run it

`!Code` opens the project with `main.c` in front. Press Ctrl-F5. `!Code` runs `make`, which compiles `main.c` and links it into `!Tea.!RunImage`, and then starts `!Tea` as a double-click would. Its `!Run` sets `Tea$Dir`, loads its sprites and runs `!RunImage`. A window opens with a heading and a button, Press me. Press it, and the text above it counts.

Close the window. The program ends, because it has no icon on the icon bar and its last window is closed.

## Step 3: read the template

`main.c` is short:

```c
#include <stdio.h>

#include "declaritive.h"

static dk_window win;
static int count;

static void pressed(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    count++;
    dk_setf(win, "count", "text", "Pressed %d time%s", count, count == 1 ? "" : "s");
}

int main(void)
{
    dk_init("Tea");
    win = dk_window_spec(
        "{'type':'window','id':'tea','title':'Tea','width':640,'body':{'type':'stack','children':["
        "{'type':'heading','text':'Hello from Tea'},"
        "{'type':'text','id':'count','text':'Not pressed yet'},"
        "{'type':'row','align':'end','children':["
        "{'type':'button','id':'press','text':'Press me','event':'press','default':true}]}]}}");
    dk_on("press", pressed, NULL);
    printf("Tea: its window is open\n");
    fflush(stdout);
    return dk_run();
}
```

- `dk_init("Tea")` makes the program a Wimp task called Tea. The Task Manager lists it from then on.
- `dk_window_spec()` creates a window from its *spec*, a JSON description. Strings in a spec may be in single quotes, so that the spec sits inside a C string. The window is a `stack` of nodes, top to bottom: a heading, a text whose `id` is `count`, and a row containing a button. The button's `event` is `press`.
- `dk_on("press", pressed, NULL)` specifies that the event `press` is handled by the function `pressed`. The last argument is passed to the function as `ctx`.
- `dk_run()` is the poll loop. It waits for the next event, calls the function given for it, and returns when the program is to end.
- In `pressed`, `dk_setf()` sets the `text` of the node `count`, `printf` style.

All of `declaritive.h` is in the header itself, so the program needs nothing else of Declaritive's. It is linked with ROSLIN's library because Declaritive's work is done there.

## Step 4: design the window

The timer needs a choice of tea, the minutes to brew it, a bar that fills as it brews, a line saying how long is left, and Start and Stop buttons. A `form` aligns its controls, with each label in a first column. Replace the call of `dk_window_spec()` with this:

```c
#include "declaritive.h"

static dk_window win;

static void make_window(void)
{
    win = dk_window_spec(
        "{'type':'window','id':'tea','title':'Tea','body':{'type':'form','children':["
        "{'type':'select','id':'tea','label':'Tea','event':'tea','value':'4',"
        " 'options':[{'value':'3','text':'Green'},{'value':'4','text':'Black'},{'value':'5','text':'Herbal'}]},"
        "{'type':'number-input','id':'minutes','label':'Minutes','value':'4','min':1,'max':15,'step':1},"
        "{'type':'progress','id':'bar','label':'Brewed','value':0,'min':0,'max':100},"
        "{'type':'text','id':'left','text':'Not brewing'},"
        "{'type':'row','align':'end','children':["
        " {'type':'button','id':'stop','text':'Stop','event':'stop'},"
        " {'type':'button','id':'start','text':'Start','event':'start','default':true}]}]}}");
}
```

- The `select` is a display field with a pop-up menu. Each option has a value, which the program reads, and a text, which the user sees. Choosing one sends the event `tea` with the option's value.
- The `number-input` is a field with arrows that step its value between `min` and `max`.
- The `progress` bar shows `value` between `min` and `max`.
- The text without a label spans both columns of the form, as the row of buttons does.
- `'default':true` makes Start the button that Return presses.

Build and run it (Ctrl-F5) to see the window. Nothing responds yet except the menu of teas.

## Step 5: answer the events

The program keeps two numbers: the seconds left, and the seconds the whole brew takes. One function shows them, and is called whenever they change:

```c
#include "declaritive.h"

static dk_window win;
static int left, total;                 /* seconds: 0 left when not brewing */

static void show(void)
{
    if (left > 0)
        dk_setf(win, "left", "text", "%d:%02d left", left / 60, left % 60);
    else
        dk_set(win, "left", "text", "Not brewing");
    dk_set_number(win, "bar", "value", total ? 100.0 * (total - left) / total : 0);
    dk_set(win, "start", "enabled", left ? "0" : "1");
    dk_set(win, "stop", "enabled", left ? "1" : "0");
}
```

`dk_set()` sets any property of a node by its id, as a string. For example, `enabled` set to `0` shades the button. `dk_set_number()` sets a number.

Choosing a tea sets the minutes to the tea's own:

```c
#include "declaritive.h"

static dk_window win;

static void on_tea(dk_event *ev, void *ctx)
{
    (void)ctx;
    dk_set(win, "minutes", "value", ev->value);
}
```

An event's `value` is a string, here the chosen option's value. `dk_get_number()` reads a node's property as a number, so Start reads the minutes from the field.

## Step 6: the timer

A window with a `tick` property is sent a `tick` event at intervals of that many centiseconds. The program sets it to 100 (a second) while it brews, and to 0 (none) when it stops. Between ticks the program is not run at all, so a waiting timer costs no processor time. Properties of the window itself have the id `""`:

```c
#include "declaritive.h"

static dk_window win;
static int left, total;
static void show(void);

static void stop_brewing(void)
{
    left = 0;
    dk_set(win, "", "tick", "0");
    show();
}

static void on_start(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    total = left = (int)dk_get_number(win, "minutes", "value") * 60;
    if (left <= 0) return;
    dk_set(win, "", "tick", "100");
    show();
}

static void on_tick(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    if (left <= 0) return;
    if (--left == 0) {
        stop_brewing();
        dk_report("Your tea is ready.");
        return;
    }
    show();
}
```

`dk_report()` shows a message in an error box, as `Wimp_ReportError` does, and waits for OK.

## Step 7: the icon bar and a menu

By RISC OS convention, an application installs an icon on the icon bar, opens its window when the icon is clicked, and has a menu with Info and Quit. In a spec, the window's `iconbar` property creates the icon, and its `menu` property creates the menu that the Menu button opens over the window. The icon has its own menu. An item whose id is `quit` ends the program by itself. A second window, made with `'open':false`, is the Info window, opened when Info is chosen.

With an icon on the icon bar, closing the window does not end the program, but Quit on the menu does.

## The whole program

Here is `main.c` with every step in place:

```c
/* Tea: a tea timer. A desktop application on Declaritive: an icon on the
 * icon bar, a window with a choice of tea, the minutes, a bar that fills
 * as it brews, and a menu with Info and Quit. */
#include <stdio.h>

#include "declaritive.h"

#define MENU "[{'id':'info','text':'Info'},'-',{'id':'quit','text':'Quit'}]"

static dk_window win, about;
static int left, total;                 /* seconds: 0 left when not brewing */

static void show(void)
{
    if (left > 0)
        dk_setf(win, "left", "text", "%d:%02d left", left / 60, left % 60);
    else
        dk_set(win, "left", "text", "Not brewing");
    dk_set_number(win, "bar", "value", total ? 100.0 * (total - left) / total : 0);
    dk_set(win, "start", "enabled", left ? "0" : "1");
    dk_set(win, "stop", "enabled", left ? "1" : "0");
}

static void stop_brewing(void)
{
    left = 0;
    dk_set(win, "", "tick", "0");
    show();
}

static void on_tea(dk_event *ev, void *ctx)
{
    (void)ctx;
    dk_set(win, "minutes", "value", ev->value);
}

static void on_start(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    total = left = (int)dk_get_number(win, "minutes", "value") * 60;
    if (left <= 0) return;
    dk_set(win, "", "tick", "100");
    show();
}

static void on_stop(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    stop_brewing();
}

static void on_tick(dk_event *ev, void *ctx)
{
    (void)ev, (void)ctx;
    if (left <= 0) return;
    if (--left == 0) {
        stop_brewing();
        dk_report("Your tea is ready.");
        return;
    }
    show();
}

static void on_info(dk_event *ev, void *ctx) { (void)ev, (void)ctx; dk_open(about); }
static void on_bar(dk_event *ev, void *ctx) { (void)ev, (void)ctx; dk_open(win); }

int main(void)
{
    dk_init("Tea");
    about = dk_window_spec(
        "{'type':'window','id':'about','title':'About this program','open':false,'resizable':false,"
        "'body':{'type':'form','children':["
        "{'type':'text','label':'Name','text':'Tea'},"
        "{'type':'text','label':'Purpose','text':'A tea timer'},"
        "{'type':'text','label':'Language','text':'C, on Declaritive'}]}}");
    win = dk_window_spec(
        "{'type':'window','id':'tea','title':'Tea','menu':" MENU ","
        "'iconbar':{'sprite':'!tea','event':'bar','menu':" MENU "},"
        "'body':{'type':'form','children':["
        "{'type':'select','id':'tea','label':'Tea','event':'tea','value':'4',"
        " 'options':[{'value':'3','text':'Green'},{'value':'4','text':'Black'},{'value':'5','text':'Herbal'}]},"
        "{'type':'number-input','id':'minutes','label':'Minutes','value':'4','min':1,'max':15,'step':1},"
        "{'type':'progress','id':'bar','label':'Brewed','value':0,'min':0,'max':100},"
        "{'type':'text','id':'left','text':'Not brewing'},"
        "{'type':'row','align':'end','children':["
        " {'type':'button','id':'stop','text':'Stop','event':'stop'},"
        " {'type':'button','id':'start','text':'Start','event':'start','default':true}]}]}}");
    dk_on("tea", on_tea, NULL);
    dk_on("start", on_start, NULL);
    dk_on("stop", on_stop, NULL);
    dk_on("tick", on_tick, NULL);
    dk_on("info", on_info, NULL);
    dk_on("bar", on_bar, NULL);
    show();
    printf("Tea: its window is open\n");
    fflush(stdout);
    return dk_run();
}
```

Press Ctrl-F5. The icon appears on the icon bar and the window opens. Start fills the bar a second at a time, and Stop ends it early. The `printf` line appears in `!Code`'s Output tab, which is where a desktop program's output goes while `!Code` runs it.

## Step 8: the application

The project's `!Tea` is the application. It contains:

| File | Contents |
|---|---|
| `!Boot` | Run when the Filer first sees the application: sets `Tea$Dir` and loads `!Sprites` |
| `!Run` | Run by a double-click: sets `Tea$Dir`, loads `!Sprites`, runs `!RunImage` |
| `!Sprites` | The icons: `!tea` for the Filer and the icon bar, `sm!tea` for small icons |
| `!RunImage` | The program, which make has built |

Open `Home.projects.c.Tea` in the Filer and double-click `!Tea`, and it starts as any application does. Draw your own icon over `!tea` in `!Sprites` with `!Paint`. To keep the application, copy `!Tea` (it needs nothing else) to wherever in your home you keep applications. [Shipping an application](08-shipping-an-application.md) explains more.

## Step 9: debug it

Put the caret on the line `if (--left == 0) {` in `on_tick` and press F9. Press F5. `!Code` builds the program for debugging, starts `!Tea`, and attaches the debugger. Press Start, and within a second the program stops at the breakpoint, and the Debug pane shows `left` and `total`. F10 steps a line, F5 continues and Shift-F5 stops debugging. See [debugging](06-debugging.md).

## Where next

- `Notes`, a C sample, is an application with a document. It loads a dropped file, and saves with a save box. Make your own copy with Project, New from sample.
- `Mines`, a C sample, draws on a Declaritive canvas and answers clicks on it.
- `Reversi` and `Meteors` are written as RISC OS programs are, with the Wimp's own SWIs (see [A Wimp task on SWIs](../riscos/06-a-wimp-task-on-swis.md)).
- The `cpp-wimp` template is the same kind of application in C++, with a lambda for each handler and the program's state in an object (see [Declaritive](../riscos/07-declaritive.md#from-c)).
- [Declaritive specs](../riscos/08-declaritive-specs.md) lists every kind of node a window can contain.
