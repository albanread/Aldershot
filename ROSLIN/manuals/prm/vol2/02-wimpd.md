# wimpd

## Introduction and Overview

`wimpd` is ROSLIN's window server. It is a single Linux process that performs the role of the RISC OS Wimp. It keeps the window stack and the tree of nested windows, the pointer, the caret and the input focus, the open menus, the icon bar, drags, the keyboard buffer, the messages in transit and the system variables. It draws every window's furniture and composes the screen on a second thread.

Tasks reach `wimpd` over a Unix stream socket and through shared memory. `wimpd` never waits for a task. Its sockets do not block, replies that do not fit are queued, and events that do not fit in a task's ring are held in an overflow queue. A task that stops reading does not affect the others, and a task that exceeds a limit has its connection closed.

roslin-init starts `wimpd`, restarts it when it fails and acts on its exit status. A program does not communicate with `wimpd` directly. It uses libriscos (see the chapter *The Wimp calls*), whose requests are described in the chapter *The Wimp protocol*.

```mermaid
flowchart TD
    T[Tasks]
    W[wimpd Wimp thread]
    S[(Window surfaces)]
    C[Compose thread]
    D[Display back end]
    P[Presenter]
    T -->|requests| W
    T -->|redraws| S
    W -->|scene| C
    S --> C
    C -->|frame| D
    D -.-> P
```

*How a window reaches the screen*

## Technical details

### Windows and the stack

A window is created with `WD_CREATE_WINDOW`. `wimpd` allocates it the next handle, counting up from &100, and a surface, which is shared memory in which the task draws the work area. A window does not appear on the screen until it is opened.

There may be 256 windows in all and 128 belonging to one task. A request that would exceed either limit is refused with `WE_NO_ROOM`.

When a window is opened, `wimpd` clamps its visible area to its extent and to the screen, rounds it to even OS units and keeps it at least its minimum size, with its top left fixed. It keeps the window on the screen if it is newly opened, has just been toggled to full size or has window flag bit 13 set, unless flag bit 6 allows it to move off the screen. The scroll offsets are made even and clamped to the extent. The window then takes its place in the stack according to its *behind* value:

| Behind | Place in the stack |
|---|---|
| -1 | The front |
| -2 | The back |
| -3 | Where it is, or the front if it was not open |
| The window's own handle | Where it is |
| Another window's handle | Just behind that window, or the front if that window is not open |

A *backdrop window* (flag bit 11) is always kept behind every other window. An open with a height of zero within 3 s of a shade request rolls the window up to its title bar, and an open with a height unrolls it.

### Nested windows

A window can be opened inside another, as a *child* of a *parent*, with `wimp_open_window_nested()` (Wimp_OpenWindow with "TASK" in R2). The child is clipped to its parent's visible area and moves with it. Each edge of the child is linked to the parent by two bits of the link flags, at bits `16 + 2e` for the edges x0, y0, x1 and y1:

| Value | The edge follows |
|---|---|
| 0 | The parent's work area, so it scrolls with it |
| 1 | The parent's left or bottom edge |
| 2 | The parent's right or top edge |

A parent of 0 or -1 makes the window a top-level window again. A parent that is missing, is the window itself, would create a loop or would make the nesting deeper than 32 is refused with `WE_BAD_PARENT`, and nothing changes. A child with flag bit 23 may lie over its parent's furniture, and is clipped to the parent's outline.

### Furniture

`wimpd` draws each window's furniture, with the look of the current theme. A press on a part of the furniture is handled in `wimpd` without involving the task, except where the action belongs to the task:

