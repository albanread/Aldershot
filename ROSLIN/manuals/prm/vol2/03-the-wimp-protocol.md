# The Wimp protocol

## Introduction and Overview

This chapter describes how a task and `wimpd` communicate: the socket, the packets on it, the shared memory that each side maps, and every request a task may send. The definitions are in `proto/wimpd_proto.h`, and the functions that move packets and create shared memory are in `proto/wire.h`.

A program does not normally use the protocol itself. libriscos uses it on the program's behalf, and the calls of `riscos_wimp.h` (see the chapter *The Wimp calls*) are the interface to use. The protocol matters to a programmer who writes tools that drive the desktop, who needs to know what a call costs, or who reads `wimpd`'s errors.

There are four channels between a task and `wimpd`:

| Channel | Direction | What it carries |
|---|---|---|
| The socket | both ways | Requests from the task, replies from `wimpd`, and descriptors passed with them |
| The event ring | `wimpd` to the task | The task's queued events, and errors found in requests sent without waiting |
| The mirror | `wimpd` to every task | What `wimpd` shows now: windows, the pointer, the caret, menus, the icon bar, the theme |
| A window's surface | the task to `wimpd` | The pixels of the window's work area, in two buffers |

## Technical details

### The socket

The socket is a Unix stream socket. Its path is the value of `ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) if that is unset or empty. `wimpd` sets `ROSLIN_WIMPD` for the tasks it starts. libriscos opens the socket close-on-exec, so that a child process does not keep its parent's task alive.

A connection becomes a task when it sends `WD_INITIALISE`. A connection that never does may still read and set system variables. libriscos uses one such connection for the variable calls that a program makes before it is a task. A connection that sends nothing within 10 s of connecting is closed.

### Packets

Every packet is a 16-byte header and a payload:

```
struct wd_hdr {
    uint32_t len;                       /* the whole packet, header included */
    uint32_t type;
    uint32_t seq;
    int32_t err;                        /* replies: 0, or an error number (WE_...) */
};
```

| Field | In a request | In a reply |
|---|---|---|
| `len` | 16 plus the payload's length | 16 plus the payload's length |
| `type` | A `WD_` request | The request's type ORed with `WD_REPLY` (&8000) |
| `seq` | The task's own count | The request's `seq` |
| `err` | `WD_NOREPLY` (1) if no reply is wanted, else 0 | 0, or a `WE_` error number |

A packet is at most `WD_MAX_PACKET`, 65536 bytes. Up to 8 descriptors may accompany one packet, as `SCM_RIGHTS`. `wimpd` keeps at most 4 descriptors waiting on one task connection, and closes any that arrive with no request to use them.

The protocol's version is `WD_VERSION`, 8. `WD_INITIALISE` with another version is refused with `WE_BAD_REQUEST`.

### Requests with and without replies

A request is answered by exactly one reply, unless its header has `WD_NOREPLY` in `err`. libriscos sends these requests without waiting: opening, closing and nesting windows, forcing a redraw, setting the extent, the caret and the title, sending messages, finishing a redraw, cancelling a drag, passing a key on, pointer zones, `WD_POLLED`, and closing the menus. It queues them and sends them in a batch before the next request that waits, or when the queue exceeds 32768 bytes.

A request sent without waiting that fails in `wimpd` is reported in the task's ring as a *late error* (`wd_late_error`), which holds the request's `seq` and type, the error, and the first handle named in the payload. libriscos passes each late error to the program's error handler at the next poll (see `wimp_set_error_handler()`).

### Errors

| Number | Name | Text from `wimp_error_message()` |
|---|---|---|
| 0 | `WE_OK` | No error |
| 1 | `WE_BAD_REQUEST` | Bad request to the Wimp |
| 2 | `WE_NO_TASK` | Not a Wimp task |
| 3 | `WE_BAD_HANDLE` | Illegal window handle |
| 4 | `WE_NO_ROOM` | Not enough memory |
| 5 | `WE_NOT_OWNER` | Access to window denied |
| 6 | `WE_BAD_PATH` | Not found |
| 7 | `WE_BAD_PARENT` | Bad parent window |
| 8 | `WE_BAD_TASK` | Illegal task handle |
| 9 | `WE_NO_CONTROL` | wimpd was not started with --control |
| 10 | `WE_NO_GPU` | Unknown Wimp error |
| 11 | `WE_NO_CAPTURE` | Only Capture can take pictures of the screen |
| 12 | `WE_LOCKED` | The screen is locked |
| 13 | `WE_PRIVATE` | A password is being asked for |
| 14 | `WE_CANCELLED` | Cancelled |
| 15 | `WE_NOT_DRAWN` | The screen is not being drawn at the moment |
| 16 | `WE_NO_SOUND` | The machine's sound cannot be recorded |
| 20 | `WE_TRANSFER_RANGE` | Wimp transfer out of range |
| 21 | `WE_AMBIGUOUS` | Unknown Wimp error |

`WE_NO_GPU` means that nothing on this machine can show a program's GPU layer. `WE_AMBIGUOUS` is TaskManager_Shutdown's "Ambiguous flags for shutdown".

### Connecting

```mermaid
sequenceDiagram
    participant T as Task
    participant W as wimpd
    T->>W: WD_INITIALISE
    W-->>T: reply and mirror
    T->>W: WD_OPEN_RING
    W-->>T: reply and ring
    T->>W: WD_POLLED
