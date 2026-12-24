# The wimp module

`riscos.wimp` is the Window Manager at its lowest level in Mojo. Most of it is generated: one function for each Wimp SWI, listed in [the generated modules](11-generated-modules.md#riscoswimp). After those comes a hand-written layer, which this chapter describes: types for task and window handles and the poll block, the event codes by name, and a few functions that create whole windows. `riscos.os` has a small hand-written layer too, described [at the end](#the-os-modules-own-functions).

A program that wants less work can use [`riscos.desktop`](07-desktop-applications.md) or [`riscos.declaritive`](08-declaritive.md) instead. This layer suits a short program that needs one window and its own poll loop, as in the Window example:

```mojo
from riscos import wimp


def main():
    var task = wimp.initialise("Mojo window")
    var win = wimp.simple_window("Hello from Mojo", "Close this window to end the task.")
    wimp.open_window(wimp.open_block_for(win))

    var block = wimp.PollBlock()
    var running = True
    while running:
        var event = wimp.poll(1, block)     # 1: no null events
        if event == wimp.OPEN_WINDOW_REQUEST:
            wimp.open_window_from_poll(block)
        elif event == wimp.CLOSE_WINDOW_REQUEST:
            running = False
    wimp.close_down(task)
```

The text arguments of these functions are of type `StringLiteral`, so they accept only strings written in the program. They call generated shims, so an error from the Wimp ends the program, as [errors](01-the-riscos-package.md#errors) describes.

## Types

### TaskHandle

```
struct TaskHandle
```

The task handle that Wimp_Initialise returns. Its field `value` is the handle, an `Int32`.

See also: [WindowHandle](#windowhandle).

### WindowHandle

```
struct WindowHandle
```

A window handle that Wimp_CreateWindow returns. Its field `value` is the handle, an `Int32`.

See also: [TaskHandle](#taskhandle), [PollBlock.words](#pollblockwords).

### PollBlock

```
PollBlock()
```

The 256-byte block that Wimp_Poll fills, in the current function's stack frame. Its field `ptr` is its address. Create it in the function that runs the poll loop, and keep it there.

#### PollBlock.words

```
block.words() -> UnsafePointer[Int32, MutUntrackedOrigin]
```

The block as 32-bit words, so `block.words()[0]` is its first word.

See also: [WindowHandle](#windowhandle).

## Event codes

The Wimp_Poll reason codes, as `Int32`:

| Constant | Value | Constant | Value |
|---|---|---|---|
| `NULL_EVENT` | 0 | `MENU_SELECTION` | 9 |
| `REDRAW_WINDOW_REQUEST` | 1 | `SCROLL_REQUEST` | 10 |
| `OPEN_WINDOW_REQUEST` | 2 | `LOSE_CARET` | 11 |
| `CLOSE_WINDOW_REQUEST` | 3 | `GAIN_CARET` | 12 |
| `POINTER_LEAVING_WINDOW` | 4 | `POLLWORD_NONZERO` | 13 |
| `POINTER_ENTERING_WINDOW` | 5 | `USER_MESSAGE` | 17 |
| `MOUSE_CLICK` | 6 | `USER_MESSAGE_RECORDED` | 18 |
| `USER_DRAG_BOX` | 7 | `USER_MESSAGE_ACKNOWLEDGE` | 19 |
| `KEY_PRESSED` | 8 | | |

## Starting and ending

### initialise

```
initialise(name: StringLiteral) -> TaskHandle
```

Registers the program as a Wimp task (Wimp_Initialise, version 310), with the given name. On ROSLIN this also ends console mode: after it, VDU output is drawn into windows during their redraws.

See also: [poll](#poll).

### poll

```
poll(mask: Int32, block: PollBlock) -> Int32
```

Waits for the next Wimp event (Wimp_Poll) and returns its reason code. `mask` has a bit set for each reason that is not wanted, for example bit 0 for null events.

See also: [initialise](#initialise), [report_error](#report_error).

### report_error

```
report_error(message: StringLiteral, flags: Int32 = 0) -> Int32
```

Shows a message in a standard error box, titled `Mojo` (Wimp_ReportError). It returns 0 if nothing was clicked, 1 for OK and 2 for Cancel. The message must be shorter than 250 bytes.

See also: [poll](#poll), [close_down](#close_down).

### close_down

```
close_down(task: TaskHandle) -> None
```

Deregisters the task (Wimp_CloseDown).

See also: [report_error](#report_error).

## Windows

### simple_window

```
simple_window(title: StringLiteral, message: StringLiteral) -> WindowHandle
```

Creates a window with a title bar, a back icon and a close icon, which can be moved, and one text icon containing `message`. The Wimp redraws it itself, so the program does not need to answer redraw requests. The title and message buffers are 64 bytes each. The window is created closed.

See also: [game_window](#game_window).

### game_window

```
game_window(title: StringLiteral, width: Int32, height: Int32) -> WindowHandle
```

Creates a window with no icons, which the program draws itself, of `width` by `height` OS units. Its work area's origin is at the top left, with y going negative downwards, and clicks on it are reported. The window is created closed.

See also: [simple_window](#simple_window), [open_block_for](#open_block_for).

### open_block_for

```
open_block_for(win: WindowHandle) -> UnsafePointer[UInt8, MutUntrackedOrigin]
```

A Wimp_OpenWindow block for a window, placed at 300, 500 to 900, 800 on the screen, at the top of the stack. Pass it to `wimp.open_window`.

See also: [game_window](#game_window), [open_window_from_poll](#open_window_from_poll).

### open_window_from_poll

```
open_window_from_poll(block: PollBlock) -> None
```

Opens a window as an Open_Window_Request asked. The poll block's first words are already an open block.

See also: [open_block_for](#open_block_for).

## Drawing a window

### begin_redraw

```
begin_redraw(block: PollBlock) -> Int32
```

Starts a redraw after a Redraw_Window_Request (Wimp_RedrawWindow). It returns non-zero while there is a rectangle to draw. The block contains the rectangle.

See also: [next_rectangle](#next_rectangle).

### next_rectangle

```
next_rectangle(block: PollBlock) -> Int32
```

Gets the next rectangle to draw (Wimp_GetRectangle), and returns 0 when there are no more.

See also: [begin_redraw](#begin_redraw), [begin_update](#begin_update).

### begin_update

```
begin_update(win: WindowHandle, block: PollBlock, x0: Int32, y0: Int32, x1: Int32, y1: Int32) -> Int32
```

Starts drawing part of a window now, outside a redraw event (Wimp_UpdateWindow), for the work area rectangle given. It is used in the same way as `begin_redraw`, with `next_rectangle`.

See also: [next_rectangle](#next_rectangle), [word](#word).

### word

```
word(block: PollBlock, index: Int32) -> Int32
```

One 32-bit word of a poll block.

See also: [begin_update](#begin_update), [origin_x](#origin_x).

### origin_x

```
origin_x(block: PollBlock) -> Int32
```

The screen x of a window's work area origin, from a redraw, open or update block, which is its visible x0 less its scroll x.

See also: [word](#word), [origin_y](#origin_y).

### origin_y

```
origin_y(block: PollBlock) -> Int32
```

The screen y of the work area origin, which is visible y1 less scroll y.

```mojo
from riscos import wimp, vdu


def main():
    var task = wimp.initialise("Board")
    var win = wimp.game_window("Board", 400, 400)
    wimp.open_window(wimp.open_block_for(win))
    var block = wimp.PollBlock()
    var running = True
    while running:
        var event = wimp.poll(1, block)
        if event == wimp.REDRAW_WINDOW_REQUEST:
            var more = wimp.begin_redraw(block)
            var ox = Int(wimp.origin_x(block))
            var oy = Int(wimp.origin_y(block))
            while more != 0:
                for row in range(8):
                    for col in range(8):
                        if (row + col) % 2 == 0:
                            vdu.gcol_rgb(40, 40, 40)
                        else:
                            vdu.gcol_rgb(220, 220, 220)
                        vdu.rectangle_fill(ox + col * 50, oy - (row + 1) * 50, 50, 50)
                more = wimp.next_rectangle(block)
        elif event == wimp.OPEN_WINDOW_REQUEST:
            wimp.open_window_from_poll(block)
        elif event == wimp.CLOSE_WINDOW_REQUEST:
            running = False
    wimp.close_down(task)
```

See also: [origin_x](#origin_x).

## Memory for the Wimp

### alloc

```
wimp.alloc(bytes_: Int32) -> UnsafePointer[UInt8, MutUntrackedOrigin]
```

Memory that lasts for the life of the program, from the same place as the window blocks. It suits a picture that a redraw must repaint from. It is never freed. On ROSLIN each call returns a fresh zeroed block from the C library's heap (`rostrt_alloc` in `mojo_swis.c`), whereas on BOX it comes from one 32 KB arena.

## Constants

| Constant | Value | Meaning |
|---|---|---|
| `WF_MOVEABLE` | bit 1 | The window can be moved |
| `WF_WIMP_REDRAW` | bit 4 | The Wimp redraws the window itself |
| `WF_BACK_ICON` | bit 24 | It has a back icon |
| `WF_CLOSE_ICON` | bit 25 | It has a close icon |
| `WF_TITLE_BAR` | bit 26 | It has a title bar |
| `WF_NEW_STYLE` | bit 31 | The flags are in the new format |
| `IF_TEXT_INDIRECTED` | &27000101 | Icon flags: indirected text, black on grey |
| `BUTTON_CLICK` | 3 << 12 | Work area button type 3: clicks are reported |

## The os module's own functions

`riscos.os` is generated, with two hand-written functions added. Both call `os_write0`, a C function in ROSLIN's `mojo_swis.c` that writes a string to standard output and flushes it.

### write0

```
os.write0(msg: StringLiteral)
```

Writes a string literal to the output (OS_Write0). Include `"\r\n"` for a new line.

See also: [write_s](#write_s).

### write_s

```
os.write_s(msg: StringLiteral)
```

The same as `write0`.

```mojo
from riscos import os


def main():
    os.write0("Hello from Mojo's riscos library.\r\n")
    print("Running for", os.read_monotonic_time() // 100, "seconds")
```

See also: [write0](#write0).

## See also

- [The generated modules](11-generated-modules.md)
- [Desktop applications](07-desktop-applications.md)
- [SWIs on ROSLIN: the Wimp](12-swis-on-roslin.md#the-wimp)
