# K02 The Wimp protocol, the mirror and event rings

The Wimp protocol is the wire between wimpd, the window server, and every Wimp task, together with the memory that the two sides share. It defines the packets that travel on a Unix stream socket, the transport code that sends and receives them, and the layouts of four shared structures: the mirror, each task's event ring, each window's surface and the layer list that wimpd publishes for a presenter. Both sides compile the same headers, so this component has no process of its own.

## 1. Purpose

This specification describes the contract between [wimpd](K01-wimpd.md) and the [Wimp client in libriscos](K03-libriscos-wimp.md). It states what each packet carries, what each shared structure holds, which side writes each field, and the rules that let the two sides share memory without either one waiting for the other.

A reader who implements either side of the wire, or who changes one of the shared layouts, needs this document. A reader who wants to know how wimpd uses a request (what a window open does to the stack, for example) should read [the wimpd specification](K01-wimpd.md) instead.

## 2. Scope and context

The component consists of these files:

| File | What it holds |
|---|---|
| `proto/wimpd_proto.h` | The packet header, the request types, the error and reason codes, every payload structure, and the layouts of the mirror, the event ring and a surface |
| `proto/wire.h` | The transport interface, in the C++ namespace `wire` |
| `proto/wire.cpp` | The transport, for Linux and macOS |
| `proto/wimpd_layers.h` | The layer list that wimpd's compose thread publishes for a presenter, a GPU layer's block, and the memory of pictures and recordings |
| `proto/wimpd_lens.h` | The magnifier's sums and flags (`WLENS_`), which wimpd and the presenter share |
| `proto/wimpd_depth.h`, `proto/wimpd_night.h` | The colour depth (`WDEPTH_`) and the night light (`WNIGHT_`), which are filters on the way to the panel |

`proto/wire.cpp` is part of `lib.a`, which wimpd and every task link. Every program depends on `proto/*.h` in the `Makefile`, so a change to a layout rebuilds both sides.

The component's users are:

- wimpd, which implements the server end in `wimpd/wimpd.cpp`, `wimpd/compose.cpp` and `wimpd/display_layers.cpp`;
- libriscos, which implements the client end in `libriscos/wimp.cpp` and the control client in `libriscos/ctl.cpp`;
- the presenter, `presenter/roslin-present.c`, which reads the layer list;
- roslin-init, which names the socket and acts on wimpd's exit status.

```mermaid
flowchart LR
    T["Task: libriscos"]
    C["Control client: riscos::ctl"]
    W["wimpd"]
    P["Presenter"]
    I["roslin-init"]
    M["Mirror"]
    R["Event ring"]
    S["Surface"]
    L["Layer list"]
    T -- "requests, socket" --> W
    W -- "replies and kicks" --> T
    C -- "control requests" --> W
    W -- writes --> M
    T -- "reads" --> M
    W -- writes --> R
    T -- reads --> R
    T -- draws --> S
    W -- shows --> S
    W -- publishes --> L
    P -- "WD_CTL_LAYERS" --> W
    P -- reads --> L
    I -- "sets ROSLIN_WIMPD, reads exit status" --> W
```

