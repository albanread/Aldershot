# Desktop applications

`riscos.desktop` is a layer over the Window Manager, the Wimp, for the usual shape of a RISC OS application: windows made from a few numbers or from a Templates file, icons, an icon on the icon bar, menus made from a list, redraw done by the program's own drawing, panes that follow their window, the messages for loading and saving files, a save drag, and the Wimp_Poll loop. A program is a struct that conforms to the trait `WimpApp`, and defines what it does when an event occurs.

```mojo
from riscos.desktop import Desktop, WimpApp, Window, Redraw, report_error
from riscos import vdu


struct Hello(WimpApp):
    var win: Window

    def __init__(out self, mut desk: Desktop) raises:
        self.win = Window.create("Hello", 400, 200)
        self.win.open_centred()

    def redraw(mut self, mut desk: Desktop, r: Redraw) raises:
        vdu.gcol_rgb(0, 0, 0)
        vdu.text_at(r.x(40), r.y(-80), "Hello from Mojo")

    def close_window(mut self, mut desk: Desktop, window: Int) raises:
        desk.quit()


def main():
    try:
        var desk = Desktop("Hello")
        var app = Hello(desk)
        desk.run(app)
    except e:
        _ = report_error(String(e))
```

[`riscos.declaritive`](08-declaritive.md) is the other way to make a desktop program, with windows described in JSON and laid out for the program. `riscos.desktop` suits a program that draws its own window content, or that wants RISC OS's own windows, icons and menus.

## Coordinates

The Wimp has two coordinate systems, both in OS units:

- **Screen coordinates** start at the bottom left of the screen, with y going up.
- **Work area coordinates** start at the top left of a window's work area, its scrollable content, with y going up. Therefore the visible part of a window has negative y. For example, a point 80 units down from the top is at y = -80.

