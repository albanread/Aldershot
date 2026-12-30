# Desktop tasks

## Introduction and Overview

Several parts of the RISC OS desktop are modules on RISC OS: the Task Manager (Switcher), Free, the Pinboard and the Hourglass. On ROSLIN the first three are ordinary Wimp tasks, `!TaskManager`, `!Free` and `!Pinboard`, each a separate Linux process. The Hourglass is not a program. It is state that `wimpd` keeps for each task and draws in place of the pointer. The icon bar also holds ROSLIN's own small tasks, such as the clock and the processor monitor.

This chapter describes what each of these provides for a program: the TaskManager calls of `libriscos/riscos_taskmanager.h`, the shutdown, the hot keys, the Pinboard's messages and the Hourglass.

roslin-init starts the Pinboard and the Task Manager in the default session, with the Filer, the Display Manager and the small icon bar tasks. Free is an application in the system's `Apps` directory.

## Technical details

### The Task Manager

The Task Manager registers under the task name `Task Manager`, and the name matters, because `wimpd` sends Ctrl-Alt-Escape to the task of this name, lets only it end the desktop, and keeps its icon at the right end of the icon bar. `taskmanager_shutdown()` also finds it by this name.

```
taskmanager [--open | --restart-box | --home-missing | --home-refused]
```

With `--open` the task display opens immediately. With `--restart-box` the program shows only the restart box. With `--home-missing` or `--home-refused` it shows only the box that says the user's Home could not be opened, before any desktop.

On the icon bar icon, SELECT opens the task display and MENU shows Task display, New task window, Lock the screen, Shutdown, Shut down and power off, Shut down and restart, and Quit. Lock the screen locks the screen as `ros lock` does, and is shaded when no hardware key is enrolled.

The task display is a tree of three groups: Applications, with each application's helper processes under it; Desktop, the desktop's own tasks; and System, the processes the desktop runs on. Each row shows the memory its process uses (its resident set), the processor time it has used since the last reading, and a bar for the memory. Below it is a second tree, of the services the service manager runs (see Volume 4, *Services*). The rows are read again at each Message_TaskInitialise and Message_TaskCloseDown and once a second while the window is open. Groups closed in the display are kept in `$ROSLIN_HOME/Choices/TaskManager`.

The display's menu names the row under the pointer. For a task, its Quit sends Message_PreQuit with flags 1 to that task. If the task does not object it is sent Message_Quit, and if it objects it is sent Message_Quit when it later presses Ctrl-Shift-F12. An application's helpers end with it. A helper process is sent SIGTERM. A service's row offers Start, Stop and Restart.

### Hot keys

The Task Manager receives its hot keys through a window with the hot keys flag (bit 12), opened off the screen, as RISC OS's Task Manager does with its "grabkeys" window.

| Key | Code | Action |
|---|---|---|
| Ctrl-F12 | &1EC (`TM_KEY_TASKWINDOW`) | Opens a new task window: a session of !TaskWin, or *TaskWindow if !TaskWin has not been seen |
| Ctrl-Shift-F12 | &1FC (`TM_KEY_SHUTDOWN`) | Resumes a quit or shutdown that a task objected to, or starts a shutdown with flags 0 |
| Ctrl-Alt-Escape | | Opens the task display. `wimpd` takes the key before the keyboard buffer and sends `MSG_TASKMANAGER_OPEN` (&53D41), so a task that has stopped cannot hold it |

### Shutting down

A program shuts the desktop down with `taskmanager_shutdown()`, which sends the flags to the Task Manager in `MSG_TASKMANAGER_SHUTDOWN` (&53D40) and returns immediately. The Task Manager then:

1. broadcasts Message_Shutdown, if flags bit 3 is set;
2. unless flags bit 1 is set, broadcasts Message_PreQuit, recorded. A task that objects acknowledges it and the shutdown stops. When that task is ready, it presses Ctrl-Shift-F12 with `wimp_process_key()`, or broadcasts `MSG_SHUTDOWN_GO_ON`, and the PreQuit is broadcast again. If the user chose Cancel, it broadcasts `MSG_SHUTDOWN_STOPPED` and the shutdown is given up;
3. when the PreQuit returns unacknowledged, broadcasts Message_Quit, recorded;
4. when the Quit returns, calls `taskmanager_shutdown_complete()`, and `wimpd` ends with the exit status the flags give.

