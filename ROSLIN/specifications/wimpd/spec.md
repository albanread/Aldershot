# wimpd: specification

wimpd is ROSLIN's window server: one Linux process that plays the part of
the RISC OS Wimp. It keeps the window stack, the pointer, the caret, the
menus, the icon bar, drags, the keyboard buffer, messages and the system
variables, composes the screen on a second thread, and sends each frame to
a display back end. Tasks reach it over a Unix stream socket and through
shared memory, and it never waits for any of them. This document states
what wimpd shall do, in EARS (section 3.1), one behaviour to a
requirement.

It sits under [K01, wimpd](../../ROSLINSPEC/key/K01-wimpd.md) and the server
side of [K02, the Wimp protocol](../../ROSLINSPEC/key/K02-wimp-protocol.md),
which are the design and state the requirements at a higher level
(K01-Rnn, K02-Rnn). Every requirement here refines one of theirs, and says
which, or covers a behaviour they describe without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the server: tasks, windows, events, messages, input, drags, keys, menus, the icon bar, themes, modes, the scene, AutoScroll, the Hourglass, the blanker's and the lock's use, the dispatcher, the main loop, `main()` | `wimpd/wimpd.cpp` |
| surfaces, the scene, the composer and the compose thread | `wimpd/compose.h`, `wimpd/compose.cpp` |
| the display interface, the `mem` and picture back ends, mode lists | `wimpd/display.h`, `wimpd/display.cpp` |
| the DRM back end | `wimpd/display_drm.cpp` |
| the layer-list back end | `wimpd/display_layers.cpp` |
| evdev input and the touchpad rules | `wimpd/display_evdev.cpp`, `wimpd/display_pad.h`, `wimpd/pad_input.h` |
| what a key types: layouts, dead keys, repeat | `wimpd/keyboard.h`, `proto/wimpd_keyboard.h`, `proto/wimpd_keytables.h` |
| game controllers | `wimpd/pads.h`, `wimpd/pads.cpp`, `wimpd/pad_map.h`, `wimpd/pad_models.h`, `wimpd/pad_battery.h`, `wimpd/display_gamepad.h`, `proto/pads_proto.h` |
| programs' pictures on the display hardware's own layers | `wimpd/screen_layers.h` |
| the channel to our QEMU, and devices that roslin-init opens for wimpd | `wimpd/hostchan.h`, `wimpd/hostchan.cpp`, `wimpd/porter.h` |
| the rules of the recorder's hot keys, choice and sign | `wimpd/capture.h` |
| the processor's settings during input, and whether the machine is on its battery | `wimpd/boost.h`, `wimpd/mains.h` |
| the Hourglass's shape | `wimpd/hourglass.h` |
| the blanker's rule | `wimpd/blanker.h` |
| the lock screen's rule | `wimpd/locker.h` |
| the server's side of the wire: packets, descriptors, shared memory | `proto/wire.cpp`, `proto/wimpd_proto.h`, `proto/wimpd_layers.h`, `proto/wimpd_lens.h`, `proto/wimpd_depth.h`, `proto/wimpd_night.h` |