A [Redraw](#redraw) converts work area coordinates to the screen for drawing, with `r.x()` and `r.y()`. A [Click](#click) provides both.

## The poll loop

A Wimp program spends its life in a loop. It calls Wimp_Poll, which waits until something happens to the program, and then handles what happened. `Desktop.run` is that loop. It calls Wimp_Poll, or Wimp_PollIdle when the program has asked for null events at an interval, and then the `WimpApp` handler for the event:

```mermaid
flowchart TD
    run["desk.run(app)"] --> poll["Wimp_Poll or Wimp_PollIdle"]
    poll --> kind{"Which event?"}
    kind -->|"Redraw_Window_Request"| redraw["app.redraw for each rectangle"]
    kind -->|"Mouse_Click"| click["app.click"]
    kind -->|"Key_Pressed"| key["app.key"]
    kind -->|"Menu_Selection"| menu["app.menu_selection"]
    kind -->|"User_Message"| msg["Load, save, help or app.message"]
    kind -->|"Message_Quit"| quit["app.quit"]
    redraw --> again{"desk.quit called?"}
    click --> again
    key --> again
    menu --> again
    msg --> again
    again -->|"no"| poll
    again -->|"yes"| done["run returns"]
    quit --> done
```


| Event | Reason code | What `run` does |
|---|---|---|
| Null_Reason | 0 | Calls `null_event`, if null events were requested |
| Redraw_Window_Request | 1 | Wimp_RedrawWindow, then `redraw` for each rectangle, with Wimp_GetRectangle between |
| Open_Window_Request | 2 | Opens the window where the user moved or sized it, with its panes |
| Close_Window_Request | 3 | Calls `close_window` |
| Mouse_Click | 6 | Calls `click`, with the click in work area coordinates as well |
| User_Drag_Box | 7 | Ends a save drag, and sends Message_DataSave to where it was dropped |
| Key_Pressed | 8 | Calls `key`, and if it returns False, passes the key on with Wimp_ProcessKey |
| Menu_Selection | 9 | Calls `menu_selection`, and reopens the menu if the item was chosen with Adjust |
| PollWord_NonZero | 13 | Calls `pollword_non_zero` |
| User_Message, User_Message_Recorded | 17, 18 | Handles the messages below, or calls `message` |

| Message | Number | What `run` does |
|---|---|---|
| Message_Quit | 0 | Calls `quit`, then ends the loop |
| Message_DataLoad | 3 | If `accepts` allows the type, acknowledges and calls `load_file` |
| Message_DataOpen | 5 | If `opens` allows the type, acknowledges and calls `load_file` with window -1 |
| Message_DataSave | 1 | If `accepts` allows the type, asks the sender to save to `<Wimp$Scrap>`, then loads it from there and deletes it |
| Message_DataSaveAck | 2 | At the end of a save drag, calls `save_file` with the path, then sends Message_DataLoad |
| Message_HelpRequest | &502 | Calls `help`, and sends its text back in Message_HelpReply |
| Any other | | Calls `message` |

An error that a handler raises is reported in an error box, and the loop continues, as in most RISC OS applications. The loop ends when `desk.quit()` is called or Message_Quit arrives. Then `run` returns, and Wimp_CloseDown is called when the `Desktop` is destroyed.

## WimpApp

### WimpApp

```
trait WimpApp
```

What a Wimp program does when events occur. A program's struct conforms to it and defines the handlers it needs. Every handler has a default, which does what a program with no interest in the event would do. Each takes `mut self` and `mut desk: Desktop`, so that it may change the program's state and call the desktop.

#### WimpApp.redraw

```
def redraw(mut self, mut desk: Desktop, r: Redraw) raises
```

Draws a rectangle of a window that the program draws itself (Redraw_Window_Request). It is called once for each rectangle to be drawn. The graphics window is already set to the rectangle, so the program may draw everything, although drawing only what is inside `r`'s clip rectangle is quicker. The default draws nothing. Drawing is done with [riscos.vdu](05-vdu-graphics.md), [riscos.fonts](06-sprites-and-fonts.md#riscosfonts) and [riscos.sprites](06-sprites-and-fonts.md), in screen coordinates.

See also: [WimpApp.click](#wimpappclick).

#### WimpApp.click

```
def click(mut self, mut desk: Desktop, c: Click) raises
```

A mouse click in one of the program's windows, or on its icon bar icon (Mouse_Click). The default does nothing.

See also: [WimpApp.redraw](#wimpappredraw), [WimpApp.key](#wimpappkey).

#### WimpApp.key

```
def key(mut self, mut desk: Desktop, window: Int, icon: Int, code: Int) raises -> Bool
```

A key pressed in a window that has the input focus (Key_Pressed). It returns True if the program used the key. Otherwise the key is passed on to other programs, as hot keys are. Return in a writable icon arrives as code 13. The default returns False.

See also: [WimpApp.click](#wimpappclick), [WimpApp.menu_selection](#wimpappmenu_selection).

#### WimpApp.menu_selection

```
def menu_selection(mut self, mut desk: Desktop, menu: Int, item: Int, sub_item: Int) raises
```

An item chosen from a menu the program opened. `menu` is the menu's `id()`, `item` its number from 0, and `sub_item` the item of the submenu, or -1. If the user chose with Adjust, the menu is opened again afterwards. The default does nothing.

See also: [WimpApp.key](#wimpappkey), [WimpApp.close_window](#wimpappclose_window).

#### WimpApp.close_window

```
def close_window(mut self, mut desk: Desktop, window: Int) raises
```

The close icon of a window was clicked (Close_Window_Request). The default closes the window and its panes. A program for which this is the only window calls `desk.quit()`.

See also: [WimpApp.menu_selection](#wimpappmenu_selection), [WimpApp.null_event](#wimpappnull_event).

#### WimpApp.null_event

```
def null_event(mut self, mut desk: Desktop) raises
```

Nothing else is happening (Null_Reason). It is called only after the program has requested it with [`want_null_events`](#desktopwant_null_events). The default does nothing.

See also: [WimpApp.close_window](#wimpappclose_window), [WimpApp.pollword_non_zero](#wimpapppollword_non_zero).

#### WimpApp.pollword_non_zero

```
def pollword_non_zero(mut self, mut desk: Desktop) raises
```

The word given to [`use_pollword`](#desktopuse_pollword) is not zero (PollWord_NonZero). The program resets it to zero. The default does nothing.

See also: [WimpApp.null_event](#wimpappnull_event), [WimpApp.accepts](#wimpappaccepts).

#### WimpApp.accepts

```
def accepts(mut self, file_type: Int) -> Bool
```

Whether the program loads files of this type, when they are dropped on it or on its windows, or double-clicked in the Filer. The default is False.

See also: [WimpApp.pollword_non_zero](#wimpapppollword_non_zero), [WimpApp.opens](#wimpappopens).

#### WimpApp.opens

```
def opens(mut self, file_type: Int) -> Bool
```

Whether this program should open a file of this type that is double-clicked in the Filer (Message_DataOpen). The default is `accepts`. A program that accepts text dropped on it, but is not the program for text files, returns False here.

See also: [WimpApp.accepts](#wimpappaccepts), [WimpApp.load_file](#wimpappload_file).

#### WimpApp.load_file

```
def load_file(mut self, mut desk: Desktop, path: String, file_type: Int, window: Int) raises
```

Loads a file that was dropped on a window (`window` is its handle) or on the icon bar icon (-2), or double-clicked in the Filer (-1). It is called only for types that `accepts` allows. The default does nothing.

See also: [WimpApp.opens](#wimpappopens), [WimpApp.save_file](#wimpappsave_file).

#### WimpApp.save_file

```
def save_file(mut self, mut desk: Desktop, path: String) raises -> Bool
```

Saves to `path`, at the end of a save drag started with [`start_save_drag`](#desktopstart_save_drag). It returns True when the file was saved. The path may be `<Wimp$Scrap>` when the drag ended on another program, which then loads it. The default returns False.

See also: [WimpApp.load_file](#wimpappload_file), [WimpApp.quit](#wimpappquit).

#### WimpApp.quit

```
def quit(mut self, mut desk: Desktop) raises
```

The desktop is closing down, or the task has been told to quit (Message_Quit). The loop ends after this. The default does nothing.

See also: [WimpApp.save_file](#wimpappsave_file), [WimpApp.help](#wimpapphelp).

#### WimpApp.help

```
def help(mut self, mut desk: Desktop, window: Int, icon: Int) raises -> String
```

Interactive help's text for an icon of one of the program's windows, or for a window when `icon` is -1, when `!Help` asks (Message_HelpRequest). Returning `""` gives no help. The text is truncated to 230 bytes. The default returns `""`.

See also: [WimpApp.quit](#wimpappquit), [WimpApp.message](#wimpappmessage).

#### WimpApp.message

```
def message(mut self, mut desk: Desktop, number: Int, block: Int) raises
```

Any other message (User_Message): its number, and the address of the poll block, whose words a program reads with [`peek`](02-swi.md#peek) or [`words`](02-swi.md#words). The default does nothing. On ROSLIN every message is delivered to every task, so a program should ignore numbers it does not recognise.

See also: [WimpApp.help](#wimpapphelp).

## Desktop

### Desktop

```
Desktop(name: String) raises
```

The program as a Wimp task, and its poll loop. Creating a `Desktop` starts the task (Wimp_Initialise, version 380, with every message wanted), and the task closes down (Wimp_CloseDown) when the `Desktop` is destroyed. The name is the task's name, which is shown in the Task Manager and in error boxes.

The field `task` is the task handle, and `running` is True until the loop is to end.

#### Desktop.run

```
desk.run[A: WimpApp](mut app: A) -> None
```

Polls the Wimp and calls `app`'s handlers until `quit` is called or Message_Quit arrives. An error a handler raises is reported with the program's name, and the loop continues. See [the poll loop](#the-poll-loop).

See also: [Desktop.quit](#desktopquit).

#### Desktop.quit

```
desk.quit() -> None
```

Ends the poll loop, so `run` returns after the current event.

See also: [Desktop.run](#desktoprun), [Desktop.want_null_events](#desktopwant_null_events).

#### Desktop.want_null_events

```
desk.want_null_events(interval: Int = 0) -> None
```

Requests `null_event`, either as often as possible with no interval, or at most every `interval` centiseconds (Wimp_PollIdle). A program that animates or polls something requests an interval, so that it does not take the processor from other tasks.

See also: [Desktop.quit](#desktopquit), [Desktop.no_null_events](#desktopno_null_events).

#### Desktop.no_null_events

```
desk.no_null_events() -> None
```

Stops `null_event`.

See also: [Desktop.want_null_events](#desktopwant_null_events), [Desktop.use_pollword](#desktopuse_pollword).

#### Desktop.use_pollword

```
desk.use_pollword(address: Int) -> None
```

Watches a word in memory. When it is not zero, `pollword_non_zero` is called (Wimp_Poll's R3, mask bit 22). [riscos.workers](10-workers-text-and-maths.md#workers) uses this to tell a program that jobs have finished.

See also: [Desktop.no_null_events](#desktopno_null_events), [Desktop.no_pollword](#desktopno_pollword).

#### Desktop.no_pollword

```
desk.no_pollword() -> None
```

Stops watching the pollword.

See also: [Desktop.use_pollword](#desktopuse_pollword), [Desktop.report](#desktopreport).

#### Desktop.report

```
desk.report(message: String) -> None
```

Reports a message in an error box, with the program's name in its title.

See also: [Desktop.no_pollword](#desktopno_pollword), [Desktop.open_window](#desktopopen_window).

#### Desktop.open_window

```
desk.open_window(window: Window, at_top: Bool = False) raises -> None
```

Opens a window at its current position, in front, with its panes. With `at_top`, it is scrolled to its work area's top left, as for a new document.

See also: [Desktop.report](#desktopreport), [Desktop.close_window](#desktopclose_window).

#### Desktop.close_window

```
desk.close_window(window: Int) raises -> None
```

Closes a window and its panes.

See also: [Desktop.open_window](#desktopopen_window), [Desktop.scroll_window](#desktopscroll_window).

#### Desktop.scroll_window

```
desk.scroll_window(window: Window, scroll_x: Int, scroll_y: Int) raises -> None
```

Scrolls an open window to a position in its work area, keeping its place in the stack, with its panes. The Wimp keeps the scroll inside the extent.

See also: [Desktop.close_window](#desktopclose_window), [Desktop.attach_pane](#desktopattach_pane).

#### Desktop.attach_pane

```
desk.attach_pane(window: Window, pane: Window, side: Int, thickness: Int, skip: Int = 0) -> None
```

Keeps a pane against a window's frame, outside it, wherever the window is moved, sized or stacked: down its left side (`PANE_LEFT`, `thickness` its width), down its right side outside the scroll bar (`PANE_RIGHT`), or along its foot below the scroll bar (`PANE_BELOW`, `thickness` its height). The pane is in front of the window. If the screen has no room for it there, it is placed over the work area instead, clear of `skip` OS units at the top, such as a toolbar's. The pane is created with `WINDOW_PANE`.

See also: [Desktop.scroll_window](#desktopscroll_window), [Desktop.detach_pane](#desktopdetach_pane).

#### Desktop.detach_pane

```
desk.detach_pane(window: Window, pane: Window) -> None
```

Detaches a pane from a window and closes it.

See also: [Desktop.attach_pane](#desktopattach_pane), [Desktop.open_menu](#desktopopen_menu).

#### Desktop.open_menu

```
desk.open_menu(menu: Menu, x: Int, y: Int) -> None
```

Opens a menu with its top left near a point (Wimp_CreateMenu). For a menu from a click in a window, the point is the click's `x - 64` and `y`.

See also: [Desktop.detach_pane](#desktopdetach_pane), [Desktop.open_iconbar_menu](#desktopopen_iconbar_menu).

#### Desktop.open_iconbar_menu

```
desk.open_iconbar_menu(menu: Menu, x: Int) -> None
```

Opens a menu above the icon bar, as an icon bar menu is opened, at the click's `x`.

See also: [Desktop.open_menu](#desktopopen_menu), [Desktop.open_dialogue](#desktopopen_dialogue).

#### Desktop.open_dialogue

```
desk.open_dialogue(win: Window, x: Int, y: Int) -> None
```

Opens a window as a menu, with its top left at a point. This is used for a save box or an Info box, which closes when the user clicks elsewhere (Wimp_CreateMenu with a window handle).

See also: [Desktop.open_iconbar_menu](#desktopopen_iconbar_menu), [Desktop.close_menu](#desktopclose_menu).

#### Desktop.close_menu

```
desk.close_menu() -> None
```

Closes the open menu tree (Wimp_CreateMenu with -1).

See also: [Desktop.open_dialogue](#desktopopen_dialogue), [Desktop.start_save_drag](#desktopstart_save_drag).

#### Desktop.start_save_drag

```
desk.start_save_drag(win: Window, icon: Int, file_type: Int, leaf: String, size: Int = 0) -> None
```

Starts a save drag from a sprite icon in a save box. When the drag ends on a Filer window or another program, the data transfer protocol asks `save_file` to save there. `leaf` is the file's leaf name and `size` its estimated size in bytes.

On RISC OS the file's icon follows the pointer (DragASprite_Start). ROSLIN does not provide DragASprite, so the drag is shown instead as a box the size of the icon, which follows the pointer (Wimp_DragBox, type 5).

See also: [Desktop.close_menu](#desktopclose_menu).

## Windows

### Window

```
Window(handle: Int, title: Int = 0, title_size: Int = 0)
Window.create(title, width, height, flags=WINDOW_PLAIN, work_colour=1, extent_width=0, extent_height=0, button_type=BUTTON_CLICK) raises -> Window
Window.from_template(file_name: String, name: String) raises -> Window
```

A window: its handle, and its title's buffer. A `Window` is only a handle, so copies of it refer to the same window. `Window(handle)` wraps a handle the program already has.

The fields are `handle`, the Wimp's window handle; `title`, the address of the title's text when it is indirected, else 0; and `title_size`, that buffer's size.

#### Window.create

```
Window.create(title: String, width: Int, height: Int, flags: Int = WINDOW_PLAIN, work_colour: Int = 1, extent_width: Int = 0, extent_height: Int = 0, button_type: Int = BUTTON_CLICK) raises -> Window
```

Creates a closed window of a given size in OS units (Wimp_CreateWindow).

| Argument | Default | Meaning |
|---|---|---|
| `title` | | The title, in a buffer of 128 bytes |
| `width`, `height` | | The visible size in OS units |
| `flags` | `WINDOW_PLAIN` | `WINDOW_PLAIN`, `WINDOW_DIALOGUE`, `WINDOW_DOCUMENT`, `WINDOW_PANE`, or Wimp window flags |
| `work_colour` | 1 | The work area's Wimp colour: 0 white, 1 light grey |
| `extent_width`, `extent_height` | the visible size | The work area's size, when it is larger than the window |
| `button_type` | `BUTTON_CLICK` | How clicks on the work area are reported |

The window has no icons until they are added with the icon methods below. Its blocks last as long as the program.

See also: [Window.from_template](#windowfrom_template).

#### Window.from_template

```
Window.from_template(file_name: String, name: String) raises -> Window
```

Loads a window from a Templates file, as made by a template editor, and creates it, closed (Wimp_OpenTemplate, Wimp_LoadTemplate). Its icons are those of the template, and their indirected data is kept for the life of the program. A template name is at most 11 characters. It raises `Template '<name>' not found in <file>` for a name the file does not contain.

See also: [Window.create](#windowcreate), [Window.state](#windowstate).

#### Window.state

```
w.state() -> WindowState
```

The window's position, and whether it is open (Wimp_GetWindowState).

See also: [Window.from_template](#windowfrom_template), [Window.open](#windowopen).

#### Window.open

```
w.open() raises -> None
```

Opens the window where it was, or brings it to the front.

See also: [Window.state](#windowstate), [Window.open_at](#windowopen_at).

#### Window.open_at

```
w.open_at(x: Int, y: Int, behind: Int = -1) raises -> None
```

Opens the window with its top left at a point on the screen, at its present size, in front (or behind the window `behind`).

See also: [Window.open](#windowopen), [Window.open_centred](#windowopen_centred).

#### Window.open_centred

```
w.open_centred() raises -> None
```

Opens the window in the middle of the screen.

See also: [Window.open_at](#windowopen_at), [Window.open_in](#windowopen_in).

#### Window.open_in

```
w.open_in(parent: Window, x0: Int, y0: Int, x1: Int, y1: Int, links: Int, behind: Int = -1) raises -> None
```

Opens the window as a child of another, its visible area at x0, y0, x1, y1 on the screen, its edges following the parent's as `links` specifies. This suits a toolbar, a palette or a pane, which the Wimp then moves and sizes with its parent (the nested Wimp: Wimp_OpenWindow with "TASK" in R2, the parent in R3 and the links in R4). See [nest_links](#nest_links).

See also: [Window.open_centred](#windowopen_centred), [Window.close](#windowclose).

#### Window.close

```
w.close() -> None
```

Closes the window (Wimp_CloseWindow). It can be opened again.

See also: [Window.open_in](#windowopen_in), [Window.delete](#windowdelete).

#### Window.delete

```
w.delete() -> None
```

Deletes the window (Wimp_DeleteWindow).

See also: [Window.close](#windowclose), [Window.force_redraw](#windowforce_redraw).

#### Window.force_redraw

```
w.force_redraw(x0: Int, y0: Int, x1: Int, y1: Int) -> None
```

Asks for part of the work area, in work area coordinates, to be redrawn, and a redraw event follows (Wimp_ForceRedraw).

See also: [Window.delete](#windowdelete), [Window.redraw_all](#windowredraw_all).

#### Window.redraw_all

```
w.redraw_all() -> None
```

Asks for the whole work area to be redrawn.

See also: [Window.force_redraw](#windowforce_redraw), [Window.set_title](#windowset_title).

#### Window.set_title

```
w.set_title(text: String) -> None
```

Changes the window's title, truncated to fit its buffer, and redraws the title bar. If the title is unchanged, it is not redrawn. A window whose title is not indirected cannot change it.

See also: [Window.redraw_all](#windowredraw_all), [Window.set_extent](#windowset_extent).

#### Window.set_extent

```
w.set_extent(width: Int, height: Int) -> None
```

Changes the size of the work area: `width` across, `height` down from the top (Wimp_SetExtent).

See also: [Window.set_title](#windowset_title), [Window.place_caret](#windowplace_caret).

#### Window.place_caret

```
w.place_caret(x: Int, y: Int, height: Int) -> None
```

Gives the window the input focus, with the caret drawn in its work area at a point (its foot) and a height, in OS units. This is for a program that draws its own text (Wimp_SetCaretPosition).

See also: [Window.set_extent](#windowset_extent), [Window.set_caret](#windowset_caret).

#### Window.set_caret

```
w.set_caret(icon: Int = -1, index: Int = -1) -> None
```

Gives the window the input focus, with the caret in an icon at a character, or invisible in the work area when `icon` is -1.

See also: [Window.place_caret](#windowplace_caret), [WindowState](#windowstate-1).

### WindowState

```
struct WindowState(Copyable, Movable)
```

A window's position, from Wimp_GetWindowState.

| Field or method | Meaning |
|---|---|
| `x0`, `y0`, `x1`, `y1` | Its visible area on the screen |
| `scroll_x`, `scroll_y` | Its scroll offsets |
| `behind` | The window in front of it, or -1 |
| `flags` | Its window flags |
| `is_open()` | Whether it is open (flags bit 16) |

See also: [Window.set_caret](#windowset_caret).

## Icons

An icon is a rectangle in a window that the Wimp draws: text, a sprite, a button or a writable field. The icon methods of `Window` add icons with indirected text, which is kept in a buffer belonging to the program so that it can be changed later. Each returns the icon's number. Coordinates are the icon's bounding box in work area coordinates.

#### Window.create_icon

```
w.create_icon(x0: Int, y0: Int, x1: Int, y1: Int, flags: Int, text: String, validation: String = "", size: Int = 0) raises -> Int
```

Adds an icon with indirected text in a buffer of `size` bytes, or just big enough for the text (Wimp_CreateIcon). `flags` are icon flags, and `validation` is a validation string, such as `R5,3` for an action button's border.

See also: [Window.label](#windowlabel).

#### Window.label

```
w.label(x0: Int, y0: Int, x1: Int, y1: Int, text: String) raises -> Int
```

Adds a line of black text, with no border.

See also: [Window.create_icon](#windowcreate_icon), [Window.button](#windowbutton).

#### Window.button

```
w.button(x0: Int, y0: Int, x1: Int, y1: Int, text: String) raises -> Int
```

Adds an action button, which reports a click.

See also: [Window.label](#windowlabel), [Window.writable](#windowwritable).

#### Window.writable

```
w.writable(x0: Int, y0: Int, x1: Int, y1: Int, text: String, size: Int = 256) raises -> Int
```

Adds a writable field of `size` bytes. Pressing Return in it is a key press that the program receives through `key`.

See also: [Window.button](#windowbutton), [Window.sprite_icon](#windowsprite_icon).

#### Window.sprite_icon

```
w.sprite_icon(x0: Int, y0: Int, x1: Int, y1: Int, sprite: String, button_type: Int = BUTTON_CLICK_DRAG) raises -> Int
```

Adds an icon that shows a sprite from the Wimp's pool, such as `file_fff`. This is the icon that a save box drags.

See also: [Window.writable](#windowwritable), [Window.tool_button](#windowtool_button).

#### Window.tool_button

```
w.tool_button(x0: Int, y0: Int, x1: Int, y1: Int, sprite: String) raises -> Int
```

Adds a toolbar or palette button: a sprite from the Wimp's pool in an action button's border, which reports a click.

See also: [Window.sprite_icon](#windowsprite_icon), [Window.tool_radio](#windowtool_radio).

#### Window.tool_radio

```
w.tool_radio(x0: Int, y0: Int, x1: Int, y1: Int, sprite: String, group: Int = 1) raises -> Int
```

Adds a tool palette's button, one of a group (an exclusive selection group, 1 to 31) of which one is selected and shown pressed in at a time, which is the current tool.

See also: [Window.tool_button](#windowtool_button), [Window.set_pressed](#windowset_pressed).

#### Window.set_pressed

```
w.set_pressed(icon: Int, on: Bool) raises -> None
```

Shows a tool button pressed in or out, as a toggle on a toolbar, by changing its border's validation between `R2` and `R5`.

See also: [Window.tool_radio](#windowtool_radio), [Window.delete_icon](#windowdelete_icon).

#### Window.delete_icon

```
w.delete_icon(icon: Int) -> None
```

Deletes an icon (Wimp_DeleteIcon). Its area is redrawn only when requested with `force_redraw`.

See also: [Window.set_pressed](#windowset_pressed), [Window.icon_text](#windowicon_text).

#### Window.icon_text

```
w.icon_text(icon: Int) -> String
```

An icon's text (Wimp_GetIconState).

See also: [Window.delete_icon](#windowdelete_icon), [Window.set_icon_text](#windowset_icon_text).

#### Window.set_icon_text

```
w.set_icon_text(icon: Int, text: String) -> None
```

Changes an indirected icon's text, truncated to fit its buffer, and redraws it (Wimp_SetIconState). Text that is unchanged is not redrawn, so a value set repeatedly does not flicker.

See also: [Window.icon_text](#windowicon_text), [Window.text_room](#windowtext_room).

#### Window.text_room

```
w.text_room(icon: Int) -> Int
```

How many bytes an icon's text can hold, which is its buffer less the terminator, or 0 for an icon whose text is not indirected.

See also: [Window.set_icon_text](#windowset_icon_text), [Window.set_selected](#windowset_selected).

#### Window.set_selected

```
w.set_selected(icon: Int, on: Bool) -> None
```

Selects or deselects an icon.

See also: [Window.text_room](#windowtext_room), [Window.set_shaded](#windowset_shaded).

#### Window.set_shaded

```
w.set_shaded(icon: Int, on: Bool) -> None
```

Shades or unshades an icon. A shaded icon cannot be clicked.

See also: [Window.set_selected](#windowset_selected), [Window.is_selected](#windowis_selected).

#### Window.is_selected

```
w.is_selected(icon: Int) -> Bool
```

Whether an icon is selected.

See also: [Window.set_shaded](#windowset_shaded), [Window.icon_screen_box](#windowicon_screen_box).

#### Window.icon_screen_box

```
w.icon_screen_box(icon: Int) -> Tuple[Int, Int, Int, Int]
```

An icon's bounding box on the screen: x0, y0, x1, y1.

See also: [Window.is_selected](#windowis_selected), [iconbar_icon](#iconbar_icon).

### iconbar_icon

```
iconbar_icon(sprite: String, right: Bool = True) raises -> Int
```

Places an icon on the icon bar, showing a sprite from the Wimp's pool, and returns its handle (Wimp_CreateIcon with window -1 for the right side, -2 for the left). Clicks on it are passed to `click` with window -2.

See also: [Window.icon_screen_box](#windowicon_screen_box).

## Events

### Redraw

```
struct Redraw(Copyable, Movable)
```

A rectangle of a window to draw, passed to `redraw`.

| Field or method | Meaning |
|---|---|
| `window` | The window's handle |
| `origin_x`, `origin_y` | The screen coordinates of the work area's origin, its top left |
| `clip_x0`, `clip_y0`, `clip_x1`, `clip_y1` | The rectangle to draw, in screen coordinates |
| `x(work_x)`, `y(work_y)` | The screen coordinates of a work area point |
| `work_clip_y0()`, `work_clip_y1()` | The bottom and top of the rectangle, as work area y |

#### Redraw.x

```
r.x(work_x: Int) -> Int
```

The screen x of a work area x.

See also: [Redraw.y](#redrawy).

#### Redraw.y

```
r.y(work_y: Int) -> Int
```

The screen y of a work area y.

See also: [Redraw.x](#redrawx), [Click](#click).

### Click

```
struct Click(Copyable, Movable)
```

A mouse click, passed to `click`.

| Field or method | Meaning |
|---|---|
| `x`, `y` | The pointer, on the screen |
| `buttons` | `SELECT`, `MENU` or `ADJUST`. For a drag, the button times 16, and for a double click, times 256 |
| `window` | The window's handle, or -2 for the icon bar |
| `icon` | The icon's number, or -1 for the work area |
| `work_x`, `work_y` | The pointer in the window's work area coordinates |
| `is_select()` | Whether Select was clicked, double-clicked or dragged |
| `is_menu()` | Whether it was Menu |
| `is_adjust()` | Whether it was Adjust |
| `is_drag()` | Whether it was the start of a drag |
| `is_double()` | Whether it was a double click |
| `on_iconbar()` | Whether it was on the program's icon bar icon |

See also: [Redraw.y](#redrawy).

## Menus

### Menu

```
Menu(title: String, items: String)
Menu(title: String, items: List[String])
```

A menu, made from its title and its items. The items are one string separated by commas, or a list of strings. An item that starts with `-` has a dotted line above it:

```
var m = Menu("Viewer", "Info,Save,-Quit")
var n = Menu("Viewer", ["Info", "Save", "-Quit"])
```

A `Menu` is the address of its block, which lasts as long as the program does, and copies of it refer to the same menu. A title longer than 11 characters is indirected.

#### Menu.id

```
m.id() -> Int
```

The number that identifies this menu in `menu_selection`.

See also: [Menu.set_ticked](#menuset_ticked).

#### Menu.set_ticked

```
m.set_ticked(i: Int, on: Bool) -> None
```

Ticks or unticks item `i`, counting from 0.

See also: [Menu.id](#menuid), [Menu.set_shaded](#menuset_shaded).

#### Menu.set_shaded

```
m.set_shaded(i: Int, on: Bool) -> None
```

Shades or unshades item `i`.

See also: [Menu.set_ticked](#menuset_ticked), [Menu.set_submenu](#menuset_submenu).

#### Menu.set_submenu

```
m.set_submenu(i: Int, sub: Menu) -> None
```

Attaches a submenu to item `i`.

See also: [Menu.set_shaded](#menuset_shaded), [Menu.set_dialogue](#menuset_dialogue).

#### Menu.set_dialogue

```
m.set_dialogue(i: Int, win: Window) -> None
```

Attaches a window to item `i`, as a save box or Info box is attached.

See also: [Menu.set_submenu](#menuset_submenu).

## Other functions

### report_error

```
report_error(message: String, flags: Int = REPORT_OK, app_name: String = "Mojo") -> Int
```

Shows a message in an error box (Wimp_ReportError), and returns 1 for OK and 2 for Cancel. `flags` adds `REPORT_CANCEL` for a Cancel button, and `REPORT_NO_PREFIX` to omit "Error from". The message is truncated to 250 bytes.

See also: [ask](#ask).

### ask

```
ask(question: String, app_name: String = "Mojo") -> Bool
```

Asks a question in an error box with OK and Cancel, and returns True for OK.

See also: [report_error](#report_error), [set_colour](#set_colour).

### set_colour

```
set_colour(colour: Int) -> None
```

Sets the graphics colour to one of the Wimp's sixteen colours, where 0 is white and 7 is black (Wimp_SetColour).

See also: [ask](#ask), [start_task](#start_task).

### start_task

```
start_task(command: String) raises -> None
```

Starts another program as a separate task (Wimp_StartTask).

See also: [set_colour](#set_colour), [text_cut](#text_cut).

### text_cut

```
text_cut(text: String, room: Int) -> String
```

Text truncated to at most `room` bytes. Under the UTF-8 alphabet (111) it does not cut in the middle of a character, whereas under another alphabet a byte is a character. The alphabet is read with OS_Byte 71, which on ROSLIN reports Latin1 (101). See [the alphabet](../appendix/05-character-set.md#the-alphabet).

See also: [start_task](#start_task), [nest_links](#nest_links).

### nest_links

```
nest_links(left: Int, bottom: Int, right: Int, top: Int) -> Int
```

The alignment flags for [Window.open_in](#windowopen_in): what each edge of a child window follows, `LINK_ORIGIN` (the parent's work area origin), `LINK_LOW` (its left or bottom edge) or `LINK_HIGH` (its right or top edge). A toolbar across the top is `nest_links(LINK_LOW, LINK_HIGH, LINK_HIGH, LINK_HIGH)`.

See also: [text_cut](#text_cut).

## Constants

### Window kinds

| Constant | A window with |
|---|---|
| `WINDOW_PLAIN` | A title bar, a back icon and a close icon, drawn by the program. A dialogue box |
| `WINDOW_DIALOGUE` | The same, drawn by the Wimp: a box of icons. `redraw` is not called for it |
| `WINDOW_DOCUMENT` | `WINDOW_PLAIN` with scroll bars, a toggle size icon and an adjust size icon |
| `WINDOW_PANE` | No furniture, drawn by the Wimp: a toolbar or palette, opened with `open_in` or attached with `attach_pane` |

### Window flags

`WF_MOVEABLE` (bit 1), `WF_AUTO_REDRAW` (bit 4), `WF_PANE` (bit 5), `WF_BACK_ICON` (bit 24), `WF_CLOSE_ICON` (bit 25), `WF_TITLE_BAR` (bit 26), `WF_TOGGLE_SIZE` (bit 27), `WF_VSCROLL` (bit 28), `WF_ADJUST_SIZE` (bit 29), `WF_HSCROLL` (bit 30) and `WF_NEW_FORMAT` (bit 31).

### Icon flags and button types

| Constant | Value | Constant | Value |
|---|---|---|---|
| `IF_TEXT` | bit 0 | `BUTTON_NEVER` | 0 |
| `IF_SPRITE` | bit 1 | `BUTTON_CLICK` | 3 |
| `IF_BORDER` | bit 2 | `BUTTON_CLICK_DRAG` | 6 |
| `IF_HCENTRED` | bit 3 | `BUTTON_MENU` | 9 |
| `IF_VCENTRED` | bit 4 | `BUTTON_DOUBLE_CLICK_DRAG` | 10 |
| `IF_FILLED` | bit 5 | `BUTTON_RADIO` | 11 |
| `IF_INDIRECTED` | bit 8 | `BUTTON_WRITABLE` | 15 |
| `IF_RJUSTIFIED` | bit 9 | | |
| `IF_SELECTED` | bit 21 | | |
| `IF_SHADED` | bit 22 | | |

### Mouse buttons, panes and links

| Constant | Value | Constant | Value |
|---|---|---|---|
| `SELECT` | 4 | `PANE_LEFT` | 0 |
| `MENU` | 2 | `PANE_BELOW` | 1 |
| `ADJUST` | 1 | `PANE_RIGHT` | 2 |
| `LINK_ORIGIN` | 0 | `REPORT_OK` | 1 |
| `LINK_LOW` | 1 | `REPORT_CANCEL` | 2 |
| `LINK_HIGH` | 2 | `REPORT_NO_PREFIX` | 16 |

### Reason codes and messages

The Wimp_Poll reason codes `NULL_REASON` (0), `REDRAW_WINDOW_REQUEST` (1), `OPEN_WINDOW_REQUEST` (2), `CLOSE_WINDOW_REQUEST` (3), `POINTER_LEAVING_WINDOW` (4), `POINTER_ENTERING_WINDOW` (5), `MOUSE_CLICK` (6), `USER_DRAG_BOX` (7), `KEY_PRESSED` (8), `MENU_SELECTION` (9), `SCROLL_REQUEST` (10), `LOSE_CARET` (11), `GAIN_CARET` (12), `POLLWORD_NON_ZERO` (13), `USER_MESSAGE` (17), `USER_MESSAGE_RECORDED` (18) and `USER_MESSAGE_ACKNOWLEDGE` (19).

The messages `MESSAGE_QUIT` (0), `MESSAGE_DATA_SAVE` (1), `MESSAGE_DATA_SAVE_ACK` (2), `MESSAGE_DATA_LOAD` (3), `MESSAGE_DATA_LOAD_ACK` (4), `MESSAGE_DATA_OPEN` (5), `MESSAGE_RAM_FETCH` (6), `MESSAGE_RAM_TRANSMIT` (7), `MESSAGE_PRE_QUIT` (8), `MESSAGE_HELP_REQUEST` (&502), `MESSAGE_HELP_REPLY` (&503) and `MESSAGE_MODE_CHANGE` (&400C1).

The module also defines a constant for each SWI it calls, named after the SWI: `Wimp_Initialise` (&400C0) to `Wimp_SendMessage` (&400E7), `DragASprite_Start` (&42400) and `DragASprite_Stop` (&42401), `OS_ReadMonotonicTime` (&42) and `OS_ReadModeVariable` (&35).

## A complete application

This program places an icon on the icon bar, opens a text viewer window when a text file is dropped on the icon, and has an icon bar menu. It is a shorter form of the Viewer example that comes with ROSLIN.

```mojo
from riscos.desktop import (Desktop, WimpApp, Window, Redraw, Click, Menu,
                            iconbar_icon, report_error, set_colour, WINDOW_DOCUMENT)
from riscos import files, vdu

comptime LINE = 40


struct Viewer(WimpApp):
    var win: Window
    var menu: Menu
    var lines: List[String]

    def __init__(out self, mut desk: Desktop) raises:
        _ = iconbar_icon("file_fff")
        self.win = Window.create("Viewer", 1000, 700, WINDOW_DOCUMENT, 0)
        self.menu = Menu("Viewer", "Info,Quit")
        self.lines = List[String]()

    def redraw(mut self, mut desk: Desktop, r: Redraw) raises:
        set_colour(7)
        for i in range(len(self.lines)):
            vdu.text_at(r.x(16), r.y(-16 - i * LINE), self.lines[i])

    def click(mut self, mut desk: Desktop, c: Click) raises:
        if c.on_iconbar() and c.is_menu():
            desk.open_iconbar_menu(self.menu, c.x)
        elif c.on_iconbar() and len(self.lines) > 0:
            self.win.open()

    def menu_selection(mut self, mut desk: Desktop, menu: Int, item: Int, sub_item: Int) raises:
        if item == 0:
            desk.report("Viewer, written in Mojo.")
        elif item == 1:
            desk.quit()

    def accepts(mut self, file_type: Int) -> Bool:
        return file_type == files.TYPE_TEXT

    def load_file(mut self, mut desk: Desktop, path: String, file_type: Int, window: Int) raises:
        var text = files.load_text(path)
        self.lines = List[String]()
        for line in text.splitlines():
            self.lines.append(String(line))
        self.win.set_extent(1000, max(700, 32 + LINE * len(self.lines)))
        self.win.set_title(path)
        self.win.redraw_all()
        desk.open_window(self.win, at_top=True)


def main():
    try:
        var desk = Desktop("Viewer")
        var app = Viewer(desk)
        desk.run(app)
    except e:
        _ = report_error(String(e), app_name="Viewer")
```

## See also

- [Declaritive](08-declaritive.md)
- [The wimp module](09-the-wimp-module.md), for the Wimp at a lower level
- [riscos.vdu](05-vdu-graphics.md)
- [Tutorial](../guide/05-tutorial.md)
