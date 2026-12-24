# TaskWindow and Throwback

## Introduction and Overview

A *task window* runs a command-line program inside the desktop. On RISC OS the TaskWindow module runs the program as a task and passes what it prints to an editor, Edit or StrongED, which shows it in a text window and passes back what is typed. On ROSLIN the module's work is done by a program, `apps/taskwindow`, which `*TaskWindow` starts. It runs the command on a pseudo-terminal as a Linux process, and talks to the editor with the module's messages, so that RISC OS's own Edit and StrongED work unchanged. If no editor claims the task window, the program passes the command to !TaskWin, ROSLIN's Task window, as a session of its own.

*Throwback* is how a compiler sends its errors to an editor, which lists them and shows each place in the file. On RISC OS the DDEUtils module provides it. On ROSLIN, libriscos sends the messages directly to the editor that has registered, and a program, `throwback`, wraps a compiler that knows nothing of the desktop.

The C interfaces are `libriscos/riscos_taskwindow.h` and `libriscos/riscos_throwback.h`.

## Technical details

### Starting a task window

```
*TaskWindow [<command>] [-name <task name>] [-quit] [-wimpslot <n>K] [-ctrl] [-display] [-task &h] [-txt &h] [-nice n]
```

Only the command, `-name`, `-quit`, `-task` and `-txt` have an effect, and the other options are read and ignored. The program is `TaskWindow$RunImage` if that is set, otherwise `taskwindow` on `PATH`. Wimp_StartTask of a `TaskWindow` command reaches the same program. Ctrl-F12, and the Task Manager's New task window, start a session of !TaskWin, or run `TaskWindow -name "Task window"` if !TaskWin has not been seen.

When no parent is named with `-task`, the task window finds one as the module does:

1. It sets `TaskWindow$Waiting` to its task handle and process number, and broadcasts TaskWindow_NewTask, recorded.
2. An editor that claims the message starts `TaskWindow <its task> <txt>`, eight hexadecimal digits each. That second copy finds the first through `TaskWindow$Waiting`, passes it the parent and txt in `TaskWindow$Parent_<handle>`, and exits.
3. The first copy reads the variable, and sends TaskWindow_Ego to the parent.
4. If the NewTask returns unclaimed, or 20 s pass, the program starts !TaskWin with the command, the `-name` and the `-quit` it was given, and ends.

Only one task window can wait for a parent at a time.

```mermaid
sequenceDiagram
    participant P as Editor
    participant C as Task window
    participant S as Pty child
    P->>C: starts it, -task and -txt
    C->>P: Ego, txt
    S->>C: output on the pty
    C->>P: Output
    P->>C: Input
    C->>S: bytes on the pty
    C->>P: Morio
```

*A task window with an editor as parent*

### The command

The command runs on a pseudo-terminal, in a child process that runs the program again as `taskwindow --shell [<command>]`. That child obeys the command as a `*` command line, or with no command shows a `*` prompt until end of file, `quit` or `exit`. A program that a `*` command runs stays in the foreground on the terminal. The child's environment has:

| Variable | Value |
|---|---|
| `ROSLIN_TASKWINDOW` | `1`; `taskwindow_in_task_window()` and TaskWindow_TaskInfo read it |
| `ROSLIN_START_TOKEN` | Removed |
| `TERM` | `dumb`, because an editor shows the output as plain text |
| `COLUMNS`, `LINES` | The terminal's size, 80 by 25 |

Typed bytes are sent to the terminal as RISC OS would send them. Return is a carriage return, and Backspace and Delete are the terminal's erase character. Escape, while the terminal has signals on, is its interrupt character, so Escape interrupts a program as on RISC OS.

When the child ends, the task window sends TaskWindow_Morio and ends. TaskWindow_Morite, Message_Quit and the end of the parent task end the child with SIGHUP, and with SIGKILL if it has not ended after half a second.

### Throwback

```mermaid
sequenceDiagram
    participant C as Compiler
    participant E as Editor
    E->>E: register as the task
    C->>E: ThrowbackStart
    C->>E: ProcessingFile
    C->>E: ErrorsIn
    C->>E: ErrorDetails
    C->>E: ThrowbackEnd
```

*A throwback session*

1. The editor registers with `ro_throwback_register()`, or DDEUtils_ThrowbackRegister. The task is kept in the system variable `DDEUtils$ThrowbackTask`, so one registered task serves every process.
2. The compiler calls `ro_throwback_start()`. If no task is registered it returns `WE_NO_TASK`. A sender that is not a Wimp task becomes one, named `DDEUtils`, until `ro_throwback_end()`.
3. For each item it calls `ro_throwback_send()`. An error or note in a new file is preceded by ErrorsIn or InfoForFile.
4. It calls `ro_throwback_end()`.