| Part | Number | Action |
|---|---|---|
| Work area | -1 | A click, sent to the task (see *Buttons*) |
| Back icon | -2 | SELECT sends the window to the back, ADJUST to the front |
| Close icon | -3 | `WR_CLOSE`, with the buttons that clicked it |
| Title bar | -4 | SELECT brings the window to the front, and either button starts a move. A double press shades or unshades it where shading is on |
| Toggle-size icon | -5 | Toggles the full size. ADJUST keeps the window's place in the stack |
| Scroll arrows | -6, -8, -10, -12 | Scroll by a line |
| Scroll wells and thumbs | -7, -11 | The thumb starts a drag, and the well scrolls by a page |
| Adjust-size icon | -9 | SELECT brings the window to the front, and either button starts a resize |
| Frame | -13 | Starts a move, when the theme allows it |

The numbers are those that `wimp_get_pointer_info()` returns as the icon over the furniture. A held arrow or well repeats after 320 ms and then every 80 ms, except in a window with flag bit 9 and not bit 8. ADJUST scrolls in the opposite direction. If the window has flag bit 8 or bit 9 set, the scroll is sent to the task as `WR_SCROLL`. Otherwise `wimpd` sends Open_Window_Request with the window scrolled by 32 OS units for a line, or by the visible size for a page.

While a move, a resize or a thumb drag is in progress, `wimpd` sends the task Open_Window_Request as the pointer moves. The task opens the window as requested, as on RISC OS.

### Buttons

The buttons are 4 for SELECT, 2 for MENU and 1 for ADJUST. A press on a work area is reported to the task as one of these codes in the `buttons` field of `WR_MOUSE_CLICK`:

| Action | Code |
|---|---|
| First SELECT or ADJUST click | `button << 8` |
| A second click within 1 s and 32 OS units, in the same window with the same button | `button` |
| Held and moved more than 16 OS units, or held for 0.8 s | `button << 4`, at the position of the press |
| The buttons are released | the buttons ORed with `WD_CLICK_RELEASE` (&10000) |
| Still held, 320 ms after the press and every 80 ms after that | the buttons ORed with `WD_CLICK_REPEAT` (&20000) |
| MENU | 2 |

The last two codes are specific to ROSLIN. libriscos, in the task, converts these codes into the click events required by the button type of the icon under the pointer (see the chapter *The Wimp calls*), so the task sees what the Wimp would send it. A press on the icon bar is sent to the icon's owner as `WR_MOUSE_CLICK` with window -2 and the icon's handle.

`wimpd` sends Pointer_Leaving and Pointer_Entering when the work area under the pointer changes, except during a window drag or an autoscroll.

### The wheel

The wheel is ignored while menus are open or a drag is in progress. Otherwise `wimpd` looks outwards from the window under the pointer for one that asks for extended scroll requests (bit 1 of its eighth colour byte) and sends it `WR_SCROLL`. Failing that, it finds the first window outwards with a scroll bar and an extent larger than its view. A window with flag bit 8 or 9 receives one `WR_SCROLL` for each 32 OS units, and any other receives Open_Window_Request with new scroll offsets. Outwards means the parent window, or for a pane (flag bit 5) the same task's next window in the stack. One notch of a wheel is 96 OS units, and a touchpad's two-finger scroll is reported in the same units.

### The caret and the input focus

The window that holds the caret has the input focus. `WD_SET_CARET` may name -1 or any window of any task, as on RISC OS. When the focus moves to another window, the task that had it receives `WR_LOSE_CARET` and the task that gains it receives `WR_GAIN_CARET`, each with the caret's block.

If the caret's icon is -1, `wimpd` draws the Wimp's own caret, inverted and clipped to the work area. Bit 25 of the caret's flags makes it invisible, and the low 16 bits give its height. A caret in an icon is drawn by the task, because the icons are the task's.

### Keys

```mermaid
flowchart TD
    K[Key typed]
    Q[Keyboard buffer]
    W{Last key taken}
    F{Caret window}
    FK[WR_KEY to owner]
    H[Hot key pass]
    D[Default action]
    K --> Q --> W
    W -->|yes| F
    F -->|yes| FK
    F -->|no| H
    FK -.->|passed on| H
    H --> D
```

*What happens to a key*