The [high-level design](../01-high-level-design.md#8-the-shared-state) lists these structures among the system's shared state. This document gives their exact layouts and guards.

## 3. Responsibilities

The component:

- frames every packet with a 16-byte header and caps a packet at 65536 bytes;
- names every request a task or a control client can send, and the one packet wimpd sends unasked;
- defines the error numbers, the Wimp_Poll reason codes and ROSLIN's additions to them;
- defines the payload of every request and reply;
- defines the layouts of the mirror, the event ring, a surface, the layer list and a GPU layer's block, and the concurrency rule for each;
- carries packets on a Unix stream socket, with descriptors passed beside them;
- gives the client a blocking send and receive, and gives the server a send and a receive that never wait;
- makes unnamed shared memory, seals its size on Linux, and gives out a read-only descriptor for the mirror;
- names the server's socket, connects to it, and pins a thread to the desktop CPU when one is configured;
- defines the message numbers that wimpd itself sends or that are ROSLIN's own, the window handles of open menus, and wimpd's exit statuses.

## 4. Requirements

Each requirement traces to a [high-level requirement](../01-high-level-design.md#3-design-requirements) where one applies.

| Id | Requirement | Traces to |
|---|---|---|
| K02-R01 | Every packet shall begin with a `wd_hdr` whose `len` counts the whole packet, header included, and a receiver shall treat a `len` below 16 or above 65536 bytes as impossible. | — |
| K02-R02 | wimpd shall answer each request with exactly one reply that carries the request's `seq` and the request's type ORed with `WD_REPLY`, unless the request has `WD_NOREPLY` set in its `err` or is a well-formed `WD_POLLED`. | — |
| K02-R03 | A request sent with `WD_NOREPLY` that fails shall produce no packet, and shall be recorded as a late error in the task's ring when the task has a ring. | — |
| K02-R04 | `WD_KICK` shall be the only packet that wimpd sends without a request, and wimpd shall send it only when it exchanges the ring's `sleeping` word from a non-zero value to 0. | HLD-R05 |
| K02-R05 | wimpd shall deliver every event other than a redraw to a task only through that task's event ring. | HLD-R06 |
| K02-R06 | wimpd shall use its own copies of a ring's head and size, and shall treat a tail that makes the used space exceed the size as a full ring. | HLD-R03, HLD-R05 |
| K02-R07 | wimpd shall change the mirror only between two increments of its `seq`, so that `seq` is odd while the mirror is being written. | HLD-R03 |
| K02-R08 | A task shall receive the mirror only through a read-only descriptor where the platform can make one. | HLD-R02 |
| K02-R09 | On Linux, wimpd shall seal the mirror with `F_SEAL_FUTURE_WRITE` where the kernel supports it, and shall print a warning where it cannot. | HLD-R02 |
| K02-R10 | On Linux, every shared-memory object that `wire::shm_make()` makes shall have its size sealed against shrinking and growing, and `shm_make()` shall fail if the seal cannot be added. | HLD-R04 |
| K02-R11 | Every shared-memory object shall be unnamed and close-on-exec. | HLD-R02 |
| K02-R12 | wimpd shall make a pending buffer the front buffer, and the task shall take a pending buffer back, only by compare-and-swap on the surface's `state` word, and neither side shall wait for the other. | HLD-R03, HLD-R05 |
| K02-R13 | wimpd shall validate a surface buffer's header fields each time it reads the buffer. | HLD-R04 |
| K02-R14 | wimpd shall read and write task sockets only without blocking, and shall queue whatever part of a reply does not fit. | HLD-R05 |
| K02-R15 | wimpd shall close a connection that sends a packet of impossible length, leaves more than 1 MB (1048576 bytes) of replies unread, needs a ninth queued descriptor, or has more than 4096 events in overflow. | HLD-R07 |
| K02-R16 | wimpd shall close a connection that sends no request within 10 s of connecting. | HLD-R07 |
| K02-R17 | wimpd shall hold at most 4 received descriptors for a task connection at once, shall receive them close-on-exec, and shall close any that no request claims. | HLD-R02 |
| K02-R18 | wimpd shall accept a shared-memory descriptor for a sprite area only if `wire::shm_is()` reports it as memory. | HLD-R05 |
| K02-R19 | wimpd shall refuse `WD_INITIALISE` with `WE_BAD_REQUEST` when its version differs from `WD_VERSION` or the connection is already a task. | — |
| K02-R20 | wimpd shall refuse every request other than `WD_INITIALISE`, `WD_READ_VAR`, `WD_SET_VAR`, `WD_ENUM_VARS`, `WD_ICONSPRITES`, `WD_ENUM_TASKS`, `WD_STATS`, `WD_CAPTURE_START`, `WD_KEYBOARD`, `WD_MODE` and the control requests with `WE_NO_TASK` until the connection has initialised. | HLD-R13 |
| K02-R21 | wimpd shall refuse every control request with `WE_NO_CONTROL` unless it was started with `--control`, except `WD_CTL_LAYERS` on the presenter socket. | HLD-R12 |
| K02-R22 | The presenter socket shall have mode 0600, shall accept only peers whose user id is wimpd's effective user id or root's, and shall answer only `WD_CTL_LAYERS`. | HLD-R12 |
| K02-R23 | wimpd shall refuse a non-zero `my_ref` whose bits 20 and up differ from the low 12 bits of the sending task's id. | HLD-R04 |
| K02-R24 | wimpd shall give the next typed key only after the previous key's task has entered Wimp_Poll with its ring's `entry_tail` past that key, or 1 s has passed. | HLD-R06, HLD-R09 |
| K02-R25 | A redraw shall be signalled by an increment of the ring's `redraw_seq`, and its rectangles shall be fetched with `WD_POLL`. | HLD-R09 |
| K02-R26 | While a presenter is attached, wimpd shall not publish a new layer list until the presenter has acknowledged the last one, and shall give the presenter up after 250 ms without an acknowledgement. | HLD-R10, HLD-R11 |
| K02-R27 | When the socket to wimpd closes, libriscos shall end the task with exit status 71, unless the program has set a handler for the loss of the desktop. | HLD-R16 |
| K02-R28 | Every send on a task socket shall return an error rather than raise `SIGPIPE` when the peer has gone. | HLD-R04 |
| K02-R29 | A task that claims the clipboard through libriscos shall broadcast Message_ClipboardOffer (&53D70) after its Message_ClaimEntity, listing every format it offers, best first, and whether the data is secret. | `docs/CLIPBOARD.md` CB-R2, CB-R7 |
| K02-R30 | !Clipboard shall keep a copy of what a holder offers, except a secret offer, and when the holder's Message_TaskCloseDown comes shall claim the clipboard with that copy, offering it with the flag `RO_CLIP_RESTORED`; it shall answer Message_ClipboardQuery (&53D71) with Message_ClipboardReply (&53D72) to the sender, its your_ref the query's my_ref; Clear all shall forget every item, the pinned ones and their files too, only after the user confirms. wimpd shall send Message_ClipboardShow (&53D73) to !Clipboard for Ctrl-Shift-V that no task took. Covered by `clipboardtest`. | `docs/CLIPBOARD.md` CB-R5, CB-R6, CB-R7 |
| K02-R31 | An item dragged from !Clipboard's history to a window shall be offered there with Message_Dragging, then with Message_DataSave to a task that does not claim it, and files with Message_DataLoad; what no task takes shall be put on the clipboard. The drag shall not otherwise change the clipboard. Covered by `clipboardtest`. | `docs/CLIPBOARD.md` 5.1, 6 |

## 5. Interfaces provided

### 5.1 The task socket

The task socket is an `AF_UNIX` `SOCK_STREAM` socket. Its path is the value of `ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) when that variable is unset or empty (`wire::socket_path()`). roslin-init sets `ROSLIN_WIMPD=/run/roslin/wimp/sock`. wimpd unlinks the path before it binds and again when it exits, and listens with a backlog of 64.

Each connection is either one task or one control connection. A task is a connection that has sent `WD_INITIALISE`. A control connection sends only control requests and is never a task (see the [glossary](../glossary.md)).

### 5.2 The presenter socket

wimpd opens a second socket when it is started with `--presenter PATH`. roslin-init passes `/run/roslin/wimp/present.sock`. wimpd creates the socket under umask 0177, sets its mode to 0600 and listens with a backlog of 4. It refuses a peer whose user id is neither its own effective user id nor root's. It answers only `WD_CTL_LAYERS`, and it closes every descriptor a presenter sends. Four of wimpd's 256 connections are kept for this socket.

### 5.3 The packet header

```c
struct wd_hdr {
    uint32_t len;   /* the whole packet, header included */
    uint32_t type;
    uint32_t seq;
    int32_t  err;
};
```

| Field | In a request | In a reply |
|---|---|---|
| `len` | 16 plus the payload's length | 16 plus the payload's length |
| `type` | A `WD_` request type | The request's type ORed with `WD_REPLY` (`0x8000`) |
| `seq` | The sender's own counter | The request's `seq` |
| `err` | `WD_NOREPLY` (1) if no reply is wanted, else 0 | 0, or a `WE_` error number |

A packet is at most `WD_MAX_PACKET`, 65536 bytes. The wire version is `WD_VERSION`, 8. It travels in `WD_INITIALISE` and in the mirror's `version` field.

### 5.4 Task requests

The table lists every request that a task sends. "fd" means a descriptor passed with the packet by `SCM_RIGHTS`. A dash means no payload.

| Type | Name | Payload | Reply |
|---|---|---|---|
| 1 | `WD_INITIALISE` | `wd_init` | `wd_init_reply`, fd: the mirror (read-only) |
| 2 | `WD_CLOSEDOWN` | — | — |
| 3 | `WD_CREATE_WINDOW` | `wd_window` | `wd_handle`, fd: the surface |
| 4 | `WD_DELETE_WINDOW` | `wd_handle` | — |
| 5 | `WD_OPEN_WINDOW` | `wd_open` | — |
| 6 | `WD_CLOSE_WINDOW` | `wd_handle` | — |
| 7 | `WD_POLL` | none is sent | `wd_event` and `wd_box[nrects]`, or reason `WR_NONE` |
| 8 | `WD_REDRAW_DONE` | `wd_handle` | — |
| 9 | `WD_FORCE_REDRAW` | `wd_force`; handle -1 is the screen | — |
| 10 | `WD_SET_EXTENT` | `wd_extent` | — |
| 11 | `WD_SEND_MESSAGE` | `wd_send` | `wd_send_reply` (the `my_ref`) |
| 12 | `WD_SET_CARET` | `wd_caret` | — |
| 13 | `WD_START_TASK` | text: the command, then the `Obey$Dir` the child has, if any | `wd_handle`: the child, or 0; sent at the child's first poll |
| 14 | `WD_SET_TITLE` | `wd_title` | — |
| 15 | `WD_OPEN_RING` | — | fd: the event ring |
| 16 | `WD_POLLED` | `wd_polled` | none, even without `WD_NOREPLY` |
| 17 | `WD_CREATE_MENU` | `wd_menu_tree`, nodes, items (at most 64 nodes and 1024 items); no nodes closes the menus | — |
| 18 | `WD_CREATE_SUB_MENU` | `wd_sub_menu` | — |
| 19 | `WD_ICONBAR_CREATE` | `wd_iconbar_icon` | `wd_handle`: the icon |
| 20 | `WD_ICONBAR_DELETE` | `wd_handle` | — |
| 21 | `WD_OPEN_NESTED` | `wd_open_nested` | — |
| 22 | `WD_ICONSPRITES` | text: a sprite file's path | — |
| 23 | `WD_SET_THEME` | text: `THEME` or `THEME+CONTROLS` | — |
| 24 | `WD_SET_BACKDROP` | `wd_backdrop_set` | — |
| 25 | `WD_DRAG_BOX` | `wd_drag_box`; type 0 cancels | — |
| 26 | `WD_SET_VAR` | text: name, NUL, value, NUL; no value unsets | — |
| 27 | `WD_READ_VAR` | text: a name | text: the value, or `WE_BAD_PATH` |
| 28 | `WD_PROCESS_KEY` | `wd_process_key` | — |
| 40 | `WD_DRAG_SPRITE` | `wd_drag_sprite`, then a sprite file's bytes | — |
| 41 | `WD_TRANSFER_BLOCK` | `wd_transfer`, then the bytes | — |
| 42 | `WD_TRANSFER_TAKE` | `wd_transfer` | `wd_transfer`, then the bytes |
| 44 | `WD_ENUM_TASKS` | — | `wd_task_info[]`, oldest first |
| 45 | `WD_MENU_WINDOW` | `wd_sub_menu` with node -1 | — |
| 46 | `WD_SHUTDOWN` | `wd_shutdown` | — |
| 47 | `WD_HOURGLASS` | `wd_hourglass` | — |
| 48 | `WD_ICONBAR_ANIMATE` | `wd_iconbar_animate` | — |
| 50 | `WD_KICK` | wimpd to a task only; no payload | — |
| 51 | `WD_SYNC` | — | — (sent when every earlier request is handled) |
| 52 | `WD_SET_POINTER` | `wd_pointer_shape` | — |
| 53 | `WD_POINTER_ZONES` | `wd_pointer_zones`, then `wd_pointer_zone[]` | — |
| 54 | `WD_GPU_LAYER` | `wd_gpu_layer`, fd: `nbufs` DMA-BUFs | fd: the layer's block |
| 55 | `WD_GPU_WAKE` | `wd_handle` | fd: the write end of the layer's wake pipe |
| 56 | `WD_AUTOSCROLL` | `wd_autoscroll` | `wd_autoscroll` |
| 57 | `WD_MODE` | `wd_mode_request` | `wd_modes`; for the night light, `wd_handle`: its strength |
| 58 | `WD_ICONBAR_SET` | `wd_iconbar_set` | — |
| 59 | `WD_ICONSPRITE_FILES` | — or text: the last path received | text: paths, each NUL-ended, at most a packet of them |
| 60 | `WD_MOVE_POINTER` | `wd_ctl_pointer`; buttons unused | — |
| 61 | `WD_SET_LOOK` | text: lines of the user's look | — |
| 62 | `WD_MENU_ADD` | `wd_menu_tree`, nodes, items | — |
| 63 | `WD_AREA_SPRITES` | `wd_area_sprites`, fd: shared memory | — |
| 64 | `WD_ENUM_VARS` | text: pattern, NUL, name to start after, NUL | text: name, NUL, value, NUL, repeated |
| 65 | `WD_SET_BLANK` | `wd_handle`: the delay in minutes, 0 for never | — |
| 66 | `WD_SET_MOVING` | `wd_handle`: what moves over the backdrop (`WMOV_`), 0 for nothing | — |
| 67 | `WD_KEYBOARD` | `wd_keyboard_request`: an operation (`WKB_`), two numbers, a text | `wd_keyboard`: the layout, the locks, a waiting accent, the choices |
| 68 | `WD_STATS` | — | `wd_stats`, then a `wd_task_stats` for each task; `WE_LOCKED` while the screen is locked |
| 78 | `WD_CAPTURE_START` | — | — |
| 79 | `WD_PRIVATE` | `wd_private`: the window, and 1 or 0 | — |
| 80 | `WD_CAP_PICK` | `wd_handle`: 1 a window, 2 an area | `wd_cap_picked`, when the user has chosen |
| 81 | `WD_CAP_STILL` | `wd_cap_still` | `wd_cap_picture`, fd: the pixels |
| 82 | `WD_CAP_RECORD` | `wd_cap_record` | `wd_cap_stream`, fd: the frames' memory (`struct wl_stream`) |
| 83 | `WD_CAP_CONTROL` | `wd_handle`: `WCC_STOP`, `WCC_PAUSE` or `WCC_GO` | — |
| 84 | `WD_CAP_EVENT` | wimpd to the recorder: `wd_cap_event` | none |
| 85 | `WD_CAP_SOUND` | — | fd: what the machine plays (`struct smon`, `proto/soundmon.h`), until the recording ends |
| 86 | `WD_TRACK` | `wd_handle`: 1 to be woken when the pointer moves or a button changes, 0 to stop | — |
| 87 | `WD_LENS` | `wd_lens`: the window (0 to end it), the way (`WLENS_`), the enlargement in hundredths (100 to 3200), the flags, the glass's size, the place | `wd_lens`, as it was made |
| 88 | `WD_LENS_PICK` | — | — (the user drags out an area, and `MSG_CLOSEUP` has it) |

Requests 80 to 85 are the recorder's socket's alone ([wimpd](K01-wimpd.md#8193-pictures-of-the-screen)). On any other connection the reply is `WE_NO_CAPTURE`.

A dash in the reply column means an empty reply when one is wanted. Most of these requests are sent with `WD_NOREPLY` (see [the request without a reply](#83-a-request-without-a-reply)).

### 5.5 Control requests

Control requests drive the desktop for tests and tools. They need no `WD_INITIALISE`. wimpd refuses all of them with `WE_NO_CONTROL` unless it was started with `--control`. The one exception is `WD_CTL_LAYERS` on the presenter socket.

| Type | Name | Payload | Reply |
|---|---|---|---|
| 100 | `WD_CTL_POINTER` | `wd_ctl_pointer`: x, y, buttons (4 SELECT, 2 MENU, 1 ADJUST) | — |
| 101 | `WD_CTL_KEY` | `wd_ctl_key` | — |
| 102 | `WD_CTL_SHOT` | text: a PNG path | — (sent once the picture is written) |
| 103 | `WD_CTL_THEME` | text: a theme name | — |
| 104 | `WD_CTL_STATS` | — | text: one line of counters |
| 105 | `WD_CTL_QUIT` | — | — (wimpd ends) |
| 106 | `WD_CTL_MODIFIERS` | `wd_ctl_key`: the modifiers held | — |
| 107 | `WD_CTL_LAYERS` | `wd_handle`: a selector | fd (see [the layer list](#78-the-layer-list)) |
| 108 | `WD_CTL_SCROLL` | `wd_ctl_pointer`: the change of scroll offsets | — |
| 109 | `WD_CTL_HOLD` | `wd_ctl_key`: an internal key number, plus `WK_DOWN` (`0x100`) while held | — |
| 110 | `WD_CTL_MENU` | — | text: the open menus |
| 111 | `WD_CTL_TITLES` | — | text: the open windows' titles |
| 112 | `WD_CTL_WINDOWS` | — | text: a line per open window, front first |
| 113 | `WD_CTL_WINDOW` | `wd_ctl_window`: op 1 to the front, 2 close, 3 its frames | op 3: text `frames N at US forced US fetched US` |
| 114 | `WD_CTL_LOCK` | `wd_ctl_key`: 1 locks the screen, 0 only asks; fd: a test's stand-in for the lock helper | text: the lock's state |
| 115 | `WD_CTL_ICONBAR` | — | text: a line per icon bar icon, left to right |
| 116 | `WD_CTL_RAWKEY` | `wd_ctl_rawkey`: Linux's key code, and 1 pressed, 0 let go or 2 repeated | — |

Each line of `WD_CTL_WINDOWS` has the form `window H task T box X0 Y0 X1 Y1 scroll SX SY flags F parent P caret C name N title ...`. `N` is the task's name with each space made `_`. Each line of `WD_CTL_ICONBAR` has the form `icon H task T box X0 Y0 X1 Y1 name N`.

While the screen is locked, `WD_CTL_MENU`, `WD_CTL_TITLES`, `WD_CTL_WINDOWS`, `WD_CTL_ICONBAR`, `WD_CTL_WINDOW` and `WD_CTL_THEME` get `WE_NO_CONTROL`.

### 5.6 Error numbers

| Value | Name | Meaning |
|---|---|---|
| 0 | `WE_OK` | Success |
| 1 | `WE_BAD_REQUEST` | Unknown type, short payload, bad value or bad version |
| 2 | `WE_NO_TASK` | The connection is not a task, or wimpd has gone |
| 3 | `WE_BAD_HANDLE` | No such window, icon or selector |
| 4 | `WE_NO_ROOM` | A limit was reached, or shared memory could not be made |
| 5 | `WE_NOT_OWNER` | The handle belongs to another task, or the task's name does not permit the call |
| 6 | `WE_BAD_PATH` | A bad theme, file path or variable name |
| 7 | `WE_BAD_PARENT` | A bad parent window for a nested open |
| 8 | `WE_BAD_TASK` | A task handle that was never a task's |
| 9 | `WE_NO_CONTROL` | A control request that wimpd does not obey |
| 10 | `WE_NO_GPU` | A GPU layer with nothing to show it ([descriptors from a task](#810-descriptors-from-a-task)) |
| 11 | `WE_NO_CAPTURE` | A picture of the screen, asked for by a program that is not the recorder, or with no recorder to start |
| 12 | `WE_LOCKED` | The screen is locked |
| 13 | `WE_PRIVATE` | A private window is open; the reply has its task's name |
| 14 | `WE_CANCELLED` | The user gave up choosing |
| 15 | `WE_NOT_DRAWN` | The presenter did not draw the picture |
| 16 | `WE_NO_SOUND` | soundd cannot be asked for what it plays: it is root, or older, or not there |
| 20 | `WE_TRANSFER_RANGE` | A transfer outside its grant |
| 21 | `WE_AMBIGUOUS` | Ambiguous shutdown flags |

wimpd never sends `WE_AMBIGUOUS`. libriscos returns it from `taskmanager_shutdown()` when more than one of the exit, restart and power-off flags is set, before any request is sent.

libriscos gives a text for each number in `wimp_error_message()`. It has no text for `WE_NO_GPU` or `WE_AMBIGUOUS`, which appear as "Unknown Wimp error".

### 5.7 Reason codes

The reason codes are Wimp_Poll's, as RISC OS defines them:

| Value | Name | Value | Name |
|---|---|---|---|
| 0 | `WR_NULL` | 10 | `WR_SCROLL` |
| 1 | `WR_REDRAW` | 11 | `WR_LOSE_CARET` |
| 2 | `WR_OPEN` | 12 | `WR_GAIN_CARET` |
| 3 | `WR_CLOSE` | 13 | `WR_POLLWORD` |
| 4 | `WR_POINTER_LEAVING` | 17 | `WR_MESSAGE` |
| 5 | `WR_POINTER_ENTERING` | 18 | `WR_MESSAGE_RECORDED` |
| 6 | `WR_MOUSE_CLICK` | 19 | `WR_MESSAGE_ACK` |
| 7 | `WR_USER_DRAG` | -1 | `WR_NONE` |
| 8 | `WR_KEY` | 256 | `WR_MENU_TEXT` |
| 9 | `WR_MENU` | | |

Two codes are ROSLIN's own:

- `WR_NONE` appears only in `WD_POLL`'s reply. It means that no redraw is due after all.
- `WR_MENU_TEXT` reports that a writable menu item's text changed. libriscos consumes it, and a program never sees it.

ROSLIN also adds fields and bits to RISC OS's events:

- `WD_CLICK_RELEASE` (`0x10000`) in a Mouse_Click's buttons means that the buttons went up after a press on the work area. libriscos turns it into a click on an icon of button type 4 or 7, and drops it for every other type.
- `WD_CLICK_REPEAT` (`0x20000`) means that the buttons are still held. wimpd sends it 32 cs after the press and every 8 cs after that. libriscos passes it on, as a plain click, only for button type 2.
- A Close_Window_Request carries `buttons`, the buttons that clicked the close icon.
- A Menu_Selection carries `kept`, which is set when the choice was made with ADJUST or MENU and the tree stays open.
- A Key_Pressed carries `chain`, where Wimp_ProcessKey carries on from, and `hot`, which is set when the key went to a hot-key window rather than the caret.

### 5.8 Message numbers and handles

| Constant | Value | Meaning |
|---|---|---|
| `MSG_RAMFETCH` | 6 | A request for data in memory. Data: buffer number, length |
| `MSG_RAMTRANSMIT` | 7 | Data written into that buffer. Data: buffer number, bytes written |
| `MSG_HELP_REQUEST` | `0x502` | Interactive help request |
| `MSG_HELP_REPLY` | `0x503` | Interactive help reply |
| `MSG_HELP_ENABLE` | `0x504` | Help on or off |
| `MSG_MENU_WARNING` | `0x400C0` | A submenu is about to open |
| `MSG_MODE_CHANGE` | `0x400C1` | The screen mode changed. ROSLIN's carries the new width and height in OS units |
| `MSG_TASK_INITIALISE` | `0x400C2` | A task started. Data: 0, 0, then the name |
| `MSG_TASK_CLOSEDOWN` | `0x400C3` | A task ended |
| `MSG_MENUS_DELETED` | `0x400C9` | The menus closed |
| `MSG_TASKMANAGER_OPEN` | `0x53D41` | ROSLIN's own. Ctrl-Alt-Escape was pressed. Sent from task 0 to the task called "Task Manager" |
| `MSG_KEYBOARD_CHANGED` | `0x53D42` | ROSLIN's own, broadcast by wimpd. The keyboard's layout or the choices about it changed; `WD_KEYBOARD` says how it is. No data |
| `MSG_LANGUAGE_CHANGED` | `0x53D45` | ROSLIN's own (`RO_MSG_LANGUAGE_CHANGED` in `riscos_lang.h`). `Choices.Language` or the user's words changed: broadcast by `ro_lang_set()` and by !Language. No data. libriscos's poll passes it to roslin-lang at once, before the program sees it; a program then asks `ro_lang_changed()` whether to check its text again (docs/LANGUAGE.md) |
| `MSG_NIGHT_LIGHT` | `0x53D46` | ROSLIN's own, broadcast by wimpd when the night light's strength has changed. Data: the strength, 0 for off (`docs/NIGHT.md`) |
| `MSG_NIGHT_WANTED` | `0x53D47` | ROSLIN's own, from a program to the task "Display Manager": the user has asked in that program for this strength over the whole screen. Data: the strength, 0 for off |
| `MSG_LAUNCH` | `0x53D60` | ROSLIN's own, from wimpd to the task named Launch, or to the Filer if there is none: Ctrl-Alt-A was pressed (`docs/APPS.md` 4). No data |
| `RO_MSG_CLIPBOARD_OFFER` | `0x53D70` | ROSLIN's own, broadcast by a task just after its ClaimEntity for the clipboard. Data: flags (bit 0 secret, bit 1 not for the history, bit 2 !Clipboard's restored item), the number of types n (at most 40), n clip types best first, then the program's name ended by a zero. A clip type is a file type, or from `0x10000` one of ROSLIN's own formats (`docs/CLIPBOARD.md` 3) |
| `RO_MSG_CLIPBOARD_QUERY` | `0x53D71` | ROSLIN's own, to !Clipboard: texts each ended by a zero (tests and the history viewer, `docs/CLIPBOARD.md` 5). The first text is the query: `state`, `item N`, `restore N`, `pin N`, `unpin N`, `delete N`, `clear` or `clear all`; N counts from 1, the newest |
| `RO_MSG_CLIPBOARD_REPLY` | `0x53D72` | !Clipboard's answer, the same shape |
| Dragging, DragClaim | `17`, `18` | RISC OS's own, between tasks. At the end of a tile's drag !Clipboard sends Dragging, recorded; a task that wants the data answers DragClaim, and the DataSave that follows has its `your_ref` (`docs/CLIPBOARD.md` 6) |
| `MSG_CLIPBOARD_SHOW` | `0x53D73` | ROSLIN's own, from wimpd to the task named Clipboard: open the history window. Sent as the Wimp's default action for Ctrl-Shift-V that no task took (`docs/CLIPBOARD.md` 5). No data |
| `MSG_CLOSEUP` | `0x53D61` | ROSLIN's own, from wimpd to the task named CloseUp, or for the key to the Filer if there is none. The first word is `WLM_KEY` (0, Ctrl-Alt-Z), `WLM_HOLD` (1), `WLM_ZOOM` (2), `WLM_PICKED` (3, an area) or `WLM_PIXEL` (4, a place and its colour). `WLM_SHOW` (5) is from a second copy of the program to the first |

A clip type of `0x10000` or more is sent in a DataRequest's list, and in the DataSave that answers it, only between programs that both know it: a holder chooses one only when the requester listed it, so no RISC OS program sees one. `0x10001` is UTF-8 text, `0x10002` UTF-8 CSV and `0x10003` a list of files (`text/uri-list`); text of file type `0xFFF` is RISC OS Latin-1.

An open menu level has a window handle, as RISC OS's menus are windows. Level n is window `WD_MENU_HANDLE + n`, where `WD_MENU_HANDLE` is `0x7E000000`. `WD_IS_MENU_HANDLE(h)` covers 8 levels. A message sent to a menu handle goes to the menu's owner.

Window flag bit 12 (`WD_WF_HOTKEYS`) marks a window that wants hot keys. `WD_TASK_NOT_READING` (1) in `wd_task_info.state` marks a stalled task.

### 5.9 wimpd's exit statuses

wimpd ends with a status that tells its parent what to do next. On a machine, [roslin-init](K12-init.md) is the parent.

| Status | Name | Cause |
|---|---|---|
| 0 | `WD_EXIT_QUIT` | `WD_CTL_QUIT` |
| 10 | `WD_EXIT_SHUTDOWN` | `WD_SHUTDOWN`: show the restart box |
| 11 | `WD_EXIT_EXIT` | `WD_SHUTDOWN` with flags bit 0: start the desktop again |
| 12 | `WD_EXIT_RESTART` | `WD_SHUTDOWN` with flags bit 5 (`0x20`): restart the machine |
| 13 | `WD_EXIT_POWEROFF` | `WD_SHUTDOWN` with flags bit 6 (`0x40`): power off |

### 5.10 The transport library

`proto/wire.h` declares these functions in the namespace `wire`:

| Function | What it does |
|---|---|
| `send(sock, type, seq, err, payload, len, fd_pass = -1)` | Sends a whole packet, with at most one descriptor, and blocks until it has gone |
| `send_fds(sock, type, seq, err, payload, len, fds, nfds)` | The same with up to 8 descriptors; it returns false for more |
| `recv(sock, pkt, fd_got)` | Receives one whole packet, blocking. It keeps the first descriptor in `*fd_got` and closes the rest, or closes all of them when `fd_got` is null. It returns false at end of file, on an error or on an impossible length |
| `Reader::fill(sock)` | Reads up to 16384 bytes without waiting and collects any descriptors. It returns false when the peer has gone |
| `Reader::next(pkt)` | Takes the next whole packet out of the buffer, if there is one |
| `send_some(sock, p, n, fd_pass)` | Sends what fits now, without waiting; returns the bytes sent, 0 if none, or -1 |
| `no_sigpipe(sock)` | Sets `SO_NOSIGPIPE` where the platform has it |
| `nonblocking(fd)`, `cloexec(fd)` | Set `O_NONBLOCK` or `FD_CLOEXEC` |
| `pipe_cloexec(p, nonblock)` | Makes a close-on-exec pipe, non-blocking if asked |
| `shm_make(size, readonly)` | Makes unnamed shared memory; optionally a second, read-only descriptor |
| `shm_map(fd, size, writable)` | Maps it shared, read-only or read-write |
| `shm_no_more_writers(fd)` | Adds `F_SEAL_FUTURE_WRITE` on Linux; false elsewhere |
| `shm_is(fd)` | True if the descriptor is shared memory |
| `socket_path()` | `$ROSLIN_WIMPD`, else `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) |
| `connect_to(path)` | Connects a stream socket, close-on-exec, with `SIGPIPE` suppressed; returns -1 on failure or for a path too long for `sun_path` |
| `pin_desktop_cpu()` | Pins the calling thread to `$ROSLIN_DESKTOP_CPU` on Linux; returns the CPU, or -1 if the variable is unset, the number is out of range or the pin fails |
| `now_us()` | The monotonic clock in microseconds |

`Reader` has these fields: `buf` (bytes read but not yet taken), `fds` (descriptors received, oldest first), `keep_fds` (default true, and false closes every descriptor that arrives), `cloexec_fds` (default false), `max_fds` (default 64) and `bad` (set by an impossible length, after which `next()` returns nothing more).

## 6. Interfaces required

| From | What |
|---|---|
| Linux | `AF_UNIX` `SOCK_STREAM` sockets; `sendmsg` and `recvmsg` with `SCM_RIGHTS`; `MSG_NOSIGNAL`, `MSG_DONTWAIT` and `MSG_CMSG_CLOEXEC`; `SO_PEERCRED` for the peer's process and user id |
| Linux | `memfd_create(MFD_CLOEXEC \| MFD_ALLOW_SEALING)`; `F_ADD_SEALS` with `F_SEAL_SHRINK`, `F_SEAL_GROW` and `F_SEAL_FUTURE_WRITE`; `F_GET_SEALS`; `/proc/self/fd/N` reopened `O_RDONLY`; `pipe2(O_CLOEXEC)`; `sched_setaffinity`; `clock_gettime(CLOCK_MONOTONIC)` |
| macOS | `shm_open` of `/roslin.PID.N` with `O_EXCL`, then `shm_unlink`; `SO_NOSIGPIPE`; `LOCAL_PEERPID` and `getpeereid`. Sealing is not available |
| [wimpd](K01-wimpd.md) | The server end: dispatch, the ring writer, the mirror publisher, recorded messages, the key buffer and the limits |
| [libriscos](K03-libriscos-wimp.md) | The client end: the outbox, request and reply, the ring reader, mirror reads, surface drawing and late errors |
| [The presenter](K11-presenter-display.md) | The reader of the layer list |
| [roslin-init](K12-init.md) | Sets `ROSLIN_WIMPD`, passes `--presenter`, and acts on the exit statuses |
| [The look](K10-gfx-look.md) | Skia's `SkRegion` for redraw rectangles and stale areas, and Skia's N32 premultiplied pixel order for surfaces |
| [Build and test](K20-build-test.md) | Puts `proto/wire.cpp` in `lib.a`, makes every program depend on `proto/*.h`, and runs the protocol suites |

## 7. Data structures

All coordinates on the wire are OS units, with y counting upwards. A desktop pixel is 2 OS units (see the [glossary](../glossary.md)). A `wd_box` is `{x0, y0, x1, y1}`, four `int32_t`.

### 7.1 Initialisation

```c
struct wd_init       { uint32_t version; uint32_t start_token; char name[64]; };
struct wd_init_reply { int32_t task; int32_t screen_w, screen_h; uint32_t mirror_size;
                       char theme[64]; int32_t surface_w, surface_h; };
```

- `start_token` is `$ROSLIN_START_TOKEN`, or 0. It links a child of Wimp_StartTask to its waiting parent.
- `task` is the task's handle. It is wimpd's connection id from `new_task_id()`, whose low 12 bits are non-zero and differ from those of every other open connection.
- `mirror_size` is the size of the whole mapping as wimpd has it, `sizeof(wd_mirror_all)`: the mirror, the pointer's trail and the panel's size.
- `surface_w` and `surface_h` are the largest mode's size in OS units. Every surface is made for this size, so that a surface never has to be made again when the screen grows.

### 7.2 Windows and events

`wd_window` is a Wimp_CreateWindow block without the icons: `vis`, `scx`, `scy`, `behind` (-1 top, -2 bottom, or a handle), `flags`, `colours[8]`, `extent`, `title_flags`, `work_flags`, `min_w`, `min_h` and `title[256]`. A task keeps its own icons, and wimpd never sees them.

`wd_open` is `{handle, vis, scx, scy, behind}`. `wd_open_nested` adds `parent`, `links` (Wimp_OpenWindow's R4) and `flags`. When bit 0 of `links` is set, `flags` replace the window's flags except the status bits.

`wd_event` is a reason code and a union of 256 bytes, so `sizeof(wd_event)` is 260 bytes:

| Member | Used by | Fields |
|---|---|---|
| `redraw` | `WR_REDRAW` | `handle`, `vis`, `scx`, `scy`, `nrects` |
| `open` | `WR_OPEN` | a `wd_open` |
| `scroll` | `WR_SCROLL` | a `wd_open`, `dx`, `dy`; 1 a line, 2 a page, 3 an autoscroll |
| `close` | `WR_CLOSE` | `handle`, `buttons` |
| `drag` | `WR_USER_DRAG` | a `wd_box` in screen coordinates |
| `mouse` | `WR_MOUSE_CLICK` | `x`, `y`, `buttons`, `handle`, `icon` |
| `key` | `WR_KEY` | `handle`, `icon`, `x`, `y`, `height`, `index`, `code`, `chain`, `hot` |
| `pointer` | `WR_POINTER_LEAVING`, `WR_POINTER_ENTERING` | a `wd_handle` |
| `caret` | `WR_LOSE_CARET`, `WR_GAIN_CARET` | `handle`, `icon`, `x`, `y`, `height`, `index` |
| `message` | reasons 17, 18, 19 | a `wd_message` |
| `menu` | `WR_MENU` | `sel[10]` (-1 after the last), `kept` |
| `menu_text` | `WR_MENU_TEXT` | `gen`, `node`, `item`, `text[64]` |
| `raw` | — | 256 bytes |

A redraw's rectangles follow the event as `wd_box[nrects]`, in screen OS units, inside the window's visible area. They travel only in `WD_POLL`'s reply, never in the ring.

### 7.3 Messages

```c
struct wd_message { int32_t size; int32_t sender, my_ref, your_ref; uint32_t action; uint8_t data[236]; };
struct wd_send    { int32_t reason; int32_t dest; int32_t is_window; struct wd_message msg; };
struct wd_polled  { int32_t ref, first; };
```

- `size` counts bytes including the header. It is a multiple of 4 and at most 256.
- `reason` is 17, 18 or 19. `dest` is a task, a window handle (with `is_window` set), or 0 to broadcast.
- `wd_polled.ref` is the recorded message given at the last poll, or 0. `first` is set on the task's first poll.

A RAMFetch names its buffer by a number that its task makes up, because tasks are separate processes. `wd_transfer` is `{task, buffer, offset, total}`. In `WD_TRANSFER_BLOCK`, `task` is the buffer's owner and `offset` is where the bytes go. In `WD_TRANSFER_TAKE`'s reply, `total` is how many bytes were put, and the bytes from `offset` follow.

### 7.4 Other payloads

| Structure | Fields and rules |
|---|---|
| `wd_caret` | `handle`, `icon`, `x`, `y`, `height`, `index` |
| `wd_process_key` | `code`, `chain`, and the `wd_caret` from the Key_Pressed that started the hot-key pass |
| `wd_menu_tree` | `x`, `y`, `nnodes`, `nitems`, `gen` (the task's count of its trees) |
| `wd_menu_node` | `title[16]`, `width`, `height`, `gap`, `nitems`, `first` |
| `wd_menu_item` | `flags` (1 ticked, 2 dotted line after, 4 writable, 8 send MenuWarning), `sub`, `sub_window`, `icon_flags` (bit 22 shaded), `text[64]`, `maxlen`, `validation[64]` |
| `wd_sub_menu` | `node` (-1 for a window), `x`, `y`, `window` |
| `wd_iconbar_icon` | `side` (-1 right, -2 left), `sprite[32]`, `text[64]` |
| `wd_iconbar_set` | `icon`, `sprite[32]` (empty leaves the sprite as it is), `text[64]` |
| `wd_force`, `wd_extent` | `handle` and a `wd_box`: the work-area box to redraw, or the new extent |
| `wd_title` | `handle`, `title[256]` |
| `wd_iconbar_animate` | `icon`, `nframes` (at most 16), `ms` (at most 5000), `frame[16][32]`; a name `name@N` is the sprite turned N degrees |
| `wd_pointer_shape` | `sprite[16]`, `ax`, `ay` |
| `wd_pointer_zones` | `handle`, `n` (at most 64), followed by `wd_pointer_zone` `{box, sprite[16], ax, ay}` |
| `wd_area_sprites` | `slot` (0 to 7), `len` (12 bytes to 16 MB) |
| `wd_drag_box` | `type` (5 a box, 6 a rubber box, 7 a point, 0 cancels), `box`, `parent` |
| `wd_drag_sprite` | `flags` (`DS_HCENTRE` 1, `DS_RIGHT` 2, `DS_VCENTRE` 4, `DS_TOP` 8, `DS_BOUND_WINDOW` `0x10`, `DS_BOUND_BOX` `0x20`, `DS_BOUND_POINTER` `0x40`, `DS_SHADOW` `0x80`, `DS_SOLID` `0x100`), `box`, `bbox`, `name[32]`, `area_len` |
| `wd_gpu_layer` | `handle`, `box`, `flags` (`WG_PINNED` 1, `WG_HOST` 2), `nbufs`, `w`, `h`, `format` (a DRM fourcc), `stride`, `offset`, `modifier_hi`, `modifier_lo` |
| `wd_autoscroll` | `flags` (bit 0 horizontal, 1 vertical, 2 send Scroll_Request, 3 icon, 7 read; bits 8 to 19 the state in the reply), `handle`, `pz[4]`, `pause`, `rout` |
| `wd_mode_request` | `op` (`WM_READ` 0, `WM_SET` 1, `WM_DEPTH` 2, `WM_NIGHT` 3) and a `wd_mode` `{w, h, scale, flags}`. For `WM_DEPTH` and `WM_NIGHT` only `flags` is read: the colour depth, or the night light's strength (`WM_NIGHT_ASK` only asks) |
| `wd_modes` | `n`, `current`, `panel_w`, `panel_h`, `mode[48]`, `depth` (`WDEPTH_`); flags `WMF_CURRENT` 1, `WMF_NATIVE` 2 |
| `wd_hourglass` | `op` (`WH_ON` 0, `WH_OFF` 1, `WH_SMASH` 2, `WH_START` 3, `WH_PERCENT` 4), `value` (the start delay in cs, or a percentage 0 to 99, -1 for none) |
| `wd_backdrop_set` | a `wd_backdrop` `{colour, tile[256]}`, then `layout` (`WB_TILE` 0, `WB_CENTRE` 1, `WB_SCALE` 2) if the packet is long enough |
| `wd_task_info` | `task`, `pid`, `name[64]`, `state` |
| `wd_shutdown` | `flags`, TaskManager_Shutdown's |
| `wd_stats`, `wd_task_stats` | The desktop's counters, and one task's: polls, requests, events, messages, redraws and times in microseconds. A reply within a second of the last is the same one (`docs/PERFMON.md` 5.3) |
| `wd_lens` | `handle`, `mode` (`WLENS_OFF` 0, `WLENS_FOLLOW` 1, `WLENS_HOLD` 2, `WLENS_GLASS` 3), `zoom` (100 to 3200), `flags` (`WLENS_SMOOTH` 1, `WLENS_MARKER` 2), `x`, `y`, `w`, `h` in desktop pixels |

### 7.5 The mirror

The mirror (`wd_mirror`) is shared memory that wimpd writes and every task maps read-only. It is guarded by a seqlock: `seq` is odd while wimpd writes (see the [glossary](../glossary.md)).

| Field | Meaning |
|---|---|
| `seq` | The sequence count |
| `version` | `WD_VERSION` |
| `screen_w`, `screen_h` | The screen in OS units |
| `ptr_x`, `ptr_y`, `buttons` | The pointer and its buttons |
| `focus_window`, `focus_icon` | The caret's window and icon |
| `nwindows`, `win[256]` | The windows, as `wd_mwin` |
| `menu_task`, `menu_levels`, `menu[8]` | The open menus: each level's `vis`, `node` and `highlight` |
| `niconbar`, `iconbar[64]` | The icon bar icons: `handle`, `task`, `box` |
| `theme[64]` | The theme in use |
| `backdrop` | The backdrop colour and tile |
| `modifiers` | `WM_SHIFT` 1, `WM_CTRL` 2, `WM_ALT` 4 |
| `menu_caret_level`, `menu_caret_item`, `menu_caret_index` | The caret in a writable menu item; level -1 if none |
| `menu_ptr_level`, `menu_ptr_item` | The menu item under the pointer; -1 if none |
| `ptr_window`, `ptr_part` | The window under the pointer (-2 the icon bar) and its part (-1 the work area, -2 to -12 the furniture) |
| `hourglass`, `hourglass_percent`, `hourglass_busy` | The hourglass frame (-1 hidden, 0 to 5), its percentage (-1 none), and 1 if shown for a stalled task |
| `ptr_shape[16]`, `ptr_ax`, `ptr_ay` | The pointer's sprite and active point |
| `keys_held[4]` | Key k is bit `k & 31` of word `k >> 5`. Keys 0 to 2 are Shift, Ctrl and Alt; 3 to 8 their left and right keys; 9 to 11 SELECT, MENU and ADJUST |
| `look[480]` | The user's colours, icon set and desktop font, NUL-ended |

A `wd_mwin` holds `handle`, `task` (0 for a free slot), `vis`, `scx`, `scy`, `extent`, `flags` (bit 16 `WF_OPEN` while open, bit 18 at full size), `stack` (0 for the front window and -1 when closed, with a child taking its top-level parent's value), `outline` and `parent` (0 if none).

#### The panel's size as it is shown

After the trail, `wd_mirror_all` holds `shown`: the size the panel is run at now, width × 65536 + height in its own pixels, as the presenter last said, or 0 when nobody has. It may differ from `panel_w` and `panel_h` of `WD_MODE`'s reply, the size the display prefers: a 4K monitor that takes that at 30 Hz only is run at 1920 × 1080. It may change at any time and is read without `seq`. A program that draws for the panel's pixels goes by it when it is not 0.

#### The pointer's trail

The mirror's memory is a `wd_mirror_all`: the `wd_mirror`, then a `wd_trail`, then `shown`. The trail is outside `wd_mirror` because that struct's size is part of the shared library's recorded interface. A task finds it from the mapping's size, so a task given a shorter mirror has no trail.

| Field | Meaning |
|---|---|
| `n` | How many places have been written since wimpd started. The newest is `point[(n - 1) % 512]` |
| `point[512]` | `x`, `y`, `buttons` and `ms`: where the pointer went, in the order it went there, each with the buttons held then and wimpd's clock |

wimpd writes a point whenever the pointer's place or its buttons change, then raises `n`. A reader takes points up to `n`, reads `n` again, and starts again if wimpd has come round to what it was reading. So a program that draws as the pointer moves can join every place, however long it was busy. While the screen is locked the pointer's moves are not written.

wimpd wakes a task that has sent `WD_TRACK` with 1 and sleeps in Wimp_Poll whenever a point is written. Nothing is put in its ring.

### 7.6 The event ring

Each task has one event ring (`wd_ring`). wimpd writes records at `head`, and the task reads them at `tail`.

| Offset | Field | Writer | Meaning |
|---|---|---|---|
| 0 | `head` | wimpd | Bytes written so far |
| 4 | `tail` | task | Bytes read so far |
| 8 | `sleeping` | task, and wimpd clears it | 1 while the task waits on its socket |
| 12 | `redraw_seq` | wimpd | Incremented when a redraw is due |
| 16 | `size` | wimpd, once | `WD_RING_SIZE`, 262144 |
| 20 | `errors` | wimpd | Late errors so far |
| 24 | `entry_tail` | task | `tail` when the task last entered Wimp_Poll after sending its queued requests |
| 28 | `pad[9]` | — | Padding to 64 bytes |
| 64 | `error[16]` | wimpd | Late errors, as `wd_late_error {seq, type, err, handle}`; error n is at `error[n % 16]` |
| 320 | `data[262144]` | wimpd | The records |

`head` and `tail` are byte counts that only grow, and they wrap modulo 2^32. A record is a `uint32_t` length, which counts the whole record and is a multiple of 4, followed by a `wd_event`. A record may wrap round the end of `data`. Every record is 264 bytes, so a ring holds 992 events.

### 7.7 The surface

A surface (`wd_surface`) is a window's shared memory. It is a 4096-byte header page (`WD_SURF_HEADER`) followed by two pixel buffers. Each buffer is `(sw/2) * (sh/2) * 4` bytes, where `sw` by `sh` is `surface_w` by `surface_h`.

```c
static inline uint64_t wd_surface_size(int32_t sw, int32_t sh);       /* 4096 + 2*(sw/2)*(sh/2)*4 */
static inline uint64_t wd_surface_buffer(int32_t sw, int32_t sh, int b); /* 4096 + b*(sw/2)*(sh/2)*4 */
```

| Field | Writer | Meaning |
|---|---|---|
| `state` | both | Bit 0 is the front buffer. `WD_SURF_PENDING` (2) means the other buffer holds a finished frame. wimpd changes it only by compare-and-swap. The task clears `PENDING` by compare-and-swap and sets it with a plain release store |
| `buf[2]` | task | Each buffer's `w`, `h` (pixels), `frame` (the task's count of its redraws) and `stride` (bytes a row) |
| `shown` | wimpd | The frame wimpd last composed |
| `damage[2]` | task | For each buffer, `base` (the frame its box is relative to, 0 if not known) and `box` (pixels changed since `base`) |

Pixels are 32-bit premultiplied, top row first, `stride` bytes a row, where `stride` is `w * 4`. The byte order is Skia's N32 order: BGRA on Linux and RGBA on the Mac host. Memory is touched only where it is drawn, so a small window uses little of its surface. A frame of 0 means that the buffer has never been drawn, and wimpd then shows only the window's furniture.

### 7.8 The layer list

The layer list (`wd_layers`, in `proto/wimpd_layers.h`) is shared memory that wimpd's compose thread writes and a presenter reads. Its fields, in order:

| Field | Writer | Meaning |
|---|---|---|
| `magic`, `version` | wimpd | `WL_MAGIC` `0x4C59524C`, `WL_VERSION` 2 |
| `seq` | wimpd | Odd while wimpd writes the list |
| `frame` | wimpd | Lists published |
| `ack` | presenter | The frame of the last list whose pixels it has read |
| `attached` | presenter | Non-zero while it runs |
| `epoch` | wimpd | Presenters given up on, and mode changes |
| `format` | wimpd | `WL_FORMAT_BGRA8888_PREMUL` 1 or `WL_FORMAT_RGBA8888_PREMUL` 2 |
| `width`, `height`, `composed_stride` | wimpd | The screen in pixels, and the composed layer's row size |
| `surface_width`, `surface_height` | wimpd | The pixel size every surface was made for |
| `full`, `ndamage`, `damage[256]` | wimpd | What changed in the composed layer |
| `nlayers`, `layer[256]` | wimpd | The layers, as `wl_layer` |
| `nrects`, `rect[4096]` | wimpd | The rectangles that the layers cover |
| `pointer` | wimpd | A `wl_pointer`, with its own `seq` and a 64 x 64 image |
| `blank`, `blanked` | wimpd, presenter | Screen blanking |
| `depth`, `night` | wimpd | The colour depth and the night light's strength to show the frame with |
| `take_at`, `take_flags` | presenter | When it means to take its next list (the low 32 bits of the clock in microseconds, 0 if it does not say), and `WL_TAKE_POINTER` |
| `lens_at` | wimpd | The desktop pixel at the magnifier's middle |
| `panel` | presenter | The panel's size, width << 16 \| height, or 0 when it has not said |
| `remote` | wimpd | 0, or in developer mode an odd number that changes when a remote request comes |

A presenter reads `blank` and each field after it only if the table's memory is long enough to hold it.

A layer's `kind` is `WL_COMPOSED` (1), `WL_WINDOW` (2), `WL_GPU` (3), `WL_BACKDROP` (4, what moves over the backdrop), `WL_LENS` (5, the magnifier's picture) or `WL_HOST` (6, a page that the Mac draws in our QEMU). A window whose visible part needs more than `WL_LAYER_RECTS` (16) rectangles is composed rather than shown from its surface. A `wl_rect` is in pixels, y down, with `x1` and `y1` outside.

Layer 0 is always the composed layer, as big as the screen. A `WL_BACKDROP` layer comes directly after it. The window, GPU and host layers follow in the stack's order, and a `WL_LENS` layer is the last. Each layer (`wl_layer`) holds these fields:

| Field | Used by | Meaning |
|---|---|---|
| `kind`, `format` | every layer | The kind, and the `WL_FORMAT_` value of its pixels. For a GPU layer `format` is a DRM fourcc |
| `id` | every layer but the composed one | The window's handle. For a backdrop layer, what moves (`WMOV_`) |
| `box` | every layer | Where the layer's pixel (0, 0) lies on the screen |
| `rects`, `nrects` | every layer | The first entry in `rect[]` and the number of entries that make the layer's part of the screen |
| `buf`, `w`, `h`, `stride` | window layers | The surface buffer to read and the frame's size and row length. For a GPU layer `w`, `h` and `stride` are each buffer's |
| `frame`, `base`, `damage` | window layers | The buffer's frame, and the box that changed since frame `base` |
| `nbufs`, `offset`, `modifier_hi`, `modifier_lo` | GPU layers | The buffers, the offset of the pixels in each, and the DRM format modifier |
| `gen` | GPU layers | A count that changes when the program gives new buffers |

The pointer (`wl_pointer`) has its own `seq`, which is odd while wimpd writes it. It also holds `x` and `y` (the image's top left on the screen), `hot_x` and `hot_y` (the active point in the image), `shown` (non-zero while the pointer has an image to show), `shape` (a count that changes when the image changes) and a 64 by 64 `image` of 32-bit pixels in the list's `format`.

`WD_CTL_LAYERS` takes a selector and returns one descriptor:

| Selector | Descriptor |
|---|---|
| `WL_FD_TABLE` (0) | The layer list |
| `WL_FD_COMPOSED` (1) | The composed layer's pixels |
| `WL_FD_WAKE` (2) | The read end of the pipe that wimpd writes a byte to after each list, each move of the pointer and each change of `blank` |
| `WL_FD_CAPTURE` (16), `WL_FD_CAPTURE_PIX` (17), `WL_FD_CAPTURE_DONE` (18) | What is to be captured (`struct wl_capture`), the pixels to write, and the pipe that says they are written |
| `WL_FD_STREAM` (19) | The memory of the recording being made |
| `WL_FD_HOST` (20) | The memory shared with our QEMU, for the places of `WL_HOST` layers |
| a window handle | That window's surface |
| `WL_FD_GPU(id, k)` = `0x40000000 \| (k << 24) \| id` | For GPU layer `id`, a window handle below 2^24: k 0 the block, 1 the wake pipe's read end, 2 + n buffer n |

Without a layers display, and for a selector that names nothing, the reply is `WE_BAD_HANDLE` with no descriptor.

### 7.9 A GPU layer's block

A GPU layer is a program's own DMA-BUF buffers that the presenter shows over part of its window. Its block (`wl_gpu_block`) is 4096 bytes (`WL_GPU_BLOCK`):

| Field | Writer | Meaning |
|---|---|---|
| `magic` | wimpd, once | `WL_GPU_MAGIC` `0x55504C47` |
| `posted` | program | `(frame << 4) \| buf`, the newest frame and its buffer |
| `shown` | presenter | The frame last put on the panel and its buffer; a futex |
| `flips` | presenter | Frames shown with this layer in them |

`WL_GPU_FRAME(v)` is `v >> 4` and `WL_GPU_BUF(v)` is `v & 15`. A layer has at most `WL_GPU_BUFS` (4) buffers of at most `WL_GPU_MAX` (8192) pixels a side.

## 8. Behaviour

### 8.1 Connection and initialisation

1. `wimp_initialise()` in `libriscos/wimp.cpp` pins the thread with `wire::pin_desktop_cpu()` and connects with `wire::connect_to(wire::socket_path())`. The socket is close-on-exec, so that a child does not keep its parent's task alive in wimpd.
2. wimpd accepts the connection. It closes it at once if it already has 252 connections (256 less the 4 kept for the presenter), or 16 from the same process. Otherwise it makes the socket close-on-exec and non-blocking, gives it an id from `new_task_id()`, and sets its reader's `max_fds` to 4 and `cloexec_fds` to true.
3. The client sends `WD_INITIALISE` with `wd_init`.
4. wimpd checks the version and that the connection is not already a task. It marks the connection live, replies with `wd_init_reply` and the read-only mirror descriptor, records the peer's process id, matches the start token to a waiting Wimp_StartTask, publishes the mirror and sends `MSG_TASK_INITIALISE` to the other tasks.
5. The client maps the mirror read-only, `mirror_size` bytes.
6. The client sends `WD_OPEN_RING`. wimpd makes `sizeof(wd_ring)` bytes of shared memory once for the task, zeroes the header, sets `size` and replies with the descriptor. It replies `WE_NO_ROOM` if it cannot make the memory.
7. The client maps the ring read-write.

```mermaid
sequenceDiagram
    participant T as Task
    participant W as wimpd
    T->>W: connect
    W-->>W: check limits, set non-blocking
    T->>W: WD_INITIALISE (wd_init)
    W-->>T: wd_init_reply + mirror fd (read-only)
    W-->>W: publish mirror
    W->>W: TaskInitialise to other tasks
    T->>W: WD_OPEN_RING
    W-->>T: reply + ring fd
    T->>T: map mirror and ring
```

The connection's life follows these states:

```mermaid
stateDiagram-v2
    [*] --> Accepted
    Accepted --> Live : WD_INITIALISE
    Accepted --> Dropped : no request in 10 s, EOF or limit
    Live --> Ringed : WD_OPEN_RING
    Ringed --> Polling : first WD_POLLED
    Live --> Dropped : WD_CLOSEDOWN, EOF or limit
    Ringed --> Dropped : WD_CLOSEDOWN, EOF or limit
    Polling --> Dropped : WD_CLOSEDOWN, EOF or limit
    Dropped --> [*]
```

A connection that never sends `WD_INITIALISE` stays in the accepted state. It may still use the requests that K02-R20 allows, such as the variables. The 10 s limit applies to it only until its first request. libriscos uses such a connection for variable requests that a program makes before Wimp_Initialise (`var_request()` in `libriscos/wimp.cpp`). It opens the connection once and keeps it.

A presenter connection is marked as a presenter and never becomes live. wimpd accepts it only while it has fewer than 256 connections.

### 8.2 A request with a reply

`request()` in `libriscos/wimp.cpp` sends a request and waits for its answer.

1. It flushes the outbox, so that requests reach wimpd in the order the program made them. The flush is a blocking send.
2. It sends the packet with the next `seq` and `err` 0, passing up to 8 descriptors with `wire::send_fds()`.
3. It blocks in `wire::recv()`, and skips every `WD_KICK`. The ring is read whether a kick came or not, so a stale kick is harmless.
4. It notes that wimpd has handled everything sent before.
5. If the reply's `seq` or type does not match, it closes any descriptor and returns `WE_BAD_REQUEST`. Otherwise it hands over the body and the descriptor and returns the reply's `err`.
6. If a send or a receive fails, it calls `desktop_gone()`. That calls the program's handler, if it set one. Otherwise it prints a message and exits with `WIMP_EXIT_DESKTOP_GONE` (71). It uses `_exit()` in a 32-bit-clean process, so that `atexit` handlers do not run.

While bytes are part sent or a reply is awaited, `wimp_request_busy` is non-zero. The fault handler in `libriscos/lowmem.c` reads it and ends the program without an error box.

### 8.3 A request without a reply

`send_later()` appends a header with `err` set to `WD_NOREPLY` to the outbox. libriscos sends these requests this way: `WD_OPEN_WINDOW`, `WD_CLOSE_WINDOW`, `WD_OPEN_NESTED`, `WD_FORCE_REDRAW`, `WD_SET_EXTENT`, `WD_SET_CARET`, `WD_SET_TITLE`, `WD_SEND_MESSAGE`, `WD_REDRAW_DONE`, `WD_DRAG_BOX` to cancel, `WD_PROCESS_KEY`, `WD_POINTER_ZONES`, `WD_POLLED`, and `WD_CREATE_MENU` with no nodes.

1. An open, a close, an extent or a caret marks the client as unsynced. Every type except `WD_POLLED` marks it as having unanswered requests.
2. The outbox is flushed when it passes 32768 bytes, and before any request or wait.
3. libriscos checks the handles it can check itself, against its own windows and the mirror, and returns those errors at once.
4. wimpd handles the request. On success it sends nothing. On failure it calls `late_error()` with the request's type and `seq`, the error, and the payload's first word as the handle.
5. `late_error()` writes `error[n % 16]`, stores `errors = n + 1` with release ordering, and kicks the task.
6. The client's `late_errors()` runs at each turn of the poll loop and in `wimp_sync()`. It skips to the last 16 if more arrived. It passes each error to the handler set by `wimp_set_error_handler()`, or prints it on standard error, and returns the first.
7. `wimp_sync()` sends `WD_SYNC` first, so that every late error has arrived before it looks.

```mermaid
sequenceDiagram
    participant T as Task
    participant W as wimpd
    participant R as Event ring
    T->>T: send_later: append to outbox
    T->>W: flush: requests with WD_NOREPLY
    W->>W: request fails
    W->>R: error[n % 16], errors = n + 1
    W-->>T: WD_KICK if sleeping
    T->>R: late_errors() at next poll
    T->>T: error handler or stderr
```

### 8.4 Event delivery through the ring

1. `post()` in `wimpd/wimpd.cpp` writes the event straight into the ring when the task has no overflow and the ring has room.
2. `ring_write()` uses wimpd's own copy of `head` and the constant `WD_RING_SIZE`. It loads `tail` with acquire ordering and computes the used space as `head - tail`. If that exceeds the size, or the free space is less than 264 bytes, the ring is full. Otherwise it copies the record byte by byte modulo the size and stores the new `head` with release ordering.
3. For a recorded message, it notes that the message is in the ring and where its record ends.
4. It calls `kick()`. That exchanges `sleeping` with 0 and sends `WD_KICK`, with `seq` 0 and no payload, only if the old value was not 0.
5. If the ring is full, the event goes to the task's overflow queue. An event that only supersedes the last one waiting replaces it: an Open_Window_Request for the same window and the same `behind`, or a `WR_MENU_TEXT` for the same tree, node and item. Past 4096 events the task is closed.
6. On each turn of its main loop, wimpd moves overflow into rings that have room again. While a task has overflow, the loop's timeout is 1 ms, or 50 ms if that task is stalled.

A redraw does not go into the ring. `redraw_due()` increments `redraw_seq` with sequentially consistent ordering and kicks the task.

### 8.5 Wimp_Poll on the client

`poll_raw()` in `libriscos/wimp.cpp` makes a Wimp_Poll out of the ring, the socket and the task's own state. Each call follows these steps:

1. If a recorded message was given at the last poll, or this is the first poll, it queues `WD_POLLED` with the message's reference and the first-poll flag.
2. It flushes the outbox and then stores `entry_tail = tail` with release ordering. This releases the next typed key in wimpd.
3. If the last poll gave a Menu_Selection and the task has not made the menu again, it queues `WD_CREATE_MENU` with no nodes, which closes the tree.
4. It gives out events kept while an error box was up, and then events that the task sent to itself.
5. It loops. It calls `late_errors()` and takes records from the ring with `ring_take()`, which reads the length at `tail`, copies the record and stores `tail + len` with release ordering. It consumes `WR_MENU_TEXT` itself. It passes on a masked-out recorded message at once with `WD_POLLED`.
6. If `redraw_seq` differs from the value it last saw, it sends `WD_POLL`. wimpd's `next_redraw()` walks the stack from front to back, each window and then its children, for this task's first shown window with an invalid area. It returns the event and its rectangles, or `WR_NONE`. On `WR_NONE` the client records the `redraw_seq` it saw.
7. It checks poll words and their descriptors, then gives `WR_POLLWORD` if a word is non-zero and not masked. It then gives a click that a window's "always" button type makes, if Mouse_Click is not masked.
8. If a null event is due and requests are unanswered, it sends `WD_SYNC` first, so that events caused by those requests come before the null.
9. It gives `WR_NULL` when one is due. At most every 100 ms beforehand, `desktop_check()` peeks at the socket for end of file or a hang-up.
10. Otherwise it sleeps, as the next diagram shows.

```mermaid
sequenceDiagram
    participant T as Task
    participant R as Event ring
    participant W as wimpd
    T->>R: sleeping = 1
    T->>R: re-check head and redraw_seq
    alt work found
        T->>R: sleeping = 0, loop
    else nothing
        T->>T: poll() socket and poll words
        W->>R: write record, head
        W->>R: exchange sleeping with 0
        W-->>T: WD_KICK (was 1)
        T->>R: sleeping = 0
        T->>T: recv the kick, loop
    end
```

The task stores `sleeping` and re-checks the ring before it calls `poll()`, and wimpd writes the ring before it exchanges `sleeping`. Both use sequentially consistent ordering, so a wake-up is never lost.

Null events are paced when pacing is on. Pacing is off unless `wimp_pace_nulls()` turns it on. The SWI layer in `libriscos/swix.c` turns it on for each Wimp_Poll that a RISC OS program makes. After 4 nulls in a row that the task returned within 500 us each, the next null waits until the last null's time plus the interval. Wimp_PollIdle is never paced. The interval is 5 ms by default. The system variable `Wimp$NullPace` sets it in ms, at most 1000, or as `<n>Hz`, and 0 turns pacing off. libriscos re-reads the variable at most every 500 ms.

### 8.6 Recorded messages and slow tasks

A recorded message (reason 18) returns to its sender as reason 19 if no task answers it before the sender polls again (see the [glossary](../glossary.md)).

1. `send_message()` in wimpd makes a size outside 20 to 256 into 256, and sets the sender to the sending task.
2. A zero `my_ref` gets wimpd's own next reference, below `1 << 20`. A non-zero `my_ref` must have bits 20 and up equal to the low 12 bits of the task's id. libriscos makes `my_ref` as `(task << 20) | (next_ref & 0xFFFFF)`. Reason 19 only returns a `my_ref`.
3. A non-zero `your_ref` clears the matching pending message that the sending task holds, so a reply stops the original from bouncing.
4. Destination 0 broadcasts to every live task. A menu handle reaches the menu's owner, and a window reaches its owner. A task that never existed gives `WE_BAD_TASK`. A plain message to a task that has gone is lost, and a recorded one bounces at once.
5. wimpd stores a pending entry in the receiver, up to 1024, and posts the event. A receiver that has gone or already holds 1024 is skipped: the message goes to a broadcast's next task, or returns to the sender.
6. When the receiver's `WD_POLLED` names the message, the task has polled again without answering. wimpd passes the message to a broadcast's next task, or returns it to the sender as reason 19.

```mermaid
stateDiagram-v2
    [*] --> Overflow : ring full
    [*] --> InRing : ring_write
    Overflow --> InRing : drained
    Overflow --> PassedOn : unread for 3 s
    InRing --> Read : tail passes ring_end
    InRing --> PassedOn : unread for 3 s
    Read --> Answered : your_ref
    Read --> PassedOn : WD_POLLED names it
    Answered --> [*]
    PassedOn --> [*]
```

`readers_tick()` runs on every turn of wimpd's main loop:

- It closes a connection that has sent no request for 10 s since it connected.
- A task with unread events, in its ring or in overflow, whose `tail` has not moved for 0.5 s is stalled. `WD_ENUM_TASKS` marks it `WD_TASK_NOT_READING`. Separately, the hourglass shows, with the mirror's `hourglass_busy` set, while the pointer is over a window whose task has left events in its ring for 0.5 s.
- A recorded message still unread 3 s after it was given to the task, whether in the ring or in overflow, is passed on without the task. Once the task has read it, the task may take as long as it likes to answer.
- A RAMFetch grant unused for 60 s is dropped.

### 8.7 The mirror seqlock

1. wimpd increments `seq` with `__atomic_add_fetch(&seq, 1, __ATOMIC_ACQ_REL)` before and after each change. `publish()` rewrites the whole mirror. `publish_pointer()` rewrites the pointer, buttons, modifiers, held keys, the thing under the pointer and the shape. `hourglass_tick()` rewrites the three hourglass fields the same way.
2. A reader, such as `mirror_window()`, loads `seq` with acquire ordering. If it is odd, the reader backs off. It spins, calls `sched_yield()` after 64 tries and `usleep(50)` after 1000, and calls `desktop_check()` every 2000 tries past 1000.
3. The reader copies the fields it needs, issues an acquire fence, and accepts the copy only if `seq` has not changed.
4. After 100000 tries it gives up and reports the window as absent.
5. Before it reads the mirror after its own queued changes, a client calls `sync_mirror()`, which sends `WD_SYNC` if the client is unsynced. `wimp_mirror()` does this and returns the mirror's address.
6. libriscos reads `look[]` only if `mirror_size` covers it.

### 8.8 Surface double buffering

1. On `WD_CREATE_WINDOW`, wimpd sizes the surface with `wd_surface_size(surface_w, surface_h)`, makes and maps it, and passes the descriptor with the reply. The client maps the same size read-write.
2. `surface_begin()` in libriscos loads `state` and chooses the buffer that is not in front. If `PENDING` is set, it uses compare-and-swap to clear it and takes back the frame that was never shown. If the swap fails, wimpd has taken the frame, so the client draws into the old front buffer, which wimpd will not read again.
3. The client brings that buffer up to date from the other buffer's newest frame wherever it is stale outside the new damage. A buffer whose stride differs is wholly stale.
4. The task draws with Skia, in rows of `w * 4` bytes, at the visible size capped at the surface size.
5. `surface_end()` sets the buffer's `w`, `h`, `frame` and `stride`, and its `damage` box and `base`. It stores `state` as the old front with `PENDING`, with a plain store of release ordering. No compare-and-swap is needed here, because wimpd changes `state` only while `PENDING` is set.
6. The client sends `WD_REDRAW_DONE` without a reply. wimpd calls `Surface::take()` in `wimpd/compose.cpp`, which swaps by compare-and-swap if no reader holds the front buffer.
7. The compose thread's `begin_read()` swaps if there are no readers, counts itself as a reader and reads the header once. It checks that `frame` is non-zero, `w` and `h` are positive, `stride * h` fits in a buffer and `w * 4` is at most `stride`. It records `shown` and clamps the damage to the frame. `end_read()` swaps again if a frame finished during the read.

```mermaid
stateDiagram-v2
    [*] --> Front0 : frame 0, never drawn
    Front0 --> Front0Pending : task finishes buffer 1
    Front0Pending --> Front1 : wimpd takes it (CAS)
    Front0Pending --> Front0 : task takes it back (CAS)
    Front1 --> Front1Pending : task finishes buffer 0
    Front1Pending --> Front0 : wimpd takes it (CAS)
    Front1Pending --> Front1 : task takes it back (CAS)
```

### 8.9 The keyboard buffer

RISC OS gives a typed key to wherever the caret is when the key is taken. wimpd does the same with the ring's `entry_tail`.

1. `Server::key()` sends Ctrl-Alt-Escape to the Task Manager as `MSG_TASKMANAGER_OPEN`. It queues other keys, up to 4096, and drops any more.
2. `pump_keys()` runs after every read pass of the main loop. While a key is outstanding, the next key waits until that task's `entry_tail` has passed the ring position after the key, or 1 s has gone by since the key was given.
3. When `entry_tail` has passed the key, wimpd waits one more turn of the main loop, so that requests the task sent before polling have been read. After the 1 s timeout it gives the next key at once.
4. `deliver_key()` closes the menus on Escape while a menu is open, edits a writable menu item that has the caret, or posts Key_Pressed to the caret's owner or the hot-key windows. If the key went into the ring of a task with no overflow, it becomes the outstanding key. The ring position is wimpd's own copy of `head`.

### 8.10 Descriptors from a task

1. `Reader::fill()` reads with `MSG_DONTWAIT` and `MSG_CMSG_CLOEXEC`, and collects any `SCM_RIGHTS` descriptors. When it holds more than `max_fds`, it closes the newest until it holds `max_fds`.
2. wimpd calls `request()` with no descriptor. `WD_GPU_LAYER` takes `nbufs` descriptors from the front of the reader's list, and `WD_AREA_SPRITES` takes one.
3. After a read pass, if no part packet remains, wimpd closes the descriptors left over.
4. `WD_AREA_SPRITES` accepts only memory that `shm_is()` recognises, a slot of 0 to 7, a length of 12 bytes to 16 MB, and a file at least that long. On Linux wimpd reads it with `pread`, without mapping it, so that the task cannot truncate it under a mapping. On macOS it maps the memory read-only and copies it.
5. `WD_GPU_LAYER` checks the format (`XR24` `0x34325258`, `AR24` `0x34325241`, `XB24` `0x34324258` or `AB24` `0x34324241`), that `flags` holds only `WG_PINNED`, that `w` and `h` are 1 to 8192, that `stride` is from `w * 4` to 65536, that `offset` is at most 1 MB, and that the box is not empty and lies within plus or minus 2^28. The window must be the task's own and its handle below 2^24. Each descriptor must not be a directory, socket, FIFO or device, and must be at least `offset + stride * h` bytes long. wimpd needs something to show the layer, or it replies `WE_NO_GPU`: a layers display, or the display's own layers on a Raspberry Pi (`docs/SCREEN-LAYERS.md`). It makes the block with its magic and a wake pipe whose two ends are non-blocking and close-on-exec, and replies with the block. It replies `WE_NO_ROOM` if it cannot make them. `nbufs` 0 removes the layer.
6. The display's own layers also take a film's picture in the format `WG_YU12` (`0x32315559`): rows of Y, then of Cb and Cr at half the width and height, with `w`, `h` and `stride` even and `stride` at least `w`. Any other display replies `WE_NO_GPU` to it.
7. `WG_HOST` with `nbufs` 0 places a page that the Mac draws in our QEMU. `modifier_lo` is the page's number and is not 0. Where no host draws pages the reply is `WE_NO_GPU`.

### 8.11 Sending without waiting

wimpd never waits for a task (HLD-R05).

1. `tx()` builds a packet. If nothing is queued for the task, it tries `wire::send_some()`. If the whole packet went, it is done.
2. Otherwise it queues the remainder. A descriptor that went with the first bytes is not sent again. A descriptor not yet sent is duplicated and counted.
3. The main loop asks `poll()` for `POLLOUT` on every task with queued output and calls `tx_flush()` when the socket can take more.
4. A task is doomed if it already has 8 queued descriptors and another must be queued, if a duplicate fails, if more than 1 MB is queued, or if a send fails because the peer has gone.

`doom()` only marks the task. `reap_doomed()` calls `drop()` at safe points. `drop()` sends `MSG_TASK_CLOSEDOWN` if the task was live. It removes the task's windows, menus, drag, grants, icon bar icons, pointer shape, sprite areas and autoscroll. It passes on the task's pending recorded messages, answers or forgets its Wimp_StartTasks, closes its descriptors, unmaps its ring, closes its socket and publishes the mirror.

### 8.12 The layer list to a presenter

1. A presenter connects to the presenter socket and asks `WD_CTL_LAYERS` for the table, the composed pixels, the wake pipe, each window's surface and each GPU layer's descriptors. A reply carries the descriptor, or `WE_BAD_HANDLE`.
2. The compose thread makes `seq` odd, writes the list and the pointer, stores the next `frame`, makes `seq` even, and writes a byte to the wake pipe. wimpd keeps its own count of frames and never reads `frame` back.
3. The presenter copies the list between two equal, even reads of `seq`, reads the damaged pixels, and stores `frame` in `ack`. It keeps `attached` non-zero while it runs.
4. While a presenter is attached, wimpd does not publish the next list or change the composed pixels until `ack` equals `frame`.
5. If no acknowledgement comes within 250 ms of publishing or attaching, whichever is later, wimpd clears `attached`, increments `epoch`, marks the whole composed layer as changed and carries on (`wimpd/display_layers.cpp`).
6. A new epoch or a new attach tells the presenter to take everything again. wimpd also increments `epoch` when the screen mode changes.
7. The pointer has its own seqlock, `pointer.seq`. wimpd rewrites the pointer and writes a byte to the wake pipe without publishing a new list.

```mermaid
sequenceDiagram
    participant C as Compose thread
    participant L as Layer list
    participant P as Presenter
    C->>L: seq odd, write list, frame++, seq even
    C->>P: byte on wake pipe
    P->>L: copy between equal even seq
    P->>P: read damaged pixels
    P->>L: ack = frame
    Note over C,P: No ack in 250 ms: attached = 0, epoch++
```

[The presenter specification](K11-presenter-display.md) describes how the presenter uses the list.

## 9. Concurrency and resources

wimpd keeps all protocol state on its Wimp thread. Its compose thread reads surfaces and immutable scenes, and writes the layer list (see [wimpd](K01-wimpd.md)). Each shared structure has its own guard, and no lock is held across two of them (HLD-R03).

| Structure | Writer | Readers | Guard |
|---|---|---|---|
| Mirror | wimpd | every task | A seqlock. `seq` is incremented with acquire-release ordering before and after each change. Readers load it with acquire ordering, copy, fence, re-check and back off |
| Event ring | wimpd at `head` | the task at `tail` | One producer and one consumer. `head` is stored with release ordering after the bytes, and `tail` is stored with release ordering. wimpd keeps its own `head` and size |
| Ring wake | the task sets `sleeping`; wimpd clears it | both | Sequentially consistent stores, a re-check before sleeping, and an exchange before the kick |
| Late errors | wimpd | the task | Entry written, then `errors` stored with release ordering; read with acquire ordering |
| Surface | the task draws; wimpd shows | the compose thread, a presenter | Compare-and-swap on `state`. Inside wimpd, a per-surface mutex round the exchange and a count of readers |
| Layer list | the compose thread | the presenter | Seqlock, plus `ack`, `attached` and `epoch` with a 250 ms give-up |
| GPU block | the program writes `posted`; the presenter writes `shown` | the other | Atomic whole words, one writer each; `shown` is a futex |

A client blocks on its own socket only in `request()`, in `flush()`, in variable requests and in `poll_raw()`'s sleep. wimpd blocks on no task socket.

When `ROSLIN_DESKTOP_CPU` is set on Linux, `pin_desktop_cpu()` places wimpd and every task's Wimp thread on that one CPU. A round trip then costs less, because no cross-CPU wake is needed.

Resources per task are a socket, a 262464-byte ring (`sizeof(wd_ring)`), one surface per window and the mirror mapping. wimpd raises its own `RLIMIT_NOFILE` to 4096 and ignores `SIGPIPE`.

## 10. Errors and failure

### 10.1 Refusals

wimpd's `request()` refuses a request with an error in its reply, or as a late error when no reply was wanted:

- An unknown type gets `WE_BAD_REQUEST`.
- A payload shorter than its structure gets `WE_BAD_REQUEST`.
- A control request without `--control` gets `WE_NO_CONTROL`. So does any request but `WD_CTL_LAYERS` on the presenter socket.
- A request before `WD_INITIALISE`, other than those listed in K02-R20, gets `WE_NO_TASK`.
- A wrong version or a second `WD_INITIALISE` gets `WE_BAD_REQUEST`.
- A window handle that is not the task's gets `WE_BAD_HANDLE` or `WE_NOT_OWNER`.
- A window limit, or a failure to make shared memory, gets `WE_NO_ROOM`.
- A bad theme or file path gets `WE_BAD_PATH`. For `WD_SET_THEME`, `WD_SET_LOOK` and `WD_ICONSPRITES`, the error's text is in the reply's body when the file was found but could not be used.
- A sprite area for `WD_AREA_SPRITES` with no descriptor, a descriptor that is not memory, a bad slot or a bad length gets `WE_BAD_REQUEST`. One whose sprites cannot be read gets `WE_BAD_PATH`.
- `WD_SHUTDOWN` from a task not called "Task Manager" gets `WE_NOT_OWNER`. So does a `WD_MODE` that sets a mode from a task not called "Display Manager", unless wimpd has `--control`.
- A nested open with a bad parent gets `WE_BAD_PARENT`.
- A `WD_TRANSFER_BLOCK` with no grant to the sending task, or outside the granted length, gets `WE_TRANSFER_RANGE`. One that would pass the limits on bytes held gets `WE_NO_ROOM`.
- A GPU layer with nothing to show it gets `WE_NO_GPU`.
- A message whose `my_ref` belongs to another task, or whose reason is not 17, 18 or 19, gets `WE_BAD_REQUEST`. An unknown window gets `WE_BAD_HANDLE`, and a task that never existed gets `WE_BAD_TASK`.

The client reports a late error through the handler set by `wimp_set_error_handler()`. Without one, it prints `libriscos: NAME: TEXT (request T, handle &H), sent without waiting`.

### 10.2 Failures that close a connection

wimpd closes a connection, through `doom()`, `reap_doomed()` and `drop()`, when:

- the peer sends a header with an impossible length;
- the peer has gone, at end of file or on a send error;
- more than 1 MB of replies is unread, or a ninth descriptor would have to be queued;
- more than 4096 events wait in overflow;
- no request arrives within 10 s of connecting;
- handling a request throws an exception, such as `std::bad_alloc`.

Every other task carries on (HLD-R07).

### 10.3 Failures on the client

- `wire::recv()` returns false at end of file, on an error, or on an impossible length.
- A reply whose `seq` or type does not match makes `request()` return `WE_BAD_REQUEST`.
- The loss of wimpd calls `desktop_gone()`. After it, calls return `WE_NO_TASK`. `wimp_close_down()` marks the client as closing first, so that its own close is not taken for wimpd's death.
- `desktop_check()` treats `POLLHUP`, `POLLERR` or `POLLNVAL` as loss of the desktop, even with an unread kick in front of the end of file.

### 10.4 Failures of shared memory

`wire::shm_make()` returns -1 if `memfd_create`, `ftruncate` or the size seal fails. On Linux the size seal is required. wimpd ends with status 1 if it cannot make the mirror. If it cannot make a read-only descriptor for the mirror, it gives tasks the writable one. It prints a warning when the mirror is also unsealed. On macOS, which has no seals, this happens when `shm_open` cannot reopen the object. On Linux a sealed mirror cannot be mapped writable through any descriptor, so no warning is needed.

## 11. Configuration

| Setting | Where | Effect |
|---|---|---|
| `ROSLIN_WIMPD` | environment, both sides | The socket's path; default `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) |
| `ROSLIN_DESKTOP_CPU` | environment, both sides | The CPU to pin wimpd and every Wimp thread to; Linux only |
| `ROSLIN_START_TOKEN` | environment of a Wimp_StartTask child | Sent in `wd_init.start_token` |
| `ROSLIN_RES` | environment, both sides | The resource directory for Themes, Wimp and Fonts. libriscos defaults to the build's `ROSLIN_DEFAULT_RES`, which is `res` unless set. wimpd's `--res` takes precedence over it |
| `--control` | wimpd's command line | Obey control requests. roslin-init passes it only with `roslin.control` on the kernel command line, or in developer mode on a disc boot |
| `--presenter PATH` | wimpd's command line | Open the presenter socket at PATH |
| `--display layers` | wimpd's command line | Publish the layer list. `WD_GPU_LAYER` needs it, but where the display's own layers show programs' pictures |
| `Wimp$NullPace` | system variable | Null-event pacing in ms or `<n>Hz`; 0 off; default 5 ms |
| `ROSLIN_KEY_TRACE` | environment | Traces key delivery in wimpd, and in libriscos unless its value is `wimpd` |
| `ROSLIN_SWI_TRACE` | environment, client | Traces SWI calls in libriscos, including variable requests made before the task has initialised |

## 12. Security

Any local process of the same user can connect to the task socket. The protocol keeps any one task from hanging, crashing or corrupting wimpd or another task.

Shared memory:

- All shared memory is unnamed (a memfd, or `shm_open` followed at once by `shm_unlink`) and close-on-exec.
- On Linux its size is sealed, so a task cannot truncate it and cause `SIGBUS` in wimpd.
- The mirror is given read-only. On Linux it is also sealed with `F_SEAL_FUTURE_WRITE` where the kernel has it, because a read-only descriptor could otherwise be reopened writable through `/proc`.

What wimpd does not trust:

- It never reads back a ring's `head`, `size` or `errors`, which it keeps itself.
- It validates a surface's header on every compose.
- It writes only the magic into a GPU block, and trusts nothing in it.
- It reads a sprite area with `pread`, and only from in-memory files, so that a descriptor on a stalled network share cannot block the desktop.
- It clamps the coordinates of windows, opens, drags and menus to plus or minus 2^28 and puts their boxes the right way round (`sane()`), and it refuses pointer zones and GPU layers whose boxes lie outside that range.

Other rules:

- A task's `my_ref` values carry its id, so one task cannot clear another's pending recorded message.
- Received descriptors are close-on-exec from arrival on Linux (`MSG_CMSG_CLOEXEC`), and from the end of the same read on macOS. At most 4 are kept per task connection, a presenter's are closed at once, and unclaimed ones are closed.
- Programs that wimpd starts inherit none of its descriptors.
- The presenter socket is restricted as K02-R22 states.

These weaknesses are accepted:

- Any task may start commands, set the theme, the backdrop and variables, send any message, and set the caret anywhere.
- `WD_SHUTDOWN` and setting a mode are gated only by the task's own name ("Task Manager", "Display Manager").
- A task can present another program's start token.
- On macOS shared memory cannot be sealed.

## 13. Limits and performance

### 13.1 Sizes

| Item | Limit |
|---|---|
| Packet | 16-byte header; at most 65536 bytes |
| Descriptors in one send | 8 |
| Server read | 16384 bytes a fill; 4 descriptors kept per task connection, 64 by default |
| Ring | 262144 bytes of records; 264 bytes a record; 992 events; 16 late errors |
| Mirror | 256 windows, 8 menu levels, 64 icon bar icons, 64-byte theme, 480-byte look |
| Surface | 4096-byte header and two buffers of `(sw/2) * (sh/2) * 4` bytes |
| Layer list | 256 layers, 4096 rectangles, 256 damage rectangles, 64 x 64 pointer, 16 rectangles a window |
| GPU layer | 4 buffers, 8192 pixels a side, 4096-byte block |
| Message | 256 bytes |
| Pointer zones | 64 a window |
| Sprite areas | 8 slots a task, 16 MB each |
| Icon bar animation | 16 frames, 5000 ms |
| Modes | 48 |
| Redraw rectangles | 2048 a redraw; more become one bounding box |

libriscos sends a dragged sprite's bytes inline only if they and the `wd_drag_sprite` fit in 65536 - 1024 bytes, and splits `WD_TRANSFER_BLOCK` into pieces of 65536 - 1024 bytes. wimpd stops `WD_ICONSPRITE_FILES` and `WD_ENUM_VARS` at 65536 - 1024 bytes, returns at most 65536 - 1024 bytes in one `WD_TRANSFER_TAKE` reply, and stops `WD_ENUM_TASKS` at (65536 - 64) / `sizeof(wd_task_info)` entries.

### 13.2 wimpd's limits

| Limit | Value |
|---|---|
| Connections | 256, of which 4 are for the presenter |
| Connections from one process | 16 |
| Time to send a first request | 10 s |
| Windows | 256 in all, 128 a task |
| Icon bar icons | 64 in all, 16 a process |
| Overflow events | 4096 a task |
| Unread output | 1 MB a task |
| Queued descriptors | 8 a task |
| Pending recorded messages | 1024 a task |
| Unanswered Wimp_StartTasks | 16 |
| Grants | 16 a task of up to 16 MB each, 16 MB a task, 64 MB in all |
| Queued keys | 4096 |
| System variables | 1 MB in all |
| A menu tree | 64 nodes, 1024 items |

### 13.3 Timers

| Timer | Value |
|---|---|
| Stalled task | 0.5 s with the tail unmoved |
| Unread recorded message passed on | 3 s |
| Unused grant dropped | 60 s |
| Key hold-back | 1 s |
| Presenter give-up | 250 ms |
| Client check for wimpd's loss | every 100 ms |
| Null pacing | 5 ms, after 4 nulls returned within 500 us |
| wimpd main-loop timeout | 100 ms by default, and shorter while a timer is due: 1 ms while a task has overflow (50 ms if that task is stalled), 2 ms while keys wait |

### 13.4 Costs

A poll that gives an event from the ring, or a null event, makes no request to wimpd. It makes no system call, except for the look for wimpd's loss at most every 100 ms. A redraw costs one `WD_POLL` round trip. A request sent without a reply costs no wait, because it goes out in a batch with the next flush. A message to another task makes wimpd send the receiver a `WD_KICK` packet only when the receiver is asleep. Pinning every Wimp thread and wimpd to one CPU with `ROSLIN_DESKTOP_CPU` removes the cross-CPU wake from a round trip.

`tests/wimptest.cpp` prints the round-trip and null-poll times on the machine it runs on. `tests/ipcbench.c` compares a pipe, a `SOCK_SEQPACKET` socket and a futex for the same round trip. The wire uses a stream socket because macOS has no `SOCK_SEQPACKET` for Unix sockets.

## 14. Verification

Each suite is named in `tests/suites.tab` (HLD-R28).

| Test | What it checks | Requirements |
|---|---|---|
| `tests/wimptest.cpp` (suites `wimptest` and `wimptest-pinned`) | Two tasks: Wimp_StartTask returning at the first poll, recorded messages answered or bounced, broadcast bounces, close requests, themes, nested windows; prints round-trip and null-poll times | K02-R02, K02-R04, K02-R05, K02-R23, K02-R25 |
| `tests/surftest.cpp` (`surftest`) | No half-drawn frame is composed; a partial redraw keeps the rest; immediate errors for bad handles; late errors only at `wimp_sync()` or the next poll | K02-R03, K02-R12, K02-R13 |
| `tests/robusttest.cpp` (`robusttest`) | Tasks killed with `SIGKILL` in drags, menus, recorded messages, redraws and transfers; tasks stopped with `SIGSTOP` marked not reading, recorded messages passed on after 3 s, ring overflow, open coalescing and closure past the limit; a client that never reads replies; `--fake` serves a mirror caught mid-change | K02-R06, K02-R07, K02-R14, K02-R15, K02-R27 |
| `tests/wirefuzz.cpp` (`wirefuzz`, 200000 packets) | Bad framing, unknown types, replies sent as requests, wrong sizes, wild values, floods, overwritten rings and surfaces, and `known_killers()`. Fails if wimpd dies, stops answering a canary task within 30 s, lets the canary's window or icon change, or lets the mirror be mapped writable | K02-R01, K02-R06, K02-R08, K02-R09, K02-R10, K02-R13, K02-R15, K02-R16, K02-R17, K02-R19, K02-R20, K02-R21 |
| `tests/run-fuzz.sh` | `wirefuzz` against a wimpd built with sanitizers (`make check-wimpd`) | K02-R01, K02-R15 |
| `tests/layertest.cpp` (`layertest`) | Reads the layer list as a presenter does and compares the assembled screen pixel for pixel with `WD_CTL_SHOT`; checks pointer shapes | K02-R22, K02-R26 |
| `tests/keytest.cpp` (`keytest`) | Key delivery order | K02-R24 |
| `tests/nullpacetest.cpp` (`nullpacetest`) | Null-event pacing and `Wimp$NullPace` | K02-R25 |
| `make tsan`, `tests/run-tsan.sh` | ThreadSanitizer over wimpd, `wimptest`, `surftest`, `composebench`, `layertest` and `robusttest` | K02-R07, K02-R12, K02-R26 |
| `tests/ipcbench.c` | Round-trip costs of candidate transports | [Limits and performance](#134-costs) |

K02-R11, K02-R18 and K02-R28 are met by construction in `proto/wire.cpp` and checked by review rather than by a dedicated test.

## 15. Known limitations

- Errors from requests sent without a reply arrive late, at the next poll or `wimp_sync()`. Only the last 16 are kept, and older ones are lost.
- Redraws do not travel in the ring, so each redraw costs one `WD_POLL` round trip. A redraw with more than 2048 rectangles becomes one bounding box.
- `ring_take()` bounds its copy to one record's size but advances `tail` by whatever length it finds. It trusts wimpd's lengths, because only wimpd and the task can write the ring.
- A reply whose `seq` or type does not match makes `request()` return `WE_BAD_REQUEST` without bringing the stream back into step.
- `mirror_window()` gives up after 100000 tries and reports the window as absent if wimpd stays mid-write.
- A ring holds 992 events. Past that, events wait in wimpd up to 4096, and then the task is closed.
- Gating by task name proves nothing about who asks.
- On macOS shared memory cannot be sealed, the mirror is protected only by its read-only descriptor, and `pin_desktop_cpu()` does nothing.
- `WD_AUTOSCROLL`'s icon bit (bit 3) is not implemented.
- A packet is at most 64 KB, so large data is split (Wimp_TransferBlock) or passed as shared memory (sprite areas).
- The wire version must match exactly. Fields at the end of a shared structure are read only where the structure's size covers them: libriscos reads `look[]` only if `mirror_size` covers it, and a presenter reads `blank` and the fields after it only if the table is long enough.
- `wd_poll {mask, idle_ms}` is defined, but the client sends `WD_POLL` with no payload and wimpd ignores any payload. The mask and the idle wait are applied inside the task.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), in particular [the shared state](../01-high-level-design.md#8-the-shared-state) and [how the parts work together](../01-high-level-design.md#7-how-the-parts-work-together)
- [The glossary](../glossary.md)
- [wimpd, the window server](K01-wimpd.md): the server end of every request
- [libriscos: the Wimp client library](K03-libriscos-wimp.md): the client end, the outbox and Wimp_Poll
- [The SWI layer and the 32-bit-clean process](K05-swi-layer.md): `wimp_request_busy` and the fault handler
- [The Wimp and VDU on RISC OS blocks](K06-swi-wimp-vdu.md): how RISC OS blocks become these payloads
- [The presenter and the displays](K11-presenter-display.md): the reader of the layer list and GPU layers
- [roslin-init and the machine](K12-init.md): the socket path and wimpd's exit statuses
- [Build, packaging and test system](K20-build-test.md): `lib.a`, `tests/suites.tab` and the sanitizer runs
- [Task Manager, Free, Pinboard and the Hourglass](../minor/M01-desktop-tasks.md): `WD_ENUM_TASKS`, `WD_SHUTDOWN` and `WD_HOURGLASS`
- [The game pane](../minor/M07-gamepane.md): a user of GPU layers