| Status | Flags | roslin-init then |
|---|---|---|
| 10 | none of bits 0, 5, 6 | Shows the restart box |
| 11 | bit 0 | Starts the desktop again |
| 12 | bit 5 | Restarts the machine |
| 13 | bit 6 | Powers the machine off |

The restart box is the Task Manager run with `--restart-box` in its own `wimpd`. It reads "The computer is now ready to be switched off" and has Power off and Restart. Restart, the default, ends that `wimpd` with flags bit 5, and Power off with bit 6.

### Free

Free shows one row for each disc: its sprite, its name, a bar of the space used and the space free. It finds the discs by the Filer's rules (`$ROSLIN_DISCS`, else Home and the mounted filing systems), so it shows the discs the Filer shows. It reads the space every two seconds with `statvfs()`, and the free space is the amount an ordinary user may write.

```
free [name...]
```

Names on the command line limit it to those discs.

### The Pinboard

The Pinboard owns one backdrop window, which covers the screen and has flag bit 11 only, so it has no furniture and `wimpd` keeps it behind every other window. Its work area's colour is 255, so the desktop's backdrop shows through it. It holds files pinned to the backdrop:

| Event | What the Pinboard does |
|---|---|
| Message_DataLoad to its window | Pins the file at the drop point and answers with Message_DataLoadAck |
| A double click on a pin | Runs the file, or opens the directory, through the Filer |
| A drag of a pin | Moves it |
| MENU | A menu with Remove icon, Tidy and Clear all |
| Message_ModeChange | Covers the new screen; pins keep their distance from the top left |
| Message_Quit | Ends |

The pins are kept in `$ROSLIN_HOME/Choices/Pinboard`, one line for each, `x y path`. The Pinboard accepts only files, and does not accept unsaved data from an application.

### The Hourglass

The Hourglass is RISC OS's busy pointer. A program turns it on and off with `wimp_hourglass()`, or the Hourglass SWIs. `wimpd` keeps a count, a start time, a delay and a percentage for each task, and shows the Hourglass when any task has had it on for its delay. It also shows it, without being asked, while the task that owns the window under the pointer has left its events unread for half a second. The mirror's `hourglass_busy` is then 1. Every 150 ms it shows the next of six frames, with the percentage below it if one is set.

| Operation | Value | Effect |
|---|---|---|
| `WH_ON` (0) | | Adds 1 to the count, noting the time if it was 0 |
| `WH_OFF` (1) | | Subtracts 1 from the count; at 0, clears the percentage and resets the delay to 33 cs |
| `WH_SMASH` (2) | | Sets the count to 0 |
| `WH_START` (3) | the delay in cs | As `WH_ON`, with a delay |
| `WH_PERCENT` (4) | 0 to 99, or -1 | Sets or clears the percentage |

### The small icon bar tasks

!Clock shows the time on the icon bar, and SELECT opens a calendar window. It sleeps until the display must change. On Linux it holds a timer that is cancelled when the clock is set, which libriscos watches while it waits (`wimp_poll_word()`), so the display follows a change of the clock immediately. !CPUMon shows how busy the processors are, once a second by default. SELECT opens its Performance window (graphs of the processors, the memory, the discs and the network, the heat, the busiest programs and what `wimpd` is doing), and ADJUST opens the Task Manager's task display. Both are started with the desktop unless `Choices/IconBar` has the line `Clock off` or `CPUMon off`. !Battery is started too on a machine with a battery, and !Lights on one with a light to set, unless the file has the line `Lights off`. The chapter *Gadgets* describes them.

## The calls

### `taskmanager_task`

**Definition**

```
typedef struct {
    int32_t task;                       /* the task's handle */
    char name[64];                      /* as given to Wimp_Initialise */
    int32_t memory_k;                   /* memory used, in kilobytes */
    uint32_t flags;                     /* RISC OS's bit 0 (module task) and bit 1 (slot can be dragged) are never set; see TM_TASK_NOT_READING */
    int32_t pid;                        /* not in RISC OS: the task's process */
} taskmanager_task;
```

**Fields**

`memory_k` is the process's resident set (`VmRSS` on Linux). `flags` has `TM_TASK_NOT_READING` (&100) when the task has left its events unread for half a second or more, which means it is busy, stopped or stuck. Unlike RISC OS, the name is held in the entry.