Every key is placed in the keyboard buffer, which holds 4096 keys, and further keys are discarded. `wimpd` delivers one key at a time. It delivers the next only when the task that took the last one has read it from its ring and polled again, or after 1 s. This preserves the RISC OS rule that a key is sent to wherever the caret is when the key is taken, whatever the task did with the previous one.

Ctrl-Alt-Escape does not enter the buffer. `wimpd` sends Message &53D41 to the task named "Task Manager", which opens its task display, and the key is sent to no other task.

`wimpd` keeps these other keys too:

| Key | What `wimpd` does |
|---|---|
| Ctrl-Alt-A | Sends `MSG_LAUNCH` to !Launch, which opens its window of applications, or to the Filer to start it |
| Ctrl-Alt-C, Ctrl-Alt-R, Ctrl-Alt-P | With `--capture`, start !Capture if necessary and tell it to take a picture, to record, and to pause |
| Ctrl-Alt-L | Locks the screen, if a hardware key is enrolled. Otherwise it is an ordinary key |
| Ctrl-Alt-Z | Opens or closes !CloseUp, the magnifier. While it is open, Ctrl-Alt-F holds its picture and Ctrl-Alt with the wheel enlarges it |
| Ctrl-Shift-V | If no task uses the key, opens !Clipboard's history |

A key is delivered as `WR_KEY` to the owner of the window with the focus, with the caret's block and the start of the *hot key chain*. A task that does not use a key passes it on with `wimp_process_key()`. The key is then offered to each window that wants hot keys (flag bit 12, `WD_WF_HOTKEYS`), front to back, each window's children before its siblings. Each owner receives it as `WR_KEY` with `hot` set. When no window remains, `wimpd` takes the default action:

| Key | Code | Default action |
|---|---|---|
| Shift-F12 | &1DC | Brings the icon bar to the front, or sends it back |
| Print, F1 to F9 | &180 to &189 | Types `Key$0` to `Key$9` into the writable icon or menu item with the caret |
| F10 to F12 | &1CA to &1CC | Types `Key$10` to `Key$12` in the same way |

A key typed when no window has the caret goes straight to the hot key pass.

### Menus

A menu tree is sent whole with `WD_CREATE_MENU`. It may have 64 nodes and 1024 items, or 128 nodes and 2048 items with submenus added later by `WD_MENU_ADD`. Opening a menu closes another task's open menus first, and that task receives Message_MenusDeleted.

As the pointer moves over the menus, the highlight follows it and deeper levels close. On the arrow of an item with a submenu, `wimpd` sends Message_MenuWarning if the item asks for it (item flag 8). Otherwise it opens the submenu, or the owner's window as a dialogue box. SELECT on an item sends `WR_MENU` and closes the tree. ADJUST or MENU sends `WR_MENU` with `kept` set and leaves the tree open. A click outside the menus or Escape closes them and sends Message_MenusDeleted, and the click is consumed.

A writable menu item is edited inside `wimpd`, which sends the owner ROSLIN's `WR_MENU_TEXT` event when the text changes. libriscos handles the event and writes the text into the task's buffer, so a task never sees it. Return chooses the item.

Each open menu level has a window handle, `WD_MENU_HANDLE` (&7E000000) plus its level, and each item is an icon of it. There are at most 8 levels. `wimp_get_pointer_info()` returns these handles, and a message sent to one is delivered to the menu's owner.

### The icon bar

An icon bar icon is created with `WD_ICONBAR_CREATE`. There may be 64 in all and 16 from one process, and handles count up from 1. Icons on the left lie in the order in which they were created. Icons on the right lie in three groups, from the left: ordinary icons, the Display Manager's, then the Task Manager's, each group in the reverse order of creation, so the Task Manager's icon is at the right end. Priorities are not used.

The icon bar is drawn behind every window. For the pointer it lies in front of backdrop windows. After Shift-F12 it is drawn in front of every window. `wimpd` draws the icons itself from sprites in its pool, so a task cannot draw in an icon bar icon. `WD_ICONBAR_ANIMATE` plays a run of 1 to 16 sprites on an icon over 1 to 5000 ms, drawn by `wimpd`'s compose thread whatever the task does meanwhile.

