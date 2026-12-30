# libriscos, the Wimp client library: specification

The Wimp client library is the task side of the ROSLIN Wimp: the part of
libriscos that every ROSLIN desktop program links in to become a Wimp
task of wimpd. It keeps the task's icons, edits its writable icons,
applies the button-type rules, runs Wimp_Poll inside the task, makes null
events, draws the task's windows into shared surfaces, and shows the
Wimp's error box. It sends requests to wimpd over one Unix stream socket,
takes events from a ring in shared memory, and reads wimpd's read-only
mirror. A small second part, the control connection, lets tests and tools
drive the desktop without being tasks. This document states what the
library shall do, in EARS (section 3.1), one behaviour to a requirement.

It sits under [K03, libriscos: the Wimp client
library](../../../ROSLINSPEC/key/K03-libriscos-wimp.md), which is the design
and states the requirements at a higher level (K03-Rnn). Every
requirement here refines one of K03's, and says which, or covers a
behaviour K03 describes without a requirement. wimpd's side of every
request is in [wimpd/spec.md](../../wimpd/spec.md), and this document
does not repeat it.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the client state, windows, the outbox, requests, the mirror's readers, the poll, null pacing, filters, poll words, icons and writable icons, surfaces and redraw, painting, menus, messages, data transfer, the error box, late errors, wimpd going, system variables, sprites, the icon bar, pointer and drags, private windows, the pointer's trail and the lens, the question about work not saved, the Task Manager's calls | `libriscos/wimp.cpp` |
| the public C interface and the C++ hooks (`riscos::Mirror`, painters, print targets, `draw_window_work()`) | `libriscos/riscos_wimp.h` |
| the Task Manager's calls, their block and flags | `libriscos/riscos_taskmanager.h` |
| the pointer's trail and the lens | `libriscos/riscos_stroke.h` |
| the question about work not saved and the answer to a shutdown | `libriscos/riscos_unsaved.h` |
| the control connection | `libriscos/ctl.cpp`, `libriscos/riscos_ctl.h` |

Out of scope: the wire format, the ring, the surface and the mirror as
structures, and the helpers in `proto/wire.cpp`
([K02](../../../ROSLINSPEC/key/K02-wimp-protocol.md)); wimpd's handling of
each request ([wimpd/spec.md](../../wimpd/spec.md)); the register layer
that turns SWIs and RISC OS blocks into these calls
([K05](../../../ROSLINSPEC/key/K05-swi-layer.md),
[K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md)); the look, which draws
work areas, icons, menus and text
([K10](../../../ROSLINSPEC/key/K10-gfx-look.md)); `ro_host_file()`
([K04](../../../ROSLINSPEC/key/K04-libriscos-os.md)); the rest of a quit that
saves, in `libriscos/unsaved.c`; the clipboard, in `libriscos/clip.c`
(K03 8.10); and the fault handler in `libriscos/lowmem.c`, which reads
`wimp_request_busy`.

## 2. Terms

K03 1 and the glossary define task, icon, indirected, caret, null event,
poll word, recorded message, mirror, event ring, surface, late error,
outbox, kick, look, OS unit, work area and furniture. This document adds:

| term | meaning |
|---|---|
| the library | `libriscos/wimp.cpp` in one process, with its global `C` |
| a request sent without waiting | a request queued in the outbox with `WD_NOREPLY`, which wimpd does not answer |
| a replied request | a request sent by `request()`, which waits for its reply |
| a kept event | an event that came for another window while the error box was up, given after the box closes |
| a self-sent event | an event of reason 2 to 16 that the task sent to itself |
| a quick null | a null event from which the task polled again within 500 us |
| the private connection | the socket that variable, IconSprites and task-list requests use before the program is a task |
| a writable icon | an icon of button type 14 or 15 that is neither shaded nor deleted |
| gone | wimpd has gone: a send or receive on the socket failed, or the socket was found at its end |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the library unless a requirement names a call or
`riscos::ctl`.

### 3.2 Numbers and traces