### `taskmanager_enumerate_tasks()`

**Prototype**

```
int taskmanager_enumerate_tasks(int32_t *cont, taskmanager_task *buf, int n, int *got);
```

**On entry**

`*cont` is 0 for the first call, and as the last call left it after that.

**On exit**

`buf` holds up to `n` entries, and `*got` gives the number. `*cont` is below 0 when there are no more.

**Use**

TaskManager_EnumerateTasks. The list comes from `wimpd`, oldest task first. It works in a program that is not a task.

### `taskmanager_task_name_from_handle()`

**Prototype**

```
int taskmanager_task_name_from_handle(int32_t task, char *name, size_t n);
```

**Use**

TaskManager_TaskNameFromHandle. Copies the task's name into `name` (`n` bytes). Returns `WE_BAD_HANDLE` for a task that is not known.

### `taskmanager_shutdown()`

**Prototype**

```
int taskmanager_shutdown(uint32_t flags);
```

**On entry**

The flags are the PRM's:

| Bit | Name | Meaning on ROSLIN |
|---|---|---|
| 0 | `TM_SHUTDOWN_EXIT` | Exit, with no restart box: the desktop starts again |
| 1 | `TM_SHUTDOWN_NO_PREQUIT` | No Message_PreQuit: the tasks are not asked |
| 2 | `TM_SHUTDOWN_CMOS` | Ignored |
| 3 | `TM_SHUTDOWN_MESSAGE` | Broadcast Message_Shutdown first |
| 4 | `TM_SHUTDOWN_NO_MEDIA` | Ignored |
| 5 | `TM_SHUTDOWN_RESTART` | Restart the machine, with no restart box |
| 6 | `TM_SHUTDOWN_POWEROFF` | Power off, with no restart box |
| 7 | `TM_SHUTDOWN_NO_POSTDESK` | Ignored |

**On exit**

0, or `WE_AMBIGUOUS` if more than one of bits 0, 5 and 6 is set, or `WE_NO_TASK` if no task named `Task Manager` is running.

**Use**

Shuts the desktop down, as the Task Manager's Shutdown does. The call returns immediately and the Task Manager does the work. The SWI TaskManager_Shutdown (&42682) does nothing for a program written for RISC OS.

### `taskmanager_shutdown_complete()`

**Prototype**

```
int taskmanager_shutdown_complete(uint32_t flags);
```

**Use**

For the Task Manager only, at the end of a shutdown when every task has quit. `wimpd` ends with the exit status the flags ask for. From any other task it is refused with `WE_NOT_OWNER`.

### `taskmanager_read_stats()`

**Prototype**

```
int taskmanager_read_stats(taskmanager_desk_stats *desk, taskmanager_task_stats *tasks, int n, int *got);
```

**On exit**

`*desk` has the desktop's figures. Up to `n` tasks' figures are in `tasks`, and `*got` gives the number. Either pointer may be NULL.

**Errors**

`WE_LOCKED` (12) while the screen is locked, when nothing is returned. `wimpd`'s other errors, as for any request.

**Use**

Returns the figures `wimpd` keeps for the desktop and for each task, as the CPU monitor's Performance window shows them. It is not in RISC OS. The counts run from `wimpd`'s start, and each task's from its own. A rate is the difference between two readings over the time between them (`at_us`). `wimpd` returns the same reply again within a second, so that no task can be timed more finely. There are no counts of keys, no titles and nothing of what a window shows. It works in a program that is not a task.

### `taskmanager_desk_stats`

**Definition**

```
typedef struct {
    uint64_t at_us;                     /* when wimpd took the figures (its monotonic clock) */
    int32_t tasks, windows, open, stalled;
    uint64_t polls, events, messages;
    uint64_t frames, frame_us, frame_px, frame_us_max;
    uint64_t cpu_us, event_cpu_us, compose_cpu_us;
} taskmanager_desk_stats;
```

**Use**

The desktop's figures that `taskmanager_read_stats()` returns, counted by `wimpd` since it started.

**Fields**

