# M01 Task Manager, Free, Pinboard and the Hourglass

This component is four small parts of the desktop that do the work of RISC OS's Switcher, Free, Pinboard and Hourglass modules. On RISC OS these are modules: pieces of the operating system loaded into shared memory (see [module](../glossary.md#m)). On ROSLIN three of them are ordinary [Wimp](../glossary.md#w) tasks: `!TaskManager`, `!Free` and `!Pinboard`. The fourth, the Hourglass, is not a program. It is state that wimpd keeps for each task and draws in place of the pointer.

## 1. Purpose

This document specifies how the desktop lists and quits tasks, shuts itself down, shows free disc space, holds files pinned to the backdrop and shows the busy pointer. It covers these sources:

- `apps/taskmanager/taskmanager.cpp`, the Task Manager.
- `apps/free/free.cpp`, Free.
- `apps/pinboard/pinboard.cpp`, the Pinboard.
- `libriscos/riscos_taskmanager.h` and its implementation in `libriscos/wimp.cpp`, the TaskManager calls for other programs.
- `wimpd/hourglass.h`, with the Hourglass code in `wimpd/wimpd.cpp` and `wimpd/compose.cpp`.

The reader is assumed to know Linux and C. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md). Sizes on the screen are in [OS units](../glossary.md#o), RISC OS's screen coordinate unit, with y counting upwards. Times written in cs are in centiseconds, hundredths of a second. SELECT, MENU and ADJUST are RISC OS's names for the left, middle and right mouse buttons.

## 2. Context

A Wimp [task](../glossary.md#t) is a program that has called Wimp_Initialise and takes part in the desktop through [wimpd](../key/K01-wimpd.md). Each of the three programs here is one such task, in a Linux process of its own. They talk to wimpd through [libriscos](../key/K03-libriscos-wimp.md). The Task Manager and Free describe their windows as JSON through [Declaritive](../key/K13-declaritive.md). The Pinboard uses the Wimp calls directly.

[roslin-init](../key/K12-init.md) starts the Pinboard and the Task Manager in the default session, together with the Filer, the Display Manager and the small icon bar tasks. Free is an application in the system's `Apps` directory that the user runs from the [Filer](../key/K18-filer.md).

```mermaid
flowchart LR
    init["roslin-init"] -->|starts| pin["!Pinboard"]
    init -->|starts| tm["!TaskManager"]
    filer["Filer"] -->|"DataLoad drops"| pin
    filer -->|runs| free["!Free"]
    tm -->|"WD_ENUM_TASKS, WD_SHUTDOWN"| wimpd["wimpd"]
    pin -->|"Wimp requests"| wimpd
    free -->|"Wimp requests"| wimpd
    apps["Other tasks"] -->|"WD_HOURGLASS"| wimpd
    apps -->|"Message TaskManager_Shutdown"| tm
    wimpd -->|"pointer snapshot: hourglass frame"| comp["Compose thread"]
    tm -->|"/proc"| linux["Linux kernel"]
    free -->|"statvfs, /proc/mounts"| linux
    wimpd -->|"exit status"| init
```

The parts relate to RISC OS as follows.

| ROSLIN part | RISC OS part | Kind on ROSLIN |
|---|---|---|
| `!TaskManager` | Switcher (the Task Manager module) | Declaritive Wimp task |
| `!Free` | Free module | Declaritive Wimp task |
| `!Pinboard` | Pinboard module | Plain libriscos Wimp task |
| Hourglass | Hourglass module | State in wimpd, drawn by the compose thread |

## 3. Behaviour

### 3.1 Task Manager start-up

The Task Manager registers with wimpd under the task name `Task Manager`. The name matters. wimpd and libriscos find the Task Manager by this name, and wimpd lets only a task of this name end the desktop.

1. The program ignores `SIGPIPE`, so that a write to a wimpd that has ended returns an error instead of killing the program.
2. It calls `decl_initialise(0, "Task Manager", &me)`.
3. It loads `!Sprites,ff9` from its own directory with `wimp_icon_sprites()`. The file holds the cog sprite `!taskmanager`.
4. If the first argument is `--restart-box`, it runs only the restart box (section 3.6) and returns.
5. It registers the Declaritive painter `memory`, which draws a 30 x 26 pixel memory chip in green, black and dark grey.
6. It loads its choices from `$ROSLIN_HOME/Choices/TaskManager` (section 6).
7. It creates the window `taskmanager`, titled `Task manager`, 1200 x 1060 OS units, resizable, with no scroll bar and a tick of 100 cs. A tick is a Declaritive event sent to the program at that interval. The window starts closed. The same description puts the cog on the [icon bar](../glossary.md#i) with a menu of seven entries: Task display, New task window, Lock the screen, Shutdown, Shut down and power off, Shut down and restart, and Quit.
8. It makes the hot-key window (section 3.5).
9. With `--open` as the first argument, it opens the task display at once.
10. It enters its main loop.

The main loop polls the Wimp itself with `wimp_poll()`, or with `wimp_poll_idle()` when null events are wanted and the idle time is above 0 ms. It uses the event mask and idle time that the last `decl_dispatch()` returned. Polling itself lets the Task Manager see hot keys, messages and acknowledgements before Declaritive does. Every other event goes to `decl_dispatch()`.

The program ends when the user chooses Quit from the icon bar menu, when it receives Message_Quit, when a poll fails, or when a shutdown completes.

wimpd keeps the Task Manager's icon rightmost on the icon bar, whatever the order in which the tasks started. The Display Manager's icon comes next to its left. The [wimpd specification](../key/K01-wimpd.md) describes the icon bar.

### 3.2 The task display

The task display is a Declaritive tree with three groups.

| Group | Row id | What it holds |
|---|---|---|
| Applications | `g-apps` | Every task that is not a desktop task |
| Desktop | `g-desk` | The tasks named Filer, Filer Action Window, Pinboard, Task Manager, Display Manager, Battery and Free |
| System | `g-serv` | The non-Wimp processes the desktop runs on |

The tree has the columns Task, Memory (150 units wide, sortable), CPU (110 units wide, sortable) and a memory bar (260 units wide). It shows 6 rows before it grows. Below it is the services' tree (section 3.10). Below that a row named `system` holds the memory-chip picture `memory-icon` (60 x 52), a parts bar `memory` and a text `free`.

The display opens when the user clicks SELECT on the icon bar icon, chooses Task display, presses Ctrl-Alt-Escape, or starts the program with `--open`. On opening, the cog turns a quarter turn in 500 ms. The Task Manager plays 16 frames through `wimp_iconbar_animate()`. The first 15 frames are named `!taskmanager@N`, where N is the frame number times 90 divided by 16, so N rises from 5 to 84 degrees. The last frame is `!taskmanager` itself. wimpd rotates the one sprite to make each frame.

A refresh reads the tasks and the processes and then updates the tree.

1. It reads the task list with `taskmanager_enumerate_tasks()` in buffers of 1024 entries.
2. On Linux, it reads every `/proc/PID/stat` for the parent, the user and system CPU time, the start time and the resident pages. On the Mac, it reads each process it needs with `proc_pidinfo()` instead. It skips zombies.
3. It finds wimpd as the process at the other end of its own connection (`wimp_server_pid()`). It may not be an ancestor: on a machine roslin-init starts both.
4. It puts each task in the Desktop or Applications group. A task's row id is `t` followed by its handle. When the program's path, from `/proc/PID/exe` on Linux or `proc_pidpath()` on the Mac, ends in `runarm32`, the name gets the suffix ` (ARM)` (see [runarm32](M14-runarm32.md)). The icon is `sm!app` or `!app` from the program's application directory, whose `!Sprites,ff9` and `!SpritesV,a6f` the Task Manager merges into its own sprites once per directory.
5. Under each task it lists the task's helpers. A helper is a non-Wimp process that descends from the task's process, such as an engine or a task window's program. The search starts at the task's children and goes down at most 9 generations. A process that is itself a task, or is wimpd, is not a helper, and the search does not go below it. Every helper's row lies directly under its task's row, whatever its generation. A helper's row id is `p` followed by its pid.
6. It lists the System group's processes: wimpd and the other children of wimpd's parent. When the parent is roslin-init, all of these count, and roslin-init is listed too. Otherwise only processes named `soundd`, `netd`, `roslin-keyring`, `presenter` and `heat` count.
7. It computes each row's CPU as the change in CPU seconds over the wall seconds since the last sample, times 100. A process seen for the first time shows 0, and so does a process whose CPU time has gone down. The figure is shown as a whole percentage and is blank below 0.5 %.
8. It shows memory in KB, MB, GB or TB, 1024 to a step, moving to the next unit at 1000. A figure in MB or above has one decimal when it is below 10. A task's memory is the `memory_k` that `taskmanager_enumerate_tasks()` gives. The memory of a helper or a process of the System group is its resident set from step 2. The bar is the row's memory over the largest memory of any row that is not a group's, rounded to 1/200, with a scale of at least 1024 KB.
9. A group row shows its name, two spaces and, in brackets, the count of the rows directly under it: tasks for Applications and Desktop, processes for System. Its memory and CPU are the sums of all its rows, helpers included. Groups are bold.
10. It compares the shape of the tree, which is each row's id, parent, name and icon. When the shape has changed, it sends all the rows. Otherwise it sends only the rows whose cells changed.
11. It reads the system memory. On Linux, the total is `MemTotal` from `/proc/meminfo`, free is `MemAvailable` and cached is `MemAvailable` less `MemFree`. On the Mac, the total is `hw.memsize`, free is the free and inactive pages together, and cached is the inactive pages. The parts bar shows used memory in `#1D4F9C` and cached memory in `#8FA9CF`, and changes only when a value changes in whole megabytes. The text reads, for example, `1.5 GB free`.

A refresh happens in three cases, and only while the display is open:

- once a second, on each Declaritive tick;
- at once on Message_TaskInitialise (`0x400C2`) or Message_TaskCloseDown (`0x400C3`), unless the last refresh was 250 ms ago or less, in which case the next tick does it;
- each time the display is opened, before it is shown.

After a helper is stopped, the next tick shows the change.

When the user opens or closes a group, the Task Manager records the closed groups and saves them to its choices file.

### 3.3 Quitting one task or helper

The user presses MENU over a row or over the window's background. The Task Manager builds its own menu, titled `Task manager`, opened 64 units left of the pointer. Its first entry names the row: `Task 'name'` for a task or for the background, `Process 'name'` for a helper or a process of the System group, or the group's name. It leads to a submenu titled `Task` or `Process` that holds one entry, Quit. The next three entries are Shutdown, Shut down and power off, and Shut down and restart, as on the icon bar menu. The first entry is shaded unless the row can be quit. Groups and the System group's processes cannot be quit. Quit on the Task Manager's own row ends it at once, as Quit on its icon bar menu does.

A task is asked before it is told to quit. This is RISC OS's PreQuit protocol. A recorded message is one that returns to its sender if no task acknowledges it (see [recorded message](../glossary.md#r)).

1. The Task Manager sends Message_PreQuit (8), 24 bytes long with a flags word of 1, as a recorded message to the task. Flag bit 0 means that only this task is to quit. It keeps the message's reference and the task's handle.
2. If the task does not object, the message returns as reason 19 (`WR_MESSAGE_ACK`) with the same reference.
3. The Task Manager then sends Message_Quit (0), 20 bytes long, to the task as an ordinary message, not a recorded one, and clears its state.
4. If the task objects, it acknowledges the PreQuit, and nothing more happens until it is ready. It then presses the key &1FC with `Wimp_ProcessKey`. The Task Manager receives the key and sends Message_Quit to the task (step 3).

A helper is stopped with `SIGTERM`. The Task Manager sends it only to a pid above 1. On Linux, when a start time was recorded for the row, it sends the signal only when the process's start time in `/proc/PID/stat` still matches. The check keeps a reused pid from being signalled.

While its own menu is open, the Task Manager answers Message_HelpRequest (`0x502`) whose window handle is a menu handle. It asks wimpd which entry is under the pointer with `wimp_get_menu_state()` and replies with Message_HelpReply (`0x503`). The [help specification](M04-help.md) describes the help protocol.

### 3.4 Shutting the desktop down

The shutdown follows RISC OS's Switcher. It starts from the Shutdown entry of either menu, from Ctrl-Shift-F12 when nothing is waiting, or from Message TaskManager_Shutdown (`0x53D40`) sent by `taskmanager_shutdown()` in another program. The first three start it with flags 0, and the restart box follows (3.6). Shut down and power off, on either menu, starts the same shutdown with flags bit 6 (`0x40`), and Shut down and restart with bit 5 (`0x20`): the tasks are asked in the same way and may object in the same way, and then roslin-init powers the machine off or restarts it with no restart box. The message carries the caller's flags in its first data word. The Task Manager accepts the message from any sender.

```mermaid
sequenceDiagram
    participant TM as Task Manager
    participant W as wimpd
    participant T as Other tasks
    participant I as roslin-init
    opt flags bit 3
        TM->>T: Message_Shutdown (broadcast)
    end
    TM->>T: Message_PreQuit (recorded broadcast)
    alt a task objects
        T-->>TM: acknowledges the PreQuit
        T->>W: Wimp_ProcessKey &1FC when ready
        W->>TM: hot key &1FC
        TM->>T: Message_PreQuit again
    end
    T-->>TM: PreQuit returns unacknowledged
    TM->>T: Message_Quit (recorded broadcast)
    T-->>TM: Quit returns
    TM->>W: WD_SHUTDOWN with the flags
    W->>I: exits with a status from the flags
```

1. The Task Manager records that a shutdown is in progress and keeps its flags.
2. If flags bit 3 is set, it broadcasts Message_Shutdown (14) as an ordinary message, 24 bytes long with a data word of 0.
3. If flags bit 1 is set, it skips the PreQuit and goes to step 5.
4. It broadcasts Message_PreQuit, 24 bytes long with flags 0, as a recorded message, and keeps the reference. A task that objects acknowledges it, and the shutdown waits. When that task presses &1FC, the Task Manager sends the PreQuit again. When the PreQuit returns, no task has objected.
5. It broadcasts Message_Quit, 20 bytes long, as a recorded message.
6. When the Quit returns, every task has had it. The Task Manager calls `taskmanager_shutdown_complete()` with the flags, which sends `WD_SHUTDOWN`, and returns 0.

When the PreQuit of a shutdown comes back, the Task Manager looks for tasks that have not read their events (`TM_TASK_NOT_READING`), because wimpd passes a recorded message on after three seconds unread and such a task was not asked. If there are any it asks: "NAME is not answering. Work in it that is not saved is lost if the desktop shuts down now.", with Shut down and Cancel, the default. After Shut down it sends the PreQuit again if fewer are silent, and otherwise goes on to Message_Quit.

MSG_SHUTDOWN_GO_ON (&53D44), broadcast by a task that objected and is ready, makes the Task Manager send the PreQuit again if a shutdown waits. It never starts one, as &1FC does.

MSG_SHUTDOWN_STOPPED (&53D43), broadcast by a task that was answered Cancel, makes the Task Manager forget the shutdown. A later &1FC starts a new one.

The Task Manager ignores its own broadcasts of PreQuit, Quit and Shutdown.

wimpd refuses `WD_SHUTDOWN` with `WE_NOT_OWNER` unless the sender's task name is `Task Manager`. Otherwise it chooses its exit status from the flags, logs `wimpd: shutdown, flags &X: exit status N`, replies and ends.

| Flags | wimpd exit status | What roslin-init does |
|---|---|---|
| bit 0 (`TM_SHUTDOWN_EXIT`) | 11 (`WD_EXIT_EXIT`) | Starts the desktop again |
| bit 5 (`TM_SHUTDOWN_RESTART`, `0x20`) | 12 (`WD_EXIT_RESTART`) | Syncs the discs and reboots |
| bit 6 (`TM_SHUTDOWN_POWEROFF`, `0x40`) | 13 (`WD_EXIT_POWEROFF`) | Powers the machine off |
| none of these | 10 (`WD_EXIT_SHUTDOWN`) | Starts a wimpd with only the restart box |

Bit 0 is tested first, then bit 5, then bit 6. `taskmanager_shutdown()` refuses a call with more than one of these bits. The [roslin-init specification](../key/K12-init.md) describes the exit statuses in full.

The Task Manager's states during a quit or a shutdown are these.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> PreQuitOut : shutdown, flags bit 1 clear
    Idle --> QuitOut : shutdown, flags bit 1 set
    PreQuitOut --> Waiting : a task acknowledges
    Waiting --> PreQuitOut : hot key &1FC
    PreQuitOut --> QuitOut : PreQuit returns
    QuitOut --> Ended : Quit returns, WD_SHUTDOWN sent
    Idle --> OneOut : Quit on a task's row
    OneOut --> Idle : PreQuit returns, Quit sent
    OneOut --> OneWaiting : the task acknowledges
    OneWaiting --> Idle : hot key &1FC, Quit sent
    Ended --> [*]
```

### 3.5 Hot keys and Ctrl-Alt-Escape

A hot key is a key that no task with the caret used. wimpd offers it to windows that have flag bit 12 (`WD_WF_HOTKEYS`) set (see [hot key](../glossary.md#h)). The Task Manager makes such a window, titled `Grab keys`, with flags `0x80000000`, bit 12 and bit 6, and opens it off screen at x and y of -8192. Bit 6 lets the window lie off screen. If the window cannot be made, the program runs on without hot keys.

| Key | Code | Action |
|---|---|---|
| Ctrl-F12 | &1EC (`TM_KEY_TASKWINDOW`) | Runs `<TaskWin$Dir>.!Run` (the Task window's session, docs/TASKWINDOW.md 3.3) with `os_cli()` when `TaskWin$Dir` is set, else `TaskWindow -name "Task window"`, and reports an error with `wimp_report_error()` |
| Ctrl-Shift-F12 | &1FC (`TM_KEY_SHUTDOWN`) | Resumes a waiting single quit, or else resumes a waiting shutdown, or else starts a shutdown with flags 0 |
| Any other | | Passed on with `wimp_process_key()` |

The New task window entry of the icon bar menu runs the same command as Ctrl-F12. The [TaskWindow specification](M05-taskwindow-throwback.md) describes the task window.

The Lock the screen entry does what `ros lock` does (`docs/HARDKEY.md` 7.1). When the lock's state file (`$ROSLIN_LOCK_STATE`, `/run/roslin/lock` on a machine) has the line `keys enrolled`, it sends wimpd, the far end of the task's connection (`wimp_server_pid`), SIGURG, and wimpd locks the screen. With no key enrolled the entry is shaded; the file is read each time MENU is clicked on the icon. Ctrl-Alt-L, which wimpd takes itself when a key is enrolled, does the same.

Ctrl-Alt-Escape is handled in wimpd before the key buffer, so that a task that has stopped reading cannot hold it. wimpd finds a live task named `Task Manager` that is not being closed and sends it Message TaskManager_Open (`0x53D41`), 20 bytes long, from task 0. The Task Manager accepts the message only from sender 0, and opens the display or brings it to the front. With no Task Manager, wimpd logs `wimpd: Ctrl-Alt-Escape: no Task Manager is running` and gives the key to no task.

### 3.6 The restart box

After exit status 10, roslin-init starts a fresh wimpd whose only task is `!TaskManager --restart-box`. When `bin/!TaskManager/!RunImage` is missing from ROSLIN's directory, roslin-init powers the machine off instead.

1. The Task Manager creates the window `shutdown`, titled `Shutdown complete`, which can be neither closed nor resized. It reads `The computer is now ready to be switched off` and has two buttons, Power off and Restart. Restart is the default.
2. It opens the window in the centre of the screen and takes the caret.
3. It passes every key except Return on with `wimp_process_key()`. Return presses Restart, because Restart is the default button.
4. Restart calls `taskmanager_shutdown_complete(TM_SHUTDOWN_RESTART)`. Power off calls `taskmanager_shutdown_complete(TM_SHUTDOWN_POWEROFF)`.
5. wimpd ends with status 12 or 13, and roslin-init reboots or powers off.

**The box about Home** is made in the same way when the machine starts and the user's Home could not be opened, with `--home-missing` (its partition was not found) or `--home-refused` (it would not mount, nor after a check). It is titled `Your Home could not be opened`, says which, and says that work saved in the empty Home is lost at power-off. Restart is the default and Power off is beside it. Carry on calls `taskmanager_shutdown_complete(TM_SHUTDOWN_EXIT)`: wimpd ends with status 11, and roslin-init starts the desktop with a Home in memory.

### 3.7 Free

Free shows one row for each disc: the `harddisc` sprite, the disc's name, a bar of the space used and a short figure of the space free.

1. Free calls `decl_initialise(0, "Free")` and loads its `!Sprites` with `ro_icon_sprites()`, which also loads `!SpritesV`.
2. It finds the discs. If `ROSLIN_DISCS` is set and not empty, it reads it as `Name=path;Name=path` and takes only those discs. It skips an entry with no `=` or with an empty name. Otherwise it takes `Home` for `$HOME` when that is a directory. On the Mac, `Home` is the only disc. On Linux it then adds each entry of `/proc/mounts` of type 9p, ext2, ext3, ext4, vfat, exfat, btrfs, xfs, ntfs, ntfs3, virtiofs, nfs, nfs4, cifs, smb3, hfsplus or f2fs. It decodes octal escapes, skips `/`, names each disc after its mount point's leaf, and drops repeated paths and names. These rules are the Filer's, so that Free shows the discs the Filer shows (see [the Filer](../key/K18-filer.md)).
3. If disc names are given on the command line, it keeps only those discs.
4. It creates the window `free`, titled `Free`, 760 units wide, fitted to its rows, with a tick of 200 cs. With no discs the window holds only the text `There are no discs.` The name column is as wide as the widest disc name plus 16 units. The bar is a parts bar of maximum 100 whose one part, in `#1D4F9C`, is the whole percentage of the disc in use.
5. On each tick it reads each disc's space and sets the bar and the free text. It changes the help text only when it differs.
6. It ends on Message_Quit, when its window is closed, or after more than 20 failed polls in a row. A failed poll prints `free: <message>` and is otherwise passed over.

The space comes from `statvfs()`. The size is `f_blocks` times `f_frsize`. The free space is `f_bavail` times `f_frsize`, which is what an ordinary user may write. When `ROSLIN_FREE_FAKE` names a file, Free reads the size and free space in bytes from it on every reading instead, and clamps free to the size. A reading succeeds only when the size is above 0.

The free figure is in bytes, KB, MB, GB or TB, 1024 to a step, moving to the next unit at 1000. A figure in KB or above has one decimal when it is below 10. It is `?` when the space cannot be read. The help text gives the full sizes in RISC OS Free's form, for example `The disc Home: 256M used of 1.00G, 768M free.` In that form a size below 1024 bytes is a whole number of bytes. A larger size is in K, M, G or T, 1024 to a step, with two decimals below 10, one decimal below 100 and none above.

### 3.8 The Pinboard

The Pinboard owns one backdrop window. A backdrop window has flag bit 11 (`WF_BACK`) set, and wimpd keeps it behind every other window (see [backdrop window](../glossary.md#b)). The icon bar stays in front of it.

1. The Pinboard calls `wimp_initialise("Pinboard")`, reads the screen size and loads its pins.
2. It creates a window that covers the screen, with flag bit 11 only, so it has no furniture. Its work-area background colour is 255, which means that wimpd does not clear it, and the desktop's backdrop shows through. Its button type is 10, which reports clicks, drags and double clicks.
3. It opens the window behind every other window (behind handle -2), and answers every Open_Window_Request the same way.
4. It polls with null events masked, so it sleeps until an event arrives.

The work area's x is the screen's x, and its y is the screen's y less the screen height. Each pin has a place, a path, a leaf name and a sprite. No pin lies on the icon bar's strip: the lowest place is 40 units, the height of a name, above the strip's top. A drop on the strip is neither pinned nor acknowledged, and a drag stops above it. A pin found on the strip, in the choices file or after a mode change, is moved up.

| Event | What the Pinboard does |
|---|---|
| Redraw | Draws each pin's sprite with its bottom middle at the pin's place, and its name in black on a white box from 36 to 4 units below |
| Message_DataLoad (3) to its window | Pins the file at the drop point, saves, redraws and replies with Message_DataLoadAck (4) |
| Double click (SELECT or ADJUST) on a pin | Gives the object to the Filer with `*Filer_Run`, as a double click in a viewer: the Filer runs it once it has booted the applications, and opens a directory. With no Filer, or a name with a double quote in it, runs it with `ro_run()`. An error is reported with `wimp_report_error()` |
| Drag (SELECT or ADJUST) on a pin | Drags the pin's box within the screen, then moves the pin to where the box ends, saves and redraws |
| MENU | Opens the menu `Pinboard`, with Remove icon, Tidy and Clear all, 64 units left of and 32 units above the pointer. Remove icon is shaded unless the pointer is over a pin, and Clear all when there are no pins |
| Remove icon | Removes the pin under the pointer when the menu opened, saves and redraws |
| Tidy | Arranges the pins in columns, saves and redraws |
| Clear all | Removes every pin, saves and redraws. The files are not touched |
| Message_ModeChange (`0x400C1`) | Reads the new screen size, sets the extent to cover it, reopens at the back and redraws. Pins keep their distance from the top left |
| Message_Quit (0) | Closes down and exits with status 0 |

The Pinboard ignores a Message_DataLoad whose first data word is not its own window handle. A drop gives the path from byte 24 of the message's data, which is byte 44 of the whole message, to a NUL or the end of the data block. A path that is empty or holds a control character or DEL is ignored, because a newline would split its line in the choices file. The acknowledgement is a copy of the message with action 4 and `your_ref` set to the drop's `my_ref`, sent as an ordinary message to the sender. The pin takes the file's leaf name from `ro_leaf_name()` and the large sprite of its file type from `ro_type_sprite()` (see [the OS layer](../key/K04-libriscos-os.md)). A pin's box is its sprite (68 x 68 by default) widened to its name, plus 4 units each side, from 40 units below its place to the top of the sprite. When pins overlap, the pin added last is found first.

Tidy starts at x 80 and y -100. Each pin goes 68 units below the column's current y, and the next is 160 units lower. When the next pin would come within 20 units of the lowest place, a new column starts 200 units to the right.

### 3.9 The Hourglass

The Hourglass is RISC OS's busy pointer: an animated hourglass shown in place of the arrow. A program turns it on and off with the Hourglass [SWIs](../glossary.md#s) or `wimp_hourglass()`, which send `WD_HOURGLASS` with an operation and a value. wimpd keeps a nesting count, a start time, a start delay and a percentage for each task.

| Operation | Value | Effect on the task's state |
|---|---|---|
| `WH_ON` (0) | | Records the start time if the count is 0, then adds 1 to the count, up to 2^30 |
| `WH_OFF` (1) | | Subtracts 1 from a count above 0. At 0, clears the percentage and resets the delay to 33 cs |
| `WH_SMASH` (2) | | Sets the count to 0, clears the percentage and resets the delay |
| `WH_START` (3) | delay in cs | As `WH_ON`, and sets the delay (a negative delay counts as 0) |
| `WH_PERCENT` (4) | 0 to 99, or -1 | Sets the percentage. A value outside 0 to 99 clears it |

wimpd decides what to show in `hourglass_tick()`, which runs after each request and from its main loop. While the hourglass shows or may soon show, wimpd's main loop waits at most 50 ms.

1. The hourglass is wanted when any task has a count above 0 and its delay has passed since its start time. The percentage is taken from such a task, the last in handle order.
2. If nothing is wanted, wimpd looks at the task that owns the window under the pointer. The icon bar and the background do not count. When that task has left events unread in its [event ring](../glossary.md#e) for at least 500 ms, the hourglass is wanted and is marked busy. This is how a [stalled](../glossary.md#s) task shows the hourglass without asking.
3. When the hourglass first shows, it shows frame 0. Every 150 ms after that it moves to the next of six frames.
4. When the hourglass is not wanted, the frame is -1.
5. On any change, wimpd writes the frame, the percentage and the busy mark into the [mirror](../glossary.md#m) under its sequence count, and updates the pointer.

```mermaid
stateDiagram-v2
    [*] --> Off
    Off --> Counting : On or Start
    Counting --> Shown : delay passed
    Counting --> Off : Off to 0, or Smash
    Shown --> Off : Off to 0, or Smash
    Off --> Busy : task under pointer unread for 500 ms
    Busy --> Off : the task reads its events
```

The compose thread draws the frame from its pointer snapshot (see [the presenter and the displays](../key/K11-presenter-display.md)). The shape comes from `wimpd/hourglass.h`, which holds the Hourglass module's 24 x 20 pixel image at 2 bits a pixel and six tables of differences, one for each frame. Its colours are cyan and blue on transparent, and its active point is (12, 10). When a percentage is set, the thread draws it below the hourglass, from row 21, as two 8 x 9 digits and a percent sign. A value below 10 has a leading 0.

### 3.10 The services' tree

Below the task display the window has a second tree, `services`, seven rows high, of the services that the service manager runs ([services, the firewall and the BEAM runtimes](../key/K21-services.md)). Each refresh asks the manager `usage` on its socket, `$ROSLIN_SERVICES_SOCK` or `/run/roslin/services/sock`, and waits at most half a second for the answer, so that a busy manager does not stop the window.

- A service's row shows its name, its state, its limit, its memory and processor time, and a bar of its memory against its limit, red from nine tenths. Its memory is the memory its processes use together, and the processor time is read in tenths of a per cent.
- The states are !Services' words. A service waiting with quick failures is `failing`, and one waiting or restarting is `starting`.
- Under a service's row are its processes, each with its memory, processor time and bar.
- A service with no processes is shaded unless it has failed, is failing or was refused, and it has no empty bar.
- With no manager, the tree's one row says "The service manager is not running." With no services, it says "There are no services."
- MENU over a service's row, or over one of its processes, opens the menu `Task manager`. Its first entry, `Service 'name'`, leads to Start, Stop and Restart, which the Task Manager asks of the manager. Each is shaded when it would do nothing. A refusal is shown in an error box. The three shutdown entries follow, as on the task display's menu.

## 4. Requirements

- **M01-R01** The Task Manager shall register with wimpd under the task name `Task Manager`.
- **M01-R02** The task display shall list every Wimp task in the Applications group or the Desktop group, and every process the desktop runs on in the System group.
- **M01-R03** The task display shall place a task named Filer, Filer Action Window, Pinboard, Task Manager, Display Manager, Battery or Free in the Desktop group.
- **M01-R04** The task display shall show each task's helper processes under it, down to 9 generations below the task's process.
- **M01-R05** The Task Manager shall refresh the open display once a second, and at once on Message_TaskInitialise or Message_TaskCloseDown unless its last refresh was 250 ms ago or less.
- **M01-R06** The Task Manager shall refresh nothing while the display is closed.
- **M01-R07** When the shape of the tree is unchanged, a refresh shall send only the rows whose cells changed.
- **M01-R08** Quit on a task's row shall send that task a recorded Message_PreQuit with flags 1 before it sends Message_Quit.
- **M01-R09** The Task Manager shall send Message_Quit to a single task only after its PreQuit returns unacknowledged, or after that task presses the key &1FC.
- **M01-R10** The Task Manager shall send `SIGTERM` to a helper only when its pid is above 1 and, on Linux with a start time recorded for the row, its start time matches that record.
- **M01-R11** The Task Manager shall offer no way to quit a group or a process of the System group.
- **M01-R12** A shutdown shall broadcast Message_Shutdown only when flags bit 3 is set.
- **M01-R13** A shutdown shall broadcast a recorded Message_PreQuit with flags 0, unless flags bit 1 is set.
- **M01-R14** A shutdown shall stop when a task acknowledges the PreQuit, and shall send the PreQuit again when the key &1FC arrives.
- **M01-R15** A shutdown shall broadcast a recorded Message_Quit after the PreQuit returns, and shall send `WD_SHUTDOWN` with its flags only after the Quit returns.
- **M01-R16** wimpd shall refuse `WD_SHUTDOWN` with `WE_NOT_OWNER` from any task whose name is not `Task Manager`.
- **M01-R17** wimpd shall end with exit status 11 for flags bit 0, else 12 for bit 5, else 13 for bit 6, and else 10.
- **M01-R18** `taskmanager_shutdown()` shall return `WE_AMBIGUOUS` when more than one of flags bits 0, 5 and 6 is set.
- **M01-R19** `taskmanager_shutdown()` shall return `WE_NO_TASK` when no task named `Task Manager` is running.
- **M01-R20** The hot key &1EC shall open a new task window.
- **M01-R21** The Task Manager shall pass on every hot key other than &1EC and &1FC.
- **M01-R22** Ctrl-Alt-Escape shall open or raise the task display, and shall reach no other task.
- **M01-R23** The Task Manager shall accept Message TaskManager_Open only from task 0.
- **M01-R24** The restart box shall end wimpd with flags `0x20` when Restart is chosen and with flags `0x40` when Power off is chosen.
- **M01-R25** Return in the restart box shall choose Restart.
- **M01-R26** Free shall show the discs found by the Filer's rules, or those named by `ROSLIN_DISCS` when it is set.
- **M01-R27** Free shall read each disc's space every 2 seconds, counting as free only the blocks available to an ordinary user.
- **M01-R28** Free shall end after more than 20 consecutive failed polls.
- **M01-R29** The Pinboard's window shall stay behind every other window, and the icon bar shall stay in front of it.
- **M01-R30** The Pinboard shall pin a file dropped on its window by Message_DataLoad and shall answer with Message_DataLoadAck.
- **M01-R31** The Pinboard shall refuse a dropped path that contains a control character or DEL, and shall send no acknowledgement for it.
- **M01-R32** The Pinboard shall save its pins after every change and shall restore them when it starts.
- **M01-R33** The hourglass shall show only after the task's delay, which is 33 cs unless Hourglass_Start sets it.
- **M01-R34** Hourglass_On and Hourglass_Off shall nest, so that the hourglass goes off only when every On has its Off.
- **M01-R35** Hourglass_Smash shall turn a task's hourglass off whatever its count.
- **M01-R36** The hourglass shall advance one of its six frames every 150 ms.
- **M01-R37** The hourglass shall show over a window whose task has left events unread for 500 ms.
- **M01-R38** The hourglass percentage shall be shown only for values from 0 to 99.
- **M01-R39** The Task Manager shall wait at most half a second for the service manager's answer.
- **M01-R41** A shutdown shall not go on past a task that has not read the PreQuit unless the user agrees, and Cancel shall be the default.
- **M01-R42** MSG_SHUTDOWN_STOPPED shall end the shutdown in hand.
- **M01-R40** Shut down and power off, on either menu, shall start a shutdown with flags `0x40`, and Shut down and restart with flags `0x20`; each shall send Message_PreQuit and honour an objection as Shutdown does.

## 5. Interfaces

### 5.1 Provided: C calls in libriscos

These are declared in `libriscos/riscos_taskmanager.h` and implemented in `libriscos/wimp.cpp`. `taskmanager_enumerate_tasks()` and `taskmanager_task_name_from_handle()` also work for a program that is not a task, because wimpd answers `WD_ENUM_TASKS` on any connection. `taskmanager_shutdown()` sends a Wimp message, which wimpd carries only for a task.

| Call | What it does |
|---|---|
| `taskmanager_enumerate_tasks(int32_t *cont, taskmanager_task *buf, int n, int *got)` | Fills up to `n` entries. `*cont` is 0 to start, becomes the last handle given, and is -1 when the list is done |
| `taskmanager_task_name_from_handle(int32_t task, char *name, size_t n)` | Gives a task's name, or returns `WE_BAD_HANDLE` |
| `taskmanager_shutdown(uint32_t flags)` | Finds the task named `Task Manager`, sends it the flags in Message TaskManager_Shutdown as an ordinary 24-byte message, and returns at once. Returns `WE_AMBIGUOUS` or `WE_NO_TASK` as [the error table](#71-errors) gives |
| `taskmanager_shutdown_complete(uint32_t flags)` | Sends `WD_SHUTDOWN`. Only the Task Manager may call it |
| `wimp_hourglass(int op, int32_t value)` | Sends `WD_HOURGLASS`. Declared in `libriscos/riscos_wimp.h` |

A `taskmanager_task` entry holds these fields.

| Field | Meaning |
|---|---|
| `task` | The task handle |
| `name` | The task name, 64 bytes |
| `memory_k` | Resident memory in KB, as an `int32_t`: `VmRSS` from `/proc/PID/status` on Linux, or the resident size from `proc_pidinfo()` on the Mac |
| `flags` | `TM_TASK_NOT_READING` (`0x100`) when wimpd counts the task as stalled, which means it has left its events unread for half a second or more. No other bit is set |
| `pid` | The task's Linux process id |

Each call to `taskmanager_enumerate_tasks()` fetches the whole list from wimpd with `WD_ENUM_TASKS` and skips entries whose handle is not above `*cont`. wimpd lists the live tasks in handle order, which is oldest first. Its reply holds at most (65536 - 64) / 76 entries, which is 861 tasks, because a `wd_task_info` entry is 76 bytes and a packet is at most 65536 bytes.

### 5.2 Provided: SWIs

The [SWI layer](../key/K05-swi-layer.md) maps these SWIs onto the calls above.

| SWI | Number | Behaviour |
|---|---|---|
| TaskManager_TaskNameFromHandle | &42680 | R0 is a task handle. Returns in R0 a pointer to the name in one of 8 rotating 64-byte buffers. Error &1E6 `Task not known` |
| TaskManager_EnumerateTasks | &42681 | R0 continuation, R1 buffer, R2 size in bytes. Writes entries of 4 words: handle, name pointer, memory in KB, flags. At most 32 entries a call, and no more than R2 / 16. Returns R0 negative when done and R1 at the end of the data. With R2 below 16 it writes nothing and returns R0 = -1. Error &1E6 `TaskManager_EnumerateTasks failed` when the list cannot be read |
| TaskManager_Shutdown | &42682 | Logs that shutting the desktop down is not a program's work on ROSLIN, does nothing and returns no error |
| Hourglass_On, Off, Smash, Start, Percentage | &406C0 to &406C4 | Call `wimp_hourglass()`. Start and Percentage take their value in R0. Hourglass_On returns `The hourglass could not be shown` only when the request fails in a task |
| Hourglass_LEDs | &406C5 | Returns R0 = 0 |

The name pointers of TaskManager_EnumerateTasks lie below 2 GB and stay valid for three further calls.

The SWIs are implemented in these files.

- `libriscos/swix_os.c` holds TaskManager_TaskNameFromHandle, which `libriscos/swix.c` lists.
- `libriscos/swix_ports.c` holds TaskManager_EnumerateTasks, for 32-bit programs.
- `libriscos/swix_classic.c` holds TaskManager_Shutdown.
- `libriscos/swix.c` holds the Hourglass SWIs.

### 5.3 Provided: messages and keys

| Message or key | Number | Layout and meaning |
|---|---|---|
| TaskManager_Shutdown | `0x53D40` | To the Task Manager, 24 bytes. Data word 0 holds the shutdown flags |
| TaskManager_Open | `0x53D41` | From wimpd (task 0) to the Task Manager, 20 bytes, no data |
| Ctrl-F12 | &1EC | Opens a new task window |
| Ctrl-Shift-F12 | &1FC | Starts a shutdown, or resumes one that a task objected to |

The shutdown flags are those of RISC OS's TaskManager_Shutdown.

| Bit | Name | Effect on ROSLIN |
|---|---|---|
| 0 | `TM_SHUTDOWN_EXIT` | The desktop starts again |
| 1 | `TM_SHUTDOWN_NO_PREQUIT` | No PreQuit is sent |
| 3 | `TM_SHUTDOWN_MESSAGE` | Message_Shutdown is broadcast first |
| 5 | `TM_SHUTDOWN_RESTART` | The machine restarts |
| 6 | `TM_SHUTDOWN_POWEROFF` | The machine powers off |
| 2 | `TM_SHUTDOWN_CMOS` | Accepted and ignored |
| 4 | `TM_SHUTDOWN_NO_MEDIA` | Accepted and ignored |
| 7 | `TM_SHUTDOWN_NO_POSTDESK` | Accepted and ignored |

### 5.4 Provided: command lines and declared windows

| Program | Command line |
|---|---|
| `!TaskManager/!RunImage` | `taskmanager [--open \| --restart-box \| --home-missing \| --home-refused]` |
| `!Free/!RunImage` | `free [name...]`, which shows only the named discs |
| `!Pinboard/!RunImage` | No arguments |

Tests read the declared windows through Declaritive's script message (see [Declaritive](../key/K13-declaritive.md)).

| Window | Element ids |
|---|---|
| `taskmanager` | `tasks` (the tree, event `task`), `services` (the services' tree, event `service`), `system`, `memory-icon`, `memory`, `free`. Row ids of `tasks`: `g-apps`, `g-desk`, `g-serv`, `t<task>` and `p<pid>`. Row ids of `services`: `sv-<name>`, `sp-<pid>`, and `none` when there is nothing to list |
| `free` | For disc i: `row-i`, `icon-i`, `name-i`, `bar-i` (a parts bar of maximum 100), `disc-i`. The text `none` when there are no discs |
| `shutdown` | `message`, `poweroff`, `restart` |
| `home` | `message`, `advice`, `warning`, `loss`, `carryon`, `poweroff`, `restart` |

### 5.5 Provided: mirror fields

| Field | Meaning |
|---|---|
| `hourglass` | The frame shown, 0 to 5, or -1 for none |
| `hourglass_percent` | The percentage, or -1. It is -1 whenever no frame shows |
| `hourglass_busy` | 1 when the hourglass shows only because the task under the pointer is stalled |

The [Wimp protocol](../key/K02-wimp-protocol.md#7-data-structures) describes the mirror.

### 5.6 Used

| From | What |
|---|---|
| [wimpd](../key/K01-wimpd.md) | `WD_ENUM_TASKS`, `WD_SHUTDOWN`, `WD_HOURGLASS`, the Ctrl-Alt-Escape key, the icon bar order, the backdrop stacking rule, stall detection, the return of recorded messages |
| [The Wimp protocol](../key/K02-wimp-protocol.md) | The requests `WD_ENUM_TASKS` (44), `WD_SHUTDOWN` (46) and `WD_HOURGLASS` (47), their structures, the `WD_EXIT_*` codes and the mirror |
| [The Wimp client](../key/K03-libriscos-wimp.md) | Polling, messages, windows, menus, `wimp_process_key()`, `wimp_drag_box()`, drawing, `wimp_iconbar_animate()` |
| [The OS layer](../key/K04-libriscos-os.md) | `os_cli()`, `ro_run()`, `ro_leaf_name()`, `ro_type_sprite()`, `ro_icon_sprites()` |
| [The look](../key/K10-gfx-look.md) | The `harddisc` sprite, file-type sprites and the application icons |
| [The presenter and the displays](../key/K11-presenter-display.md) | The compose thread, which draws the hourglass |
| [roslin-init](../key/K12-init.md) | The default session and the handling of wimpd's exit status |
| [Declaritive](../key/K13-declaritive.md) | Windows, the tree and parts-bar widgets, painters, ticks and the script message |
| [The Filer](../key/K18-filer.md) | Drops on the Pinboard and the rules for finding discs |
| [Help](M04-help.md) | Message_HelpRequest and Message_HelpReply |
| [TaskWindow](M05-taskwindow-throwback.md) | The `TaskWindow` command |
| Linux | `/proc/PID/stat`, `/proc/PID/status`, `/proc/PID/exe`, `/proc/meminfo`, `/proc/mounts`, `statvfs()`, `kill()` |
| macOS | `proc_pidinfo()`, `proc_listchildpids()`, `proc_pidpath()`, `sysctl` `hw.memsize`, `host_statistics64()` for the hosted build |

## 6. Configuration and files

| Item | Meaning |
|---|---|
| `$ROSLIN_HOME` | The user's settings directory, `$HOME/.roslin` by default. The choices files live in its `Choices` directory, which is made with mode 0755 |
| `Choices/TaskManager` | One line, `closed` followed by the ids of the closed groups. When the file is missing, the System group is closed |
| `Choices/Pinboard` | One line per pin, `x y path`, in work-area OS units. x is the middle of the sprite and y is its bottom |
| `ROSLIN_DISCS` | `Name=path;Name=path`, which replaces disc discovery for Free and the Filer |
| `ROSLIN_FREE_FAKE` | A file holding `size free` in bytes, which every disc reports. It is for tests |
| `Session` | A session file in ROSLIN's directory replaces the default session, which starts the Pinboard, the Filer, the Display Manager, the Task Manager and the small icon bar tasks. A `roslin.run` command on the kernel command line takes the place of both |

The Pinboard writes its choices to `Pinboard.new` and renames it over `Pinboard` only after the file closes without error. It reads each line into a buffer of 2048 bytes and skips any line that does not parse as `x y path` or has an empty path. It strips a trailing carriage return or line feed from the path. When `$ROSLIN_HOME` or its `Choices` directory is missing, the Pinboard makes it before it saves. A failed save is ignored.

The build makes the application directories `!TaskManager`, `!Free` and `!Pinboard`, each with `!RunImage` and `!Sprites,ff9`. The image puts `!Pinboard` and `!TaskManager` in `sys/bin` and `!Free` in `sys/Apps`. The [build specification](../key/K20-build-test.md) describes this.

## 7. Errors and limits

### 7.1 Errors

| Part | Condition | Result |
|---|---|---|
| Task Manager | `decl_initialise()` or `decl_create()` fails | Prints `taskmanager: <message>` and exits with status 1 |
| Task Manager | A poll fails, for example because wimpd has ended | Leaves its loop |
| Task Manager | `decl_dispatch()` returns an error | Prints the error and carries on |
| Task Manager | The choices file cannot be written | Carries on |
| Task Manager | The task window cannot be started | Shows the error in an error box |
| `taskmanager_shutdown()` | More than one of bits 0, 5 and 6 | `WE_AMBIGUOUS`, `Ambiguous flags for shutdown` |
| `taskmanager_shutdown()` | No Task Manager | `WE_NO_TASK` |
| wimpd | `WD_SHUTDOWN` from another task | `WE_NOT_OWNER`, counted as refused |
| SWIs | Unknown task, or a task list that cannot be read | Error &1E6 |
| Hourglass_On | The request fails while the caller is a task | Error 0, `The hourglass could not be shown` |
| roslin-init | Exit status 10 with no `!TaskManager` installed | Powers the machine off instead of showing the restart box |
| Free | A poll fails | Prints `free: <message>`, and ends after more than 20 failures in a row |
| Pinboard | No desktop or no window | Prints `pinboard: no desktop` or `pinboard: no window` and exits with status 1 |
| Pinboard | A poll fails | Prints `pinboard: Wimp_Poll failed: the task ends` and exits with status 1 |
| Pinboard | A pinned file cannot be run | Shows the error in an error box |

### 7.2 Limits

| Item | Limit |
|---|---|
| Task list buffer | 1024 entries a read |
| Helper depth | 9 generations below the task's process |
| `WD_ENUM_TASKS` reply | 861 tasks |
| Mac child list | 256 processes |
| Refresh throttle | 250 ms |
| Task display tick | 100 cs |
| Cog animation | 16 frames over 500 ms |
| Task display window | 1200 x 1060 OS units, 6 visible rows of tasks and 7 of services |
| Bar scale | At least 1024 KB, in steps of 1/200 |
| Task name | 64 bytes |
| TaskManager_EnumerateTasks | 32 entries a call, 4 sets of 32 name buffers |
| TaskManager_TaskNameFromHandle | 8 rotating buffers |
| Free tick | 200 cs |
| Free window | 760 units wide, free text 130 units wide |
| Free mount fields | 511, 511 and 63 characters |
| Pinboard choices line | 2048 bytes |
| Default pin box | 68 x 68 units, plus 40 units for the name |
| Hourglass delay | 33 cs (330000 us) by default |
| Hourglass frame time | 15 cs (150000 us) |
| Stall threshold | 500 ms |
| wimpd wait while the hourglass is due | 50 ms at most |
| Hourglass nesting | 2^30 |
| Hourglass image | 24 x 20 pixels, plus 24 x 9 for the percentage |

## 8. Verification

The [test system](../key/K20-build-test.md) runs these suites.

| Test | What it checks |
|---|---|
| `tests/taskmgrtest.cpp` | Enumeration, opening the display from the icon bar, quitting a task from its row menu, Ctrl-Alt-Escape with and without a Task Manager, Ctrl-F12 and New task window, a shutdown that a task objects to and resumes with &1FC, the shutdown errors, flags bits 3 and 5, both restart box buttons and Return, and Shut down and power off and Shut down and restart from the two menus, each objected to and resumed |
| `tests/taskmgrtest_many.inc` | With `--measure N`, the CPU cost and fit of the display with many tasks |
| `tests/apptest.cpp` | Free's rows, the close icon, and a fake disc; the Hourglass delay, frames, percentage, nesting, Off, Smash and the busy hourglass; the Pinboard's stacking, a drop, its choices, a double click and a restart |
| `tests/filertest.cpp` | A drop on an icon bar icon over the backdrop, pinning by drag from a Filer window, moving a pin, Remove icon and Message_Quit |
| `tests/robusttest.cpp` | That the Pinboard and Free end within 5 s with `wimpd has gone` and a non-zero status when wimpd is killed |
| `tests/helptest.cpp` | Help for the Task Manager's icon bar menu, tree rows and row menu |
| `tests/displaytest.cpp` | That the Display Manager's icon sits just left of the Task Manager's |
| `tests/run-vm.sh` with `--desktop` | The Pinboard in a booted desktop, and the shutdown, restart box and reboot |

## 9. Known limitations

- TaskManager_Shutdown as a SWI (&42682) does nothing for programs written for RISC OS. Only the C call `taskmanager_shutdown()` reaches the Task Manager.
- The comment in `libriscos/riscos_taskmanager.h` gives TaskManager_Shutdown as &42683. The SWI tables use &42682, which is RISC OS's number, and &42683 is TaskManager_StartTask.
- TaskManager_StartTask (&42683) and Hourglass_Colours (&406C6) have names only.
- Shutdown flags bits 2, 4 and 7 have no effect. Bit 0 starts the desktop again instead of leaving it for a command line.
- TaskManager_EnumerateTasks never sets RISC OS's flag bits 0 (module task) and 1 (slot can be dragged). The Task Manager cannot change a task's memory allocation.
- On the Mac, the start-time check before `SIGTERM` always passes, so a reused pid is not detected.
- The System group's processes are recognised by name unless wimpd's parent is roslin-init. Desktop tasks are recognised by a fixed list of names.
- The refresh after a helper is stopped, or after a task change inside the 250 ms throttle, comes from the next 1 s tick.
- Any task that registers as `Task Manager` can end the desktop, because wimpd checks `WD_SHUTDOWN` by name only.
- The Pinboard accepts only Message_DataLoad, so it takes files from the Filer but not unsaved data from an application. It has no backdrop sprites, no iconised windows, no `*Pin` command and no grid.
- Free shows only the Filer's discs. It does not list each filing system's discs as RISC OS's Free does.

## 10. Related documents

- [The high-level design](../01-high-level-design.md) and the [glossary](../glossary.md).
- [wimpd, the window server](../key/K01-wimpd.md), for the icon bar, stacking, hot keys and stall detection.
- [The Wimp protocol](../key/K02-wimp-protocol.md), for the requests and the mirror.
- [The Wimp client](../key/K03-libriscos-wimp.md) and [the OS layer](../key/K04-libriscos-os.md), for the calls these programs make.
- [The SWI layer](../key/K05-swi-layer.md), for the TaskManager and Hourglass SWIs.
- [The look](../key/K10-gfx-look.md) and [the presenter and the displays](../key/K11-presenter-display.md), for sprites and the pointer.
- [roslin-init](../key/K12-init.md), for the session and the exit statuses.
- [Declaritive](../key/K13-declaritive.md), for the declared windows.
- [The Filer](../key/K18-filer.md), for drops and discs.
- [Appearance and Display](M02-appearance-display.md), for the Display Manager.
- [Help](M04-help.md), [TaskWindow](M05-taskwindow-throwback.md), [desktop gadgets](M13-gadgets.md) and [runarm32](M14-runarm32.md).
- [Services, the firewall and the BEAM runtimes](../key/K21-services.md), for the services' tree.
