# Canvases and surfaces

A `canvas` shows a short list of drawing commands, such as a chart. A `surface` is a window inside the window, and its contents are entirely the program's, for example a picture from an engine, a game or a page of a document. If the objects in the picture are to be clicked or dragged individually, use a [drawing](07-drawings.md).

## A canvas

```python program chart
import declaritive as ui

app = ui.App("Rain")
rain = [12, 30, 22, 48, 35, 9]
win = app.window(ui.canvas(id="chart", event="chart", width=520, height=260),
                 ui.text(id="said", text="Click on a bar"), title="Rain", resizable=False)


def show(chosen=-1):
    commands = [ui.draw.clear("#FFFFFF")]
    for i, mm in enumerate(rain):
        commands.append(ui.draw.fill(30 + i * 80, 230 - mm * 4, 60, mm * 4, "#CC6600" if i == chosen else "#3366CC"))
    commands.append(ui.draw.line(20, 230, 500, 230, "#000000"))
    win.draw("chart", commands)


@app.on("chart")
def clicked(event):
    x, y = map(int, event.value.split(","))
    bar = (x - 30) // 80
    if 0 <= bar < len(rain):
        show(bar)
        win["said"] = "Day %d had %d mm" % (bar + 1, rain[bar])


show()
app.run()
```

![A chart drawn in a canvas](../pictures/chart.png)

Set `commands` replaces the list. Each command is an object with an `op`:

| `op` | Its members |
|---|---|
| `clear` | `colour` |
| `fill`, `rect` | `x`, `y`, `w`, `h`, `colour`: a filled box, or its outline |
| `line` | `x`, `y`, `x2`, `y2`, `colour` |
| `polyline` | `points`, `colour` |
| `circle`, `disc` | `x`, `y`, `r`, `colour`: an outline, or filled |
| `text` | `x`, `y`, `text`, `colour` |

Positions are in OS units from the canvas's top left, increasing downwards. A click sends an event of the kind `canvas`, with `x,y` as its value.

## A surface

A surface grows in both directions automatically. It is white until something is shown in it. There are four ways to fill one:

| Way | For |
|---|---|
| Set `commands` | the same commands as a canvas's |
| `"painter": NAME` | a function in C or C++ that the program passes to `decl_register_painter`, called whenever part of the surface must be drawn |
| `"bind": {"session": S, "slot": K}` | a picture that a ROSAPPS engine produces. The engine is told the size whenever it changes |
| Get `window` | the surface's own window handle, for a game pane or for drawing with the Wimp's calls |

| Event | When | Value |
|---|---|---|
| pointer | the pointer does something on it | `press X,Y`, `double X,Y`, `drag X,Y`, `move X,Y`, `release X,Y`, or `menu X,Y` if the window has no menu |
| key | a key is pressed while the surface has the caret | the number is the key's code |
| resize | it has been laid out at a new size, or for the first time | `size W,H` |
| drop | a file is dropped on it | the pathname |

A click gives the surface the caret. Setting `redraw` to `X Y W H` makes its painter redraw that part, and setting it to nothing redraws all of it. Setting `caret` to `X Y H` shows a caret there.

```python program scribble
import declaritive as ui

app = ui.App("Scribble")
win = app.window(ui.surface(id="page", event="page", width=500, height=300), title="Scribble", scrollbar=False)
lines = []


@app.on("page")
def page(event):
    what = event.value.split()[0]
    if what in ("press", "drag"):
        lines.append([event.x, event.y])
    elif what in ("move", "release"):
        lines[-1] += [event.x, event.y]
        win.set("page", "commands", [ui.draw.polyline(line, "#1D4F9C") for line in lines if len(line) > 2])


app.run()
```

In this program every event of the surface has the same name, `page`. If the surface had no `event`, a program would handle `pointer`, `key` and `resize` separately.

## See also

- [3D views](13-3d-views.md), for things with depth
- [The game pane](../../programming/gamepane/01-what-the-game-pane-is.md), for pictures that move
- [ROSAPPS' engines](../../programming/desktop/04-rosapps-engines.md)