```

*A task joins the desktop*

`WD_INITIALISE` carries the task's name and its start token (from `$ROSLIN_START_TOKEN`, 0 if none). The reply contains the task handle, the screen's size, the size of the mirror and of a window's surface, the theme in use, and a read-only descriptor for the mirror. The task then asks for its ring with `WD_OPEN_RING`, and maps both.

### The event ring

Each task has one ring, `struct wd_ring`, in shared memory that `wimpd` creates for it. `wimpd` writes records at `head` and the task reads them at `tail`. Both are byte counts that only grow, modulo 2^32. A record is a `uint32_t` length, counting the whole record and a multiple of 4, followed by a `wd_event`. A record may wrap round the end of `data`.

| Field | Writer | Meaning |
|---|---|---|
| `head` | `wimpd` | Bytes written so far |
| `tail` | the task | Bytes read so far |
| `sleeping` | the task | 1 while the task waits on its socket |
| `redraw_seq` | `wimpd` | Changes when a redraw is due |
| `size` | `wimpd` | `WD_RING_SIZE`, 262144 bytes |
| `errors` | `wimpd` | The count of late errors; the last 16 (`WD_RING_ERRORS`) are in `error[n % 16]` |
| `entry_tail` | the task | `tail` when the task last entered its poll, after sending its queued requests |

Every record is 264 bytes, so a ring holds 992 events. When a ring is full, `wimpd` holds further events in the task's overflow queue and moves them into the ring as it empties. An Open_Window_Request that only replaces the last one waiting for the same window takes its place. A task with more than 4096 events waiting is closed.

```mermaid
sequenceDiagram
    participant T as Task
    participant R as Ring
    participant W as wimpd
    T->>R: sleeping = 1
    T->>R: look again
    W->>R: write record
    W->>R: clear sleeping
    W-->>T: WD_KICK
    T->>R: read at tail