### The pointer

`wimpd` chooses the pointer's shape in this order:

1. During an autoscroll that asks for them, one of the autoscroll pointers.
2. A shape a task set with `WD_SET_POINTER`, until the pointer leaves the window it was over when it was set, or the task ends. The shape must be a sprite of the pool, at most 64 by 64 pixels.
3. Over a work area, the shape of a *pointer zone*: an icon whose validation string has the `P` command, which libriscos reports to `wimpd` with `WD_POINTER_ZONES`.
4. `ptr_double` for 0.5 s after a first click, within 32 OS units of it.
5. `ptr_default`.

A task does not need to restore the pointer, and a task that dies leaves no shape behind.

### Drags

`WD_DRAG_BOX` starts a drag of type 5 (a box that moves with the pointer), 6 (a rubber box anchored at one corner) or 7 (a point, with nothing drawn), kept inside a parent box. Any other type, or 0, cancels the task's drag. Starting a drag ends any other task's drag, and that task receives its `WR_USER_DRAG`. When the buttons are released, the task receives `WR_USER_DRAG` with the box's final position. If no button is held when the drag starts, it ends immediately.

`WD_DRAG_SPRITE` (DragASprite_Start) drags a copy of a sprite, from the pool or from a sprite area the task sends with it. Without `DS_SOLID` every other pixel is omitted, as RISC OS dithers it. `DS_SHADOW` adds a shadow. A sprite that is not found is refused with `WE_BAD_HANDLE`, and libriscos drags a box instead.

### Wimp_AutoScroll

`WD_AUTOSCROLL` starts, stops or reads an autoscroll of one of the task's own windows. `wimpd` checks the pointer every 10 ms or less. While it is in a pause zone, `wimpd` waits for the pause (-1 means 50 cs) and then scrolls every 8 cs, either by sending `WR_SCROLL` (flags bit 2) or by sending Open_Window_Request with the scroll offsets moved. During an autoscroll the pointer counts as over no window. It ends when its owner turns it off, when the window is deleted or when the owner ends. Bit 3 (an icon's autoscroll) is not supported, and the state is returned unchanged.

### The Hourglass

Each task has its own Hourglass count, which `WH_ON` and `WH_OFF` raise and lower. `wimpd` shows the Hourglass once any task has had it on for its start delay (330 ms unless `WH_START` gave another), or when the task that owns the window under the pointer has left its events unread for half a second. It is drawn over the pointer, with the percentage below it if one was set.

### The screen blanker and the lock

The screen is blanked after the blanker's delay with no input (0 means never, and the maximum is 600 minutes). Motion restores it. A press, key or wheel turn that restores it is discarded. While a window is being redrawn ten or more times a second, 10,000 pixels or more each time, or a GPU layer is advancing, the idle time is not counted. roslin-init blanks and restores the screen with the signals SIGUSR1 and SIGUSR2.

Where a hardware key is enrolled, `wimpd` can lock the screen. It then composes only the backdrop and a box that accepts a PIN, publishes no task's surface and passes no input to any task. Volume 4, *The hardware key*, describes the lock.

### Themes, the look and the backdrop

The theme provides the furniture, the Wimp's sprites and the desktop font. `WD_SET_THEME` changes it for the whole desktop. `wimpd` loads the new look first and changes nothing if it fails. Otherwise it replays the `*IconSprites` files into the new pool, broadcasts Message_WimpThemeChanged (&53D00) and redraws every window. `WD_SET_LOOK` applies the colours, icon set and desktop font chosen in !Appearance in place of the theme's. Each task loads the look itself, from the mirror, so that it draws its icons as `wimpd` draws the furniture.

The backdrop is a colour and, optionally, a sprite file whose first sprite is tiled, centred or scaled over it.

### Screen modes