Each message is sent unrecorded, straight to the registered task. A file named by a Linux path is sent in RISC OS form, but `ro_throwback_send_riscos()` and DDEUtils_ThrowbackSend send the name as given.

### The throwback program

```
throwback COMMAND [ARGS...]
```

`throwback` runs a compiler that is not a Wimp task, passes its output through unchanged, and reads each line of the form `FILE:LINE[:COL]: KIND: TEXT`, where KIND is `fatal error: ` (severity 2), `error: ` (1) or `warning: ` (0). When the command has ended, if there were such lines, it becomes the task `Throwback` and broadcasts a session: ThrowbackStart, ProcessingFile, ErrorsIn and ErrorDetails for each place, and ThrowbackEnd. It exits with the command's status. The SDK's `cc` and `clang` run themselves under it when given `-throwback`.

The file names `throwback` sends are full Linux paths. It does not read `DDEUtils$ThrowbackTask`, but broadcasts instead.

## The calls

### `taskwindow_start()`

**Prototype**

```
#define TASKWINDOW_QUIT 1                 /* -quit: the task window ends with the command */
#define TASKWINDOW_CTRL 2                 /* -ctrl: control characters passed on */
int taskwindow_start(const char *command, int32_t txt, const char *name, uint32_t flags);
```

**On entry**

`command` is a `*` command, or "" for a prompt. `txt` is any number the parent knows the window by, and the task window's Ego returns it. `name` is the task's name, or NULL for "TaskWindow".

**On exit**

0, or `WE_BAD_REQUEST` if the command could not be started.

**Use**

Runs *TaskWindow with this task as the parent. Its output arrives at this task as TaskWindow_Output. Match its Ego by `txt` and keep the Ego's sender, which is the child to send Input to.

**Related calls**

`taskwindow_input()`, `taskwindow_tell()`, `taskwindow_decode()`

### `taskwindow_input()`

**Prototype**

```
int taskwindow_input(int32_t child, const void *data, size_t n);
```

**Use**

Sends typed bytes to the child as TaskWindow_Input, in as many messages as they need (`TASKWINDOW_CHUNK`, 232 bytes, each).

### `taskwindow_tell()`

**Prototype**

```
int taskwindow_tell(int32_t child, uint32_t action);
```

**Use**

Sends TaskWindow_Morite, Suspend or Resume to the child. Any other action returns `WE_BAD_REQUEST`.

### `taskwindow_decode()`

**Prototype**

```
typedef struct {
    uint32_t action;
    int32_t task;
    int32_t txt;
    const uint8_t *data;
    int n;
} taskwindow_message;
int taskwindow_decode(const wimp_message *msg, taskwindow_message *out);
```

**On exit**

1 if `msg` is one of TaskWindow's messages (&808C0 to &808C7), else 0.

**Use**

Unpacks a message. `task` is the sender and `txt` is Ego's handle. `data` and `n` are the bytes of Input or Output, or NewTask's command. `data` points inside `msg`.

### `taskwindow_ego()`

**Prototype**

```
int taskwindow_ego(int32_t parent, int32_t txt);
int taskwindow_output(int32_t parent, const void *data, size_t n);
int taskwindow_morio(int32_t parent);
```

**Use**

The child's side, for a program that is itself a task window. These calls send Ego, Output and Morio to the parent.

### `taskwindow_newtask()`

**Prototype**

```
int taskwindow_newtask(const char *command, int32_t *my_ref);
```

**Use**

Broadcasts TaskWindow_NewTask, recorded. `*my_ref` receives its reference. The message returns as `WR_MESSAGE_ACK` if no editor claims it.

### `taskwindow_in_task_window()`

**Prototype**

```
int taskwindow_in_task_window(void);
```

**On exit**

Non-zero if this program runs in a task window (`ROSLIN_TASKWINDOW` is set and not empty). This is TaskWindow_TaskInfo 0.

### `ro_throwback_register()`

**Prototype**

```
int ro_throwback_register(int32_t task);
int ro_throwback_unregister(int32_t task);
int32_t ro_throwback_task(void);                   /* the registered task, or 0 */
```

**Use**

An editor registers its task to receive throwback, and unregisters when it ends. Unregistering clears the variable only if it contains this task. `ro_throwback_task()` returns the registered task.

### `ro_throwback_start()`

**Prototype**

```
int ro_throwback_start(void);
int ro_throwback_end(void);
```

**On exit**

`WE_NO_TASK` if no task is registered.

**Use**

Begin and end a session. A caller that is not a Wimp task becomes one, named `DDEUtils`, between the two.

### `ro_throwback_send()`

**Prototype**