```

*How a sleeping task is woken*

A task that has found nothing to read sets `sleeping`, looks at the ring once more, and only then waits on its socket. `wimpd` writes the record first and then exchanges `sleeping` with 0, and sends `WD_KICK` on the socket only if the old value was 1. Each sleep therefore receives one kick, and no wake-up is lost.

A redraw is not written into the ring. `wimpd` changes `redraw_seq`, and the task, having read its queued events, sends `WD_POLL` to fetch the redraw. This keeps the Wimp's order: queued events, then redraws, then null events. Null events are generated in the task by libriscos, so a poll that returns one costs no request.

`entry_tail` paces the keyboard. `wimpd` delivers the next key only when this has passed the last key it delivered, so that a key is sent to wherever the caret is when the task takes it.

### The mirror

The mirror, `struct wd_mirror`, is shared memory that `wimpd` writes and every task maps read-only. It is sealed against writers where Linux allows it.

| Field | Meaning |
|---|---|
| `seq` | The sequence count; odd while `wimpd` writes |
| `version` | `WD_VERSION` |
| `screen_w`, `screen_h` | The screen, in OS units |
| `ptr_x`, `ptr_y`, `buttons` | The pointer and its buttons |
| `focus_window`, `focus_icon` | The caret's window and icon |
| `nwindows`, `win[256]` | The windows, as `wd_mwin` |
| `menu_task`, `menu_levels`, `menu[8]` | The open menus: each level's visible area, node and highlighted item |
| `niconbar`, `iconbar[64]` | The icon bar icons: handle, task and box |
| `theme[64]` | The theme in use |
| `backdrop` | The backdrop's colour and tile |
| `modifiers` | The modifier keys held: `WM_SHIFT` 1, `WM_CTRL` 2, `WM_ALT` 4 |
| `menu_caret_level`, `menu_caret_item`, `menu_caret_index` | The caret in a writable menu item; level -1 if none |
| `menu_ptr_level`, `menu_ptr_item` | The menu item under the pointer, or -1 |
| `ptr_window`, `ptr_part` | The window under the pointer (-2 the icon bar) and its part (-1 the work area, -2 to -12 the furniture) |
| `hourglass`, `hourglass_percent`, `hourglass_busy` | The Hourglass's frame (-1 if hidden), its percentage (-1 if none), and 1 if it shows because a task is not reading its events |
| `ptr_shape`, `ptr_ax`, `ptr_ay` | The pointer's sprite and active point |
| `keys_held[4]` | The keys held, by RISC OS's internal key number: key k is bit `k & 31` of word `k >> 5` |
| `look[480]` | The colours, icon set and desktop font chosen over the theme's |

Two more parts follow the mirror in the same memory, as `struct wd_mirror_all`. A task that uses them first checks that the mirror's size in `wd_init_reply` holds them:

| Part | Meaning |
|---|---|
| `trail` | The pointer's last 512 places (`WD_TRAIL_POINTS`), each with its time and buttons, for a program that draws as the pointer moves |
| `shown` | The size at which the panel is run now, `width << 16 \| height` in its own pixels, or 0 if it is not known |

Each window in the mirror is a `wd_mwin`:

```
struct wd_mwin {
    int32_t handle, task;               /* 0: a free slot */
    struct wd_box vis;
    int32_t scx, scy;
    struct wd_box extent;
    uint32_t flags;                     /* WF_OPEN (bit 16) set while open */
    int32_t stack;                      /* 0 the front window, or -1 closed; a child: its parent's */
    struct wd_box outline;
    int32_t parent;                     /* a nested child's parent, or 0 */
};
```

`wimpd` rewrites the mirror in place, one field after another, with `seq` odd while it does. A reader must copy what it needs between two reads of `seq` that are equal and even. `wimp_mirror_copy()` does this.

### Window surfaces

`WD_CREATE_WINDOW` returns a descriptor for the window's surface, `struct wd_surface`: a header page of `WD_SURF_HEADER` (4096) bytes followed by two buffers, each with room for the screen's pixels at the size given in `wd_init_reply`. The functions `wd_surface_size()` and `wd_surface_buffer()` return the surface's size and the offset of a buffer. Memory is used only where it is drawn, so a small window uses little.

Pixels are 32 bits, premultiplied, top row first, `stride` bytes a row. The byte order is Skia's: B, G, R, A on Linux.

The task draws a redraw into the buffer `wimpd` is not showing and then marks it pending. `wimpd` takes a pending buffer when it composes the window, and that buffer becomes the front one. Neither side waits for the other:

| Field | Writer | Meaning |
|---|---|---|
| `state` | both | Bit 0 is the front buffer; `WD_SURF_PENDING` (2) means the other holds a finished frame. Changed by compare and swap |
| `buf[2]` | the task | Each buffer's width and height in pixels, frame count and stride |
| `shown` | `wimpd` | The frame last composed |
| `damage[2]` | the task | For each buffer, the box of pixels it changed since frame `base` |

If the task starts a redraw while its last frame is still pending, it takes the buffer back and draws into it again, since it was never shown. If `wimpd` took it first, the task draws into the old front buffer, which `wimpd` will not read again. A frame count of 0 has never been drawn, and `wimpd` shows the furniture alone.

### Recorded messages

A message sent with reason 18 is *recorded*: it returns to its sender as reason 19 if no task answers it. `wimpd` holds it as pending in the receiving task. When the task polls again without answering (it sends `WD_POLLED` naming the message), or leaves it unread for 3 s, `wimpd` passes it to the next task of a broadcast, or returns it to the sender. A reply is a message whose `your_ref` is the original's `my_ref`, and it clears the pending entry.

A `my_ref` of 0 is given a new reference by `wimpd`, below 1 << 20. A non-zero `my_ref` made by a task must have the low 12 bits of the task's handle in bits 20 and up; libriscos makes references this way.

### Memory data transfer

Tasks are separate processes, so Message_RAMFetch names its buffer by a number that the receiving task chooses. When `wimpd` passes a RAMFetch to one task, it grants that task, and no other, the right to write that many bytes to the buffer. The sender of the data writes them into `wimpd` with `WD_TRANSFER_BLOCK`, and the buffer's owner takes them with `WD_TRANSFER_TAKE` when the RAMTransmit arrives. libriscos does both (see `wimp_ram_fetch()` and `wimp_ram_transmit()`).

| Limit | Value |
|---|---|
| One buffer | 16 MB |
| Buffers one task may have granted at once | 16 |
| Bytes waiting in one task's buffers | 16 MB |
| Bytes waiting in all | 64 MB |
| A grant neither written nor taken | dropped after 60 s |

### Control requests

Requests 100 and up drive the desktop for tests and tools. They need no `WD_INITIALISE`, and `wimpd` refuses all of them with `WE_NO_CONTROL` unless it was started with `--control`. The exception is `WD_CTL_LAYERS` on the presenter's socket.

## The requests

### `WD_INITIALISE` (1)

**Request**

`struct wd_init { uint32_t version; uint32_t start_token; char name[64]; };`

**Reply**

`struct wd_init_reply`: the task's handle, the screen's width and height in OS units, the mirror's size, the theme in use, and the surface size in OS units. A descriptor for the mirror, read-only, comes with it.

**Use**

Makes the connection a task. Refused with `WE_BAD_REQUEST` if the version is not `WD_VERSION` or the connection is already a task. `wimpd` broadcasts Message_TaskInitialise to the other tasks.

**Related requests**

`WD_OPEN_RING`, `WD_CLOSEDOWN`

### `WD_CLOSEDOWN` (2)

**Request**

No payload.

**Reply**

Empty.

**Use**

Ends the task. `wimpd` replies and then removes it, with its windows, menus and icon bar icons, and broadcasts Message_TaskCloseDown.

**Related requests**

`WD_INITIALISE`

### `WD_CREATE_WINDOW` (3)

**Request**

`struct wd_window`: the window's block as Wimp_CreateWindow's, without the icons.

**Reply**

`struct wd_handle`: the window's handle. A descriptor for the window's surface comes with it.

**Use**

Creates a window, which is closed. Handles count up from &100. Refused with `WE_NO_ROOM` past 256 windows in all or 128 for the task, or if the surface cannot be created.

**Related requests**

`WD_OPEN_WINDOW`, `WD_DELETE_WINDOW`

### `WD_DELETE_WINDOW` (4)

**Request**

`struct wd_handle`.

**Reply**

Empty.

**Use**

Deletes one of the task's windows. Its children become top-level windows, its autoscroll ends, and if it is a dialogue box in the open menu tree the tree is cut back to its level.

**Related requests**

`WD_CREATE_WINDOW`

### `WD_OPEN_WINDOW` (5)

**Request**

`struct wd_open { int32_t handle; struct wd_box vis; int32_t scx, scy, behind; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Opens a window, or moves it, at the given place in the stack. A child window opened this way keeps its parent and links. See the chapter *wimpd* for the rules.

**Related requests**

`WD_OPEN_NESTED`, `WD_CLOSE_WINDOW`

### `WD_CLOSE_WINDOW` (6)

**Request**

`struct wd_handle`.

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Removes the window from the stack, moves the focus from it and ends any drag of it.

**Related requests**

`WD_OPEN_WINDOW`

### `WD_POLL` (7)

**Request**

`struct wd_poll { uint32_t mask; int32_t idle_ms; };` libriscos sends no payload.

**Reply**

A `wd_event` of reason `WR_REDRAW` followed by its rectangles (`wd_box[nrects]`, screen OS units), or reason `WR_NONE`.

**Use**

Fetches the task's next redraw, which is for its first shown window with an invalid area, front first, each window followed by its children. More than 2048 rectangles are replaced by their bounding box. The task sends it only when the ring's `redraw_seq` has changed.

**Related requests**

`WD_REDRAW_DONE`, `WD_FORCE_REDRAW`

### `WD_REDRAW_DONE` (8)

**Request**

`struct wd_handle`.

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Reports that the window's surface is up to date, so the pending buffer may be shown.

**Related requests**

`WD_POLL`

### `WD_FORCE_REDRAW` (9)

**Request**

`struct wd_force { int32_t handle; struct wd_box box; };` The box is in work area coordinates. A handle of -1 means the whole screen.

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Marks part of a window as needing a redraw, or every open window with -1.

**Related requests**

`WD_POLL`

### `WD_SET_EXTENT` (10)

**Request**

`struct wd_extent { int32_t handle; struct wd_box extent; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Sets the window's extent, rounded down to even OS units, and opens the window again in its place if it is open.

**Related requests**

`WD_OPEN_WINDOW`

### `WD_SEND_MESSAGE` (11)

**Request**

`struct wd_send { int32_t reason; int32_t dest; int32_t is_window; struct wd_message msg; };` The reason is 17, 18 or 19. `dest` is a task, a window handle (with `is_window` set), or 0 for every task.

**Reply**

`struct wd_send_reply { int32_t my_ref; };` libriscos sends it without waiting.

**Use**

Sends a message (Wimp_SendMessage). A size outside 20 to 256 becomes 256, and the sender is set to the sending task. A menu handle reaches the menu's owner. A task that never existed produces `WE_BAD_TASK`, and a window with no owner produces `WE_BAD_HANDLE`. A plain message to a task that has ended is lost, and a recorded one returns immediately. A RAMFetch to one task creates a grant.

**Related requests**

`WD_POLLED`, `WD_TRANSFER_BLOCK`

### `WD_SET_CARET` (12)

**Request**

`struct wd_caret { int32_t handle, icon, x, y, height, index; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Moves the caret, and with it the input focus. The window may be any task's, or -1.

### `WD_START_TASK` (13)

**Request**

Text: the command, NUL, then the `Obey$Dir` the child is to have, if any, NUL.

**Reply**

`struct wd_handle`: the child's task handle, or 0. The reply is sent at the child's first poll, or when the start fails or times out.

**Use**

Runs a command as a new process (Wimp_StartTask). A task may have 16 starts unanswered, and a seventeenth is answered with 0 immediately. `wimpd` started with `--unlock` refuses it.

### `WD_SET_TITLE` (14)

**Request**

`struct wd_title { int32_t handle; char title[256]; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Sets a window's title. The next frame shows it.

### `WD_OPEN_RING` (15)

**Request**

No payload.

**Reply**

Empty, with a descriptor for the task's event ring. `WE_NO_ROOM` if the memory cannot be created.

**Use**

Gives the task its ring, once, after `WD_INITIALISE`.

**Related requests**

`WD_INITIALISE`

### `WD_POLLED` (16)

**Request**

`struct wd_polled { int32_t ref, first; };` `ref` is the recorded message the task was given at its last poll (0 if none), and `first` is set on its first poll.

**Reply**

None.

**Use**

Tells `wimpd` that the task has polled again. A recorded message it names and has not answered is passed to the next task or returns to its sender. The first one answers the parent's Wimp_StartTask.

### `WD_CREATE_MENU` (17)

**Request**

`struct wd_menu_tree { int32_t x, y, nnodes, nitems, gen; };` then `nnodes` of `struct wd_menu_node` and `nitems` of `struct wd_menu_item`. Node 0 is the root. With no nodes, the request closes the task's menus.

**Reply**

Empty.

**Use**

Opens a menu tree with its top left at (x, y). A tree of more than 64 nodes or 1024 items is refused with `WE_BAD_REQUEST`, and so is one in which a node's items lie outside the tree's items, or an item's submenu is not one of the tree's nodes. The open menus stay as they are when a tree is refused. `gen` is the task's count of its trees.

**Related requests**

`WD_CREATE_SUB_MENU`, `WD_MENU_ADD`, `WD_MENU_WINDOW`

### `WD_CREATE_SUB_MENU` (18)

**Request**

`struct wd_sub_menu { int32_t node, x, y, window; };`

**Reply**

Empty.

**Use**

Opens a node of the tree, or a window as a dialogue box (node -1), as the submenu after the level that sent Message_MenuWarning.

### `WD_ICONBAR_CREATE` (19)

**Request**

`struct wd_iconbar_icon { int32_t side; char sprite[32]; char text[64]; };` Side -2 is the left, and any other value is the right.

**Reply**

`struct wd_handle`: the icon's handle.

**Use**

Creates an icon bar icon. There may be 64 in all and 16 from one process.

**Related requests**

`WD_ICONBAR_SET`, `WD_ICONBAR_DELETE`, `WD_ICONBAR_ANIMATE`

### `WD_ICONBAR_DELETE` (20)

**Request**

`struct wd_handle`.

**Reply**

Empty, or `WE_BAD_HANDLE` if the icon is not the task's.

**Use**

Removes one of the task's icon bar icons.

### `WD_OPEN_NESTED` (21)

**Request**

`struct wd_open_nested { struct wd_open open; int32_t parent; uint32_t links; uint32_t flags; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Opens a child window in its parent, with the links of Wimp_OpenWindow's R4. If links bit 0 is set, `flags` become the window's flags, except the status bits 16 to 21. A bad parent is refused with `WE_BAD_PARENT`, and another task's window with `WE_NOT_OWNER`.

### `WD_ICONSPRITES` (22)

**Request**

Text: a sprite file's path.

**Reply**

Empty.

**Use**

Loads a sprite file's sprites into the Wimp's pool (*IconSprites). The file is read once, at most 8 MB, without following a link. The pool holds up to 2048 files and 64 MB.

### `WD_SET_THEME` (23)

**Request**

Text: `THEME` or `THEME+CONTROLS`.

**Reply**

Empty, or `WE_BAD_PATH` if the name is not a leaf of 1 to 63 characters.

**Use**

Changes the desktop's theme (*WimpTheme). Nothing changes if the new look does not load.

### `WD_SET_BACKDROP` (24)

**Request**

`struct wd_backdrop_set { struct wd_backdrop b; int32_t layout; };` The layout is `WB_TILE`, `WB_CENTRE` or `WB_SCALE`.

**Reply**

Empty.

**Use**

Sets the backdrop's colour (&BBGGRR00) and its tile, a sprite file of at most 64 MB, or none.

### `WD_DRAG_BOX` (25)

**Request**

`struct wd_drag_box { int32_t type; struct wd_box box, parent; };`

**Reply**

Empty; sent with `WD_NOREPLY` to cancel.

**Use**

Starts a drag (Wimp_DragBox) of type 5, 6 or 7. Type 0 cancels the task's drag.

### `WD_SET_VAR` (26)

**Request**

Text: the name, NUL, the value, NUL. No value unsets the variable.

**Reply**

Empty, or `WE_NO_ROOM` for a name over 255 characters or past 1 MB in all.

**Use**

Sets a system variable. Needs no `WD_INITIALISE`.

**Related requests**

`WD_READ_VAR`, `WD_ENUM_VARS`

### `WD_READ_VAR` (27)

**Request**

Text: a name.

**Reply**

Text: the value, or `WE_BAD_PATH` if it is unset.

**Use**

Reads a system variable. Needs no `WD_INITIALISE`.

### `WD_PROCESS_KEY` (28)

**Request**

`struct wd_process_key { int32_t code, chain; struct wd_caret caret; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Wimp_ProcessKey. With `chain` 0 the key is sent to the caret as if typed. Otherwise the hot key pass continues from `chain`, or with -1 the Wimp's default action is taken.

### `WD_DRAG_SPRITE` (40)

**Request**

`struct wd_drag_sprite { uint32_t flags; struct wd_box box, bbox; char name[32]; uint32_t area_len; };` then `area_len` bytes of a sprite file, or none for a sprite of the pool.

**Reply**

Empty; `WE_BAD_HANDLE` if there is no such sprite, `WE_NO_ROOM` if it is larger than the screen.

**Use**

DragASprite_Start. The flags are the `DS_` values of `wimpd_proto.h`.

### `WD_TRANSFER_BLOCK` (41)

**Request**

`struct wd_transfer { int32_t task, buffer, offset, total; };` then the bytes. `task` is the buffer's owner.

**Reply**

Empty; `WE_TRANSFER_RANGE` without a grant to this task or if the bytes extend past the buffer; `WE_NO_ROOM` past the limits on bytes held.

**Use**

Wimp_TransferBlock: writes bytes into a buffer named by a RAMFetch this task was sent. libriscos splits large transfers into pieces of 65536 - 1024 bytes.

### `WD_TRANSFER_TAKE` (42)

**Request**

`struct wd_transfer`: the buffer and the offset to read from.

**Reply**

`struct wd_transfer` with `total` the bytes written, then the bytes from `offset`, at most 65536 - 1024 at a time.

**Use**

The buffer's owner takes what was written to it. Reading to the end ends the grant.

### `WD_ENUM_TASKS` (44)

**Request**

No payload.

**Reply**

An array of `struct wd_task_info { int32_t task, pid; char name[64]; int32_t state; };`, oldest first. `state` has `WD_TASK_NOT_READING` (1) if the task has left events unread for half a second.

**Use**

Lists the live tasks, as many as fit in one packet. TaskManager_EnumerateTasks uses it.

### `WD_MENU_WINDOW` (45)

**Request**

`struct wd_sub_menu` with node -1.

**Reply**

Empty.

**Use**

Opens a window as a menu (Wimp_CreateMenu of a window handle). It closes as a menu does.

### `WD_SHUTDOWN` (46)

**Request**

`struct wd_shutdown { uint32_t flags; };` TaskManager_Shutdown's flags.

**Reply**

Empty; `WE_NOT_OWNER` from a task not named "Task Manager".

**Use**

Reports that the desktop has shut down. `wimpd` ends with the exit status selected by the flags.

### `WD_HOURGLASS` (47)

**Request**

`struct wd_hourglass { int32_t op, value; };` op is `WH_ON`, `WH_OFF`, `WH_SMASH`, `WH_START` or `WH_PERCENT`.

**Reply**

Empty.

**Use**

The Hourglass module's calls, for this task's own count.

### `WD_ICONBAR_ANIMATE` (48)

**Request**

`struct wd_iconbar_animate { int32_t icon, nframes, ms; char frame[WD_ANIM_FRAMES][32]; };`

**Reply**

Empty.

**Use**

Plays 1 to 16 frames on an icon bar icon over 1 to 5000 ms. Icon 0 is the task's first icon.

### `WD_KICK` (50)

**Request**

Sent by `wimpd` to a task, with `seq` 0 and no payload.

**Reply**

None.

**Use**

Wakes a sleeping task to look at its ring. A task never sends it.

### `WD_SYNC` (51)

**Request**

No payload.

**Reply**

Empty, once every earlier request of the task has been handled.

**Use**

A barrier. `wimp_sync()` uses it, and libriscos sends it before reading the mirror after its own changes.

### `WD_SET_POINTER` (52)

**Request**

`struct wd_pointer_shape { char sprite[16]; int32_t ax, ay; };` A sprite of "" restores the Wimp's shape.

**Reply**

Empty.

**Use**

Sets the pointer's shape to a sprite of the pool, at most 64 by 64 pixels, with its active point.

### `WD_POINTER_ZONES` (53)

**Request**

`struct wd_pointer_zones { int32_t handle, n; };` then `n` of `struct wd_pointer_zone { struct wd_box box; char sprite[16]; int32_t ax, ay; };`

**Reply**

None; sent with `WD_NOREPLY`.

**Use**

Tells `wimpd` where the icons of one of the task's windows with a `P` validation command lie, up to 64, so that it changes the pointer over them without asking the task.

### `WD_GPU_LAYER` (54)

**Request**

`struct wd_gpu_layer`, with `nbufs` DMA-BUF descriptors.

**Reply**

Empty, with a descriptor for the layer's block (`WL_GPU_BLOCK`, 4096 bytes). `WE_NO_GPU` if there is no presenter and the display hardware has no layers of its own for it.

**Use**

Gives one of the task's windows a layer the program draws with the GPU, over part of its work area. `nbufs` 0 removes it. The buffers have 32 bits a pixel. Where the display hardware shows the layers itself, on a Raspberry Pi, a film's picture may also be given as `WG_YU12`: the rows of Y, then Cb and Cr at half the size, top row first.

### `WD_GPU_WAKE` (55)

**Request**

`struct wd_handle`: a window with a GPU layer.

**Reply**

Empty, with the write end of the layer's wake pipe.

### `WD_AUTOSCROLL` (56)

**Request**

`struct wd_autoscroll { uint32_t flags; int32_t handle; int32_t pz[4]; int32_t pause, rout; };`

**Reply**

`struct wd_autoscroll`, with the state now in `flags`, and for a read the block as it was set.

**Use**

Wimp_AutoScroll. Bits 0 and 1 need the task's own window.

### `WD_MODE` (57)

**Request**

`struct wd_mode_request { int32_t op; struct wd_mode mode; };` op `WM_READ`, `WM_SET`, `WM_DEPTH` or `WM_NIGHT`. For `WM_DEPTH`, `mode.flags` is a `WDEPTH_` value (`proto/wimpd_depth.h`) and the rest of `mode` is not read. For `WM_NIGHT` it is the night light's strength, 0 to 100, or `WM_NIGHT_ASK` (&FFFFFFFF) to change nothing.

**Reply**

`struct wd_modes`: the list of modes, the current one, the panel's size and the colour depth in use. For `WM_NIGHT`, `struct wd_handle`: the strength in use.

**Use**

Reads the screen's modes, chooses one, or chooses the colour depth the desktop is shown in. Only the task named "Display Manager" may choose either, unless `wimpd` has `--control`, and other tasks receive `WE_NOT_OWNER`. A depth takes effect at the next frame. The mode is unchanged and no Message_ModeChange is sent. The night light is treated in the same way, and any task may ask for its strength.

### `WD_ICONBAR_SET` (58)

**Request**

`struct wd_iconbar_set { int32_t icon; char sprite[32]; char text[64]; };`

**Reply**

Empty.

**Use**

Changes an icon bar icon's text, and its sprite unless the name is "". A new sprite stops an animation.

### `WD_ICONSPRITE_FILES` (59)

**Request**

No payload, or text: the name of the file to list after.

**Reply**

Text: the files *IconSprites put in the pool, each NUL-ended, as many as fit in a packet.

**Use**

Lets a task load the same sprites into its own look.

### `WD_MOVE_POINTER` (60)

**Request**

`struct wd_ctl_pointer { int32_t x, y, buttons; };` The buttons are not used.

**Reply**

Empty.

**Use**

Moves the pointer (OS_Word 21, 3 and 5). Refused while the screen is locked.

### `WD_SET_LOOK` (61)

**Request**

Text: the lines of the colours, icon set and desktop font that override the theme's.

**Reply**

Empty.

**Use**

Every task loads its look again. A failure keeps the old lines.

### `WD_MENU_ADD` (62)

**Request**

`struct wd_menu_tree`, nodes and items, as `WD_CREATE_MENU`. `x` is the index the first new node must have, and `gen` the tree's.

**Reply**

Empty.

**Use**

Adds nodes to the task's open tree at a Message_MenuWarning, for the Toolbox's submenus. The tree may reach 128 nodes and 2048 items.

### `WD_AREA_SPRITES` (63)

**Request**

`struct wd_area_sprites { int32_t slot; uint32_t len; };` with a descriptor for anonymous shared memory holding `len` bytes of a sprite file.

**Reply**

Empty.

**Use**

Places one of the task's sprite areas in the Wimp's pool, for the pointer shapes it names. Slots are 0 to 7, and using a slot again replaces its contents. An area may be 12 bytes to 16 MB. All are removed when the task ends.

### `WD_ENUM_VARS` (64)

**Request**

Text: a pattern (`*` any run, `#` any one character, "" all), NUL, then the name to start after ("" from the first), NUL.

**Reply**

Text: name, NUL, value, NUL, repeated, in name order, as many as fit in a packet.

**Use**

Lists system variables (*Show).

### `WD_SET_BLANK` (65)

**Request**

`struct wd_handle`: the blanker's delay in minutes, 0 for never.

**Reply**

Empty.

**Use**

*Configure ScreenBlanker. The delay is counted from now.

### `WD_KEYBOARD` (67)

**Request**

`struct wd_keyboard_request { int32_t op, a, b; char text[512]; };`: an operation, `WKB_READ`, `WKB_TAKE`, `WKB_SELECT`, `WKB_SET` or `WKB_TYPE`.

**Reply**

`struct wd_keyboard`: the layout in use, Caps Lock and Num Lock, a pending accent, a count of changes, and the choices.

**Use**

`wimp_keyboard()` and `wimp_take_characters()`. Any task may read the state and declare that it takes `WK_CHAR` codes. `WKB_SELECT`, `WKB_SET` and `WKB_TYPE` are for !Keyboard, !Unlock and !Install, and any other task receives `WE_NOT_OWNER`.

### `WD_CTL_POINTER` (100)

**Request**

`struct wd_ctl_pointer`: x, y and the buttons (4 SELECT, 2 MENU, 1 ADJUST).

**Use**

Moves the pointer and sets the buttons, as input would.

### `WD_CTL_KEY` (101)

**Request**

`struct wd_ctl_key { int32_t code; };`

**Use**

Types a key.

### `WD_CTL_SHOT` (102)

**Request**

Text: a PNG file's path.

**Reply**

Empty, once the picture is written.

**Use**

`wimpd` composes the whole screen and writes it.

### `WD_CTL_THEME` (103)

**Request**

Text: a theme's name.

**Use**

Changes the theme.

### `WD_CTL_STATS` (104)

**Reply**

Text: one line of counters.

### `WD_CTL_QUIT` (105)

**Use**

`wimpd` ends, with status 0.

### `WD_CTL_MODIFIERS` (106)

**Request**

`struct wd_ctl_key`: the modifiers held (`WM_SHIFT`, `WM_CTRL`, `WM_ALT`).

### `WD_CTL_LAYERS` (107)

**Request**

`struct wd_handle`: `WL_FD_TABLE`, `WL_FD_COMPOSED`, `WL_FD_WAKE`, or a window's handle.

**Reply**

A descriptor: the layer table, the composed pixels, the wake pipe, or the window's surface (`proto/wimpd_layers.h`).

**Use**

The presenter's request. It is obeyed on the presenter's socket without `--control`.

### `WD_CTL_SCROLL` (108)

**Request**

`struct wd_ctl_pointer`: x and y are the change of the scroll offsets, as a wheel or two fingers give.

### `WD_CTL_HOLD` (109)

**Request**

`struct wd_ctl_key`: an internal key number (INKEY(-n) is n - 1), plus `WK_DOWN` (&100) while it is held.

**Use**

Holds a key down or releases it.

### `WD_CTL_MENU` (110)

**Reply**

Text: the open menus, a line for each level and each item.

### `WD_CTL_TITLES` (111)

**Reply**

Text: the open windows, a line each: `window H task T title ...`.

### `WD_CTL_WINDOWS` (112)

**Reply**

Text: the open windows, front first, a line each: `window H task T box X0 Y0 X1 Y1 scroll SX SY flags F parent P caret C name N title ...`, where N is the task's name with each space replaced by `_`.

### `WD_CTL_WINDOW` (113)

**Request**

`struct wd_ctl_window { int32_t handle, op; };` op 1 to the front, 2 close, 3 read its frames.

**Reply**

For op 3, text: how many frames of the window have been shown, and the times, in microseconds, at which the last of them was shown and a redraw was last asked for and fetched. Otherwise empty.

**Use**

Ops 1 and 2 ask the window's owner to bring it to the front or close it, as its title bar's icons would.

### `WD_CTL_LOCK` (114)

**Request**

`struct wd_ctl_key`: code 1 to lock the screen now, 0 only to ask.

**Reply**

Text: the lock's state.

**Use**

Locks the screen, as `ros lock` does. Volume 4, *The hardware key*, describes the lock.

### Other requests

These requests serve particular programs of ROSLIN's own. Their blocks are in `proto/wimpd_proto.h`.

| Request | Number | What it does |
|---|---|---|
| `WD_SET_MOVING` | 66 | Chooses what moves over the backdrop, a `WMOV_` value: none, snow, leaves, petals, seeds or fireflies |
| `WD_STATS` | 68 | Returns the figures of the desktop and of each task, at most a second old. `taskmanager_read_stats()` sends it. `WE_LOCKED` while the screen is locked |
| `WD_CAPTURE_START` | 78 | Starts the program given by `--capture`, or has the one running open its window |
| `WD_PRIVATE` | 79 | Makes one of the task's windows private. While it is on the screen no picture can be taken |
| `WD_CAP_PICK` | 80 | Lets the user choose a window or an area. `WE_CANCELLED` if the user gives up |
| `WD_CAP_STILL` | 81 | Takes a picture |
| `WD_CAP_RECORD` | 82 | Starts a recording |
| `WD_CAP_CONTROL` | 83 | Stops, pauses or resumes the recording |
| `WD_CAP_EVENT` | 84 | Sent by `wimpd` to the recorder: a key was pressed, or the recording has paused, resumed or ended |
| `WD_CAP_SOUND` | 85 | Gives the recorder the sound the machine plays. `WE_NO_SOUND` if it cannot |
| `WD_TRACK` | 86 | Wakes the task whenever the pointer moves or a button changes, as well as for its events |
| `WD_LENS` | 87 | Enlarges a part of the screen, in a window of the task's or in a glass at the pointer. One task at a time, or `WE_NO_ROOM` |
| `WD_LENS_PICK` | 88 | Lets the user drag out an area for the task that has the lens. `MSG_CLOSEUP` carries the answer |
| `WD_CTL_ICONBAR` | 115 | A control request. Text: the icon bar's icons, left to right, a line each: `icon H task T box X0 Y0 X1 Y1 name N` |
| `WD_CTL_RAWKEY` | 116 | A control request. Presses, repeats or releases a key by Linux's key code, which the layout turns into a character |

`WD_CAP_PICK` to `WD_CAP_SOUND` are obeyed only on the socket that `wimpd` gave the recorder it started, and any other connection receives `WE_NO_CAPTURE`.

## Application notes

### What a call costs

| Call | Cost |
|---|---|
| A poll that gives an event from the ring, or a null event | No request and no system call, apart from a check for the loss of `wimpd` at most every 100 ms |
| A poll that gives a redraw | One round trip (`WD_POLL`) |
| A request sent without waiting | No wait, because it is sent in the next batch |
| A call that reads state, such as `wimp_get_window_state()` | A read of the mirror, preceded by a `WD_SYNC` only if the task has changed something since |
| A message to another task | `wimpd` sends the receiver `WD_KICK` only if it is asleep |

### Writing a tool that drives the desktop

A test or tool connects to the socket, sends control requests and never sends `WD_INITIALISE`. `wimpd` must be started with `--control`. libriscos's control connection (`riscos_ctl.h`) wraps these requests.