`WD_MODE` lists the screen's modes and chooses one. Only the task named "Display Manager" may choose, unless `wimpd` was started with `--control`. When the mode changes, `wimpd` closes the menus, broadcasts Message_ModeChange with the new size, keeps on the screen each top-level window that may not move off it, and sends every top-level open window's owner Open_Window_Request.

In ROSLIN's own QEMU on a Mac, the screen is the Mac's window. When the user changes the window's size and the desktop is in the panel's own mode, `wimpd` changes the mode to match.

A window's surface is created for the largest mode, so it never has to be recreated when the screen grows.

### Composing the screen

The Wimp thread builds a *scene* from its state: the icon bar, each window from the back with its children, the menus, the caret, the drag and the pointer. It passes the scene to the compose thread and never changes it afterwards. The compose thread makes a frame at most every 16 ms. It takes each window's front buffer from its surface, works out what has changed and paints only that: the backdrop, the windows from the back, the drag and the pointer. More than 64 changed rectangles are replaced by their bounding box.

The display back end is chosen with `--display`:

| Back end | Use |
|---|---|
| `drm` or `drm:DEVICE` | Draws on a display card directly, with Linux DRM |
| `layers`, `layers:evdev` | Publishes a list of layers to the presenter, which shows them with the GPU. `layers:evdev` also reads input devices |
| `mem` | Composes into memory only, for timing |
| none | Composes only pictures asked for by tests |

With a presenter, a program may also give a window its own GPU layer (`wimp_gpu_layer()`). On a Raspberry Pi, where wimpd draws on the display card itself, the display hardware's own layers show these.

### Messages wimpd sends

`wimpd` sends these messages itself. Message_TaskInitialise and Message_TaskCloseDown have the task that starts or ends as their sender; the others have sender 0.

| Message | Number | When |
|---|---|---|
| Message_MenuWarning | &400C0 | The pointer reaches the arrow of an item whose submenu asks for a warning |
| Message_ModeChange | &400C1 | After a mode change; the data is the screen's width and height in OS units |
| Message_TaskInitialise | &400C2 | A task has initialised |
| Message_TaskCloseDown | &400C3 | A task has ended |
| Message_MenusDeleted | &400C9 | The menus closed without a choice; the data is one word, 0 |
| Message_WimpThemeChanged | &53D00 | The theme changed; the data is the theme's name |
| `MSG_TASKMANAGER_OPEN` | &53D41 | Ctrl-Alt-Escape was pressed; sent to the Task Manager only |
| `MSG_KEYBOARD_CHANGED` | &53D42 | The keyboard's layout or its choices changed; no data |
| `MSG_NIGHT_LIGHT` | &53D46 | The strength of the night light changed; the data is one word, the strength, 0 for off |
| `MSG_LAUNCH` | &53D60 | Ctrl-Alt-A was pressed; sent to !Launch, or to the Filer if it is not running |
| `MSG_CLOSEUP` | &53D61 | An event for !CloseUp, the magnifier, or for the Filer to start it; the data is five words, of which the first is a `WLM_` code |
| `MSG_CLIPBOARD_SHOW` | &53D73 | Ctrl-Shift-V was pressed and no task used it; sent to !Clipboard only |

### System variables

`wimpd` keeps the system variables, so every task sees the same ones. The exception is `Obey$Dir`, of which each process that obeys a file has its own. Names are compared without regard to case. A name may be 255 characters, and names and values together 1 MB. At startup `wimpd` sets:

| Variable | Value |
|---|---|
| `Wimp$SolidDrags` | `1` |
| `Boot$OSVersion` | `530` |
| `Font$Path` | The fonts directory, with a trailing `/` |
| `Choices$Write` | `$ROSLIN_HOME/Choices`, else `$HOME/.roslin/Choices`, else `/tmp/.roslin/Choices` |
| `Choices$Path` | `<Choices$Write>.` |

### Limits