```
enum { THROWBACK_PROCESSING = 0, THROWBACK_ERROR = 1, THROWBACK_INFO = 2 };
enum { THROWBACK_WARNING = 0, THROWBACK_ERR = 1, THROWBACK_SERIOUS = 2 };
int ro_throwback_send(int reason, const char *file, int32_t line, int32_t severity, const char *text);
int ro_throwback_send_riscos(int reason, const char *file, int32_t line, int32_t severity, const char *text);
```

**Use**

Sends one item. `THROWBACK_PROCESSING` sends ProcessingFile. `THROWBACK_ERROR` and `THROWBACK_INFO` send ErrorsIn or InfoForFile first when the kind or the file differs from the last item's, then ErrorDetails or InfoDetails with the line, the severity and the text. Any other reason returns `WE_BAD_REQUEST`. `ro_throwback_send()` converts a Linux path to a RISC OS name, whereas `ro_throwback_send_riscos()` sends the name as given.

## The messages

The offsets are from the start of the message.

### `TaskWindow_Input` (&808C0)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The number of bytes |
| +24 | The bytes, at most 232 |

**Use**

Parent to child: typed bytes. Accepted only from the named parent.

### `TaskWindow_Output` (&808C1)

**Message block**

As TaskWindow_Input.

**Use**

Child to parent: what the program printed.

### `TaskWindow_Ego` (&808C2)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The parent's txt handle |

**Use**

Child to parent: "I am its child". The sender is the child's task handle.

### `TaskWindow_Morio` (&808C3)

**Use**

Child to parent: the child has ended.

### `TaskWindow_Morite` (&808C4)

**Use**

Parent to child: end the child.

### `TaskWindow_NewTask` (&808C5)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The command, terminated by a zero byte; ROSLIN always sends `TaskWindow` |

**Use**

Broadcast, recorded, by a task window looking for a parent. The editor that claims it starts `TaskWindow <task> <txt>`.

### `TaskWindow_Suspend` (&808C6)

**Use**

Parent to child: stop the program (SIGSTOP).

### `TaskWindow_Resume` (&808C7)

**Use**

Parent to child: let the program continue (SIGCONT).

### `ThrowbackStart` (&42580)

**Use**

A throwback session begins.

### `ProcessingFile` (&42581)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The file being processed |

### `ErrorsIn` (&42582)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The file the errors that follow are in |

### `ErrorDetails` (&42583)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The line |
| +24 | The severity: 0 warning, 1 error, 2 serious |
| +28 | The text |

### `ThrowbackEnd` (&42584)

**Use**

The session ends.

### `InfoForFile` (&42585)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The file the notes that follow are in |

### `InfoDetails` (&42586)

**Message block**

As ErrorDetails.

## The SWIs

### `DDEUtils_ThrowbackRegister` (&42585)

**On entry**

| R0 | The task handle |
|---|---|

**ROSLIN**

As `ro_throwback_register()`. The SWI numbers &42585 and &42586 are also the message numbers of InfoForFile and InfoDetails. SWI and message numbers are separate, so they do not clash.

### `DDEUtils_ThrowbackUnRegister` (&42586)

**On entry**

| R0 | The task handle |
|---|---|

### `DDEUtils_ThrowbackStart` (&42587)

**ROSLIN**

As `ro_throwback_start()`.

### `DDEUtils_ThrowbackSend` (&42588)

**On entry**

| R0 | The reason |
|---|---|
| R2 | The file name, in RISC OS form |
| R3 | The line |
| R4 | The severity |
| R5 | The text |

**ROSLIN**

As `ro_throwback_send_riscos()`.

### `DDEUtils_ThrowbackEnd` (&42589)

**ROSLIN**

As `ro_throwback_end()`.

### `TaskWindow_TaskInfo` (&43380)

**On entry**

| R0 | 0 |
|---|---|

**On exit**

| R0 | 1 in a task window, else 0 |
|---|---|

**ROSLIN**

Any other reason returns error &1E6.

## Application notes

### Variables

| Variable | Meaning |
|---|---|
| `TaskWindow$RunImage` | The task window program; `taskwindow` on `PATH` if unset |
| `TaskWindow$Waiting`, `TaskWindow$Parent_<HEX8>` | The hand-over between two copies; not for programs |
| `DDEUtils$ThrowbackTask` | The registered throwback task, in hexadecimal |

### Traps

- Any task can write the hand-over variables and `DDEUtils$ThrowbackTask`, and so redirect a task window's output or a compiler's errors.
- `throwback` broadcasts, so every task sees the errors.
- A language's `!Boot` that sets `Alias$@RunType_XXX` to a `TaskWindow` command makes its programs run in a task window when double-clicked.