A requirement is numbered `LW-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K03 requirement it refines, or "K03 n.n" for the section
that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R02 | no memory is writable by two processes outside the shared state |
| HLD-R03 | shared state has a guard of its own |
| HLD-R04 | a fault ends one program and no other |
| HLD-R05 | wimpd never waits for a task |
| HLD-R06 | no task waits for another without limit |
| HLD-R08 | a task draws its own windows' contents |
| HLD-R09 | events reach a task in the Wimp's order |
| HLD-R12 | control requests need leave |
| HLD-R13 | one set of system variables |
| HLD-R14 | the register layer translates RISC OS blocks |
| HLD-R16 | when wimpd ends, a task ends with status 71 unless it asked to be told |

## 5. Requirements

### 5.1 Joining and leaving the desktop

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R01 | X | If `wimp_initialise()` is called while the task's socket is open, then it shall return `WE_BAD_REQUEST`. | K03 5.1 |
| LW-R02 | U | The library shall connect to the socket named by `$ROSLIN_WIMPD` or, when that is unset or empty, to `/run/roslin/wimp/sock` on Linux and `/tmp/roslin-wimpd.sock` on a Mac. | K03-R01 |
| LW-R03 | X | If no wimpd answers on that socket, then `wimp_initialise()` shall return `WE_NO_TASK`. | K03-R01 |
| LW-R04 | X | If wimpd accepts the connection and then closes it, or a send or receive fails, before `wimp_initialise()` has finished, then `wimp_initialise()` shall return `WE_NO_TASK` and shall not end the program. | K03-R01 |
| LW-R05 | E | When `wimp_initialise()` starts, the library shall call `faultid_install()` with the task's name and pin the thread to `$ROSLIN_DESKTOP_CPU` where Linux allows it. | K03 8.1 |
| LW-R06 | U | `WD_INITIALISE` shall carry `WD_VERSION` (8), the decimal start token from `$ROSLIN_START_TOKEN` (0 when unset), and the name in at most 64 bytes. | K03 8.1 |
| LW-R07 | X | If wimpd refuses `WD_INITIALISE`, then `wimp_initialise()` shall return wimpd's error; if the reply is shorter than `wd_init_reply` or carries no descriptor, `WE_NO_TASK`. | K03 5.1 |
| LW-R08 | U | The library shall map the mirror read-only, at the size the reply gives. | K03-R02 |
| LW-R09 | X | If the mirror cannot be mapped, then `wimp_initialise()` shall return `WE_NO_TASK`. | K03 5.1 |
| LW-R10 | U | The library shall take the surface size from the reply, or the screen size when the reply gives 0. | K03 8.1 |
| LW-R11 | U | The library shall look for `Themes`, `Wimp` and `Fonts` under `$ROSLIN_RES`, or under `ROSLIN_DEFAULT_RES` when that variable is unset or empty. | K03 11 |
| LW-R12 | E | When the look is loaded, the library shall lay the user's look lines from the mirror over the theme, only when the mirror is long enough to hold them, and load again the task's icon sprite files, own areas and pool slots. | K03 8.1 |
| LW-R13 | X | If the theme fails to load, then the library shall print `libriscos: theme X: ERR` on standard error and go on without a loaded look. | K03 10 |
| LW-R14 | E | When the mirror is mapped, the library shall send `WD_OPEN_RING`, map the ring read-write, and return `WE_NO_ROOM` if either fails. | K03 8.1 |
| LW-R15 | X | If `wimp_initialise()` fails after it has connected, then the library shall close the socket, so that the program is not a task and may try again. | K03 8.1 |
| LW-R16 | E | When `wimp_close_down()` is called, the library shall send `WD_CLOSEDOWN` and wait, unmap the ring and every surface, forget its windows, kept and self-sent events, RAMFetch buffers and the recorded message last given, close the socket and clear `gone` and `closing`. | K03 5.1 |
| LW-R17 | U | A close-down sent to a wimpd that has gone shall not end the program. | K03 8.13 |
| LW-R18 | E | When `wimp_close_down()` completes, the library shall also unmap the mirror and forget that the task has polled, so that a later `wimp_initialise()` starts a new task afresh. | K03 8.1 |
| LW-R19 | U | `wimp_is_task()` shall be 1 only while the socket is open and wimpd has not gone, `wimp_current_task()` shall give the task's handle or 0, and `wimp_task_name()` shall give `""` before the program is a task. | K03 5.1 |
| LW-R20 | E | When `wimp_start_task()` is called, the library shall send `WD_START_TASK` with the command, and with the program's own `Obey$Dir` when it has one, wait for the reply, and store the child's handle when the reply carries one. | K03 5.1 |
| LW-R21 | U | `wimp_server_pid()` shall give the process number of the socket's peer, or 0 when the program is not a task or wimpd has gone. | K03 5.1 |
| LW-R22 | U | The task's socket shall be close-on-exec, and no send on it shall raise `SIGPIPE`. | K03 12 |
| LW-R23 | U | The library shall hold one task per process, and every call shall come from the thread that called `wimp_initialise()`. | K03 9 |

### 5.2 Requests and the outbox

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R30 | U | The library shall queue a request sent without waiting in the outbox, with the next sequence number and `WD_NOREPLY`. | K03-R09 |
| LW-R31 | E | When a request is queued and the outbox then holds more than 32768 bytes, the library shall send the outbox. | K03-R09 |
| LW-R32 | U | The library shall send the outbox before every replied request and before the task waits in the poll. | K03-R09 |
| LW-R33 | E | When the outbox is sent and an icon has come, gone or changed, the library shall first queue the pointer zones of every window whose zones changed. | K03 8.2 |
| LW-R34 | X | If sending the outbox fails other than with `EINTR`, then the library shall clear the outbox and treat wimpd as gone. | K03 8.2 |
| LW-R35 | U | A replied request shall send the outbox, then its own packet with any descriptors, then read packets, skipping kicks, until a reply comes. | K03 8.2 |
| LW-R36 | X | If a reply's sequence number or type is not the request's, then the library shall close any descriptor it brought and return `WE_BAD_REQUEST`. | K03 10 |
| LW-R37 | E | When any reply comes, the library shall count every request sent without waiting as answered, because wimpd handles a task's requests in order. | K03 9 |
| LW-R38 | U | The library shall send without waiting only these: open, close, nested open, force redraw, set extent, set title, set caret, send message, redraw done, polled, process key, pointer zones, private window, track pointer, the type 0 drag box of `dragasprite_stop()`, and the empty tree that closes a menu after a choice; every other request shall wait for its reply. | K03 8.2 |
| LW-R39 | X | If an open, close, nested open, set extent or set title names a window that is not the task's, then the call shall return `WE_NOT_OWNER` for another task's window and `WE_BAD_HANDLE` for any other handle, and queue nothing. | K03-R10 |
| LW-R40 | U | A force redraw, set caret or message to a window shall accept any task's window, and return `WE_BAD_HANDLE` for a handle that is no window. | K03-R10 |
| LW-R41 | X | If a request would make a packet longer than `WD_MAX_PACKET` (65536 bytes), then the library shall return `WE_BAD_REQUEST` without sending it. | K03 13 |
| LW-R42 | X | If a program that is not a task makes a call that needs wimpd, then the call shall return `WE_NO_TASK` and queue nothing. | K03 10 |
| LW-R43 | X | If a reply's body is shorter than the call reads from it, then the call shall return `WE_BAD_REQUEST`. | K03 10 |
| LW-R44 | U | `wimp_request_busy` shall be non-zero while the outbox is being sent or a replied request is being sent or waits for its reply. | K03-R27 |
| LW-R367 | E | When a request is sent and a window's state as private has changed, the library shall first send `WD_PRIVATE` for it. A window is private when a live text icon's validation has a `D<character>` command, or when `wimp_private()` says so. | docs/CAPTURE.md 3.1 |

### 5.3 Reading the mirror

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R50 | U | The library shall read more than one field of the mirror only between two equal, even values of its `seq`, loaded with acquire ordering and fenced, trying again when they differ. | K03-R03 |
| LW-R51 | U | A reader shall try at most 100,000 times, yield the processor after 64 tries, sleep 50 us a try after 1000, and every 2000 tries past 1000 look whether wimpd has gone. | K03 9 |
| LW-R52 | X | If every try was overlapped by a write, then a call that reads the mirror shall return `WE_BAD_REQUEST`, or `WE_BAD_HANDLE` where it looks for a window. | K03 9 |
| LW-R53 | E | When a call is about to read the mirror and a queued request may change it, the library shall first make a `WD_SYNC` round trip. | K03 8.2 |
| LW-R54 | U | An open, close, nested open, set extent, set caret or menu window request shall mark the mirror as possibly changed. | K03 8.2 |
| LW-R55 | U | The library shall bound every count it reads from the mirror (`nwindows`, `niconbar`, `menu_levels`) by the size of the array it indexes. | K03 7.5 |
| LW-R56 | E | When `wimp_get_window_state()` is called, it shall give the window's visible area, scroll offsets, flags, open bit (flag bit 16, set for an open child even while its parent is closed) and the handle of the top-level window in front of it in the stack, or -1 at the front. | K03 5.6 |
| LW-R57 | U | `wimp_get_window_state()` shall set flag bit 17 only when the window is in the stack and no open top-level window in front of it overlaps its outline, and flag bit 20 only when it is in the stack and it, or a window nested in it, has the input focus. | K03 5.6 |
| LW-R58 | X | If the window is not in the mirror, then `wimp_get_window_state()` and `wimp_get_window_outline()` shall return `WE_BAD_HANDLE`. | K03 5.6 |
| LW-R59 | E | When `wimp_get_window_info()` is called for a window of the task, it shall give the local definition with the live visible area, scroll offsets, window in front, flags and extent laid over it, and the number of icons, deleted ones included. | K03 5.6 |
| LW-R60 | X | If `wimp_get_window_info()` names a window that is not the task's, then it shall return `WE_BAD_HANDLE`. | K03 5.6 |
| LW-R61 | E | When `wimp_get_pointer_info()` is called and a menu level is under the pointer, it shall give the handle `0x7E000000` plus the level and the item as the icon. | K03 8.5 |
| LW-R62 | E | When the mirror puts the pointer over the icon bar, or no window holds the pointer, `wimp_get_pointer_info()` shall give window -2 and the icon bar icon under the pointer, or -1 for the bar's background. | K03 8.5 |
| LW-R63 | U | `wimp_get_pointer_info()` shall otherwise give the front-most window whose outline holds the pointer, a nested child counting only inside its parent's visible area, and a top-level backdrop window only when it is wimpd's pointer window. | K03 8.5 |
| LW-R64 | U | Over a window that is wimpd's pointer window, `wimp_get_pointer_info()` shall give the furniture part the mirror names as the icon. | K03 8.5 |
| LW-R65 | U | Over the work area of a window of the task, `wimp_get_pointer_info()` shall give the highest-numbered live icon under the pointer, and over another task's work area icon -1. | K03 8.5 |
| LW-R66 | E | When `wimp_get_caret_position()` is called, it shall give the focus window when it is the task's, with the local caret icon and index, and -1 for each otherwise. | K03 5.6 |
| LW-R67 | U | `wimp_get_caret()` shall give the x, y and height last given to `wimp_set_caret_position_at()` when the caret is in that window, and 0, 0 and -1 otherwise. | K03 5.6 |
| LW-R68 | S | While this task does not own the open menu tree, `wimp_get_menu_state()` shall give -1 in every entry. | K03 8.8 |
| LW-R69 | E | When `wimp_get_menu_state()` is called with flag bit 0 clear, it shall give the item highlighted at each menu level, at most 9, then -1. | K03 8.8 |
| LW-R70 | E | When `wimp_get_menu_state()` is called with flag bit 0 set, it shall give the path to the item at the window and icon given, matching a dialogue-box level by its visible area's x0 and y1. | K03 8.8 |
| LW-R71 | X | If a level above the end of the path has nothing highlighted, then `wimp_get_menu_state()` shall give -1 in every entry. | K03 8.8 |
| LW-R72 | E | When `wimp_mirror_copy()` is called, it shall copy the mirror between two equal, even `seq` values, zero what a shorter mirror lacks, give zeros and `WE_NO_TASK` when the program is not a task, and `WE_BAD_REQUEST` with the last copy when every try was overlapped. | K03 5.6 |
| LW-R73 | E | When `wimp_screen_size()` is called before the program is a task, it shall ask wimpd for the current mode once and give its size, or 0 by 0 if that fails. | K03 5.6 |
| LW-R74 | U | `wimp_get_furniture()` shall estimate the furniture's sizes from the outline and the visible area, with reserved and gap words 0. | K03 15 |
| LW-R75 | U | `wimp_read_palette()` shall give a fixed table of the 16 Wimp colours, the border and the pointer's three colours, each with its 256-colour GCOL number in the low byte. | K03 15 |
| LW-R368 | E | When `wimp_last_release()` is called, it shall give a count of the releases seen on work areas, and the place of the last one, returning 1 when that was not over the window named. | K03 5.6 |
| LW-R369 | U | `wimp_can_update()` shall be 1 only when the window is open, no redraw is due or being drawn, and the newest frame was drawn at the window's present size and scroll offsets. | K03 5.5 |
| LW-R370 | U | `wimp_iconbar_top()` shall give the top of the icon bar's strip, in OS units from the foot of the screen. | K03 5.6 |

### 5.4 The poll

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R80 | U | `wimp_poll()` shall give events in this order: kept events, self-sent events, the ring's events in the order wimpd wrote them, a redraw, a poll word, a click on an icon of button type 1, a null event. | K03-R06 |
| LW-R81 | E | When the task polls for the first time, the library shall queue `WD_POLLED` with `first` set. | K03 8.1 |
| LW-R82 | E | When the task polls after it was given a recorded message, and no error box is up, the library shall queue `WD_POLLED` with that message's reference. | K03 8.9 |
| LW-R83 | E | When a poll begins, the library shall send the outbox and then store the ring's tail in `entry_tail` with release ordering. | K03 8.3 |
| LW-R84 | E | When a poll begins after a menu choice was given and the task has not made its menu again, the library shall queue an empty `WD_CREATE_MENU`. | K03-R15 |
| LW-R362 | E | When a key is taken that wimpd gave to a window from which the task has since moved the caret to another of its windows, and that one has the caret, the poll shall give the key for that window, with its caret. | K01-R08 |
| LW-R85 | S | While the error box is up, the poll shall give no kept and no self-sent event. | K03 8.11 |
| LW-R86 | X | If a kept event's reason is one the mask excludes, then the poll shall not give it, and shall pass on a kept recorded message at once. | K03-R06 |
| LW-R87 | E | When a self-sent event's turn comes and the mask excludes its reason, the poll shall drop it. | K03 8.3 |
| LW-R88 | U | The library shall read the ring's `head` with acquire ordering and write its `tail` with release ordering. | K03 9 |
| LW-R89 | X | If a ring record's length is not that of one event record, or would take the tail past the head, or the ring's size is 0, then the library shall not use the record and shall treat wimpd as gone. | K03 7.5 |
| LW-R90 | E | When a `WR_MENU_TEXT` is taken from the ring, the library shall copy its text into the item's buffer, up to the buffer's size less 1 and a terminating zero, and not give the event. | K03 8.3 |
| LW-R91 | X | If a `WR_MENU_TEXT` names an older tree, or a node or item that the tree does not have, then the library shall drop it. | K03 7.4 |
| LW-R92 | E | When a Lose_Caret or Gain_Caret names a window of the task whose caret is in an icon, the library shall write the local caret icon and index into the event, record whether the caret is lost, and redraw the caret's icon. | K03 8.3 |
| LW-R93 | E | When a recorded message comes that the mask excludes, the library shall queue `WD_POLLED` with its reference at once. | K03 8.3 |
| LW-R94 | E | When a key that is not a hot key comes for a window of the task, the library shall fill in the icon and index from the local caret. | K03 8.3 |
| LW-R95 | E | When a key is given, the library shall remember its chain and caret for `wimp_process_key()` until the next poll. | K03 8.3 |
| LW-R96 | E | When a Gain_Caret comes for a window whose Gain_Caret the library already gave before a click, the library shall drop it. | K03 8.3 |
| LW-R97 | E | When a click put the caret into a window that did not have the focus, the poll shall give Gain_Caret for that window first and keep the click for the next poll. | K03 8.3 |
| LW-R98 | E | When a menu choice is given, the library shall record that a choice was made and whether the tree was kept open. | K03 8.3 |
| LW-R99 | E | When the ring's `redraw_seq` differs from the value last seen, the library shall send `WD_POLL` and give a redraw reply with its rectangles, or else record the value as seen and look again. | K03 8.3 |
| LW-R100 | X | If a `WD_POLL` reply is shorter than one event, then the poll shall return `WE_BAD_REQUEST`. | K03 8.3 |
| LW-R101 | U | The library shall use no more of a redraw's rectangles than its reply holds, whatever `nrects` says. | K03 7.5 |
| LW-R102 | E | When no ring event or redraw is due, a poll word is non-zero and reason 13 is not masked, the poll shall give reason 13. | K03 5.4 |
| LW-R103 | E | When nothing else is due, clicks are not masked and the mirror puts the pointer over the work area of a window of the task, on a live, unshaded icon of button type 1, the poll shall give a click with buttons 0 on that icon. | K03 8.3 |
| LW-R104 | E | When a null is due and a request sent without waiting is unanswered, the poll shall complete a `WD_SYNC` round trip and look again before it gives the null. | K03-R07 |
| LW-R105 | U | The library shall make every null event inside the task, with no request to wimpd. | K03-R08 |
| LW-R106 | E | When a null is to be given, the library shall first look whether wimpd has gone, at most once every 100 ms. | K03 8.3 |
| LW-R107 | S | While nothing is due, the poll shall store 1 in the ring's `sleeping` with sequential consistency, read `head` and `redraw_seq` again and stop sleeping if either changed, and otherwise wait in `poll()` on the socket and the poll words' descriptors until the null is due. | K03 9 |
| LW-R108 | E | When the wait ends, the library shall store 0 in `sleeping`, and read a waiting kick. | K03 8.3 |
| LW-R109 | E | When `wimp_poll_idle()` is called with a time, the poll shall give no null sooner than that many milliseconds after the call. | K03 5.4 |
| LW-R110 | E | When a redraw comes for a window with auto-redraw on, `wimp_poll_given()` shall draw it itself and go on polling. | K03 8.3 |
| LW-R111 | E | When `wimp_poll_given()` returns an event, outside a filter, the library shall bring the task's writable icon buffers into step. | K03 8.3 |
| LW-R112 | E | When `wimp_poll()` or `wimp_poll_idle()` gives a message of reason 17, 18 or 19 with action 2 to 5 or `0x80145`, a size of 48 to 256, and a file name at data offset 24 that does not start with `/`, it shall replace the name by `ro_host_file()`'s Linux path, using the file type at data offset 20. | K03-R18 |
| LW-R113 | E | When it replaces a name, the library shall set the message's size to `(44 + n + 1 + 3) & ~3`, n being the new name's length. | K03 8.3 |
| LW-R114 | U | `wimp_poll_given()`, which the register layer uses, shall give file names as they were sent. | K03-R19 |
| LW-R115 | U | `wimp_message_names_file()` shall be true for actions 2 to 5 and `0x80145`, and false for every other. | K03 5.4 |
| LW-R116 | O | Where `$ROSLIN_KEY_TRACE` is set to anything but `wimpd`, the library shall print each key event as the task takes it. | K03 11 |
| LW-R371 | E | When `wimp_draw_due()` is called and no error box is up, the library shall complete a `WD_SYNC` round trip before each redraw it takes, give at most 64 redraws, and take no other event. | K03 5.4 |
| LW-R372 | E | When the function given to `wimp_draw_due()` answers 0 to a redraw, the library shall give that redraw at a later poll. | K03 5.4 |

### 5.5 Null pacing

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R120 | S | While pacing is on, a poll with no idle time and nulls not masked, after 4 or more quick nulls in a row, shall give its null no sooner than one pacing interval after the last null. | K03-R23 |
| LW-R121 | U | A null shall count as quick when the task polls again within 500 us of being given it; a slower return shall reset the count. | K03 8.4 |
| LW-R122 | U | The pacing interval shall be 5 ms, or `Wimp$NullPace` in milliseconds or as `<n>Hz`, 0 turning pacing off and a value above 1000 ms being taken as 1 s. | K03 8.4 |
| LW-R123 | U | The library shall read `Wimp$NullPace` when pacing starts and then at most once every 500 ms, and use the default when it does not start with a digit. | K03 8.4 |
| LW-R124 | U | Pacing shall delay only the null: a ring event, a redraw or a poll word shall end the wait at once. | K03-R24 |
| LW-R125 | U | Pacing shall be off until `wimp_pace_nulls()` turns it on. | K03 5.4 |
| LW-R126 | U | `wimp_null_counts()` shall give the nulls given and how many of them were given under pacing. | K03 5.4 |
| LW-R127 | E | When `wimp_bench_null_polls(n)` is called, it shall poll n times with nothing masked and give the mean time of a poll in microseconds. | K03 5.4 |
| LW-R363 | U | `wimp_trail_read()` shall copy the trail's points from the number given, in order, and move the number past them; points that wimpd may have written over shall be passed over, never given wrong. | K02 7.5 |
| LW-R364 | S | While `wimp_track_pointer(1)` is in force, a poll with no idle time and nulls not masked shall give its null as soon as the trail has a new point, but no sooner than 2 ms after the last null; with no new point the pacing interval shall hold. | K02 7.5 |
| LW-R365 | U | `wimp_trail_next()` and `wimp_track_pointer()` shall return 0 when wimpd keeps no trail. | K02 7.5 |
| LW-R366 | U | `wimp_lens()` shall send `WD_LENS` and put the lens as made in the caller's block, and `wimp_lens_pick()` shall send `WD_LENS_PICK`. | K01 8.19.4 |

### 5.6 Filters and poll words

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R130 | E | When the task polls with filters registered, the library shall run each pre-filter in order of registration with the mask and the time left, and poll with the mask and time they give. | K03 8.3 |
| LW-R131 | E | When a post-filter claims an event, the library shall drop it and poll again. | K03 8.3 |
| LW-R132 | E | When a null comes that the task masked, or before the task's own idle time, the library shall drop it and poll again. | K03 8.3 |
| LW-R133 | U | A poll made from inside a filter shall not be filtered. | K03 8.3 |
| LW-R134 | X | If a filter is deregistered that is not registered with that function and context, then the call shall return `WE_BAD_HANDLE`. | K03 5.4 |
| LW-R135 | E | When `wimp_poll_word()` is called with a word already registered, the library shall replace its entry, and remove it when the descriptor is -1 and the function null. | K03 5.4 |
| LW-R136 | E | When a poll word's descriptor is readable, the library shall call its function inside the poll, for at most 64 rounds a poll. | K03 8.3 |
| LW-R137 | E | When a descriptor is at its end, or closed under the library, the library shall stop watching it and keep the word. | K03 8.3 |
| LW-R138 | E | When a poll word's function takes nothing from a readable descriptor, or the word has no function, the library shall not wait on that descriptor until the next poll. | K03 8.3 |

### 5.7 Local fix-ups and the click rules

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R140 | E | When a RAMTransmit names a buffer the task offered with `wimp_ram_fetch()`, the library shall take its bytes with `WD_TRANSFER_TAKE` until the total is in, never past the length recorded, before the task sees the message. | K03-R20 |
| LW-R141 | E | When it has taken them, the library shall set data word 1 to the smaller of the count sent and the bytes taken, and forget the buffer. | K03 8.10 |
| LW-R142 | E | When a RAMFetch of the task's comes back unanswered, the library shall forget its buffer. | K03 8.5 |
| LW-R143 | E | When a redraw is given, the library shall store its visible area and scroll offsets in the window's definition. | K03 8.5 |
| LW-R144 | E | When a click comes for a window of the task, the library shall find the highest-numbered live icon under the pointer from the mirror's visible area and scroll offsets. | K03 8.5 |
| LW-R145 | E | When SELECT or ADJUST is first pressed on a writable icon, the library shall place the caret in it at the nearest character, and give Gain_Caret first when the focus was elsewhere. | K03 8.5 |
| LW-R146 | E | When a HelpRequest (`0x502`) with icon -1 names a window of the task, the library shall fill in the icon under the pointer. | K03 8.5 |
| LW-R147 | E | When Message_WimpThemeChanged (`0x53D00`) comes from sender 0, the library shall load the look again with the theme it names. | K03-R29 |
| LW-R148 | E | When Message_ModeChange (`0x400C1`) comes from sender 0, the library shall take its screen size when both sides are positive and within the surface size. | K03-R29 |
| LW-R149 | X | If a theme or mode change message comes from a sender other than 0, then the library shall not act on it. | K03-R29 |
| LW-R150 | U | A click's button type shall be bits 12 to 15 of the icon's flags, or of the window's work area flags when no icon is hit, a work area of type 15 counting as type 10. | K03-R12 |
| LW-R151 | E | When an auto-repeat comes, the library shall give it only for type 2 on an unshaded icon. | K03-R12 |
| LW-R152 | E | When a release comes, the library shall give it only for types 4 and 7. | K03-R12 |
| LW-R153 | E | When a release comes on the unshaded icon that was pressed, the library shall deselect it for type 4, and for type 7 unless it was dragged. | K03 8.5 |
| LW-R154 | U | A MENU click shall always be given. | K03 8.5 |
| LW-R155 | E | When a drag comes, the library shall give it only for types 6, 7, 8, 10, 11, 12 and 14. | K03 8.5 |
| LW-R156 | E | When the first click of SELECT or ADJUST comes on an unshaded icon of type 4, 5, 7, 8 or 11, the library shall select it as the Wimp does: toggle an icon in no selection group, select an icon in a group and deselect the group's others, and toggle alone an icon with bit 10 under ADJUST. | K03 8.5 |
| LW-R157 | U | A single click shall give nothing for types 0 and 15, wait for the release for types 4 and 7, give only the double click for types 5, 8 and 12, give the first click as the button times 256 and a double as the button for type 10, and give the button for the others. | K03-R12 |
| LW-R158 | E | When a click names no window of the task, the library shall drop its releases and auto-repeats and give the rest unchanged. | K03 8.5 |
| LW-R373 | E | When Message_LanguageChanged comes, the library shall call the program's language hook if it has one. | docs/LANGUAGE.md |

### 5.8 Icons and writable icons

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R160 | U | A task's icons shall be held only in that task's process, and no icon shall be sent to wimpd. | K03-R04 |
| LW-R161 | E | When an icon is created in a window of the task, the library shall give it the number of the lowest deleted icon, or the next number, forget any buffer the old icon had, and queue no redraw. | K03 5.3 |
| LW-R162 | X | If an icon call names a window that is not the task's, or an icon number outside the window's, then it shall return `WE_BAD_HANDLE`. | K03 5.3 |
| LW-R163 | E | When an icon is created that names a sprite, the library shall fetch new files of the Wimp's pool, at most once every 500 ms. | K03 8.12 |
| LW-R164 | E | When an icon is deleted, the library shall mark it `IF_DELETED`, keep the other icons' numbers, redraw its box, forget its buffer and take the caret out of it. | K03 5.3 |
| LW-R165 | E | When an icon is moved, the library shall redraw its old box and its new one. | K03 5.3 |
| LW-R166 | E | When an icon's state is set, the library shall read its buffer again, clear the flags given and then toggle those given, and redraw the icon. | K03 5.3 |
| LW-R167 | E | When an icon's text is set, the library shall replace it with at most 255 characters, keep the caret's index within the text, and redraw the icon. | K03 5.3 |
| LW-R168 | E | When `wimp_which_icon()` is called, it shall list at most max - 1 live icons whose flags match the mask and value, then -1, and return the number listed. | K03 5.3 |
| LW-R169 | E | When `wimp_icon_buffer()` is called, the library shall tie the icon to the buffer, or end the tie when the buffer is null. | K03 5.3 |
| LW-R170 | U | The library shall read an icon's buffer up to its first control character, at most the buffer's size for a writable icon and 255 characters otherwise. | K03 8.6 |
| LW-R171 | E | When a poll gives an event and the user has typed into a writable text icon with a buffer, the library shall write the text into the buffer, at most its size less 1, ended by the buffer's own terminator, or CR when it has none. | K03-R14 |
| LW-R172 | E | When a poll gives an event and the task has changed a writable icon's buffer, the library shall copy the buffer into the icon. | K03-R14 |
| LW-R173 | E | When `wimp_set_icon_state()` or `wimp_force_redraw()` of a window is called, the library shall read that window's icon buffers again; when a window is opened, its title buffer and its buffers that are not writable. | K03 8.6 |
| LW-R174 | U | The library shall edit a writable icon's text only while the caret is in it. | K03-R13 |
| LW-R175 | E | When Backspace (`0x08`) or Delete (`0x7F`) is typed in a writable icon, the library shall delete the character before or after the caret. | K03-R13 |
| LW-R176 | E | When `0x18C` or `0x18D` is typed, the library shall move the caret left or right; `0x1E` or `0x1AC`, to the start; `0x18B` or `0x1AD`, to the end. | K03 8.6 |
| LW-R177 | E | When Ctrl-U (`0x15`) is typed, the library shall clear the text. | K03 8.6 |
| LW-R178 | E | When a character from `0x20` to `0xFF` other than `0x7F` is typed that the icon's `A` validation command allows, the library shall insert it at the caret while the text stays within 255 characters and, with its terminator, within the task's own buffer. | K03-R13 |
| LW-R179 | E | When any other key is typed, or a character the `A` command refuses, the library shall give the key to the task. | K03-R13 |
| LW-R180 | E | When a key edits an icon, the library shall redraw it, and also give the task the key when the `K` validation command has `N`, or has `D` and the key deleted. | K03 8.6 |
| LW-R181 | U | A click shall place the caret at the nearest midpoint between characters, measuring the text from 12 OS units in from the left, centred for a centred icon, or ending 12 OS units in from the right for a right-justified icon. | K03 8.6 |
| LW-R182 | U | The library shall read an icon's text and validation string only within their 256 and 128 bytes, whether or not they end in a zero. | K03 7.3 |
| LW-R183 | E | When pointer zones are sent, the library shall send for each window the `P<sprite>[,x,y]` commands of its live text icons, at most 64, with the active point clamped to 0 to 63, and only when the window's list has changed. | K03 8.12 |
| LW-R374 | E | When `wimp_caret_near()` is called for a writable icon of the task, the library shall place the caret at the nearest character to the x given in screen OS units, and return `WE_BAD_HANDLE` for any other icon. | K03 5.7 |

### 5.9 Redraw into a surface

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R190 | X | If `wimp_redraw()` is given an event that is not a redraw, then it shall return `WE_BAD_REQUEST`; a window that is not the task's or has no surface, `WE_BAD_HANDLE`. | K03 8.7 |
| LW-R191 | U | The area drawn shall be, in pixels, the smaller of half the visible width and half the surface width, and the same for the height, clipped to the union of the redraw's rectangles. | K03 8.7 |
| LW-R192 | E | When the area is empty or the look is not loaded, `wimp_redraw()` shall draw nothing and still queue `WD_REDRAW_DONE`. | K03 8.7 |
| LW-R193 | U | The library shall draw a window's work area, icons and caret in the task's own process, only into the surface buffer that is not on show. | K03-R05 |
| LW-R194 | E | When the back buffer is still pending, the library shall take it back by compare-and-swap on `state`, and draw into the old front buffer when wimpd showed the pending one first. | K03 8.7 |
| LW-R195 | E | When a redraw begins, the library shall copy from the other buffer the stale region less the area to be drawn, marking all of a buffer stale whose stride changed and copying nothing from a buffer with no frame. | K03 8.7 |
| LW-R196 | U | A redraw shall clear and tile the work area, but for a part that the window's coverer says it will cover, or start it clear for a backdrop window whose work area colour is 255, then call the engine painter if one is set, call the program's painter with the screen position of the work area's origin, and draw the live icons with the caret unless it is lost. | K03 8.7 |
| LW-R197 | E | When a redraw ends, the library shall write the buffer's width, height, frame number and stride (width times 4), the damage box of everything the other buffer lacks with its base frame (0 when the two sizes differ), and then the state word with release ordering, with `WD_SURF_PENDING` set. | K03 8.7 |
| LW-R198 | E | When a redraw ends, the library shall queue `WD_REDRAW_DONE` and call the redraw-done hook. | K03 8.7 |
| LW-R199 | E | When `wimp_set_auto_redraw()` names a window of the task, the library shall answer that window's redraws itself; otherwise it shall return `WE_BAD_HANDLE`. | K03 5.2 |
| LW-R200 | U | `wimp_create_window()` shall not take auto-redraw from window flag bit 4. | K03 15 |

### 5.10 Painting and the C++ hooks

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R205 | S | While a print target is set, the painting calls shall go to it with the coordinates they were given. | K03 5.12 |
| LW-R206 | S | While neither a painter runs nor a print target is set, the painting calls shall draw nothing. | K03 5.5 |
| LW-R207 | U | Painting colours shall be `&BBGGRR00`, and `wimp_paint_rect()` shall exclude the x1 and y1 edges. | K03 5.5 |
| LW-R208 | E | When `riscos::set_window_painter()` is called, the library shall call its painter before the program's in every redraw, and its done function after each redraw is handed back; `riscos::set_window_coverer()` sets the function that says whether that painter covers all that is drawn. | K03 5.12 |
| LW-R209 | E | When `riscos::draw_window_work()` is called, it shall draw the area with no background, the painter last given to `wimp_redraw()` at origin 0, 0, and the icons with no caret, returning `WE_BAD_HANDLE` for a window not the task's and `WE_BAD_REQUEST` with no look or no canvas. | K03 5.12 |
| LW-R210 | U | `riscos::paint_canvas()` shall give the canvas of the print target or of the painter that runs, and none at other times, and `riscos::paint_look()` the task's look. | K03 5.12 |
| LW-R357 | U | `wimp_paint_text()`, `wimp_text_width()` and `wimp_font_width()` shall take each byte as its Latin-1 character and draw and measure it as the hashes and widths recorded in the suite `rosapps-utf8` say. | K03 5.5 |
| LW-R358 | U | `wimp_paint_text_utf8()`, `wimp_text_width_utf8()`, `wimp_font_width_utf8()` and `wimp_font_glyphs_utf8()` shall read a valid UTF-8 sequence as its character and any other byte of &80 or more as its Latin-1 character, and stop at the first control character. | K03 5.5 |
| LW-R359 | U | For a character its font lacks, the UTF-8 calls shall take the glyph from Sidney, then Selwyn, then the drawn lines and blocks (U+2500 to U+259F), and else draw a hollow box, two cells wide for a wide character; a combining mark shall take no room. | K03 5.5 |
| LW-R360 | U | `wimp_font_width_utf8()` shall equal how far `wimp_paint_text_utf8()` moves, and `wimp_font_glyphs_utf8()` shall give the source, glyph and cells it draws for each character. | K03 5.5 |

### 5.11 Windows, the caret and keys

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R215 | E | When `wimp_create_window()` is called, the library shall wait for the reply, keep the definition, and map the window's surface for the life of the window, returning `WE_NO_ROOM` if it cannot. | K03 5.2 |
| LW-R216 | E | When `wimp_delete_window()` is called, the library shall wait for the reply, unmap the surface and forget the window. | K03 5.2 |
| LW-R217 | E | When a window of the task is opened, the library shall send a title changed in its buffer first. | K03 8.6 |
| LW-R218 | X | If a nested open names as parent the window itself, or a handle that is no window, then it shall return `WE_BAD_PARENT`; a parent of -1 or 0 shall make the window top-level. | K03 5.2 |
| LW-R219 | E | When a nested open has links bit 0 set, the library shall set the window's local flags to those given, keeping status bits 16 to 21. | K03 5.2 |
| LW-R220 | E | When `wimp_set_extent()` or `wimp_set_title()` is queued, the library shall also change the local definition, a title being cut to its field. | K03 5.2 |
| LW-R221 | E | When `wimp_title_buffer()` names a window of the task, the library shall read the title from that buffer at `wimp_force_redraw(-1)` and when the window is opened; otherwise it shall return `WE_BAD_HANDLE`. | K03 8.6 |
| LW-R222 | E | When `wimp_force_redraw()` is called with handle -1, the library shall send every changed indirected title first and ask for the whole screen. | K03 5.2 |
| LW-R223 | E | When the caret is set, with -1 turning it off, the library shall redraw the icon it leaves and the icon it enters, keep the icon and index locally, and remember x, y and height. | K03 5.7 |
| LW-R224 | E | When `wimp_process_key()` is called after a key was given, the library shall queue the key with that key's chain and caret, once; at any other time with chain 0. | K03 5.7 |
| LW-R375 | E | When `wimp_keyboard()` is called, it shall send `WD_KEYBOARD` and give the keyboard's state, in a program that is not a task too, and return `WE_BAD_REQUEST` for a text that does not fit its field. | docs/KEYBOARDS.md |
| LW-R376 | U | `wimp_key_character()` shall give the Unicode character of a key's code, from the character bits when it has them and else from the RISC OS byte, and 0 for a key that is no character. | docs/KEYBOARDS.md |
| LW-R377 | U | `wimp_keyboard_country()` shall give RISC OS's number for the keyboard's country, 0 for a country that has none and 1 when wimpd cannot be asked. | docs/KEYBOARDS.md |

### 5.12 Menus

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R230 | E | When `wimp_create_menu()` is given a tree, the library shall forget an earlier choice, list the tree breadth-first, each block once, and stop looking for further submenus once 64 nodes are listed. | K03 8.8 |
| LW-R231 | E | When a tree is made, the library shall raise the menu generation and send it in `WD_CREATE_MENU`, and wait. | K03 7.4 |
| LW-R232 | U | A node of height 0 shall be sent with height 44. | K03 8.8 |
| LW-R233 | U | A writable item (flag 4) with a buffer shall be sent with its buffer's text up to the first control character and a maximum length of the buffer's size less 1, and with its validation up to the first control character. | K03 8.8 |
| LW-R234 | E | When `wimp_create_menu()` is given `NULL` or `WIMP_CLOSE_MENU`, the library shall forget the tree and send an empty one, and wait. | K03 8.8 |
| LW-R235 | E | When `wimp_create_sub_menu()` is given a block that is not in the tree, the library shall add it and its submenus, stopping once 128 nodes are listed, send `WD_MENU_ADD` with the first new node and the generation, and then `WD_CREATE_SUB_MENU`. | K03 8.8 |
| LW-R236 | X | If wimpd refuses the addition, then the library shall remove the new nodes and return the error. | K03 8.8 |
| LW-R237 | E | When `wimp_create_sub_menu()` is given a block in the tree whose contents have changed since it was sent, the library shall send it again as a new node, and reuse a copy wimpd holds as it is now. | K03 8.8 |
| LW-R238 | X | If `wimp_create_sub_menu()` is given a block that is neither in the tree nor addable, then it shall return `WE_BAD_HANDLE`. | K03 8.8 |
| LW-R239 | E | When `wimp_create_sub_window()` is called, the library shall send the window's changed title and buffers, send `WD_CREATE_SUB_MENU` with node -1, and on success put the caret in its first writable icon. | K03 8.8 |
| LW-R240 | E | When `wimp_create_menu_window()` names a window of the task, the library shall forget an earlier choice, send the window's changed title and buffers, send `WD_MENU_WINDOW`, and on success put the caret at the end of the window's first writable, unshaded icon. | K03 8.8 |
| LW-R241 | X | If `wimp_create_menu_window()` names a window that is not the task's, then it shall return `WE_BAD_HANDLE`. | K03 8.8 |
| LW-R242 | U | `wimp_menu_warning_sub()` shall give the block of the node a MenuWarning names, or null for a window or a node not in the tree. | K03 5.8 |
| LW-R243 | U | `wimp_menu_chosen_with_adjust()` shall be true after a choice whose event said the tree was kept, until the next poll or until a menu is made again. | K03 8.8 |
| LW-R244 | U | `wimp_menu_height()` shall give the height of a menu's items as the look lays them out. | K03 5.8 |

### 5.13 Messages and data transfer

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R250 | E | When a message is sent, the library shall set its sender to the task and its `my_ref` to `(task << 20) \| (n & 0xFFFFF)`, n counting the task's messages. | K03-R16 |
| LW-R251 | E | When a message of reason 17, 18 or 19 passes its checks, the library shall queue it as `WD_SEND_MESSAGE`. | K03 8.9 |
| LW-R252 | E | When an event of reason 2 to 16 is sent to the task itself, by its handle or one of its windows, the library shall keep it and give it at the next poll, with no request to wimpd. | K03-R17 |
| LW-R253 | X | If an event of another reason is sent, or one of reason 2 to 16 to another task, then the call shall return `WE_BAD_REQUEST`. | K03 5.7 |
| LW-R254 | X | If a message names a menu level that the mirror does not have open, then the call shall return `WE_BAD_HANDLE`. | K03 8.9 |
| LW-R255 | E | When a message is sent to window -2, the library shall send it to the owner of the icon bar icon given, found in the mirror, or return `WE_BAD_HANDLE` when there is none. | K03 8.9 |
| LW-R256 | U | `wimp_send_message_to()` shall send to the task when its handle names a task, and to a window's owner only when it names a window. | K03 5.7 |
| LW-R257 | E | When `wimp_ram_fetch()` is called, the library shall record the buffer under a new number, a multiple of 4 and further from the last than that buffer is long, since a sender may add to it, and send a recorded RAMFetch with that number and the length in reply to the message given, forgetting the buffer if the send fails. | K03 8.10 |
| LW-R258 | X | If `wimp_ram_fetch()` is given no message, no buffer or a negative length, or `wimp_ram_transmit()` a message that is not a RAMFetch or a negative count, then the call shall return `WE_BAD_REQUEST`. | K03 8.10 |
| LW-R259 | E | When `wimp_ram_transmit()` is called, the library shall clamp the count to the length asked, transfer the bytes, and send RAMTransmit, recorded when the data filled the buffer. | K03 8.10 |
| LW-R260 | U | `wimp_transfer_block()` shall send its data in pieces of at most `WD_MAX_PACKET - 1024` bytes, each waiting for its reply, and stop at the first error. | K03 8.10 |

### 5.14 The error box

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R265 | U | `wimp_report_error()` shall pass only flag bits 0 to 7 and no extra buttons. | K03 5.11 |
| LW-R266 | E | When neither flag bit 0 nor bit 1 is set and there are no extra buttons, the box shall have OK. | K03 8.11 |
| LW-R267 | U | The box's buttons, from the right, shall be OK or Continue (1), Cancel or Quit (2), Describe (99, with `WIMP_RE_DESCRIBE`), and the extra buttons from a comma-separated list (3, 4 and so on). | K03-R21 |
| LW-R268 | E | When `flags & 7` is 7, Cancel shall be the default button. | K03 8.11 |
| LW-R269 | O | Where flag bit 8 is set, the box shall use Continue, the category sprite of bits 9 to 11, and an application sprite that defaults to `!` and the task's name in lower case. | K03 8.11 |
| LW-R270 | E | When the box opens, the library shall write `error box (TITLE): MESSAGE` to standard error, the title being `Error from NAME` when none is given. | K03 8.11 |
| LW-R271 | U | The box shall be a window of the task with flags `0x84000042` and title flags `0x13D`, 260 OS units high with sprites or 220 without, 600 to the screen width less 64 wide, buttons at least 168 wide, the default's validation `R6,3` and the others' `R5,3`, the default's box 8 units larger on each side when there are two buttons or more, at the screen's centre with the caret in it. | K03 8.11 |
| LW-R272 | E | When the box opens and the task has a menu tree made, the library shall close the menus first. | K03 8.11 |
| LW-R273 | O | Where `$ROSLIN_REPORTS` names a file, the library shall append the box, its buttons' screen centres and later the answer to it. | K03 8.11 |
| LW-R274 | S | While the box is up, the library shall poll with nulls and poll words masked, keep redraws, opens and closes for other windows and every message but the PreQuit of the desktop's shutdown, and lose clicks and keys aimed elsewhere. | K03 8.11 |
| LW-R275 | S | While the box is up, the library shall not report a recorded message it gave earlier as handled. | K03 8.3 |
| LW-R276 | E | When Return is typed in the box, it shall choose the default button; Escape, Cancel, or the default when there is no Cancel. | K03 8.11 |
| LW-R277 | X | If the box's poll fails, then the call shall answer 2. | K03 8.11 |
| LW-R278 | E | When a button is chosen, the library shall close and delete the box, put the caret back where it was unless something has moved it, give back the rectangles of a redraw in progress, and return the answer; if the box's window cannot be created, the call shall return that error instead. | K03 8.11 |
| LW-R378 | E | When `wimp_ask_unsaved()` is called, the box shall ask about the document, or the number of documents, with Save (3, the default), Cancel (2) and Discard (1), or with `UNSAVED_NO_SAVE` only Cancel, the default, and Discard; Escape and a failed poll shall be Cancel. | K03-R30 |
| LW-R379 | S | While the question about work not saved is up, the library shall object at once to a recorded Message_PreQuit. | K03-R31 |
| LW-R380 | E | When the PreQuit of the desktop's shutdown comes while another error box is up, the library shall object to it at once, and call `wimp_answer_shutdown(2)` after the box is answered. | K03 8.11 |
| LW-R381 | E | When `wimp_answer_shutdown()` is called, the library shall broadcast `MSG_SHUTDOWN_GO_ON`, or `MSG_SHUTDOWN_STOPPED` for 0. | K03-R33 |
| LW-R382 | U | `wimp_shutdown_agreed()` shall be true for 120 seconds after `wimp_answer_shutdown(1)`, and end sooner when the shutdown is stopped or the user clicks or types in the task. | K03-R33 |

### 5.15 Late errors and wimpd going

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R285 | E | When a pass of the poll loop begins, or `wimp_sync()` has its reply, the library shall give each new late error once to the program's error handler, with the request type and handle. | K03-R11 |
| LW-R286 | E | When a late error comes and there is no handler, the library shall print `libriscos: NAME: MSG (request T, handle &H), sent without waiting`. | K03-R11 |
| LW-R287 | X | If more than 16 late errors came since the last read, then the library shall give the 16 newest. | K03 10 |
| LW-R288 | S | While the error handler runs, the library shall give no further late error. | K03 9 |
| LW-R289 | E | When `wimp_sync()` is called, it shall complete a `WD_SYNC` round trip and return its error, or else the first late error. | K03 5.4 |
| LW-R290 | E | When a send or receive on the socket fails, `poll()` reports a hang-up or error on it, or a peek reads its end, the library shall treat wimpd as gone. | K03 8.13 |
| LW-R291 | X | If wimpd goes while the task is closing down or after it has already gone, then the library shall do nothing more than return `WE_NO_TASK`. | K03 8.13 |
| LW-R292 | E | When wimpd goes and the program has registered no `wimp_on_desktop_gone()` function, the library shall print `NAME: wimpd has gone, and the desktop with it: the task ends` and end the program with status 71, by `_exit()` in a program written for RISC OS. | K03-R25 |
| LW-R293 | E | When wimpd goes and the program has registered a function, the library shall call it once. | K03-R26 |
| LW-R294 | S | While wimpd is gone, every call that needs wimpd, those sent without waiting included, shall return `WE_NO_TASK` at once and add nothing to the outbox. | K03-R26 |
| LW-R295 | U | `wimp_error_message()` shall give K03 10's text for each error number, and "Unknown Wimp error" for any other. | K03 10 |

### 5.16 Variables, sprites, services and the Task Manager

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R300 | U | System variables shall be read and written in wimpd, on the task's socket when it is open and otherwise on the private connection, so that a program that is not a task can use them. | K03-R22 |
| LW-R301 | X | If the private connection cannot be opened on first use, then the library shall not try again, and every request on it shall return `WE_NO_TASK`. | K03 8.14 |
| LW-R302 | U | A request on the private connection shall skip kicks and return `WE_BAD_REQUEST` for a reply of another sequence number or type. | K03 8.14 |
| LW-R303 | E | When `os_set_var()` is called, the library shall send the name and value, each ended by a zero byte, and the name alone when the value is null, which unsets the variable. | K03 8.14 |
| LW-R304 | E | When `os_read_var()` is called, it shall give the value cut to the buffer, or `""` and wimpd's error (`WE_BAD_PATH` for one not set), after it has tried the variables the kernel makes when wimpd has no such name; the program's own `Obey$Dir`, and `$ROSLIN_CHOICES_WRITE` for `Choices$Write`, shall come before wimpd's. | K03 8.14 |
| LW-R305 | E | When `os_enum_vars()` is called, the library shall ask for pages, each after the last name received, until a page comes back empty, and call the function for each complete name and value, the program's own `Obey$Dir` in place of wimpd's. | K03 8.14 |
| LW-R306 | U | `WD_ICONSPRITES`, `WD_ENUM_TASKS`, `WD_KEYBOARD` and `WD_STATS` shall go the same way as the variable requests. | K03 8.14 |
| LW-R307 | E | When `wimp_icon_sprites()` is called, the library shall load the file into the task's look, remember its path, and send `WD_ICONSPRITES`, returning `WE_BAD_PATH` when the local load failed. | K03 5.10 |
| LW-R308 | U | The icon sprite files loaded into the task's look shall hold at most `ICON_FILE_PIXELS` (32M) pixels in all. | K03 12 |
| LW-R309 | E | When the pool is synchronised, the library shall ask wimpd for its icon sprite files, a packet at a time from the last name it has, and load each it has not loaded, at most once every 500 ms, or at once after `wimp_pool_changed()`. | K03 8.12 |
| LW-R310 | E | When `wimp_area_sprites()` is called, the library shall add the area to the task's look only, add nothing for an area given before, and return `WE_BAD_PATH` when the look refuses it. | K03 8.12 |
| LW-R311 | X | If `wimp_pool_area()` is given a slot outside 0 to 7, or an area shorter than 12 bytes or longer than `WD_AREA_MAX`, then it shall add the area to the task's look and return `WE_BAD_REQUEST`, or `WE_BAD_PATH` when the look refuses it. | K03 8.12 |
| LW-R312 | E | When `wimp_pool_area()` is given a valid slot, the library shall keep one copy for the slot, replacing what was there, and, when the program is a task, send the area to wimpd in unnamed shared memory with `WD_AREA_SPRITES`. | K03 12 |
| LW-R313 | U | `wimp_set_theme()`, `wimp_set_look()`, `wimp_set_blank()`, `wimp_set_backdrop()`, `wimp_set_backdrop_laid()`, `wimp_hourglass()`, `wimp_move_pointer()`, `wimp_screen_modes()`, `wimp_screen_depth()`, `wimp_night_light()`, `wimp_set_moving()`, `wimp_lens()` and `wimp_gpu_layer()` shall each be a replied request. | K03 5.11 |
| LW-R314 | E | When `wimp_screen_modes()` sets a mode, the library shall take the new mode's size when it fits within the surface size. | K03 5.11 |
| LW-R315 | X | If `wimp_gpu_layer()` is given more than `WL_GPU_BUFS` buffers, or buffers and no descriptors, then it shall return `WE_BAD_REQUEST`. | K03 5.11 |
| LW-R316 | E | When `wimp_gpu_layer()` adds a layer, the library shall then send `WD_GPU_WAKE`, and give the caller the block's and the wake's descriptors, or close both and return an error. | K03 5.11 |
| LW-R317 | E | When `taskmanager_enumerate_tasks()` is called, it shall give the tasks after the one `*cont` names, up to n, with handle, name, process, resident memory in KB and the not-reading flag, and set `*cont` below 0 when none are left. | K03 5.11 |
| LW-R318 | U | The Task Manager calls shall never set the module-task or draggable-slot flags. | K03 15 |
| LW-R319 | X | If `taskmanager_task_name_from_handle()` names no live task, then it shall return `WE_BAD_HANDLE`. | K03 5.11 |
| LW-R320 | X | If `taskmanager_shutdown()` is given more than one of the exit, restart and power-off flags, then it shall return `WE_AMBIGUOUS`. | K03 5.11 |
| LW-R321 | E | When `taskmanager_shutdown()` is called, the library shall send `MSG_TASKMANAGER_SHUTDOWN` with the flags to the task named `Task Manager`, or return `WE_NO_TASK` when there is none. | K03 5.11 |
| LW-R322 | E | When `taskmanager_shutdown_complete()` is called, the library shall send `WD_SHUTDOWN` with the flags and wait. | K03 5.11 |
| LW-R323 | U | `wimp_solid_drags()` shall be 0 when `Wimp$SolidDrags` is `0`, and 1 otherwise. | K03 5.9 |
| LW-R383 | E | When `taskmanager_read_stats()` is called, it shall send `WD_STATS` and give the desktop's counts and those of at most n tasks, in a program that is not a task too. | K03 5.11 |

### 5.17 The icon bar, the pointer and drags

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R330 | E | When `wimp_iconbar_create()` is called, the library shall send the side, the sprite and the text, each cut to its field, and give back the new icon's handle. | K03 5.9 |
| LW-R331 | U | `wimp_iconbar_create_icon()` shall put positions -1, -7 and -8 on the right, -2, -5 and -6 on the left, and -3 and -4 on the side of icon `beside`, judged by its `box.x0` against half the screen width, or on the right when that icon is not found. | K03 5.9 |
| LW-R332 | X | If `wimp_iconbar_create_icon()` is given another position, or no icon block, then it shall return `WE_BAD_REQUEST`. | K03 5.9 |
| LW-R333 | U | An indirected text-and-sprite icon block shall name its sprite by the `S` validation command, up to `;` or `,`, and any other sprite icon by its text. | K03 5.9 |
| LW-R334 | X | If `wimp_iconbar_animate()` is given other than 1 to 16 frames, an empty frame name or one of 32 bytes or more, or a time outside 1 to 5000 ms, then it shall return `WE_BAD_REQUEST`. | K03 13 |
| LW-R335 | X | If `wimp_set_pointer_shape()` is given a name of 16 bytes or more, or an active point outside 0 to 63, then it shall return `WE_BAD_REQUEST`. | K03 5.9 |
| LW-R336 | E | When `dragasprite_start()` is given an area that fits in a packet with the request and 1024 bytes, the library shall send it inline with `WD_DRAG_SPRITE`. | K03 13 |
| LW-R337 | X | If the area is too big, or wimpd refuses the sprite drag, then `dragasprite_start()` shall start a type 5 drag box bounded by the bounding box with `DS_BOUND_BOX`, or else by the screen. | K03 5.9 |
| LW-R338 | E | When `dragasprite_stop()` is called, the library shall queue a type 0 drag box. | K03 8.2 |
| LW-R339 | X | If `wimp_auto_scroll()` sets flag bit 0 or 1 without reading and has no block, then it shall return `WE_BAD_REQUEST`. | K03 5.9 |
| LW-R340 | E | When `wimp_auto_scroll()` reads the state and auto-scrolling is on, it shall fill the block. | K03 5.9 |

### 5.18 The control connection

| id | pat. | requirement | trace |
|---|---|---|---|
| LW-R350 | U | `riscos::ctl` shall work without `wimp_initialise()`, on a socket of its own to the task socket's path, with its own sequence numbers. | K03-R28 |
| LW-R351 | X | If a control request's send or receive fails, then `riscos::ctl` shall close the socket, connect again and try once more, and return `WE_NO_TASK` if that fails too. | K03-R28 |
| LW-R352 | U | A text reply shall be the reply's body up to its first zero byte. | K03 8.15 |
| LW-R353 | E | When `click()` is called, `riscos::ctl` shall send a press and then a release; `drag()`, a press, `steps` moves along the line and a release, stopping at the first error. | K03 5.14 |
| LW-R354 | E | When `hold()` is called, `riscos::ctl` shall send the internal key number's low byte, with `WK_DOWN` when the key goes down. | K03 5.14 |
| LW-R355 | X | If a `windows()` or `iconbar()` request fails, then the call shall give empty text and set its error argument. | K03 8.15 |
| LW-R356 | E | When `lock()` is given a helper descriptor, `riscos::ctl` shall send it with the request, once, without reconnecting. | K03 5.14 |
| LW-R384 | E | When `frames()` is called, `riscos::ctl` shall give the count of a window's frames shown and the time of the last, and return `WE_BAD_REQUEST` when the reply cannot be read. | K03 5.14 |

## 6. Interfaces

K03 gives each in full; this document does not repeat them.

| interface | where |
|---|---|
| the C calls and their meanings | K03 5.1 to 5.11 |
| the C++ hooks | K03 5.12 |
| the busy flag | K03 5.13 |
| the control connection and its text replies | K03 5.14 |
| what the library needs from wimpd, the protocol, the look, the OS layer and the system | K03 6 |
| the client state, `LocalWin`, the public blocks, the file statics | K03 7.1 to 7.4 |
| the ring, the surface and the mirror | K03 7.5; K02 7 |
| environment and system variables | K03 11 |
| limits | K03 13 |

## 7. Verification

The suites are in `tests/suites.tab` (K03 14).

| test | requirements |
|---|---|
| `tests/wimptest.cpp` (`wimptest`, `wimptest-pinned`) | LW-R03, LW-R80 to LW-R82, LW-R99, LW-R147, LW-R174 to LW-R178, LW-R193, LW-R218, LW-R250 |
| `tests/surftest.cpp` (`surftest`) | LW-R39, LW-R40, LW-R193 to LW-R198, LW-R285 to LW-R289 |
| `tests/nullpacetest.cpp` (`nullpacetest`; `arm32-nulls` under runarm32) | LW-R105, LW-R109, LW-R120 to LW-R126 |
| `tests/twinstest.cpp` (`twinstest`) | LW-R59, LW-R75, LW-R87, LW-R114, LW-R150 to LW-R157, LW-R160, LW-R168 to LW-R173, LW-R199, LW-R221, LW-R252, LW-R331, LW-R333 |
| `tests/keytest.cpp` (`keytest`) | LW-R90, LW-R95, LW-R174 to LW-R180, LW-R224 |
| `tests/menutest.cpp` (`menutest`) | LW-R84, LW-R98, LW-R230 to LW-R243, LW-R330 |
| `tests/dragtest.cpp` (`dragtest`) | LW-R112, LW-R113, LW-R140 to LW-R142, LW-R257 to LW-R260, LW-R336, LW-R337 |
| `tests/robusttest.cpp` (`robusttest`) | LW-R50, LW-R51, LW-R136 to LW-R138, LW-R267, LW-R273, LW-R292, LW-R312 |
| `tests/wirefuzz.cpp` (`wirefuzz`) | LW-R30 to LW-R32 |
| `tests/helptest.cpp` (`helptest`) | LW-R61 to LW-R65, LW-R69, LW-R70, LW-R146 |
| `tests/taskmgrtest.cpp` (`taskmgrtest`) | LW-R224, LW-R293, LW-R317, LW-R320, LW-R321 |
| `tests/layertest.cpp` (`layertest`) | LW-R334, LW-R335 |
| `tests/locktest.cpp` (`locktest`) | LW-R356 |
| `tests/stroketest.cpp` (`stroketest`) | LW-R363 to LW-R365, LW-R369 |
| `tests/closeuptest.cpp` (`closeuptest`) | LW-R366 |
| `tests/capturetest.cpp` (`capturetest`) | LW-R367 |
| `tests/keyboardapp.cpp` (`keyboardapp`) | LW-R375 to LW-R377 |
| `tests/perfmontest.cpp` (`perfmontest`) | LW-R383 |
| `rosapps-unsaved` | LW-R378 to LW-R382 |
| `rosapps-utf8` | LW-R357 to LW-R360 |
| `decltest`, `filertest`, the `rosapps-*` suites, `apptest` | LW-R256, LW-R273, LW-R350 to LW-R355 |

Tests we want:

- `wimp_initialise()` against a wimpd that closes the connection, or
  refuses `WD_INITIALISE`, and a second `wimp_initialise()` after it
  (LW-R04, LW-R15);
- `wimp_close_down()` and a second `wimp_initialise()` whose first poll
  releases a waiting Wimp_StartTask (LW-R18);
- a menu of 450 items, and a variable value of 70,000 bytes (LW-R41);
- calls made with a gone handler registered, after wimpd is stopped,
  sent without waiting in a loop (LW-R294);
- calls that need wimpd from a program that is not a task (LW-R42);
- `wimp_send_message_to()` with a task handle that is also a window's
  handle (LW-R256);
- a message kept by the error box while the task polls with messages
  masked (LW-R86);
- the filters: a pre-filter that asks for nulls, a post-filter that
  claims, deregistering an unknown filter (LW-R130 to LW-R134);
- `os_enum_vars()` across several pages (LW-R305);
- `taskmanager_shutdown()` with two end flags (LW-R320);
- an icon whose validation string fills its 128 bytes (LW-R182).

## 8. Where the code does not yet keep a requirement

The functions are in `libriscos/wimp.cpp` unless another file is named.

| requirement | what the code does |
|---|---|
| LW-R04 | `wimp_initialise()` sends `WD_INITIALISE` through `request()`, which on a failed send or receive calls `desktop_gone()`. With no gone function registered, that prints "wimpd has gone, and the desktop with it" and calls `exit(71)`. wimpd closes a new connection at once when 252 are open or the process has 16 (WD-R06), so a program started then ends with status 71 instead of getting `WE_NO_TASK`. |
| LW-R15 | `wimp_initialise()` returns after a refused `WD_INITIALISE` and after a ring that could not be made with `C.sock` still open (and, with a gone function, `C.gone` set). `wimp_is_task()` then says 1, and a second `wimp_initialise()` returns `WE_BAD_REQUEST`. A program that retries after wimpd refused it, or after the ring could not be made, cannot become a task. |
| LW-R09 | `wimp_initialise()` does not check `wire::shm_map()`'s result. A mirror that cannot be mapped leaves `C.mirror` null and the call succeeds; the task then has no window state, `wimp_get_pointer_info()` gives `WE_NO_TASK` and every click finds no icon. |
| LW-R18 | `wimp_close_down()` does not unmap the mirror, and `C.polled` is never cleared. After a close-down and a new `wimp_initialise()`, the old mirror mapping stays, and the new task's first poll does not send `WD_POLLED` with `first` set, so a parent waiting in Wimp_StartTask is answered only at wimpd's 30 s limit (WD-R191). |
| LW-R41 | Neither `request()` nor `wire::send_fds()` checks a packet against `WD_MAX_PACKET`. A menu item is 148 bytes, so `wimp_create_menu()` of one menu with 443 items makes a packet of 65,640 bytes; wimpd dooms the task for "a packet of an impossible length" and the task ends with status 71. `os_set_var()` with a value over 64 KB, `wimp_set_look()` and `wimp_start_task()` with long text do the same, and on the private connection every later variable request fails. |
| LW-R42 | `wimp_force_redraw(-1)`, `wimp_set_caret_position_at(-1, ...)`, `wimp_process_key()`, `wimp_send_message()` to a task handle and `dragasprite_stop()` queue without looking whether the program is a task, and return 0. Once 32 KB is queued, `flush()` sends on socket -1, the send fails, and `desktop_gone()` ends a program that never joined the desktop with status 71 and "wimpd has gone". |
| LW-R43 | `wimp_create_window()` copies the handle from the reply's body without checking its size. A reply with no body reads past an empty vector. |
| LW-R50 | Readers in several places take mirror fields outside the `seq` protocol: `always_click()` reads the pointer window, part, x and y one after another, so a click of button type 1 can name an icon from one pointer position and coordinates from another; `wimp_get_caret_position()`, the caret test in `finish_event()`, the menu-level test in `wimp_send_message()` and the window in front in `wimp_get_window_state()` (known, K03 15) read single fields unguarded. |
| LW-R55 | `wimp_get_window_state()`, `wimp_get_pointer_info()`, `wimp_get_menu_state()` and `wimp_iconbar_create_icon()` loop to the mirror's `nwindows` or `niconbar` with no bound by the arrays' 256 and 64 entries. Today only a faulty wimpd could make them read past the arrays. |
| LW-R86 | `poll_raw()` gives a kept event without looking at the mask. A task that, after an error box kept a recorded DataOpen, polls with messages masked is given the message anyway, and it is not passed on at once. |
| LW-R89 | `ring_take()` trusts the record's length and the ring's `size` from shared memory: a length of 0 gives the same event for ever with the tail never moving, a length past the head takes the tail beyond it, and a size of 0 divides by zero. The ring is writable by the task's own process, so a wild write there, as from a RISC OS program, hangs or kills the task. |
| LW-R101 | The poll sizes `C.rects` from the reply but leaves the event's `nrects` as wimpd wrote it; `wimp_redraw()` and the error box's copy of a kept redraw read `nrects` rectangles. A redraw whose `nrects` exceeds the rectangles sent reads past the vector. |
| LW-R182 | `wimp_create_icon()` copies the block as given without ending its text and validation. `kletter()`, `valid_char()` and `bar_sprite()` run to a zero byte, and `buffers_after_poll()`, `wimp_icon_buffer()`, `refresh_icon()` and `caret_to_first_writable()` take the text with `strlen` semantics; an icon whose validation fills its 128 bytes is read past its end. |
| LW-R256 | `wimp_send_message_to()`, which the register layer uses for every Wimp_SendMessage, takes any handle for which `wimp_get_window_state()` succeeds as a window. wimpd numbers windows from &100 and gives every connection, tasks, variable and control connections alike, the next task number from 1, so once task numbers reach the handles of windows still open (the Pinboard's and the Filer's from start-up), a RISC OS program's reply to a task, sent to `msg->sender`, goes to the owner of the window with that number. |
| LW-R294 | After wimpd has gone with a gone function registered, `check_window()` and `send_later()` do not look at `C.gone`, so open, close, force redraw, caret, message and redraw-done calls return 0; and `flush()` returns without clearing the outbox, so it grows by every such call without limit. A test or tool that goes on driving its windows after wimpd stops grows until it runs out of memory. |

## 9. Known limitations

K03 15 lists them. Those that bear on these requirements:

- Icons are invisible to wimpd and other tasks: over another task's work
  area the pointer's icon is -1 (LW-R65).
- Icon bar priorities are ignored, and positions -3 and -4 only choose a
  side (LW-R331).
- A task can send a non-message event only to itself (LW-R253).
- `wimp_create_window()` does not take auto-redraw from the flags
  (LW-R200).
- Only 16 late errors are kept between reads (LW-R287).
- The error box loses clicks and keys aimed elsewhere (LW-R274).
- The palette is a fixed table, and the furniture an estimate (LW-R74,
  LW-R75).
- `wimp_error_message()` has no text for `WE_NO_GPU` or `WE_AMBIGUOUS`
  (LW-R295).
- Writable icons have no selection and no clipboard (LW-R175 to
  LW-R180).
- `taskmanager_shutdown()` finds the Task Manager by its name (LW-R321).
- One task per process, on one thread (LW-R23).

## 10. Related documents

- [K03](../../../ROSLINSPEC/key/K03-libriscos-wimp.md): the design.
- [K02](../../../ROSLINSPEC/key/K02-wimp-protocol.md): the protocol, the mirror and the ring.
- [wimpd/spec.md](../../wimpd/spec.md): wimpd's side of every request.
- [K01](../../../ROSLINSPEC/key/K01-wimpd.md): wimpd's design.
- [K05](../../../ROSLINSPEC/key/K05-swi-layer.md) and [K06](../../../ROSLINSPEC/key/K06-swi-wimp-vdu.md): the register layer above this library.
- [K10](../../../ROSLINSPEC/key/K10-gfx-look.md): the look.
- [apps/runarm32/spec.md](../../apps/runarm32/spec.md): runarm32, whose programs are paced.