| What | Limit |
|---|---|
| Connections | 256, of which 4 are kept for the presenter; 16 from one process |
| A first request after connecting | within 10 s |
| Windows | 256 in all, 128 for each task |
| Icon bar icons | 64 in all, 16 for each process |
| Events held for a task whose ring is full | 4096, then the task is closed |
| Replies a task has not read | 1 MB, then the task is closed |
| Recorded messages a task holds unanswered | 1024 |
| A recorded message left unread | 3 s, then it is passed to the next task |
| Wimp_StartTasks of one task not yet answered | 16 |
| RAMFetch buffers | 16 for each task, 16 MB each, 64 MB held in all |
| Rectangles in one redraw | 2048; more become their bounding box |
| Keys in the keyboard buffer | 4096 |

A task that exceeds a limit on what it holds is refused with `WE_NO_ROOM`. One that exceeds a limit on what it leaves unread, or sends a packet of impossible length, is closed. Closing a task deletes its windows, closes its menus, ends its drag, removes its icon bar icons and pointer shape, and passes on each recorded message it held.

### Starting a task

`WD_START_TASK` runs a command. `wimpd` splits it into words (a word in double quotes may contain spaces) and runs it with `posix_spawnp`, in its own environment with `ROSLIN_WIMPD`, a new `ROSLIN_START_TOKEN` and the parent's `Obey$Dir`, if it has one. The parent receives one of these answers:

| Case | Answer |
|---|---|
| The child's first poll | The child's task handle |
| The command could not be run | 0 |
| The child is not a task after 8 s, or waits to read its input | 0 |
| The child has not polled 30 s after Wimp_Initialise | The child's task handle |
| The child's process ends first | The child's handle if that task lives on in another process, else 0 |

### Exit status

`wimpd` ends with a status that tells roslin-init what to do next.

| Status | Name | Cause |
|---|---|---|
| 0 | `WD_EXIT_QUIT` | A control request asked it to end |
| 1 | | It could not start: the theme, the display, a socket or shared memory |
| 2 | | A bad option |
| 10 | `WD_EXIT_SHUTDOWN` | The desktop shut down: show the restart box |
| 11 | `WD_EXIT_EXIT` | Shutdown with flags bit 0: start the desktop again |
| 12 | `WD_EXIT_RESTART` | Shutdown with flags bit 5: restart the machine |
| 13 | `WD_EXIT_POWEROFF` | Shutdown with flags bit 6: power off |

Only the task named "Task Manager" may shut the desktop down.

### The command line

```
wimpd [--theme NAME] [--res DIR] [--size WxH] [--panel WxH]
      [--display drm[:DEVICE]|mem|layers|layers:evdev] [--choices FILE]
      [--control] [--presenter SOCKET] [--blank MINUTES]
      [--blank-state FILE] [--lock-state FILE] [--unlock] [--check-frames]
      [--capture PROGRAM]
```

| Option | Meaning |
|---|---|
| `--theme NAME` | The theme to load; `Classic` by default |
| `--res DIR` | The resource directory, holding `Themes`, `Wimp` and `Fonts`; `$ROSLIN_RES` by default |
| `--size WxH` | The desktop's size in pixels; 1280x800 by default |
| `--panel WxH` | The size of the presenter's panel in pixels, from which the list of modes is made |
| `--display SPEC` | The display back end |
| `--choices FILE` | The choices file of !Appearance |
| `--control` | Obey control requests (for tests and tools) |
| `--presenter SOCKET` | Make the socket on which a presenter reads the layer list |
| `--blank MINUTES` | The blanker's delay, unless the choices file gives one |
| `--blank-state FILE` | The file in which wimpd says whether the screen is blanked |
| `--lock-state FILE` | The file in which wimpd says whether the screen is locked |
| `--unlock` | Be the start-up prompt of a protected Home, with one task |
| `--check-frames` | A self-check: compare each frame with the whole scene composed afresh |
| `--capture PROGRAM` | The program that may take pictures of the screen |

See also: the chapter *The Wimp protocol* for the requests; Volume 4 for the lock screen and power.