Out of scope: the task side of the protocol in libriscos
([K03](../../ROSLINSPEC/key/K03-libriscos-wimp.md)), the look that measures
and draws the furniture ([K10](../../ROSLINSPEC/key/K10-gfx-look.md)), the
presenter ([K11](../../ROSLINSPEC/key/K11-presenter-display.md)), the lock
helper and `!Unlock` ([apps/hardkey/spec.md](../apps/hardkey/spec.md),
which also states the lock box's handling of a PIN), the recorder that
wimpd starts ([M30](../../ROSLINSPEC/minor/M30-capture.md)) and the rules for
game controllers ([M34](../../ROSLINSPEC/minor/M34-game-controllers.md)).

## 2. Terms

K01 2 and 7 and K02 define task, window, work area, furniture, icon bar,
caret, message, recorded message, sprite, pool, theme, Hourglass, OS
unit, task handle, mirror, event ring, surface, layer list, late error and
doomed. This document adds:

| term | meaning |
|---|---|
| the Wimp thread | the thread that runs `main()` and `Server::run()`, and owns every piece of server state |
| the compose thread | the thread that runs `wcomp::Screen::run()` |
| a control request | a request of type 100 or more (`WD_CTL_*`) |
| a safe point | a point in the main loop outside every request, where doomed tasks are closed |
| a start | a Wimp_StartTask in progress |
| a grant | a RAMFetch's leave to write into a buffer of the sender's |
| shown | open, and not hidden behind a menu-tree dialogue's parent |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is wimpd, its Wimp thread, its compose thread or a display
back end.

### 3.2 Numbers and traces

A requirement is numbered `WD-Rnn`; a number is never reused for a
different requirement, and the gaps are left for later ones. The trace
column names the K01 or K02 requirement it refines, or "K01 n.n" or "K02
n.n" for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R02 | no memory is writable by two processes outside the shared state |
| HLD-R03 | shared state has a guard of its own |
| HLD-R04 | a fault ends one program and no other |
| HLD-R05 | wimpd never waits for a task |
| HLD-R06 | no task waits for another without limit |
| HLD-R07 | every resource a task can use has a limit |
| HLD-R08 | a task draws its own windows' contents |
| HLD-R09 | events reach a task in the Wimp's order |
| HLD-R10 | composing never delays the Wimp |
| HLD-R11 | a presenter that stops is given up |
| HLD-R12 | control requests need leave |
| HLD-R13 | one set of system variables |
| HLD-R21 | wimpd's exit tells roslin-init what to do |
| HLD-R29, HLD-R30 | the start-up prompt and the lock screen |

## 5. Requirements

### 5.1 Sockets and connections

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R01 | U | wimpd shall listen on the task socket at `$ROSLIN_WIMPD` or, when that is unset or empty, at `/run/roslin/wimp/sock` on Linux and `/tmp/roslin-wimpd.sock` on a Mac, after unlinking any old file there, with a backlog of 64. | K01 5.1 |
| WD-R02 | X | If the task socket's path is too long for a Unix socket address, then wimpd shall exit with status 1. | K01 5.1 |
| WD-R03 | U | wimpd shall make every socket it listens on or accepts close-on-exec, and every accepted socket non-blocking. | K01-R01 |
| WD-R04 | U | wimpd shall send on a task socket only in a way that returns an error, not SIGPIPE, when the peer has gone, and shall ignore SIGPIPE. | K02-R28 |
| WD-R05 | E | When wimpd ends, it shall unlink the task socket's path and the presenter socket's. | K01 5.1 |
| WD-R06 | X | If a task connection arrives while 252 or more connections are open, or while its process already has 16, then wimpd shall close it at once. | K01 8.2 |
| WD-R313 | U | wimpd shall make the task socket under umask 0177 with mode 0600, and close at once a connection there whose peer's user id is neither its own effective user id nor root's. | K01 5.1 |
| WD-R07 | E | When an accept fails other than with `EINTR`, `EAGAIN` or `ECONNABORTED` (for want of descriptors, say), wimpd shall leave both listening sockets out of its poll for 100 ms. | K01 8.2 |
| WD-R08 | U | wimpd shall raise its soft `RLIMIT_NOFILE` to 4096 at start when it is lower, within the hard limit. | K01 8.1 |
| WD-R09 | X | If a connection sends no request within 10 s of connecting, then wimpd shall close it. | K01-R04 |
| WD-R10 | O | Where started with `--presenter PATH`, wimpd shall make that socket under umask 0177 with mode 0600, and listen with a backlog of 4. | K02-R22 |
| WD-R11 | O | Where it has a presenter socket, wimpd shall accept a peer there only when the peer's user id is wimpd's effective user id or root's and fewer than 256 connections are open, and give the memory shared with our QEMU only to root's. | K01-R21 |
| WD-R12 | S | While a connection is a presenter's, wimpd shall obey only `WD_CTL_LAYERS` on it, answer anything else with `WE_NO_CONTROL`, close every descriptor it sends, and never make it a task. | K01-R21 |

### 5.2 Packets and replies

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R15 | X | If a packet's `len` is below 16 or above 65536, then wimpd shall close the connection. | K02-R01 |
| WD-R16 | U | wimpd shall hold at most 4 received descriptors for a connection at once, receive them close-on-exec, and close any that no request claims. | K02-R17 |
| WD-R17 | U | wimpd shall answer each request with exactly one reply carrying the request's `seq` and its type ORed with `WD_REPLY`, except a request with `WD_NOREPLY` in its `err`, a well-formed `WD_POLLED`, and a `WD_START_TASK` whose reply is held back. | K02-R02 |
| WD-R18 | E | When a request sent with `WD_NOREPLY` fails, wimpd shall send no packet, and, when the task has a ring, write a late error (sequence, type, error, the payload's first word) at `error[n % 16]`, store `errors = n + 1` with release ordering, and kick the task. | K02-R03 |
| WD-R19 | U | wimpd shall handle a connection's requests in the order they arrive, so that the reply to `WD_SYNC` means every earlier request is done. | K01 5.2 |
| WD-R20 | S | While a connection has not sent `WD_INITIALISE`, wimpd shall refuse every request but `WD_INITIALISE`, `WD_READ_VAR`, `WD_SET_VAR`, `WD_ENUM_VARS`, `WD_ICONSPRITES`, `WD_ENUM_TASKS`, `WD_STATS`, `WD_CAPTURE_START`, `WD_KEYBOARD`, `WD_MODE` and the control requests with `WE_NO_TASK`. | K02-R20 |
| WD-R21 | X | If a request's type is unknown, then wimpd shall refuse it with `WE_BAD_REQUEST`. | K01 5.2 |
| WD-R22 | X | If a block is shorter than its request needs, or a count or offset in it runs past the packet, then wimpd shall refuse the request with `WE_BAD_REQUEST`. | K01 12 |
| WD-R23 | U | wimpd shall hold every coordinate a task gives within ±2^28 and put every box in order before it uses it. | K01 12 |
| WD-R24 | E | When a reply does not fit in the socket, wimpd shall queue the rest and send it when the socket can take it. | K01-R01 |
| WD-R25 | X | If a task has more than 1 MB of replies unread, or needs a ninth queued descriptor, or has no descriptor free to keep with a queued reply, then wimpd shall doom it. | K01-R03 |
| WD-R26 | X | If handling a request throws, then wimpd shall doom that task and carry on with every other. | K01-R05 |
| WD-R27 | X | If writing to a task's socket fails, then wimpd shall doom the task. | K01 10.2 |
| WD-R28 | U | wimpd shall close a doomed task only at a safe point, never inside a request. | K01 8.3 |
| WD-R29 | E | When wimpd closes a task for a reason, it shall log `wimpd: task N (name, pid P) closed: reason` and count it; an end of file shall close the task with no log line. | K01 10.2 |

### 5.3 Control requests

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R32 | X | If a control request comes and wimpd was not started with `--control`, then wimpd shall refuse it with `WE_NO_CONTROL`, except `WD_CTL_LAYERS` on the presenter socket. | K01-R14 |
| WD-R33 | O | Where started with `--control`, wimpd shall obey the control requests of K01 5.3: pointer, key, a key by its number on the keyboard, modifiers, scroll, hold, picture, theme, statistics, menus, titles, windows, a window's open or close, the icon bar, layers, quit and lock. | K01 5.3 |
| WD-R314 | S | While the screen is locked, wimpd shall refuse the control requests for menus, titles, windows, the icon bar, a window's open or close and the theme with `WE_NO_CONTROL`, and `WD_STATS` with `WE_LOCKED`. | K01 5.3 |
| WD-R34 | E | When `WD_CTL_SHOT` is asked, wimpd shall reply only once the PNG is written; with 16 pictures queued it shall refuse another with `WE_NO_ROOM`. | K01 5.3 |
| WD-R35 | E | When `WD_CTL_STATS` is asked, wimpd shall reply with one line of the counters in K01 5.3's order, and reset `frame_us_max`. | K01 5.3 |
| WD-R36 | E | When `WD_CTL_QUIT` is obeyed, wimpd shall end with exit status 0. | K01 5.9 |
| WD-R308 | O | Where `ROSLIN_DEVELOPER` is 1 at the start and wimpd was started with `--control`, wimpd shall keep the layer list's `remote` word odd, and change it when it has obeyed a control request that is not the presenter's, at most ten times a second. | K11 5.1 |
| WD-R309 | O | Where `ROSLIN_DEVELOPER` is 1 and the display has no presenter, wimpd shall draw nothing at the screen's edges. | K11 5.1 |
| WD-R310 | O | Where the display's driver is `vc4` and `ROSLIN_DRM_PLANES` is not 0, or `ROSLIN_DRM_PLANES` is 1 on another, the `drm` back end shall put programs' pictures on the display's own layers. | docs/SCREEN-LAYERS.md 5 |
| WD-R311 | E | When a program offers a layer in the format YU12, wimpd shall take it only where its display has layers of its own. | docs/SCREEN-LAYERS.md 9 |

### 5.4 A task's life

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R40 | X | If `WD_INITIALISE` comes from a connection that is already a task, or its version is not `WD_VERSION` (8), then wimpd shall refuse it with `WE_BAD_REQUEST`. | K02-R19 |
| WD-R41 | E | When `WD_INITIALISE` is accepted, wimpd shall make the connection live, record its name, start token and process, and reply with the task handle, screen size, mirror size, surface size, theme and a read-only mirror descriptor. | K01 8.3 |
| WD-R42 | U | wimpd shall give each task a handle whose low 12 bits are non-zero and differ from those of every live task. | K01 7.1 |
| WD-R43 | E | When a task initialises, wimpd shall publish the mirror and send Message_TaskInitialise, with the task as sender, to every other live task. | K01-R23 |
| WD-R44 | E | When `WD_OPEN_RING` is asked, wimpd shall make the task's 256 KB ring once, zero its header, set its size and reply with its descriptor, or `WE_NO_ROOM` if it cannot make it. | K02 8.1 |
| WD-R45 | E | When `WD_CLOSEDOWN` is asked, wimpd shall reply and then drop the task. | K01 8.26 |
| WD-R46 | E | When a live task is dropped, wimpd shall send Message_TaskCloseDown, with it as sender, to every other live task. | K01-R23 |
| WD-R47 | E | When a task is dropped, wimpd shall delete its windows, close its menus, end its drag, erase the grants it owns or that name it, its icon bar icons, its pointer shape, its pool areas, its autoscroll and its lens, end the recording if it was the recorder, pass on every recorded message it holds, answer its own start with 0 if it never polled, remove the starts it waits for, close its descriptors, ring and socket, and publish the mirror. | K01 8.3 |
| WD-R48 | E | When `WD_ENUM_TASKS` is asked, wimpd shall reply with the handle, process, name and not-reading state of as many live tasks as fit in one packet. | K01 8.26 |

### 5.5 Events and the ring

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R50 | U | wimpd shall deliver every event but a redraw to a task only through the task's ring. | K02-R05 |
| WD-R51 | E | When an event is posted and the task's overflow is empty and its ring has room, wimpd shall write it into the ring. | K01-R02 |
| WD-R52 | E | When an event is posted and it cannot go into the ring, wimpd shall replace the last queued event with it if that is an Open_Window_Request for the same window and "behind", or a `WR_MENU_TEXT` for the same tree, node and item; otherwise it shall add it to the end of the overflow queue. | K01 8.25 |
| WD-R53 | X | If a task's overflow queue holds more than 4096 events, then wimpd shall doom it. | K01-R03 |
| WD-R54 | U | wimpd shall never drop an event from the middle of what a task is told. | K01 8.25 |
| WD-R55 | U | wimpd shall work out a ring's free space from its own copy of the head and the ring's fixed size, and read the tail with acquire ordering. | K02-R06 |
| WD-R56 | X | If a ring's tail makes the used space larger than the ring, or the free space is less than 264 bytes, then wimpd shall treat the ring as full. | K02-R06 |
| WD-R57 | U | wimpd shall copy a record into the ring modulo its size and then store the new head with release ordering. | K02 8.4 |
| WD-R58 | E | On every turn of its main loop, wimpd shall move overflow events into rings that have room again. | K01 8.25 |
| WD-R59 | U | wimpd shall keep its own count of a ring's late errors and never trust the ring's. | K01-R20 |
| WD-R60 | U | wimpd shall send `WD_KICK` only after it exchanges the ring's `sleeping` word with 0 and finds it was not 0, and send no other packet without a request. | K02-R04 |
| WD-R61 | S | While a task has unread events and its tail has not moved for 0.5 s, wimpd shall count it as stalled. | K01 13 |

### 5.6 The mirror and shared memory

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R65 | U | wimpd shall change the mirror only between two increments of its `seq`, so that `seq` is odd while it is written. | K02-R07 |
| WD-R66 | U | wimpd shall give a task the mirror only through a read-only descriptor. | K01-R19 |
| WD-R67 | O | Where Linux allows it, wimpd shall seal the mirror with `F_SEAL_FUTURE_WRITE`; where it cannot, it shall print a warning. | K02-R09 |
| WD-R301 | E | When the pointer's place or its buttons change and the screen is not locked, wimpd shall write the place, the buttons and the time to the trail after the mirror, then raise the trail's count. | K02 7.5 |
| WD-R302 | E | When a point is written to the trail, wimpd shall wake each task that sent `WD_TRACK` with 1 and is asleep, and put nothing in its ring. | K02 7.5 |
| WD-R303 | E | When a task sends `WD_LENS` with a window of its own, wimpd shall enlarge there, or in a glass at the pointer, the part of the screen it asks for, and shall reply with the lens as made. | K01 8.19.4 |
| WD-R304 | E | When the lens's window closes or its task ends, wimpd shall end the lens. | K01 8.19.4 |
| WD-R305 | S | While the screen is locked, wimpd shall show nothing enlarged. | K01-R35 |
| WD-R306 | E | When the user presses SELECT on the enlarged picture, wimpd shall send that pixel's place to the lens's task, with its colour only if a picture of the screen would be allowed. | K01-R35 |
| WD-R307 | E | When only the place shown moves, wimpd shall publish it without a new layer list. | K01 8.19.4 |
| WD-R68 | U | Every shared-memory object wimpd makes shall be unnamed and close-on-exec, and on Linux its size shall be sealed against shrinking and growing, the making failing if the seal cannot be added. | K02-R10 |
| WD-R69 | U | wimpd shall publish the pointer, buttons, modifiers, held keys, the item under the pointer and the shape before any event caused by the same input. | K01 8.6 |

### 5.7 Windows

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R75 | E | When `WD_CREATE_WINDOW` is asked, wimpd shall make a window with the next handle from &100, and a two-buffer surface sized for the largest mode. | K01 8.26 |
| WD-R76 | X | If a new window would make more than 256 in all or 128 for its process, or its surface cannot be made, then wimpd shall refuse it with `WE_NO_ROOM`. | K01 13 |
| WD-R77 | E | When a window is opened, wimpd shall clamp its visible area to its extent and to the screen, round it to even OS units and keep its minimum size with its top left fixed. | K01 8.4 |
| WD-R78 | E | When a window is toggled to full size, wimpd shall fit it on the screen; when it is opened newly, with flag bit 13 or with the caller's asking, wimpd shall keep it on screen unless flag bit 6 lets it go off. | K01 8.4 |
| WD-R79 | U | wimpd shall make a window's scroll offsets even and clamp them to its extent. | K01 8.4 |
| WD-R80 | E | When a window is opened, wimpd shall place it in the stack as its "behind" says: -1 the front, -2 the back, -3 or its own handle its place (the front if it was not in the stack), another handle just behind that window (the front if that is not in the stack). | K01 8.4 |
| WD-R81 | U | wimpd shall keep every backdrop window (flag bit 11) behind every other window, in its own order. | K01-R16 |
| WD-R82 | E | When a window is opened with zero height within 3 s of a shade request, wimpd shall roll it up to its title bar; an open with a height shall unshade it. | K01 8.4 |
| WD-R83 | E | When an open resizes or scrolls a window, wimpd shall invalidate it, place its children again, publish the mirror and work out the pointer again. | K01 8.4 |
| WD-R84 | E | When `WD_OPEN_NESTED` gives a parent of 0 or -1, wimpd shall make the window top-level again. | K01 8.4 |
| WD-R85 | X | If a nesting's parent is missing, is the window itself, makes a loop, or makes a nesting deeper than 32, then wimpd shall refuse it with `WE_BAD_PARENT` before anything changes. | K01-R17 |
| WD-R86 | X | If a task opens, nests, closes, deletes or changes another task's window, then wimpd shall refuse it with `WE_NOT_OWNER`. | K01 8.4 |
| WD-R87 | U | wimpd shall place each child window from its parent by its link bits, and clip a child with flag bit 23 to the parent's outline. | K01 8.4 |
| WD-R88 | E | When `WD_CLOSE_WINDOW` is asked, wimpd shall take the window out of the stack, clear its invalid region, move the focus from it and end its window-part drag. | K01 8.26 |
| WD-R89 | E | When `WD_DELETE_WINDOW` is asked, wimpd shall end its autoscroll, make its children top-level, cut the menu tree back if it is a dialogue there, close it and erase it, keeping its surface mapped until no scene names it. | K01 8.26 |
| WD-R90 | E | When `WD_SET_EXTENT` is asked, wimpd shall set the extent rounded down to even OS units and open the window again in its place if it is open. | K01 8.26 |

### 5.8 Redraw and surfaces

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R95 | E | When a window is invalidated, wimpd shall add the rectangles, in surface pixels rounded outwards, to its invalid region, raise the ring's `redraw_seq` with sequentially consistent ordering, and kick the task if it sleeps. | K02-R25 |
| WD-R96 | E | When `WD_FORCE_REDRAW` names -1, wimpd shall invalidate every open window. | K01 8.5 |
| WD-R97 | E | When `WD_POLL` is asked, wimpd shall answer with the task's first shown window with an invalid area, walking the stack front first, each window followed by its children in the order they were opened, as one `WR_REDRAW` with up to 2048 rectangles, and clear that region. | K01-R07 |
| WD-R98 | X | If a redraw has more than 2048 rectangles, then wimpd shall send their bounding box. | K01-R07 |
| WD-R99 | E | When `WD_POLL` finds no window to redraw, wimpd shall answer `WR_NONE`. | K01 8.5 |
| WD-R100 | E | When `WD_REDRAW_DONE` comes, wimpd shall make the pending buffer the front, by compare-and-swap on `state`, unless a reader holds the front, and tell the compose thread. | K01-R18 |
| WD-R101 | U | wimpd shall show a surface buffer only once its task has marked it pending, and never exchange buffers while one is read. | K01-R18 |
| WD-R102 | U | wimpd shall read a surface buffer's header once each time it reads the buffer, and use it only if `frame` is non-zero, `w` and `h` are positive, `stride * h` fits a buffer and `w * 4` is at most `stride`, with the damage clamped to the frame. | K02-R13 |
| WD-R103 | U | wimpd shall hold surfaces and GPU layers by shared pointers, so that their memory stays mapped while a scene or layer list names them. | K01 9 |

### 5.9 Pointer, buttons and the wheel

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R110 | E | When a pointer report comes, wimpd shall clamp the pointer to the screen and work out which buttons were pressed and released. | K01 8.6 |
| WD-R111 | E | When SELECT or ADJUST is first pressed on a work area, wimpd shall send the click code `button << 8`; a second press within 1 s and 32 OS units on the same window with the same button, `button`; a hold that moves more than 16 OS units or lasts 0.8 s, `button << 4` at the press point. | K01 8.6 |
| WD-R112 | E | When a button is released over a work area, wimpd shall send `buttons \| 0x10000`; while one is held there, `buttons \| 0x20000` after 320 ms and then every 80 ms; MENU shall send 2. | K01 8.6 |
| WD-R113 | E | When the pointer changes work area, wimpd shall send Pointer_Leaving and Pointer_Entering, except during a window drag or an autoscroll. | K01 8.6 |
| WD-R114 | E | When the icon bar is pressed, wimpd shall send `WR_MOUSE_CLICK` with window -2 and the icon's handle to the icon's owner. | K01 8.6 |
| WD-R115 | E | When a window's furniture is pressed, wimpd shall act as K01 8.6's table of parts says: back, close, title, toggle, arrows, wells, thumbs, adjust size and frame. | K01 8.6 |
| WD-R116 | S | While an arrow or well is held on the same part, wimpd shall repeat it every 80 ms after 320 ms, skipping a repeat while the owner has unread events, and not at all for a window with flag bit 9 and not bit 8. | K01 8.6 |
| WD-R117 | U | wimpd shall send a scroll as `WR_SCROLL` to a window with flag bits 8 or 9, and otherwise as an Open_Window_Request moved by 32 OS units for a line or the visible size for a page, ADJUST reversing it. | K01 8.6 |
| WD-R118 | S | While a window-part drag runs, wimpd shall send Open_Window_Requests with the new area or offsets, and end the drag when the buttons are released. | K01 8.6 |
| WD-R119 | S | While menus are open or a drag runs, wimpd shall ignore the wheel. | K01 8.7 |
| WD-R120 | E | When the wheel turns, wimpd shall send `WR_SCROLL` to the first window outwards that asks for extended scroll requests (colours[7] bit 1), in units of 96 OS units (32 with bit &80) times 4; failing that, scroll the first window outwards with a scroll bar and an extent larger than its view. | K01 8.7 |

### 5.10 Drags

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R125 | E | When `WD_DRAG_BOX` gives type 0, or a type outside 5 to 7, wimpd shall cancel the task's drag. | K01 8.8 |
| WD-R126 | E | When a task starts a drag with `WD_DRAG_BOX` or `WD_DRAG_SPRITE`, wimpd shall end any other task's drag, which gets its `WR_USER_DRAG`, and send Pointer_Leaving to the window under the pointer. | K01 8.8 |
| WD-R127 | E | When a drag starts with no button held, wimpd shall end it at once. | K01 8.8 |
| WD-R128 | U | wimpd shall clamp a drag box to its parent box when that is not empty. | K01 8.8 |
| WD-R129 | E | When the buttons are up during a user drag, wimpd shall end it and send `WR_USER_DRAG`. | K01 8.6 |
| WD-R130 | X | If `WD_DRAG_SPRITE` names a sprite that is not found, then wimpd shall refuse it with `WE_BAD_HANDLE`; a sprite larger than the screen, with `WE_NO_ROOM`. | K01 8.8 |

### 5.11 Keys and the caret

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R135 | E | When Ctrl-Alt-Escape is typed, wimpd shall send `MSG_TASKMANAGER_OPEN` to the Task Manager at once, before the keyboard buffer. | K01 8.9 |
| WD-R315 | E | When Ctrl-Alt-A is typed, wimpd shall send `MSG_LAUNCH` to the task Launch, or to the Filer if there is none, before the keyboard buffer. | K01-R34 |
| WD-R316 | U | wimpd shall give a character that the desktop's alphabet lacks only to a task that asked for such with `WD_KEYBOARD`. | docs/KEYBOARDS.md |
| WD-R136 | U | wimpd shall hold up to 4096 keys in its keyboard buffer, and drop any more. | K01 13 |
| WD-R137 | U | wimpd shall give the next key only after the task that took the previous key has its ring's `entry_tail` past that key and one more turn of the main loop has passed, or after 1 s. | K01-R08 |
| WD-R138 | E | When a key is given with menus open and it is Escape, wimpd shall close the menus. | K01 8.9 |
| WD-R139 | E | When a key is given and there is a focus window, wimpd shall send `WR_KEY` to its owner with the caret fields and the start of the hot key chain; with no focus window, it shall start the hot key pass. | K01 8.9 |
| WD-R140 | E | When `WD_PROCESS_KEY` gives chain 0, wimpd shall type the key again; -1, run the default action; any other value, continue the hot key pass from that window. | K01 8.9 |
| WD-R141 | U | The hot key pass shall offer a key to each shown window of a live task with flag bit 12, front to back, each window's children newest first, then its siblings, and run the default action when none is left. | K01 8.9 |
| WD-R142 | U | The default actions shall be: Shift-F12 (&1DC) brings the icon bar to the front or sends it back; Ctrl-Shift-V sends `MSG_CLIPBOARD_SHOW` to the task Clipboard, if there is one; Print (&180), F1 to F9 (&181 to &189) and F10 to F12 (&1CA to &1CC) type `Key$0` to `Key$12` into the writable icon or menu item with the caret. | K01 8.9 |
| WD-R143 | S | While a writable menu item has the menu caret, wimpd shall edit it itself with the keys of K01 8.9, check a printable character against its validation and length, send a refused character to the owner as `WR_KEY` with window `WD_MENU_HANDLE + level` and icon `3 * item + 1`, and send `WR_MENU_TEXT` on each change. | K01 8.9 |
| WD-R144 | E | When `WD_SET_CARET` names -1 or an existing window of any task, wimpd shall leave the menu caret and set the focus. | K01 8.10 |
| WD-R312 | S | While a window or a window nested in it at any depth has the focus, wimpd shall draw its title bar in the title's highlight colour. | K01 8.10 |
| WD-R145 | E | When the focus window changes, wimpd shall send `WR_LOSE_CARET` to the old owner and `WR_GAIN_CARET` to the new. | K01 8.10 |

### 5.12 Menus

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R150 | E | When `WD_CREATE_MENU` has no nodes and the open menus are the task's, wimpd shall close them without Message_MenusDeleted. | K01 8.11 |
| WD-R151 | X | If a menu tree has more than 64 nodes or 1024 items, a node's items out of range or an item's submenu out of range, then wimpd shall refuse it with `WE_BAD_REQUEST` and leave the open menus as they are. | K01 8.11 |
| WD-R152 | E | When a task opens a menu while another task's menus are open, wimpd shall close those first and send that task Message_MenusDeleted. | K01 8.11 |
| WD-R153 | E | When the pointer reaches the arrow of an unshaded item with a submenu at the last level, wimpd shall send Message_MenuWarning, once each time the item is highlighted, if the item asks for it, and otherwise open the submenu or the owner's dialogue box. | K01 8.11 |
| WD-R154 | E | When SELECT chooses an item, wimpd shall send `WR_MENU` with the selections and close the tree; on a shaded item it shall only close the tree. | K01 8.11 |
| WD-R155 | E | When ADJUST or MENU chooses an item, wimpd shall send `WR_MENU` with `kept` set and leave the tree open. | K01 8.11 |
| WD-R156 | E | When a click falls outside every menu level, wimpd shall close the menus, send Message_MenusDeleted, and use the click up. | K01 8.11 |
| WD-R157 | X | If `WD_MENU_ADD` comes for a menu that is not open, not the task's or of another generation, then wimpd shall refuse it with `WE_NOT_OWNER`; if its first node does not follow the last, or the totals would pass 128 nodes or 2048 items, with `WE_BAD_REQUEST`. | K01 8.11 |
| WD-R158 | U | wimpd shall open at most 8 menu levels, with handles `WD_MENU_HANDLE + level`, and give a message sent to one to the menu's owner. | K01 8.11 |
| WD-R300 | E | Where a menu item's icon flags say sprite and not text, wimpd shall give the look the item as a sprite item, and the look shall draw the sprite that the item's text names from the pool, centred where the text would be, and the menu's width shall take the widest sprite. A name that is not in the pool draws nothing. | K01 8.11 |

### 5.13 Messages and RAMFetch

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R165 | U | wimpd shall make a message size outside 20 to 256 bytes 256, and set the sender field to the sending task. | K02 8.6 |
| WD-R166 | E | When a message's `my_ref` is 0, wimpd shall give it a new reference below `1 << 20`. | K02 8.6 |
| WD-R167 | X | If a message's non-zero `my_ref` has bits 20 and up that differ from the sending task's low 12 bits, then wimpd shall refuse it with `WE_BAD_REQUEST`. | K02-R23 |
| WD-R168 | E | When a message has a non-zero `your_ref`, wimpd shall clear the sender's matching pending message. | K02 8.6 |
| WD-R169 | X | If a message's reason is not 17, 18 or 19, then wimpd shall refuse it; reason 19 shall not be delivered. | K01 8.12 |
| WD-R170 | U | wimpd shall send a message to destination 0 to every live task, to a menu handle to the menu's owner, and to a window to its owner. | K01 8.12 |
| WD-R171 | X | If a message names a window with no owner, then wimpd shall refuse it with `WE_BAD_HANDLE`; a task that never existed, with `WE_BAD_TASK`. | K01 8.12 |
| WD-R172 | E | When a message is sent to a task that has gone, wimpd shall lose a plain one and bounce a recorded one at once. | K01 8.12 |
| WD-R173 | E | When a recorded message is given to a task, wimpd shall hold it as pending for that task, skipping a task that holds 1024. | K01 8.12 |
| WD-R174 | E | When a task polls again without answering a recorded message it has read, wimpd shall pass it to a broadcast's next task, or bounce it to its sender as reason 19. | K01 8.12 |
| WD-R175 | E | When a recorded message has been left unread for 3 s, in the ring or in overflow, wimpd shall pass it on without the task. | K01-R09 |
| WD-R176 | E | When a RAMFetch of 0 to 16 MB is sent to one task, wimpd shall grant that task leave to write into the sender's buffer, up to 16 grants per sender. | K01 8.13 |
| WD-R177 | X | If `WD_TRANSFER_BLOCK` has no grant, or its data would end past the buffer, then wimpd shall refuse it with `WE_TRANSFER_RANGE`; data past 16 MB for an owner or 64 MB in all, with `WE_NO_ROOM`. | K01 8.13 |
| WD-R178 | E | When `WD_TRANSFER_TAKE` is asked, wimpd shall give the owner at most `WD_MAX_PACKET - 1024` bytes and the total, and erase the grant once it is read to the end. | K01 8.13 |
| WD-R179 | E | When a grant has been neither written nor taken for 60 s, or its RAMFetch bounced, wimpd shall drop it. | K01 8.13 |

### 5.14 Wimp_StartTask

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R185 | E | When `WD_START_TASK` is asked, wimpd shall split the command into words, a double-quoted word holding spaces and `""` in it standing for one quote, and run it with `posix_spawnp`. | K01 8.14 |
| WD-R186 | U | wimpd shall give a child its own environment without `ROSLIN_START_TOKEN`, `ROSLIN_WIMPD` or `ROSLIN_OBEY_DIR`, plus a new `ROSLIN_START_TOKEN`, `ROSLIN_WIMPD` set to the socket's path, and `ROSLIN_OBEY_DIR` when the request has a directory after the command. | K01 8.14 |
| WD-R187 | X | If a task has 16 starts outstanding, or the spawn fails, then wimpd shall answer the start with 0 at once. | K01 8.14 |
| WD-R188 | E | When the child's first `WD_POLLED` comes, wimpd shall answer the parent with the child's handle. | K01-R10 |
| WD-R189 | E | When the child's process exits before that, wimpd shall answer with the child's handle if that task lives on in another process, and with 0 otherwise. | K01 8.14 |
| WD-R190 | E | When the child is not a task and has been seen waiting to read its input after 300 ms (Linux; twice for its first thread, or in three looks 50 ms apart for another thread with none at work), or is not a task after 8 s, wimpd shall answer with 0. | K01 8.14 |
| WD-R191 | E | When the child has not polled 30 s after initialising, wimpd shall answer with its handle if it is still live, and with 0 otherwise. | K01-R10 |
| WD-R192 | O | Where started with `--unlock`, wimpd shall refuse every start with `WE_NOT_OWNER`, and end when the last of its connections has gone. | K01-R29 |

### 5.15 System variables

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R195 | U | wimpd shall keep one set of system variables, names compared without regard to case, and answer every task from it. | K01-R15 |
| WD-R196 | E | When `WD_SET_VAR` has no value, wimpd shall delete the variable. | K01 8.26 |
| WD-R197 | X | If a name is over 255 characters or the total would pass 1 MB, then wimpd shall refuse the set with `WE_NO_ROOM`; a missing variable shall give `WE_BAD_PATH`. | K01 8.26 |
| WD-R198 | E | When `WD_ENUM_VARS` is asked, wimpd shall reply with the variables after a given name whose names match the pattern, `*` any run and `#` any one character, without regard to case, as many as fit in one packet. | K01 8.26 |
| WD-R200 | U | wimpd shall match a `WD_ENUM_VARS` pattern against a name in time no worse than the product of their lengths, whatever runs of `*` the pattern holds. | HLD-R05 |
| WD-R199 | U | wimpd shall set at start `Wimp$SolidDrags` to 1, `Boot$OSVersion` to 530, `Font$Path` to the fonts directory's real path with a trailing `/`, `Choices$Write` to `$ROSLIN_HOME/Choices`, else `$HOME/.roslin/Choices`, else `/tmp/.roslin/Choices` (made if missing), and `Choices$Path` to `<Choices$Write>.`. | K01 11.3 |

### 5.16 The icon bar, the pointer shape, AutoScroll and the Hourglass

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R205 | E | When `WD_ICONBAR_CREATE` gives side -2, wimpd shall make an icon on the left; any other side, on the right; with handles counting up from 1. | K01 8.15 |
| WD-R206 | X | If an icon would make more than 64 in all or 16 for its process, then wimpd shall refuse it. | K01 13 |
| WD-R207 | U | wimpd shall lay left icons in the order made, and right icons in three groups, ordinary, Display Manager's, Task Manager's, each in reverse order of making. | K01 8.15 |
| WD-R208 | X | If `WD_ICONBAR_ANIMATE` gives other than 1 to 16 frames, a frame name other than 1 to 31 printing characters, or a duration outside 1 to 5000 ms, then wimpd shall refuse it. | K01 8.15 |
| WD-R209 | X | If `WD_ICONBAR_DELETE` or `WD_ICONBAR_SET` names an icon not the task's, then wimpd shall refuse it with `WE_BAD_HANDLE`. | K01 8.26 |
| WD-R210 | U | wimpd shall draw the icon bar behind every window and hit-test it in front of backdrop windows, and in front of every window after Shift-F12. | K01 8.15 |
| WD-R211 | U | wimpd shall choose the pointer shape from, in order: an autoscroll pointer, the task's own shape until the pointer leaves its window, a pointer zone's (searched from the last), `ptr_double` for 0.5 s within 32 OS units of a first click, and `ptr_default`. | K01 8.16 |
| WD-R212 | X | If `WD_SET_POINTER` names a sprite not in the pool or larger than 64 by 64, or `WD_POINTER_ZONES` names another task's window, more than 64 zones, a name of other than printing characters or a hot spot of 64 or more, then wimpd shall refuse it. | K01 8.16 |
| WD-R213 | E | When `WD_AUTOSCROLL` sets flag bits 0 or 1, wimpd shall need the task's own window, refusing with `WE_BAD_HANDLE` or `WE_NOT_OWNER`, end any current autoscroll and store the new one. | K01 8.17 |
| WD-R214 | X | If a task asks to turn off another task's autoscroll, then wimpd shall leave it running; a task that starts its own shall end the other's. | K01 8.17 |
| WD-R215 | S | While an autoscroll runs, wimpd shall tick it every 10 ms or less, wait out a pause zone's pause (-1 meaning 50 cs), scroll every 8 cs, and count the pointer as over no window. | K01 8.17 |
| WD-R216 | E | When the autoscroll's owner turns it off, its window is deleted or its owner goes, wimpd shall end it. | K01 8.17 |
| WD-R217 | U | wimpd shall show the Hourglass when any task has been nested for its delay (330 ms by default), or the owner of the window under the pointer has left events unread for 500 ms, cycling six frames every 150 ms, with -1 in the mirror while it is hidden. | K01 8.18 |

### 5.17 Modes, themes and sprites

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R225 | X | If a task not named "Display Manager" asks to change the mode and wimpd was not started with `--control`, then wimpd shall refuse it with `WE_NOT_OWNER`; and so with the colour depth and the night light, which any task may ask for. | K01-R22 |
| WD-R226 | X | If the new mode is not in the list or does not fit the surfaces, then wimpd shall refuse it with `WE_BAD_REQUEST`. | K01 8.21 |
| WD-R227 | E | When the mode changes, wimpd shall close the menus, end a window drag and any recording, clamp the pointer, tell the display and the compose thread, broadcast Message_ModeChange with the screen size, open again each top-level window without flag bit 6, post an Open_Window_Request with behind -3 to the owner of every top-level open window, and publish the mirror. | K01-R24 |
| WD-R228 | E | When the display refuses a mode, wimpd shall go back to the mode the display kept. | K01 8.21 |
| WD-R317 | E | When the colour depth is set with `WD_MODE`, wimpd shall show every frame from then on in it. | docs/DEPTH.md |
| WD-R318 | E | When the night light is set with `WD_MODE`, from 0 (off) to 100, wimpd shall show every frame from then on through it and broadcast `MSG_NIGHT_LIGHT` with the strength. | docs/NIGHT.md |
| WD-R319 | E | When `WD_SET_MOVING` or the choices file's `moving` line chooses what moves over the backdrop, wimpd shall have it shown, but for as long as the machine is on its battery, which it shall look at every 5 s. | docs/SEASONS.md |
| WD-R229 | X | If a theme's name is not a leaf of 1 to 63 characters with no `/` and no leading `.`, then wimpd shall refuse it with `WE_BAD_PATH`. | K01 8.20 |
| WD-R230 | E | When a theme is set, wimpd shall first load a probe of it, change nothing if that fails, and otherwise load it, replay the IconSprites files and pool areas, publish the mirror, broadcast Message_WimpThemeChanged and invalidate every open window. | K01 8.20 |
| WD-R231 | X | If `WD_SET_LOOK`'s reload fails, then wimpd shall restore the old look lines. | K01 8.20 |
| WD-R232 | X | If a backdrop tile is not a plain regular file of at most 64 MB, then wimpd shall refuse it. | K01 8.20 |
| WD-R233 | U | wimpd shall read an IconSprites file once, of at most 8 MB, without following a link, keep its bytes, and hold at most 2048 files, 64 MB and 32M pixels in the pool. | K01 8.20 |
| WD-R237 | U | wimpd shall count every decoded sprite the pool holds against the pool's 32M pixels, and take a sprite area's sprites out of the pool when its slot is replaced or its task goes. | HLD-R07, K01 8.20 |
| WD-R234 | X | If `WD_AREA_SPRITES` gives a slot outside 0 to 7, a size outside 12 bytes to 16 MB, or a descriptor that `wire::shm_is()` does not report as memory, then wimpd shall refuse it. | K02-R18 |
| WD-R235 | U | On Linux wimpd shall read a task's sprite area with `pread` and never map it. | K01 12 |
| WD-R236 | U | wimpd shall check every GPU buffer descriptor with `fstat`: not a directory, socket, FIFO or device, and large enough for the buffer. | K01 12 |

### 5.18 The scene and the compose thread

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R240 | U | The compose thread shall draw only from a `Scene` that the Wimp thread does not change after it hands it over. | K01-R11 |
| WD-R241 | U | The Wimp thread shall never wait for a frame. | K01-R12 |
| WD-R242 | U | The compose thread shall wait at most 2 ms for a scene, and with no answer draw from the last scene and ask again later. | K01-R12 |
| WD-R243 | U | The compose thread shall compose at most one frame every 16 ms after the last frame shown (4 ms while a presenter says in `take_at` when it takes its lists, one for each refresh of its panel), and only when the display is ready. | K01-R25 |
| WD-R243a | E | When only the pointer has moved and the display is direct, the compose thread shall pass the pointer to the display at once, as no frame (Display::pointer), and it shall not count as a frame for WD-R243. | K01-R25 |
| WD-R243c | E | When input comes (a move of the pointer, a key, a button, a wheel), wimpd shall set each processor's energy_performance_preference to "performance", and 250 ms after the last input it shall put back the preference it found, unless the preference found is "performance" or "power" (`boost.h`). Where no processor has that file, it shall do the same with each cpufreq policy's `scaling_min_freq`, raised to two thirds of `cpuinfo_max_freq` and no higher than `scaling_max_freq`; it shall not raise it, and within 500 ms of input it shall put it back, while any `scaling_max_freq` or `max_perf_pct` is lower than at wimpd's start (the heat guard holds the processor). It shall keep the preference found in /run/roslin/boost-baseline (the least speeds in boost-baseline-min) while it is changed, and at its start put back one left there; ended by a signal (SIGTERM, SIGINT, SIGHUP, SIGQUIT, SIGSEGV, SIGBUS, SIGABRT, SIGFPE, SIGILL) it shall put it back before it ends; and it shall say in its log whether the boost is on, or off and why. roslin-init shall put back a preference left in that file when wimpd has ended. | K01-R25 |
| WD-R243b | S | While a presenter is busy flipping (it takes each list a while after it was published) and the time between its takes is known, the compose thread shall compose the next frame 4 ms before the presenter's next take is due, not at once. | K01-R25 |
| WD-R243d | S | While the table's `take_at` is not 0, the compose thread shall go by it and not by WD-R243b: if it is within the next 50 ms, it shall begin the next frame before it by the longest time a list has lately taken to make and 1 ms (2 to 6 ms in all), and otherwise at once. wimpd shall clear `take_at` when it gives a presenter up. | K01-R25 |
| WD-R243e | S | While `take_at` is not 0 and `take_flags` has `WL_TAKE_POINTER`, the compose thread shall pass a move of the pointer on at once while a frame waits for its time or for the display. Without the flag the pointer goes with that frame. | K01-R25 |
| WD-R244 | X | If an attached presenter has not acknowledged a frame within 250 ms of its publishing or of the presenter's attaching, then the `layers` back end shall treat it as gone. | K01-R13 |
| WD-R245 | S | While a presenter is attached, wimpd shall not publish a new layer list until the presenter has acknowledged the last one. | K02-R26 |
| WD-R246 | U | A scene's layers shall be, back to front: the icon bar unless it is in front, each window in the stack from the back followed by its children (menu-tree dialogues left out), the icon bar if in front, and the menu levels. | K01 8.22 |
| WD-R247 | U | The compose thread shall apply a pending mode change between frames, and skip a scene whose size is not the display's. | K01 8.23 |
| WD-R248 | U | The compose thread shall merge more than 64 changed rectangles into their bounding box. | K01 8.23 |
| WD-R249 | S | While an icon animation runs, the compose thread shall keep making frames. | K01 8.23 |
| WD-R250 | O | Where started with `--check-frames`, wimpd shall compose every changed frame whole as well, log each difference and correct the frame, and on the first write `frame-composed.png` and `frame-whole.png` to `$ROSLIN_CHECK_DIR` when it is set. | K01 8.23 |
| WD-R251 | U | The two threads shall share one mutex, held only for a few assignments, with a pipe to wake the Wimp thread. | K01 9 |
| WD-R252 | U | wimpd shall never read the layer table's counts back from the table, which the presenter can write. | K01 12 |

### 5.19 Displays and input

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R255 | O | Where the display is `drm[:DEVICE]` (by default `/dev/dri/card0`), the back end shall ask to be DRM master, use the first connected connector with modes and its preferred mode (else its first), draw into a dumb buffer, flush with `DIRTYFB` of at most 64 clips, scale by whole numbers and blank with DPMS; where its first scale is above 1 and the connector has a quicker mode of the desktop's own size, it shall use that mode at a scale of 1. | K01 8.23 |
| WD-R256 | O | Where the display is `layers` or `layers:evdev`, the back end shall publish the layer list for a presenter, within 256 layers, 4096 rectangles, 16 a layer and 256 damage rectangles; `layers:evdev` shall also read evdev input. | K01 8.23 |
| WD-R257 | X | If `WD_GPU_LAYER` is asked without a `layers` display or one with layers of its own (WD-R310), then wimpd shall refuse it with `WE_NO_GPU`; a GPU layer shall have at most 4 buffers of at most 8192 pixels each way. | K01 5.5 |
| WD-R258 | U | Each display method shall run on one thread: `set_mode()`, `show()`, `pointer()`, `ready()` and `frame_memory()` on the compose thread, the input methods and `blank()` on the Wimp thread. | K01 9 |
| WD-R259 | O | Where evdev input is read, wimpd shall classify each device as a keyboard, absolute pointer, relative pointer, touchpad or game controller, watch `/dev/input` and rescan 100 ms after a change, keep open each device that is still there, and report as let go the keys and buttons that a device held when it went. | K01 8.24 |
| WD-R260 | U | wimpd shall map keys with the layout in use (the UK's when none is chosen; docs/KEYBOARDS.md 4), Ctrl turning letters into control codes, and give special keys RISC OS's codes as K01 8.24 lists them, Shift adding &10 and Ctrl &20. | K01 8.24 |
| WD-R320 | U | wimpd shall take the keyboard's choices from `$ROSLIN_HOME/Choices/Keyboard`, or from `$ROSLIN_KEYBOARD` until there is one, and let only the tasks Keyboard, Unlock and Install (or any with `--control`) change them or type by `WD_KEYBOARD`, and none while the screen is locked. | docs/KEYBOARDS.md |
| WD-R321 | O | Where it is not started with `--unlock`, wimpd shall give the state of up to four game controllers to the programs that connect to the socket named in `ROSLIN_PADS`, and make keys of the controllers while no program reads them. | K01 8.24 |
| WD-R261 | U | wimpd shall report one wheel notch as 96 OS units. | K01 8.7 |

### 5.20 The blanker

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R265 | U | The blanker's delay shall come from `--blank`, else `$ROSLIN_BLANK`, replaced by the choices file's `blank` line and `WD_SET_BLANK`, clamped to 0 to 600 minutes, 0 meaning never. | K01 8.19 |
| WD-R266 | E | When the screen has had no input for the delay, or SIGUSR1 comes, wimpd shall darken it; on input or SIGUSR2, light it. | K01 8.19 |
| WD-R267 | E | When input wakes the screen, wimpd shall pass on motion, and swallow a waking button press with everything until all buttons are up, a waking key until released (10 s at most, or 0.5 s with no internal number), and a waking wheel turn. | K01 8.19 |
| WD-R268 | S | While a window has done 10 or more redraws of at least 10,000 pixels, or a GPU layer advanced 10 or more frames, in the last second, wimpd shall not count idle time, and shall not light a dark screen for it. | K01 8.19 |
| WD-R269 | U | wimpd's signal handlers shall only store into an atomic, and the main loop shall act on it. | K01 9 |
| WD-R270 | E | When the blanker's state changes, wimpd shall call the display's `blank()`, log the result and write the blank state file (`--blank-state` or `$ROSLIN_BLANK_STATE`), opened with `O_NOFOLLOW` and mode 0644, with the lines `state`, `why`, `delay`, `by` and `busy`. | K01 5.10 |

### 5.21 The lock screen

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R275 | S | While roslin-init has not given wimpd `ROSLIN_LOCK_FD`, or the helper has not said `READY N` with N of 1 or more, wimpd shall never lock. | K01 8.19.1 |
| WD-R276 | U | wimpd shall remove `ROSLIN_LOCK_FD` from its environment, so that no started task sees it. | K01 8.19.1 |
| WD-R277 | E | When the screen has been dark for want of input for 30 s and `lock blank` is on, or SIGURG, Ctrl-Alt-L or `WD_CTL_LOCK` code 1 comes, or the helper says `REMOVED` and `lock key` is on, wimpd shall lock the screen. | K01 8.19.1 |
| WD-R278 | E | When the screen locks, wimpd shall let go of the keys held in the mirror and tell the helper `locked`. | K01 8.19.1 |
| WD-R279 | S | While the screen is locked, wimpd shall compose only the backdrop, the lock box and the Wimp's own pointer, publish no task's surface, and give no key, click, wheel turn or pointer move to any task. | K01-R27 |
| WD-R322 | E | When a mouse button is pressed on the lock box's last line, which names the keyboard's layout, wimpd shall go on to the next layout. | docs/KEYBOARDS.md 8.2 |
| WD-R286 | E | When the screen locks, wimpd shall compose no frame from a scene made before the lock. | K01-R27 |
| WD-R280 | S | While the screen is locked, wimpd shall not move the pointer for a task. | K01 8.19.1 |
| WD-R281 | E | When the helper answers `OK` to a PIN wimpd sent, wimpd shall unlock and give the tasks the pointer and buttons as they are. | K01-R28 |
| WD-R282 | E | When the helper answers `NO`, wimpd shall take a PIN again; a `SAY` line shall go on the box's last line. | K01 8.19.1 |
| WD-R283 | X | If the helper's descriptor closes while the screen is locked, then wimpd shall stay locked and say "The key's helper has stopped. Restart the machine with its button." | K01-R28 |
| WD-R284 | X | If `WD_CTL_LOCK` brings a stand-in helper when roslin-init gave one, or with `--unlock`, then wimpd shall refuse it with `WE_NOT_OWNER`. | K01 5.3 |
| WD-R285 | U | wimpd shall write the lock's state to the file named by `--lock-state` or `$ROSLIN_LOCK_STATE` as the lines `state`, `why`, `keys`, `helper`, `onblank`, `onkey`, `taken`, `busy` and `say`. | K01 5.10 |

### 5.22 Start, options and exit

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R290 | X | If an option is not one of K01 5.8's, then wimpd shall print its usage and exit with 2. | K01 5.8 |
| WD-R291 | U | wimpd shall take its resources from `--res`, else `$ROSLIN_RES`, else the path compiled in. | K01 8.1 |
| WD-R292 | X | If the theme, the display, a socket or the mirror cannot be made at start, then wimpd shall print why and exit with 1. | K01 10.3 |
| WD-R293 | U | wimpd shall take the desktop's size from the display, or from `--size` (64 to 16384 pixels each way, 1280 by 800 by default); a `--size` or `--panel` out of range shall be a bad option. | K01 11.1 |
| WD-R294 | U | wimpd shall apply at start the first `mode W H SCALE` line of `$ROSLIN_HOME/Choices/Display`, or of the `--choices` file when that file does not exist, if the mode is in the list, and with it the first `colours` line, the colour depth, and the first `night` line, the night light. | K01 8.1 |
| WD-R295 | O | Where `$ROSLIN_DESKTOP_CPU` is set, wimpd shall pin both its threads to that processor. | K01 8.1 |
| WD-R296 | X | If `WD_SHUTDOWN` comes from a task not named "Task Manager", then wimpd shall refuse it with `WE_NOT_OWNER`. | K01-R22 |
| WD-R297 | E | When `WD_SHUTDOWN` is accepted, wimpd shall end with status 11 for flags bit 0, else 12 for bit 5, else 13 for bit 6, else 10. | K01-R26 |
| WD-R298 | X | If `poll()` fails other than with `EINTR`, then wimpd shall end its main loop. | K01 8.2 |
| WD-R299 | U | The main loop's timeout shall be at most 100 ms, shortened for pending work as K01 8.2 says. | K01 8.2 |

### 5.23 Pictures of the screen

| id | pat. | requirement | trace |
|---|---|---|---|
| WD-R325 | E | When `WD_CAPTURE_START` or one of the recorder's hot keys (Ctrl-Alt-C, Ctrl-Alt-R, Ctrl-Alt-P) comes, wimpd shall start the program that `--capture` or `$ROSLIN_CAPTURE_BIN` names, with one end of a socket pair as descriptor 3 and an environment that wimpd writes out, or tell the one that runs. | K01 8.19.3 |
| WD-R326 | X | If a `WD_CAP_` request comes on any socket but the recorder's, or another request on the recorder's, then wimpd shall refuse it. | K01-R30 |
| WD-R327 | X | If wimpd runs as an ordinary user and the recorder's file is not root's, or a user other than root can read or write it, then wimpd shall start no recorder. | K01 12 |
| WD-R328 | S | While the screen is locked, or a private window is shown, wimpd shall refuse a picture and hold back a recording's frames. | K01-R31 |
| WD-R329 | S | While the user chooses what to take a picture of, wimpd shall tell no task of the pointer, the buttons or the keys. | K01 8.19.3 |
| WD-R330 | S | While a recording is made, wimpd shall draw its sign in front of the windows and the menus, saying `Recording`, `Paused` or `Waiting`. | K01-R32 |
| WD-R331 | E | When `WD_CAP_SOUND` is asked while a recording is made, wimpd shall make memory for the sound, give it to soundd on a connection that roslin-init makes, and give it to the recorder, waiting for no answer from soundd. | K01 8.19.3 |
| WD-R332 | X | If a presenter has not made a picture within 1 s, then wimpd shall answer the recorder that it could not be drawn. | K01 8.19.3 |

## 6. Interfaces

K01 and K02 give each in full; this document does not repeat them.

| interface | where |
|---|---|
| the task socket and its requests | K01 5.1, 5.2; K02 5.1, 5.4 |
| control requests | K01 5.3; K02 5.5 |
| the presenter socket | K01 5.4; K02 5.2 |
| the packet header, errors, reason codes, messages | K02 5.3, 5.6 to 5.8 |
| shared memory: mirror, ring, surface, layer list, GPU block | K01 5.5; K02 7.5 to 7.9 |
| messages wimpd sends | K01 5.7 |
| the command line, exit status, signals and state files | K01 5.8 to 5.10 |
| options and environment | K01 11 |

## 7. Verification

The suites are in `tests/suites.tab` (K01 14).

| test | requirements |
|---|---|
| `tests/wimptest.cpp` | WD-R43, WD-R97, WD-R174, WD-R175, WD-R188 |
| `tests/menutest.cpp` | WD-R114, WD-R150 to WD-R158, WD-R205, WD-R207 |
| `tests/keytest.cpp` | WD-R136 to WD-R143 |
| `tests/dragtest.cpp` | WD-R130, WD-R176 to WD-R179, WD-R195 |
| `tests/surftest.cpp` | WD-R18, WD-R100 to WD-R102 |
| `tests/displaytest.cpp` | WD-R225 to WD-R228 |
| `tests/robusttest.cpp` | WD-R06, WD-R09, WD-R24 to WD-R29, WD-R53, WD-R187 to WD-R191 |
| `tests/wirefuzz.cpp` | WD-R15, WD-R22, WD-R23, WD-R26 |
| `tests/layertest.cpp` | WD-R244, WD-R245, WD-R252, WD-R256 |
| `tests/composebench.cpp` | WD-R241 to WD-R243 |
| `tests/closeuptest.cpp` | WD-R303 to WD-R307 |
| `tests/capturetest.cpp` | WD-R325 to WD-R332 |
| `tests/keyboardtest.cpp`, `tests/keyboardapp.cpp` | WD-R260, WD-R316, WD-R320 |
| `tests/gamepadrules.cpp`, `tests/padstest.cpp`, `tests/gamepadstest.cpp` | WD-R321 |
| `tests/planestest.c`, `tests/screenlayertest.cpp` | WD-R310, WD-R311 |
| `tests/snowtest.cpp` | WD-R319 |
| `tests/blanktest.cpp` | WD-R265 to WD-R268 |
| `tests/padrules.cpp` | WD-R261 |
| `tests/wimpcmp/` | WD-R80, WD-R81, WD-R97 |
| `make tsan` | WD-R240, WD-R241, WD-R251 |
| `make check-wimpd` | WD-R15, WD-R22 |
| hktest, stage0-hardkey (apps/hardkey/spec.md) | WD-R275 to WD-R285 |

Tests we want:

- the presenter socket refusing another user and every request but
  `WD_CTL_LAYERS` (WD-R11, WD-R12);
- the control requests refused without `--control` (WD-R32);
- `WD_SHUTDOWN`'s four statuses, and its refusal by name (WD-R296,
  WD-R297);
- variables: the 1 MB total, a 256-character name, enumeration with `#`
  (WD-R197, WD-R198);
- a menu tree past its limits, and `WD_MENU_ADD`'s refusals (WD-R151,
  WD-R157);
- the icon bar's limits and its animation's refusals (WD-R206, WD-R208);
- the blanker's state file, and a screen held lit by moving pictures
  (WD-R268, WD-R270).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| WD-R200 | `WD_ENUM_VARS`'s matcher (`wimpd.cpp`, the `match` lambda) tries every place for each `*` by recursion, with no memo. A pattern of 20 `*` and a character no name holds, against a 30-character name, makes some 5 × 10^13 calls; a pattern of some 65,000 `*` recurses that deep through `std::function`. Either holds wimpd's one Wimp thread, and so the whole desktop, or overflows its stack. Any connection may send it, even before `WD_INITIALISE`. |
| WD-R279 | `update_shape()` does not look at the lock. A task's shape set with `WD_SET_POINTER` (any 64 by 64 pool sprite, in full colour) stays while the frozen `ptr_window` matches, and `cursor_now()` gives it to the composer, so a task's picture is drawn on the lock screen as the pointer. `WD_SET_POINTER` is not refused while locked either. |
| WD-R286 | `on_locked()` only marks the desktop changed. If the Wimp thread does not answer the compose thread's next ask within 2 ms, the compose thread draws from its last scene, which holds the task windows, and a task's `WD_REDRAW_DONE` in that time puts its new pixels on the screen. |
| WD-R237 | `Look::add_area()` adds each sprite to the pool by name and never takes one out. Replacing a slot's area, sending the same IconSprites path again, or the task going (`drop()` removes only `pool_areas`) leaves the old decoded sprites in place, and each `WD_AREA_SPRITES` is held to 32M pixels on its own only. A task that sends slot 0 again and again, each time with 16 MB of newly named sprites, grows wimpd and its compose thread without limit. |
| WD-R126 | `drag_sprite()` sets `udrag` with no `udrag_end()` first, as `WD_DRAG_BOX` has, so another task's drag is taken over and that task never gets its `WR_USER_DRAG`. |
| WD-R05 | The sockets' paths are unlinked only when the main loop ends; the `return 1` paths after the bind (a presenter socket or the mirror that cannot be made) leave the file. |
| WD-R17 | A held-back `WD_START_TASK` reply is sent even when the request had `WD_NOREPLY` (`start_reply()` calls `tx()`). |
| WD-R29 | A write error on a task's socket dooms it with an empty reason (`doom(t, "")`), so it is closed without a log line, as at end of file. |
| WD-R66 | If no read-only descriptor of the mirror can be made, the writable one is given to tasks (`mirror_ro = mirror_fd`), with a warning only when the seal also failed. |
| WD-R168, WD-R169 | The sender's pending entry for `your_ref` is erased before the reason is checked, so a message refused for its reason still stops the original bouncing. |
| WD-R179 | A grant's time is renewed on `WD_TRANSFER_BLOCK` only; `WD_TRANSFER_TAKE` does not renew it, so an owner reading slowly can lose a grant part read. |
| WD-R293 | A `--size` or `--panel` value out of range, or that does not parse, is ignored without a word. |
| WD-R295 | `wire::pin_desktop_cpu()` pins the calling thread only, and runs after the compose thread has started, so the compose thread is not pinned. |

The lock box's copy of the PIN is also not wholly wiped. `Locker::wipe()`
and `lock_key()` write zeros over the PIN and the line that is sent, but
the `push_back` of `Locker::key()` and the joining of
`"unlock " + pin + "\n"` can leave freed buffers that hold it. [apps/hardkey/spec.md](../apps/hardkey/spec.md)
HK-R84 states that requirement.

## 9. Known limitations

K01 15 and K02 15 list them. Those that bear on these requirements:

- The rights of the Task Manager and the Display Manager rest on task
  names, which any task can choose (WD-R225, WD-R296).
- Running any command, setting the theme, backdrop, look, blank delay or
  variables, sending any message, setting the caret in any window and
  moving the pointer are open to any task, as on RISC OS.
- Input is handled when it arrives, not at the next poll, and a redraw is
  one event with all its rectangles.
- A key is held back at most 1 s for a task that does not poll
  (WD-R137).
- Wimp_DragBox types other than 5 to 7 cancel the drag (WD-R125).
- The DRM back end uses the first connected connector, modes no larger
  than the preferred one, and whole-number scales (WD-R255).
- No input method; a character outside the alphabet goes only to a task that takes one (WD-R260).
- On macOS there is no DRM, no evdev and no sealing (WD-R67, WD-R68).

## 10. Related documents

- [K01](../../ROSLINSPEC/key/K01-wimpd.md): wimpd's design.
- [K02](../../ROSLINSPEC/key/K02-wimp-protocol.md): the protocol.
- [K03](../../ROSLINSPEC/key/K03-libriscos-wimp.md): the task side.
- [K11](../../ROSLINSPEC/key/K11-presenter-display.md): the presenter and the displays.
- [apps/hardkey/spec.md](../apps/hardkey/spec.md): the lock helper and the lock box's PIN.
- [init/spec.md](../init/spec.md): roslin-init, which starts wimpd and acts on its exit.