`tasks` is the number of tasks, `windows` and `open` the windows created and on the screen, `stalled` the tasks that have left their events unread for half a second. `polls`, `events` and `messages` are the polls asked for, the events delivered and the messages sent. `frames` are the frames shown, `frame_us` their time and `frame_px` their pixels in all, and `frame_us_max` is the longest frame since the last reading. `cpu_us` is `wimpd`'s processor time, `event_cpu_us` its main thread's and `compose_cpu_us` its compose thread's, in microseconds.

### `taskmanager_task_stats`

**Definition**

```
typedef struct {
    int32_t task, pid;
    char name[64];
    uint32_t flags;
    uint64_t polls, trips, sent, events, msgs_sent, msgs_got, redraws, redraw_px;
    uint64_t req_us, batches;
    uint32_t wait_us, wait_max_us;
} taskmanager_task_stats;
```

**Use**

One task's figures that `taskmanager_read_stats()` returns, counted by `wimpd` since the task started.

**Fields**

`flags` has `TM_TASK_NOT_READING` as `taskmanager_task`'s has. `polls` are the task's polls; `trips` its requests that waited for an answer and `sent` those that did not; `events` the events given it; `msgs_sent` and `msgs_got` its messages; `redraws` and `redraw_px` the redraws it was asked for and their pixels. `req_us` is `wimpd`'s time on its requests and `batches` the batches they came in. `wait_us` is how long its oldest unread event has waited now, and `wait_max_us` the longest wait in the last second, in microseconds.

## The messages

### `MSG_TASKMANAGER_SHUTDOWN` (&53D40)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The shutdown flags |

**Use**

Not in RISC OS. This is `taskmanager_shutdown()`'s request to the Task Manager.

### `MSG_TASKMANAGER_OPEN` (&53D41)

**Message block**

No data.

**Use**

Not in RISC OS. It is sent by `wimpd`, from task 0, to the task named "Task Manager" when Ctrl-Alt-Escape is pressed. The Task Manager accepts it only from sender 0. With no Task Manager, the key is sent to no task.

### `MSG_SHUTDOWN_STOPPED` (&53D43)

**Message block**

No data.

**Use**

Not in RISC OS. It is broadcast by a task that objected to the desktop's shutdown and was answered Cancel. The shutdown is given up. `wimp_answer_shutdown()` sends it.

### `MSG_SHUTDOWN_GO_ON` (&53D44)

**Message block**

No data.

**Use**

Not in RISC OS. It is broadcast by a task that objected to the desktop's shutdown and is ready. If a shutdown is waiting, the Task Manager sends Message_PreQuit again. If this task alone was to quit, it is sent Message_Quit. Unlike Ctrl-Shift-F12, it never starts a shutdown.

## The SWIs

### `TaskManager_TaskNameFromHandle` (&42680)

**On entry**

| R0 | A task handle |
|---|---|

**On exit**

| R0 | A pointer to the task's name |
|---|---|

**ROSLIN**

The name is in one of 8 buffers used in turn. Error &1E6, "Task not known", for a task that is not known.

### `TaskManager_EnumerateTasks` (&42681)

**On entry**

| R0 | 0 to start, or the value from the last call |
|---|---|
| R1 | A buffer |
| R2 | Its size in bytes |

**On exit**

| R0 | Negative when there are no more |
|---|---|
| R1 | The end of the data written |

**ROSLIN**

Entries of four words: handle, name pointer, memory in KB, flags. At most 32 entries a call. The name pointers stay valid for three further calls.

### `Hourglass_On` (&406C0)

**ROSLIN**

Calls `wimp_hourglass()`. Hourglass_Off (&406C1), Hourglass_Smash (&406C2), Hourglass_Start (&406C3, the delay in R0) and Hourglass_Percentage (&406C4, the value in R0) do the same with their operations. Hourglass_LEDs (&406C5) returns R0 = 0.

## Application notes

- A task with unsaved data should answer Message_PreQuit, and after asking, call `wimp_answer_shutdown()`. `unsaved_ask()` does all of this. A task that does not read its events is not asked. Instead, the Task Manager asks the user about it.
- Bracket a long piece of work with `wimp_hourglass(WH_ON, 0)` and `wimp_hourglass(WH_OFF, 0)`. A task that does not poll is shown the Hourglass anyway while the pointer is over its windows.
- The header `riscos_taskmanager.h` gives TaskManager_Shutdown as SWI &42683 in a comment. The SWI tables use &42682, RISC OS's number.
