# M05 TaskWindow and Throwback

This component is two parts of RISC OS's development desktop, rebuilt as ordinary Linux programs that talk to other tasks through Wimp messages. TaskWindow runs a command line inside the desktop: it starts a command, or a `*` prompt, on a pseudo-terminal and hands the text to an editor, or shows it in a terminal window of its own. Throwback carries a compiler's errors to an editor, so that the editor can list them and open each file at its line. Both use RISC OS's own message numbers, so RISC OS's Edit and StrongED, run unchanged, work with them.

## 1. Purpose

This document specifies how ROSLIN runs a [task window](../glossary.md#t) and how it sends [throwback](../glossary.md#t). On RISC OS both are modules: the TaskWindow module, and the DDEUtils module of the Desktop Development Environment (DDE). A [module](../glossary.md#m) is a part of the operating system loaded into shared memory. ROSLIN has no modules. Their work is done by programs and by code in [libriscos](../key/K03-libriscos-wimp.md).

The component covers these sources:

- `apps/taskwindow/taskwindow.cpp`, the program behind `*TaskWindow`.
- `tests/twterm.h`, the terminal model of the program's own window until rr21, which the line editor's tests still use.
- `apps/taskwindow/taskwindow.mk`, its make rules. The same file also holds the rules that build `!Python3` and `!Tcl`, the two languages that run in task windows.
- `libriscos/riscos_taskwindow.h` and `libriscos/taskwindow.cpp`, the C calls that build and decode the TaskWindow messages.
- `apps/throwback/throwback.cpp` and `apps/throwback/throwback.mk`, the program that wraps a compiler and broadcasts its errors.
- `libriscos/riscos_throwback.h` and `libriscos/throwback.c`, the throwback calls and the DDEUtils SWI handlers.
- The entries for these SWIs in `libriscos/swix.c`, and the entries for `*TaskWindow` and `*Quit` in `libriscos/commands.cpp`.

The reader is assumed to know Linux and C. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

## 2. Context

A task window has two sides. The **parent** is the task that shows the text: an editor such as Edit or StrongED, the [ROSAPPS shell](../key/K14-rosapps.md), or a test. The **child** is the task window itself, the program `taskwindow`. The parent knows each of its task windows by a number of its own choosing, called the **txt** handle, which the child echoes back to it.

Each task window is two Linux processes. The first is a Wimp [task](../glossary.md#t): it has called Wimp_Initialise and talks to [wimpd](../key/K01-wimpd.md). The second runs on a pseudo-terminal (a pty) and is the same program started again with `--shell`. It obeys the command line through ROSLIN's [OS layer](../key/K04-libriscos-os.md), and the programs it runs inherit the pty.

Throwback also has two sides. An editor registers its task handle in the system variable `DDEUtils$ThrowbackTask`. A sender then sends it a session of messages: the file being processed, each error with its line, and the end. There are two senders. The library calls in libriscos send directly to the registered task. The program `throwback` runs a compiler, reads its output and broadcasts the errors to every task.

[System variables](../key/K04-libriscos-os.md) are held in wimpd, so every process sees the same values. Both parts use them to find each other.

```mermaid
flowchart LR
    tm["Task Manager"] -->|"*TaskWindow"| tw["taskwindow"]
    ed["Edit or StrongED"] -->|"claims NewTask"| tw
    ros["ROSAPPS shell"] -->|"taskwindow_start"| tw
    tw <-->|"TaskWindow messages"| wimpd["wimpd"]
    tw -->|"forkpty"| sh["taskwindow --shell"]
    sh -->|"os_cli"| os["OS layer"]
    sh -->|"fork, exec"| prog["Linux program"]
    cc["cc -throwback"] -->|exec| tb["throwback"]
    tb -->|"posix_spawnp"| comp["compiler"]
    tb -->|"broadcast"| wimpd
    lib["ro_throwback_*, DDEUtils SWIs"] -->|"to registered task"| wimpd
    wimpd -->|"messages"| ed
    wimpd -->|"messages"| ros
```

The parts relate to RISC OS as follows.

| RISC OS | ROSLIN |
|---|---|
| TaskWindow module | The program `taskwindow`, found through `TaskWindow$RunImage` or on `PATH` |
| A task window's task, run in the module | A Wimp task and a pty child process |
| DDEUtils' throwback SWIs | `ro_throwback_*()` in `libriscos/throwback.c`, and the SWIs &42585 to &42589 in the SWI table |
| A DDE compiler's `-throwback` option | `cc -throwback`, run under the SDK's `throwback` program |

## 3. Behaviour

### 3.1 Starting a task window

`*TaskWindow` is an entry in the command table in `libriscos/commands.cpp`. Its handler `oscmd_taskwindow()` in `libriscos/os.cpp` starts the program named by `taskwindow_program()`, followed by the rest of the command line. `taskwindow_program()` gives the value of `TaskWindow$RunImage`, quoted, if it is set. Otherwise it gives `taskwindow`, which is found on `PATH`. `os_start_task()` does the same when the first word of the command it is given, after spaces and stars and in any case, is `TaskWindow`, so that Wimp_StartTask on a `TaskWindow` command also reaches the program.

Both paths start the program through `start()` in `libriscos/os.cpp`. When the caller is a Wimp task, wimpd starts the program. When the caller is not a Wimp task, such as the command line inside another task window, `start()` forks the program itself in a new session and does not wait for it. That child has `ROSLIN_START_TOKEN` and `ROSLIN_TASKWINDOW` removed from its environment and its standard input on `/dev/null`.

The program takes two forms of command line:

- The new form: `taskwindow [<command>] [-wimpslot <n>K] [-name <name>] [-display] [-quit] [-ctrl] [-task <handle>] [-txt <handle>] [-nice <n>]`.
- The old form: `taskwindow <task> <txt>`, where each argument is eight hexadecimal digits. Edit and StrongED start this form after they claim a NewTask message.

`main()` calls `shell()` when the first argument is `--shell`. Otherwise it ignores SIGPIPE and calls `task_window()`. The steps of `task_window()` are these.

1. If there are exactly two arguments and both are eight hexadecimal digits, the line is the old form. The program sets the parent and txt from them, and then looks for a waiting copy (see [section 3.3](#33-an-editor-claims-the-task-window)).
2. Otherwise it joins the arguments into one string, putting an argument that is empty or holds a space or a double quote in double quotes, with each double quote in it written `""`. It parses the string with `os_read_args()` and the template `,wimpslot,name,display/S,quit/S,ctrl/S,task/K/E,txt/K/E,nice`. It keeps the command, the name, `-quit`, and the numbers given by `-task` and `-txt`.
3. It calls `wimp_initialise()` with the name, which is `TaskWindow` by default.
4. If no parent was named, it calls `find_parent()`.
5. If it has a parent, it sends Ego with the txt handle. If not, it gives its command to a session of !TaskWin's and ends (see [section 3.10](#310-no-editor-a-session-of-taskwins)).
6. It finds its own path from `/proc/self/exe`, or else from `realpath(argv[0])`, and starts the pty child (see [section 3.5](#35-the-pty-child)).
7. It runs its event loop until the child ends or it is told to end.

```mermaid
stateDiagram-v2
    [*] --> Initialised : arguments parsed, wimp_initialise
    Initialised --> FindingParent : no -task
    Initialised --> WithParent : -task given
    FindingParent --> WithParent : TaskWindow$Parent_ set
    FindingParent --> ToSession : NewTask bounced, or 20 s
    ToSession --> [*] : !TaskWin -session started
    WithParent --> Running : Ego sent, child started
    Running --> Suspended : Suspend
    Suspended --> Running : Resume
    Running --> [*] : child ended (Morio)
    Running --> [*] : Morite, Message_Quit
```

### 3.2 Finding a parent

When no parent is named, `find_parent()` asks the desktop for one, as the RISC OS module does.

1. It sets `TaskWindow$Waiting` to its own task handle, as eight hexadecimal digits, a space, and its process number in decimal.
2. It clears `TaskWindow$Parent_<handle>`, where `<handle>` is its own task handle in eight hexadecimal digits.
3. It broadcasts TaskWindow_NewTask as a [recorded message](../glossary.md#r), with the command `TaskWindow`, and keeps the message's reference.
4. It polls up to 400 times with `wimp_poll_idle()` and a 50 ms timeout, which is 20 s at most. It stops when the broadcast comes back unclaimed as reason 19 (`WR_MESSAGE_ACK`) with its own reference. It also stops if `wimp_poll_idle()` returns an error. It exits at once, with status 0, on Message_Quit (action 0). After each event it reads `TaskWindow$Parent_<handle>`. When that starts with a hexadecimal number, it takes it as the parent handle, takes a second hexadecimal number as the txt handle (0 if there is none), and stops.
5. It clears `TaskWindow$Parent_<handle>`, and clears `TaskWindow$Waiting` if that still starts with its own handle.

If no parent was found, the program gives its command to !TaskWin (see [section 3.10](#310-no-editor-a-session-of-taskwins)).

### 3.3 An editor claims the task window

Edit and StrongED claim the NewTask broadcast and start the old form, `TaskWindow <their task> <txt>`. This starts a second copy of the program. The two copies hand over through system variables.

```mermaid
sequenceDiagram
    participant A as taskwindow (copy A)
    participant W as wimpd
    participant E as Edit or StrongED
    participant B as taskwindow (copy B)
    A->>W: set TaskWindow$Waiting
    A->>W: NewTask, recorded broadcast
    W->>E: NewTask
    E->>B: starts TaskWindow task txt
    B->>W: read TaskWindow$Waiting
    B->>W: set TaskWindow$Parent_A, clear Waiting
    B-->>B: exits
    A->>W: read TaskWindow$Parent_A
    A->>E: Ego (txt)
    A->>E: Output, many
    E->>A: Input
    A->>E: Morio
```

1. Copy B reads `TaskWindow$Waiting` as a hexadecimal task handle and a decimal process number.
2. If the process number is positive and `kill(pid, 0)` succeeds, copy B sets `TaskWindow$Parent_<copy A's handle>` to its own two arguments, separated by a space. It clears `TaskWindow$Waiting` and exits with status 0.
3. Copy A finds the variable at its next poll, takes the parent and txt, and sends Ego to the parent.
4. If no copy is waiting, copy B is the task window itself. Its parent is the task its arguments name, and it gives a prompt. StrongED's new task window starts this way.

### 3.4 A parent named explicitly

A task that wants to own a task window calls `taskwindow_start()`. It builds the line `TaskWindow "<command>" -task &<own handle> -txt &<txt>`, with eight hexadecimal digits for each handle, and adds ` -name "<name>"`, ` -quit` and ` -ctrl` as asked. A double quote inside the command or the name is replaced by a single quote. The call runs the line through `os_start_task()`.

The child sees `-task`, skips `find_parent()`, and sends Ego at once. The parent matches the Ego by its txt handle and records the message's sender as the child's task handle. From then on it sends Input with `taskwindow_input()`, controls the child with `taskwindow_tell()`, and receives Output and finally Morio. The ROSAPPS shell is such a parent. It builds txt as `((doc.k & 0xFFFFF) << 8) | (id & 0xFF)` and asks for `TASKWINDOW_QUIT`.

### 3.5 The pty child

`start_child()` calls `forkpty()` with the terminal's size, which is 80 columns by 25 rows unless the window has been resized. In the child it sets the environment and then runs the program again:

| Variable | Value |
|---|---|
| `ROSLIN_TASKWINDOW` | `1` |
| `ROSLIN_START_TOKEN` | Removed, so that no program run here can present itself as the task wimpd started (see [start token](../glossary.md#s)) |
| `TERM` | `dumb`: an editor is the parent |
| `PYTHON_BASIC_REPL` | `1`, only if it is not already set |
| `COLUMNS`, `LINES` | The terminal's columns and rows |

The child restores SIGPIPE to its default and calls `execv()` on its own path with the arguments `taskwindow --shell [<command>]`. If that fails it prints `taskwindow: cannot run its command line (<reason>)` and exits with status 127.

In the Wimp task, the master end of the pty is made non-blocking and close-on-exec. It is registered with `wimp_poll_word()`, so that libriscos watches it inside `wimp_poll()` and calls `on_readable()` when it can be read. A [poll word](../glossary.md#p) makes the poll return reason 13 (`WR_POLLWORD`) while it is non-zero.

### 3.6 The event loop

The loop polls with `wimp_poll_idle()`. The timeout is 250 ms, or 20 ms while typed bytes wait to be written to the pty. It acts on each event as follows.

| Event | Action |
|---|---|
| Null | Writes waiting typed bytes. Checks with `waitpid(WNOHANG)` whether the child has ended (see [section 3.8](#38-the-end-of-the-child)). |
| Poll word | Clears the word. Passes the waiting output on to the parent as Output. Then calls `ended()` if the child has ended. |
| Message | Message_Quit calls `finish()`. The TaskWindow messages are obeyed as the table below says. |

The program has no window of its own (since rr21), so it has no redraw, open, close, click or key events.

The program obeys the TaskWindow messages under these rules.

| Message | Accepted from | Effect |
|---|---|---|
| Input | The parent only | The bytes are sent to the child |
| Morite | The parent only | `finish()` |
| Suspend | The parent only | SIGSTOP to the child's process group and to the child |
| Resume | The parent only | SIGCONT to the child's process group and to the child |
| NewTask and others | Ignored | None |

### 3.7 Typed bytes

`to_child()` turns typed bytes into what the pty expects.

1. A Wimp key code above 255 travels as a 0 byte followed by its low eight bits. It is rebuilt as `0x100 | byte` and converted by `term_key()`.
2. Byte 13 is sent as a carriage return.
3. Byte 127, when the edit keys are on, is sent as `ESC [ 3 ~`.
4. Byte 8 or 127 is otherwise sent as the terminal's erase character (`VERASE`).
5. Byte 27, while the terminal has signals on (`ISIG`), is sent as its interrupt character (`VINTR`). Escape therefore interrupts a program, as it does on RISC OS.
6. Every other byte is sent unchanged.

The **edit keys** are a private terminal mode that a program turns on with `ESC [ ? 7530 h` and off with `ESC [ ? 7530 l`. ROSLIN's line editor turns it on. The mode counted only in the program's own window, which rr21 removed; `tests/twterm.h` keeps it for the line editor's tests.

`term_key()` in `tests/twterm.h` takes `key = code & 0x1CF` and the modifier `mod = (code >> 4) & 3`, where 1 is Shift and 2 is Ctrl.

| Key | Without edit keys | With edit keys |
|---|---|---|
| Left, Right, Down, Up (&18C to &18F) | `ESC [ D`, `C`, `B`, `A` | The same, with `1;2` (Shift), `1;5` (Ctrl) or `1;6` (both) before the letter |
| Copy, which is End (&18B) | Dropped | `ESC [ F`, with the same modifiers |
| Insert (&1CD) | Dropped | `ESC [ 2 ~` |
| Tab (&18A) | Dropped | Tab, or `ESC [ Z` with Shift |
| Any other code above 255 | Dropped | Dropped |

The converted bytes are added to a queue. `flush_to_child()` writes as much of the queue as the non-blocking pty takes. The rest waits for the next key or null event. When the child has ended, the queue is emptied.

### 3.8 The end of the child

The child's end is seen in two ways, because a pty whose other end has closed does not always become readable.

1. `on_readable()` reads up to 4096 bytes. A read of 0 bytes, or an error other than `EAGAIN` or `EINTR`, marks the child as ended. Every call sets the poll word.
2. On each null event, `waitpid(WNOHANG)` is called. If the child has been reaped, its process number is kept negated, up to 100 more reads of 4096 bytes drain the pty, and the child is marked as ended and the poll word set.

At the next poll word the remaining output is passed on first. Then `ended()` runs.

1. It waits for the child if it has not been reaped.
2. It stops watching the pty and closes it.
3. It sends Morio to the parent, calls `wimp_sync()` and `wimp_close_down()`, and exits.

`finish()` ends the task window at any time. It is run by Morite and by Message_Quit.

1. It sends SIGHUP to the child's process group and to the child.
2. It waits up to 20 times 25 ms (0.5 s) for the child to end.
3. If the child is still alive, it sends SIGKILL and waits for it.
4. With a parent, it sends Morio and calls `wimp_sync()`.
5. It calls `wimp_close_down()` and exits with status 0.

### 3.9 The command line on the pty

`shell()` is the `--shell` mode. It runs the command line inside the task window.

1. It calls `os_set_program_runner(run_program)`, so that a program that a `*` command runs stays in the foreground on this pty and is not started as a separate Wimp task.
2. It installs a SIGINT handler without `SA_RESTART`, so that an interrupt makes the prompt's read fail. It makes standard output line-buffered.
3. With arguments, it joins them with spaces, obeys them as one line, and returns.
4. With none, it makes a line editor with `lineedit_new(0)`, which holds this window's own history of lines.
5. It keeps the terminal quiet (with `ECHO` and `ECHONL` off) while it is not reading a line, when standard input is a terminal that the line editor recognises. The line editor recognises a terminal only when `ROSLIN_TASKWINDOW` is set and both its input and its output are terminals. A `pthread_atfork()` handler gives every forked child the terminal with its echo on.
6. It then loops. It makes the terminal quiet and reads a line with `lineedit_read()`, the prompt `*`, a 4096-byte buffer and `LINEEDIT_TAB`.
   - `LINEEDIT_ESCAPE` prints `Escape` on a new line and prompts again.
   - `LINEEDIT_EOF` ends the loop.
   - `LINEEDIT_PLAIN` means the line editor does not handle this terminal. The shell then prints `*` and reads the line with `fgets()`, with the echo on.
7. A line that reads `quit` or `exit` in any case, once leading spaces and stars and trailing spaces and line ends are removed, ends the loop. Any other line goes to `run_line()`.

`run_line()` obeys one line.

1. It removes trailing carriage returns and line feeds. A line of only spaces and stars is ignored.
2. It calls `os_cli()`. If that succeeds, it has done.
3. If the error is exactly `File '<first word>' not found`, the line is not a `*` command. If the first word is not on `PATH`, its lower-case form is tried, so that `Make` finds the SDK's `make`. If the word is on `PATH`, the line is split into words and run with `run_argv()`.
4. Otherwise it prints the error.

`run_argv()` forks. The child restores SIGINT and SIGQUIT to their defaults and calls `execv()`, or `execvp()` for a name without `/`. The parent waits. The return code is the exit status, or 128 plus the signal number for a program a signal ended. It is passed to `os_return_code()`, which sets `Sys$ReturnCode` and applies the `Sys$RCLimit` rule of the [OS layer](../key/K04-libriscos-os.md).

`*Quit` is a command-table entry with the `OS_CMD_PROMPT` flag, which marks a command that a task window's prompt answers itself. At the prompt, `*Quit` is caught by the rule in step 7 and ends the command line, so the pty child ends as [section 3.8](#38-the-end-of-the-child) describes. In the program's own window without `-quit`, the window then stays open, so that its text can be read. Run anywhere else, the entry's handler `cmd_quit()` fails with the error `*Quit ends a task window's command line: there is none here`.

### 3.10 No editor: a session of !TaskWin's

Until rr21 a task window that no editor claimed showed its text in a window of its own. That window is gone (stage 6 of the Task window's design, `docs/TASKWINDOW.md` section 3.5). `to_session()` now gives the command to the Task window, !TaskWin.

1. If `TaskWin$Dir` is not set, it writes `taskwindow: the Task window (!TaskWin) has not been seen` to standard error, closes down and exits with status 1.
2. Otherwise it obeys `Run <TaskWin$Dir>.!Run [-quit] [-name NAME] [-command COMMAND]` through `os_cli()`. `-quit` is there when it was given, `-name` when a name other than `TaskWindow` was given, and `-command` when there is a command. The name and the command are each one quoted word, a double quote in them written `""`.
3. It closes down and exits, with status 1 if the command failed and 0 otherwise.

!TaskWin's `!Run` starts its shell with `-session` and these words. The shell (`apps/rosapp/rosapp.cpp`) reads `-quit`, `-name` and `-command` before any other word. When it finds any of them:

- its task has the name `-name` gave, so the Task Manager shows the name the old window's task had;
- it ends when its last window closes (`for_task`), so each such command has a copy of !TaskWin of its own;
- it tells its engine `sessionname NAME` and `sessionquit`, then `session COMMAND`.

The engine titles the window `NAME: <the current folder>`. A block done, it writes `ESC _ROSLIN;sync ESC \` on the shell's input; the shell reads up to it and says what came before, keys typed while the block ran and left unread, as `ahead;text=KEYS` (M05-R47). With `sessionquit` it says `closewin` when the first block ends. What the session runs has `ROSLIN_TASKWINDOW=1` and, unless it is set already, `PYTHON_BASIC_REPL=1`. `TaskWindow$Dump` names the session's dump file, as it named the own window's text.

### 3.11 The terminal model

`struct Term` in `tests/twterm.h` held the text of the program's own window until rr21. It is kept for `lineedittest` and `outkindtest`, as the plainest terminal of lines. It keeps at most 2000 lines. The screen is the last `rows` of them. The cursor's row is an index into the lines, not a row of the screen. Its escape parser has five states: normal, after ESC, inside `ESC [`, inside a string sequence (`ESC _`, `ESC ]`, `ESC P`, `ESC ^`), and after an ESC inside one. A string sequence is dropped whole at `ESC \` or the bell, so the session's markers (`libriscos/outkind.h`) and GamePane calls are never shown as text.

| Input | Effect |
|---|---|
| CR, LF, BS | Column 0. The next line in the same column. One column left, never past column 0. |
| TAB | The next multiple of 8, at most the last column |
| FF (VDU 12) | Clears all the text |
| BEL | Calls the bell |
| DEL | Ignored |
| `ESC 7`, `ESC 8` | Keep and restore the cursor's place, by line of text |
| `ESC [ H`, `ESC [ f` | Place the cursor, counting from 1 at the top left of the screen |
| `ESC [ J` | 0 clears to the end. 2 or 3 clears all. |
| `ESC [ K` | 0 clears to the end of the line, 1 to the cursor, 2 the whole line |
| `ESC [ A`, `B`, `C`, `D` | Move up, down, right, left |
| `ESC [ ? 7530 h`, `l` | Turn the edit keys on and off |
| Any other private mode (`ESC [ ?`) | Ignored |
| ESC followed by any other character | Ignored, as a two-character sequence |
| Any other sequence, colours (`m`) included | Ignored |
| Any byte from 32 | Written at the cursor, one column per byte |

A character written past the last column starts the next line. A short line is padded with spaces up to the cursor. After every `ESC [` sequence that is not a private mode, the cursor is kept on the screen. When more than 2000 lines are held, the oldest are dropped from the top, and the cursor and the place kept by `ESC 7` move with the text.

### 3.12 A throwback session through libriscos

The calls in `riscos_throwback.h` send a session to the registered task.

1. The editor registers. `ro_throwback_register()` sets `DDEUtils$ThrowbackTask` to its task handle in hexadecimal. StrongED does this through the SWI DDEUtils_ThrowbackRegister. The ROSAPPS shell takes throwback for an engine that asks for it with the line `throwback on`.
2. The sender calls `ro_throwback_start()`. If no task is registered, it returns `WE_NO_TASK`. If the caller is not a Wimp task, it becomes one named `DDEUtils` for the session. It forgets the last file named and sends ThrowbackStart.
3. The sender calls `ro_throwback_send()` for each item. A file name that starts with `/` is converted to a RISC OS name by `ro_canonical_name()`. `ro_throwback_send_riscos()`, and the SWI DDEUtils_ThrowbackSend, send the name as given.
   - Reason `THROWBACK_PROCESSING` sends ProcessingFile with the file name.
   - Reason `THROWBACK_ERROR` or `THROWBACK_INFO` first sends ErrorsIn or InfoForFile with the file name, when the kind or the file differs from the last item's. It then sends ErrorDetails or InfoDetails with the line, the severity and the text.
   - Any other reason returns `WE_BAD_REQUEST`.
4. The sender calls `ro_throwback_end()`. It sends ThrowbackEnd, forgets the file, and closes the temporary task down if it made one.

Each message is an unrecorded message (reason 17) sent directly to the registered task.

```mermaid
sequenceDiagram
    participant C as compiler or *CC
    participant W as wimpd
    participant E as registered editor
    E->>W: set DDEUtils$ThrowbackTask
    C->>W: read DDEUtils$ThrowbackTask
    C->>E: ThrowbackStart
    C->>E: ProcessingFile
    C->>E: ErrorsIn (file)
    C->>E: ErrorDetails (line, severity, text)
    C->>E: ThrowbackEnd
```

The BoxTools commands in `libriscos/boxtools.cpp`, such as `*CC`, send a session this way when a compile fails with a status other than 0 or 130, it reported at least one place, and a task is registered.

### 3.13 The throwback program

`throwback COMMAND [ARGS...]` wraps a compiler that is not a Wimp task. The SDK's `cc` and `clang` driver, `tools/sdk/llvm-name.c`, removes the option `-throwback` or `-Throwback` and runs `<sdk bin>/throwback <sdk bin>/<tool> <arguments>`.

1. The program makes two pipes and starts the command with `posix_spawnp()`, with its standard output and standard error on the pipes.
2. A `poll()` loop copies each read of up to 4096 bytes to the program's own standard output or standard error, and flushes it. The output therefore passes through unchanged.
3. Each line of either stream is parsed. A final line without a newline counts as a line. At most 8192 characters of a line are kept.
4. A line of the form `FILE:LINE[:COL]: KIND: TEXT` is a **place**: one report of a file, line, severity and text. KIND is `fatal error: ` (severity 2), `error: ` (1) or `warning: ` (0). Any other line, a `note:` line included, is not a place. The line number is capped at 999999999. A file name that is not a full path is prefixed with the current directory and `/`.
5. When both pipes have closed, the program waits for the command.
6. If there were places, it decides which file was being compiled. It is the last argument after the command that does not start with `-`, contains a `.`, and does not follow one of `-o`, `-I`, `-L`, `-D`, `-U`, `-x`, `-include`, `-MF`, `-MT`, `-MQ` or `-target`. Only the arguments after the command are looked at. A name that is not a full path is prefixed with the current directory and `/`. If there is none, it is the first place's file.
7. It calls `wimp_initialise("Throwback")`. If that fails, it sends nothing. Otherwise it broadcasts ThrowbackStart and ProcessingFile, then for each change of file ErrorsIn, and for each place ErrorDetails, and then ThrowbackEnd. It polls five times with a 10 ms timeout, so that the messages are delivered, and closes down.
8. It exits with the command's status, or 128 plus the signal number if a signal ended the command.

The file names in ProcessingFile and ErrorsIn are full Linux paths. The program does not convert them to RISC OS names. ErrorsIn is sent each time the file changes from one place to the next, so the places of one file are grouped only if the compiler reports them together.

Every message goes to destination 0, the broadcast, as an unrecorded message. A recorded broadcast waits on each task in turn, so a busy task would hold the later messages back. The program does not read `DDEUtils$ThrowbackTask`.

## 4. Requirements

| Id | Requirement | Meets |
|---|---|---|
| M05-R01 | `*TaskWindow` shall accept both the new form with the template `,wimpslot,name,display/S,quit/S,ctrl/S,task/K/E,txt/K/E,nice` and the old form of two eight-digit hexadecimal handles. | HLD-R01 |
| M05-R02 | A task window shall run its command, or a `*` prompt, in a separate Linux process on a pseudo-terminal. | HLD-R01 |
| M05-R03 | A task window started without `-task` shall broadcast TaskWindow_NewTask as a recorded message and wait at most 20 s for a parent. | HLD-R01 |
| M05-R04 | An old-form copy that finds a live process named in `TaskWindow$Waiting` shall give it the parent and txt through `TaskWindow$Parent_<task>` and exit. | HLD-R01 |
| M05-R05 | A task window with a parent shall send Ego with the parent's txt handle before any Output. | HLD-R01 |
| M05-R06 | A task window shall send its child's output to its parent as Output messages of at most 232 bytes of text each. | HLD-R01 |
| M05-R07 | A task window shall pass Input to its child only when the message's sender is its parent. | HLD-R01 |
| M05-R08 | A task window shall send Morio to its parent when its child ends or when it is told to end. | HLD-R01 |
| M05-R09 | Morite shall end the child with SIGHUP and, if it is still alive after 0.5 s, with SIGKILL. | HLD-R04 |
| M05-R10 | Suspend and Resume shall send SIGSTOP and SIGCONT to the child's process group and to the child. | HLD-R01 |
| M05-R11 | A task window that no editor claims shall give its command to a session of !TaskWin's (`Run <TaskWin$Dir>.!Run` with `-quit`, `-name` and `-command` as given) and end. (Until rr21 it showed the text in a window of its own.) | HLD-R08, TW-R4 |
| M05-R12 | Withdrawn in rr21 with the own window: the session's terminal is the window's size (docs/TERMINAL.md). | HLD-R01 |
| M05-R13 | Withdrawn in rr21 with the own window: the function keys are the session's (docs/TASKWINDOW.md 3.3). | HLD-R01 |
| M05-R14 | Escape typed into a task window shall be sent as the terminal's interrupt character while the terminal has signals on. | HLD-R01 |
| M05-R15 | Typed bytes that the pseudo-terminal does not take at once shall be kept and written when it has room, until the child ends. | HLD-R06 |
| M05-R16 | Withdrawn in rr21 with the own window: without `-quit` the session stays at its prompt when the command ends (M05-R44). | HLD-R01 |
| M05-R17 | The pty child's environment shall hold `ROSLIN_TASKWINDOW=1` and shall not hold `ROSLIN_START_TOKEN`. | HLD-R01 |
| M05-R18 | The `--shell` prompt shall obey a line through `os_cli()` and, when the first word is not a command, alias or file, shall run that word as a Linux program found on `PATH`. | HLD-R01 |
| M05-R19 | A program run from the `--shell` prompt shall leave its exit status, or 128 plus its signal number, in `Sys$ReturnCode`. | HLD-R01 |
| M05-R20 | TaskWindow_TaskInfo with R0 = 0 shall return 1 in R0 when `ROSLIN_TASKWINDOW` is set and non-empty, and 0 otherwise. | HLD-R14 |
| M05-R21 | `taskwindow_decode()` shall never give a byte count larger than the message's own size allows. | HLD-R04 |
| M05-R22 | `ro_throwback_start()` shall return `WE_NO_TASK` when `DDEUtils$ThrowbackTask` holds no task. | HLD-R01 |
| M05-R23 | A throwback sender shall send ErrorsIn or InfoForFile with the file name before the first details of each file and each kind. | HLD-R01 |
| M05-R24 | A throwback sender that is not a Wimp task shall become the task `DDEUtils` for the session and close down at its end. | HLD-R01 |
| M05-R25 | DDEUtils_ThrowbackStart, DDEUtils_ThrowbackSend and DDEUtils_ThrowbackEnd shall return error &20D02 "Throwback not available" when no task is registered. | HLD-R14 |
| M05-R26 | The `throwback` program shall pass its command's standard output and standard error through unchanged. | HLD-R01 |
| M05-R27 | The `throwback` program shall exit with its command's exit status, or 128 plus the signal number. | HLD-R01 |
| M05-R28 | The `throwback` program shall send its messages as unrecorded broadcasts. | HLD-R06 |
| M05-R29 | The `throwback` program shall send no message when its command's output reports no place. | HLD-R01 |
| M05-R30 | A program that writes VDU codes to standard output shall write `ESC _ ROSLIN;output=vdu ESC \` once, before the first of them, with its terminal's output processing off, when and only when `ROSLIN_OUTPUT_KINDS` is set and not empty (`outkind_vdu()`, `libriscos/outkind.h`; docs/TASKWINDOW.md 4.2). | TW-R5 |
| M05-R31 | `*VDUOutput On` and `Off` shall write `ESC _ ROSLIN;vduoutput=on ESC \` (or `off`) when `ROSLIN_OUTPUT_KINDS` is set, and fail with an error that says there is no session otherwise. | TW-R5 |
| M05-R32 | Withdrawn in rr21 with the own window; the terminal of lines that `lineedittest` and `outkindtest` use (`tests/twterm.h`) still drops every string sequence whole. | TW-R1 |
| M05-R33 | `taskwindow --shell --session` shall write `ESC _ ROSLIN;ready;dir=NAME ESC \` before it reads each line, `ESC _ ROSLIN;run ESC \` before it obeys it, and `ESC _ ROSLIN;done;ok=O;rc=N ESC \` after, O being 0 when the line failed and N `Sys$ReturnCode`; it shall read the line with its terminal's echo off and give the echo back to a program that it runs. | TW-R1 |
| M05-R34 | `*TaskWindow` with no command, when no editor claims it and `TaskWin$Dir` is set, shall run `<TaskWin$Dir>.!Run` and end; when `TaskWin$Dir` is not set it shall say that !TaskWin has not been seen and end with status 1. | TW-R4 |
| M05-R35 | !TaskWin shall write each line given as a block's first line, linked (OSC 8) to `roslin-block:N`, and show at its right the time it took, from one second, and whether it failed. | TW-R1 |
| M05-R36 | !TaskWin shall keep the lines given in `Choices.TaskWindow.History`, mode 600 in a folder of mode 700, at most 1,000, leaving out a line that starts with a space and a line the same as the one before. | TW-R9 |
| M05-R37 | While a block runs, !TaskWin shall send Escape to its program as Ctrl-C, or as Escape while the program has its own screen, and shall tell the shell the document is modified, so that closing the window asks first. | TW-R6 |
| M05-R38 | !TaskWin shall hold at most 20,000 lines of the session's text. | TW-R8 |
| M05-R39 | The programs the session's shell runs shall have `ROSLIN_TARGET` set to `graphtask`, so that a program linked with libriscos writes its VDU stream whole after the mark `output=vdu`; the shell's own output shall stay text (`ROSLIN_OUTKIND_SHELL`). | TW-R5 |
| M05-R40 | !TaskWin shall show a block's VDU codes as text until the first code that is the screen's alone (MODE, CLS, CLG, GCOL, PLOT, VDU 19, 5, 23, 24, 28, 29, 30, 31) or a GamePane call, and from there shall draw the block's codes from its first with !GraphTask's drivers into rows kept in the block, at the screen's own shape; the last picture shall stay when the program ends. | TW-R5 |
| M05-R41 | While a program that writes VDU codes runs, !TaskWin shall send it a key's RISC OS code, a function or cursor key's less &100; Shift-F11 shall make the last screen fill the window and put the text back. | TW-R5 |
| M05-R42 | In a session, `*BASIC`, `*BASIC64` and a BASIC program (&FFB, &FD1) run by its name shall be run by !BASIC's own engine with its screen in the block, once `BASIC$Dir` is set; the shell shall wait for `basicdone ok=O rc=N` and put N in `Sys$ReturnCode`. | TW-R5 |
| M05-R43 | At !TaskWin's prompt the session shall ask the shell, by the line `ESC _ROSLIN;ask;id=N;at=C;line=TEXT ESC \`, and the shell shall answer with the mark `answer;id=N;from=F;help=H;items=I` and run nothing: commands and aliases for the first word, variables after `<`, files otherwise, ordered by `apps/ideshell/complete.hpp`. Tab shall put the chosen item in; the foot shall show the command's syntax. | TW-R2, TW-R3 |
| M05-R44 | !TaskWin started with `-session` and any of `-quit`, `-name NAME` and `-command COMMAND` before other words shall be a task named NAME that ends with its last window; its session's first block shall be COMMAND, its title NAME and, with `-quit`, its window shall close when that block ends. | HLD-R08, TW-R4 |
| M05-R45 | What a session runs shall have `ROSLIN_TASKWINDOW=1`, and `PYTHON_BASIC_REPL=1` unless that is set. | HLD-R01 |
| M05-R46 | Completion's answer shall give the names that start with the word first, then those with a word inside that does, and the others only when there are none of those; a command or alias shall carry its own line of help, which the foot shall show while it is the one chosen; a folder shall be put in with its `.`; Tab shall open the list though no letter of the word is typed; a first word that nothing fits shall have a line of help that says so. | TW-R2 |
| M05-R47 | Keys typed while a block runs and left unread by it shall not be lost or obeyed out of place: the session shall write `ESC _ROSLIN;sync ESC \` on the shell's input when the block is done and keep later keys (and those typed while it starts) for its prompt; the shell shall hand back what came before the sync, or before a question on the same line, as `ahead;text=KEYS`, whose whole lines the session gives next and whose rest begins its line. | TW-R1 |

## 5. Interfaces

### 5.1 Provided: commands and programs

| Interface | Description |
|---|---|
| `*TaskWindow [<command>] [-name <task name>] [-quit] [-wimpslot <n>K] [-ctrl] [-display] [-task &h] [-txt &h] [-nice n]` | Opens a task window. Only the command, `-name`, `-quit`, `-task` and `-txt` have an effect. The other options are read and ignored. |
| `taskwindow <task> <txt>` | The old form that Edit and StrongED start |
| `taskwindow --shell [<command>...]` | The command line that runs on the pty. With arguments it obeys them as one line and exits. With none it gives a `*` prompt until end of file, `quit` or `exit`. The Makefile also runs it without a desktop to make the manuals, as `taskwindow --shell 'Commands -table'`. |
| `taskwindow --shell --session` | The command line of !TaskWin's session: no line editor and no prompt; the marks `ready`, `run` and `done` around each line (M05-R33; docs/TASKWINDOW.md 3.3) |
| `!TaskWin -session [<command>]` | The Task window's session (`apps/taskwin`), the command its first block. Ctrl-F12, the Task Manager's New task window and `*TaskWindow` with no command open it once its `!Boot` has set `TaskWin$Dir` (M05-R34) |
| `*Quit` | Ends a task window's command line. The window stays. |
| `throwback COMMAND [ARGS...]` | Installed in the SDK as `usr/bin/throwback` |
| `cc -throwback`, `clang -throwback` | Run the compile under the SDK's `throwback` |

### 5.2 Provided: TaskWindow messages

All the messages are those of RISC OS's TaskWindow module. The offsets are into the message's data, after its 20-byte header.

| Message | Number | Direction | Data |
|---|---|---|---|
| TaskWindow_Input | &808C0 | Parent to child | +0 the byte count, +4 the bytes, at most 232 |
| TaskWindow_Output | &808C1 | Child to parent | As Input |
| TaskWindow_Ego | &808C2 | Child to parent | +0 the parent's txt handle. The sender field gives the child's task handle. |
| TaskWindow_Morio | &808C3 | Child to parent | None. The child has ended. |
| TaskWindow_Morite | &808C4 | Parent to child | None. End the child. |
| TaskWindow_NewTask | &808C5 | Recorded broadcast | +0 the command, NUL-terminated. ROSLIN always sends `TaskWindow`. |
| TaskWindow_Suspend | &808C6 | Parent to child | None |
| TaskWindow_Resume | &808C7 | Parent to child | None |

A message's size is `(20 + n + 3) & ~3` bytes for `n` bytes of data, with `n` cut to the size of the data area, which is 236 bytes. NewTask is sent as a recorded message (reason 18, `WR_MESSAGE_RECORDED`), and its size counts the command's terminating NUL. Every other TaskWindow message is sent as an unrecorded message (reason 17, `WR_MESSAGE`). Message delivery and recorded messages are specified in [the Wimp protocol](../key/K02-wimp-protocol.md#73-messages).

### 5.3 Provided: C calls for task windows

The calls are declared in `libriscos/riscos_taskwindow.h`. Each returns 0 or a `WE_` error number.

| Call | Side | Description |
|---|---|---|
| `taskwindow_start(command, txt, name, flags)` | Parent | Runs `*TaskWindow` with this task as the parent. `flags` are `TASKWINDOW_QUIT` (1) and `TASKWINDOW_CTRL` (2). Returns `WE_BAD_REQUEST` if `os_start_task()` fails. |
| `taskwindow_input(child, data, n)` | Parent | Sends bytes as Input, in as many messages as they need |
| `taskwindow_tell(child, action)` | Parent | Sends Morite, Suspend or Resume. Any other action returns `WE_BAD_REQUEST`. |
| `taskwindow_decode(msg, out)` | Either | Returns 1 for a message from &808C0 to &808C7 and fills a `taskwindow_message` (action, sender task, txt, data, byte count). Returns 0 for any other message. |
| `taskwindow_ego(parent, txt)` | Child | Sends Ego |
| `taskwindow_output(parent, data, n)` | Child | Sends bytes as Output |
| `taskwindow_morio(parent)` | Child | Sends Morio |
| `taskwindow_newtask(command, my_ref)` | Child | Broadcasts NewTask, recorded, and gives its reference so that the caller can match the bounce |
| `taskwindow_in_task_window()` | Any | 1 if `ROSLIN_TASKWINDOW` is set and non-empty |

`taskwindow_decode()` takes the room for data as the message's size less 20, at most the size of the data area. It clamps the byte count of Input and Output to between 0 and that room less 4. It reads NewTask's command up to the first byte below 32.

### 5.4 Provided: throwback messages and calls

The throwback messages are those of DDEUtils.

| Message | Number | Data |
|---|---|---|
| ThrowbackStart | &42580 | None |
| ProcessingFile | &42581 | +0 the file name |
| ErrorsIn | &42582 | +0 the file name |
| ErrorDetails | &42583 | +0 the line, +4 the severity, +8 the text |
| ThrowbackEnd | &42584 | None |
| InfoForFile | &42585 | +0 the file name |
| InfoDetails | &42586 | As ErrorDetails |

The offsets are into the data. In the PRM's terms, counting from the start of the message, they are +20, +24 and +28. The `throwback` program never sends InfoForFile or InfoDetails.

The calls are declared in `libriscos/riscos_throwback.h`. Each returns 0 or a `WE_` error number.

| Call | Description |
|---|---|
| `ro_throwback_register(task)` | Sets `DDEUtils$ThrowbackTask` to the task handle in hexadecimal |
| `ro_throwback_unregister(task)` | Clears the variable if it holds this task |
| `ro_throwback_task()` | The registered task, or 0 |
| `ro_throwback_start()` | Begins a session |
| `ro_throwback_send(reason, file, line, severity, text)` | Sends one item. A Linux path is converted to a RISC OS name. |
| `ro_throwback_send_riscos(...)` | As `ro_throwback_send()`, with the file name sent as given |
| `ro_throwback_end()` | Ends the session |

The reasons are `THROWBACK_PROCESSING` (0), `THROWBACK_ERROR` (1) and `THROWBACK_INFO` (2). The severities are `THROWBACK_WARNING` (0), `THROWBACK_ERR` (1) and `THROWBACK_SERIOUS` (2).

### 5.5 Provided: SWIs

These SWIs are entries in the SWI table in `libriscos/swix.c`, answered inside the calling process by the [SWI layer](../key/K05-swi-layer.md#56-swis-answered). They serve RISC OS programs such as StrongED.

| SWI | Number | Registers |
|---|---|---|
| DDEUtils_ThrowbackRegister | &42585 | R0 = task handle |
| DDEUtils_ThrowbackUnRegister | &42586 | R0 = task handle |
| DDEUtils_ThrowbackStart | &42587 | None |
| DDEUtils_ThrowbackSend | &42588 | R0 = reason, R2 = file name (RISC OS form), R3 = line, R4 = severity, R5 = text |
| DDEUtils_ThrowbackEnd | &42589 | None |
| TaskWindow_TaskInfo | &43380 | R0 = 0 on entry. R0 on exit is 1 in a task window, else 0. |

The SWI numbers &42585 and &42586 equal the message numbers of InfoForFile and InfoDetails. SWI numbers and message numbers are separate name spaces, so the two do not clash.

### 5.6 Used

| From | What is used |
|---|---|
| [wimpd](../key/K01-wimpd.md) | Delivery of messages, recorded broadcasts and their bounce, starting tasks, and the system variables shared between processes |
| [The Wimp client](../key/K03-libriscos-wimp.md) | `wimp_initialise()`, `wimp_poll_idle()`, `wimp_poll_word()`, `wimp_send_message()`, `wimp_create_window()`, `wimp_open_window()`, `wimp_get_window_state()`, `wimp_set_extent()`, `wimp_force_redraw()`, `wimp_redraw()`, `wimp_paint_text()`, `wimp_paint_rect()`, `wimp_font_find()`, `wimp_font_width()`, `wimp_text_width()`, `wimp_screen_size()`, `wimp_set_caret_position_at()`, `wimp_set_title()`, `wimp_process_key()`, `wimp_sync()`, `wimp_close_down()`, `wimp_current_task()`, `wimp_error_message()` |
| [The OS layer](../key/K04-libriscos-os.md) | `os_cli()`, `os_read_args()`, `os_read_var()`, `os_set_var()`, `os_start_task()`, `os_set_program_runner()`, `os_return_code()`, `ro_canonical_name()`, the line editor (`lineedit_new()`, `lineedit_read()`, `lineedit_terminal()`), and the command table |
| [The SWI layer](../key/K05-swi-layer.md) | The SWI table and `swix_fail()` |
| [Sound](../key/K16-sound.md) | `sound_beep()` for the terminal's bell |
| [Build and test](../key/K20-build-test.md) | The `host_prog` and `linux_prog` make macros, `tools/build-sdk.sh`, `tests/run-box.sh`, `tests/gate.sh` and `tests/suites.tab` |
| Linux | `forkpty()` (from `pty.h`, or `util.h` on macOS), termios, `TIOCSWINSZ` and SIGWINCH, process groups, the signals SIGHUP, SIGKILL, SIGSTOP and SIGCONT, `waitpid()`, `posix_spawnp()`, `pipe()`, `poll()`, `/proc/self/exe` and `pthread_atfork()` |

### 5.7 Clients

| Client | Use |
|---|---|
| [Task Manager](M01-desktop-tasks.md) | Ctrl-F12 and the menu entry for a new task window run `TaskWindow -name "Task window"` |
| [RISC OS's Edit and StrongED](M10-riscos-apps.md) | Claim NewTask and act as parents. StrongED registers for throwback and shows a throwback window. |
| [The ROSAPPS shell](../key/K14-rosapps.md) | Acts as a parent through `taskwindow_start()`, and receives throwback for an engine that asked for it |
| [Language runtimes](M08-languages.md) | Language `!Boot` files set `Alias$@RunType_<type>` to a `TaskWindow` command, so that a program file runs in a task window |
| [BBC BASIC](../key/K15-bbc-basic.md) | Changes its behaviour when `ROSLIN_TASKWINDOW` is set |
| [Development tools](M09-dev-tools.md) | `*CC` and the BoxTools commands send throwback. `!Code` receives it. |

The ROSAPPS shell passes throwback to its engine as text lines: `throwback start`, `throwback processing <file>`, `throwback file <file>`, `throwback error <line> <severity> <text>` and `throwback end`. File names are converted to Linux paths with `ro_host_path()`. Line feeds and carriage returns in an error's text are replaced by spaces. InfoForFile is passed on as `throwback file`, and InfoDetails as `throwback error` with severity -1. The shell ignores throwback messages that it sent itself.

## 6. Configuration and files

| Item | Meaning |
|---|---|
| `TaskWindow$RunImage` | The path of the task window program. If it is unset, `taskwindow` is found on `PATH`. |
| `TaskWindow$Dump` | For tests: it names a file that receives a session's whole text. !TaskWin's shell gives it to the engine as `TASKWIN_DUMP`; the engine writes it after each block and, while one runs, ten times a second at most: `--- blocks` and a line for each: its number, `ok`, `failed` or `running`, `rc=N`, `vdu=0` or `1`, and its line; `--- prompt` while a line is typed; then `--- text` and the text, which so grows at the file's end. |
| `TaskWin$Dir` | Set by !TaskWin's `!Boot`. Ctrl-F12 and `*TaskWindow` with no command open !TaskWin when it is set |
| `Choices.TaskWindow.History` | !TaskWin's lines given (M05-R36) |
| `ROSLIN_OUTKIND_SHELL` | Set by the session's shell to its process number: its own output is text, its programs' VDU codes are passed whole (M05-R39) |
| `TaskWindow$Waiting` | Internal. The waiting copy's task handle in eight hexadecimal digits and its process number. |
| `TaskWindow$Parent_<HEX8>` | Internal. The parent and txt handles in hexadecimal, given by the old-form copy. |
| `DDEUtils$ThrowbackTask` | The registered throwback editor's task handle in hexadecimal |
| `Sys$ReturnCode`, `Sys$RCLimit` | Set and checked when the shell runs a program |
| `PATH` | Used by the shell to find Linux programs. The default is `/bin:/usr/bin`. An empty entry means the current directory. |
| The child's environment | See [section 3.5](#35-the-pty-child) |

`out/<target>/taskwindow` is staged as `RL/apps/taskwindow` in box images by `tests/run-box.sh`. `out/<target>/throwback` is copied into the SDK as `usr/bin/throwback` by `tools/build-sdk.sh`. `tests/twterm.h` is a dependency of `lineedittest` and `outkindtest`.

## 7. Errors and limits

### 7.1 Errors

| Where | Condition | Result |
|---|---|---|
| `taskwindow` | `os_read_args()` fails | Prints `taskwindow: <error>` and exits with status 1 |
| `taskwindow` | `wimp_initialise()` fails | Prints `taskwindow: <error>` and exits with status 1 |
| `taskwindow` | No editor claims the task and `TaskWin$Dir` is not set | Prints `taskwindow: the Task window (!TaskWin) has not been seen` and exits with status 1 |
| `taskwindow` | `forkpty()` fails | Sends `taskwindow: cannot make a pseudo-terminal` as Output followed by Morio to the parent and exits with status 1 |
| Pty child | `execv()` fails | Prints `taskwindow: cannot run its command line (<reason>)` and exits with status 127 |
| `--shell` | A line is no command and not on `PATH` | Prints the command line's error, such as `File 'X' not found` |
| `--shell` | `fork()` fails | `Cannot start <name>` |
| `--shell` | A program cannot be executed | The forked child prints `<name>: <reason>` and exits with status 127 |
| `--shell` | A status above `Sys$RCLimit` (256 when unset) | `Return code limit exceeded`, from `os_return_code()` |
| `--shell` | Escape | Prints `Escape` and prompts again |
| `*Quit` | Run outside a task window's prompt | Error `*Quit ends a task window's command line: there is none here` |
| `taskwindow_tell()` | Another action | `WE_BAD_REQUEST` |
| `taskwindow_start()` | `os_start_task()` fails | `WE_BAD_REQUEST` |
| Throwback calls | No task registered, or the temporary `wimp_initialise()` fails | `WE_NO_TASK` |
| `ro_throwback_send()` | A reason other than 0, 1 or 2 | `WE_BAD_REQUEST` |
| DDEUtils SWIs | `WE_NO_TASK` | Error &20D02 `Throwback not available` |
| DDEUtils SWIs | Any other `WE_` error | Error &20D03 with the error's text |
| TaskWindow_TaskInfo | R0 not 0 | Error &1E6 `TaskWindow_TaskInfo <n> is not on ROSLIN` |
| `throwback` | No arguments | Prints `Syntax: throwback COMMAND [ARGS...]` and exits with status 2 |
| `throwback` | A pipe cannot be made | Exits with status 127 |
| `throwback` | The command cannot be started | Prints `throwback: <command>: <reason>` and exits with status 127 |
| `throwback` | No desktop | Sends nothing. The command's status is returned. |

### 7.2 Limits

| Limit | Value |
|---|---|
| Text per Input or Output message | 232 bytes (`TASKWINDOW_CHUNK`) |
| Wait for a parent | 400 polls × 50 ms = 20 s |
| Null event interval | 250 ms, or 20 ms while typed bytes wait |
| Wait after SIGHUP before SIGKILL | 20 × 25 ms = 0.5 s |
| Pty read | 4096 bytes per read, at most 100 reads in the final drain |
| Shell line buffer | 4096 bytes |
| `os_read_args()` string space | 4096 bytes |
| System variable read buffer | 1024 bytes |
| Own path | 4096 bytes |
| Terminal, at start | 80 columns × 25 rows |
| Lines kept by the terminal | 2000 |
| Escape sequence parameter | At most 9999. A parameter string is cut at 32 characters. |
| Own window fit | 20 to 400 columns, 2 to 200 rows |
| Character width | Measured from Corpus.Medium 12 point. The default is 18 OS units. |
| Line height | 36 OS units |
| Margins | 8 OS units |
| Throwback variable buffer | 32 bytes |
| Throwback file name | 256 bytes |
| Throwback message data | 236 bytes. Text is cut to fit. |
| `throwback` line kept | 8192 characters |
| `throwback` line number | At most 999999999 |
| `throwback` relay buffer | 4096 bytes |
| `throwback` polls before closing down | 5 × 10 ms |
| Task windows waiting for a parent at once | 1 |

### 7.3 Concurrency

Each task window is two processes. The Wimp task runs a single-threaded event loop. The pty child runs the command, and its own children run in the foreground of the pty.

The NewTask handover uses a single desktop-wide `TaskWindow$Waiting` variable. Only one task window can wait for a parent at a time, and nothing else guards two `*TaskWindow` commands started together.

The throwback library keeps its state (whether it made its own task, the last file and its kind) in one static structure per process. It supports one session at a time and is not safe to use from several threads. The `throwback` program does all its Wimp work after the command has exited.

### 7.4 Security

A task window runs commands with the user's own privileges. Input is accepted only from the named parent. Morite, Suspend and Resume are accepted from any task when the window is its own. The handover variables and `DDEUtils$ThrowbackTask` are not authenticated: any task can write them, and so redirect a task window's output or a compiler's errors. The `throwback` program broadcasts error text to every task. `TaskWindow$Dump` writes the window's text to any path it names.

## 8. Verification

The suites below are defined in `tests/suites.tab` and run by `tests/gate.sh`, as [build and test](../key/K20-build-test.md) describes.

| Suite | Code | What it checks |
|---|---|---|
| `taskwindow` | `tests/rosappstest_tw.inc`, part `taskwindow` | Completion's answers (M05-R46). With no editor, a command becomes a session's first block, drawn, and stays; `-quit` closes it. A `*` prompt with no command. Typed text reaches the child. An unknown command reports `not found`. `*Quit` keeps the window. The close icon and Message_Quit end it. `Sys$ReturnCode` and `Sys$RCLimit`. The test as parent: Ego, Output, Input, Morite and Morio, and no own window. 200000 bytes of Input to a child that is not reading are all delivered. BASIC's `INPUT` with the test as parent. |
| `taskwindow-edit` | Parts `edittw` and `strongedtw` | RISC OS's Edit and StrongED claim NewTask. The prompt is drawn in the editor, and typed text reaches the child. Edit's Suspend, Resume and Kill. `*Quit`. A second task window is claimed again. |
| `lineedittest` | `tests/lineedittest.cpp` | The line editor against `tests/twterm.h`'s `Term`. The output of `term_key()` for each key. `lineedit_read()` on a real pty. |
| `ports-python` and `ports-tcl` | `tests/rosappstest.cpp`, parts `python` and `tcl` | Python 3 and Tcl in task windows: a command's answer, an interactive line, and each application's `!Run` |
| `cli-tools` | `tests/rosappstest_tools.inc` | `throwback` passes output through, throws an error back at the right line, names the compiled file in ProcessingFile, and handles a final line without a newline. `*CC` on a broken file sends ErrorsIn and the error's line to a registered task. |
| `ports-stronged` | `tests/rosappstest.cpp`, `stronged_throwback()` | StrongED registers. A session opens StrongED's throwback window, and a click opens the file at the line. |
| `ports-strongedlang` | `tests/rosappstest_strongedlang.inc` | Compile errors from F10 and from `cc -throwback` appear in StrongED's throwback window under the RISC OS file name |
| `rosapps-code` | `tests/rosappstest_code.inc` | `cc -throwback` and compiles under `make` reach `!Code` |
| `taskmgrtest` | `tests/taskmgrtest.cpp` | Ctrl-F12 and the menu entry start !TaskWin, its window and a `*` prompt |
| `rosapps-taskwin` | `tests/rosappstest_taskwin.inc` | !TaskWin's sessions: blocks, history, screens, BASIC, the Obey editor; on the Mac too |

## 9. Known limitations

- `-wimpslot`, `-display`, `-ctrl` and `-nice` are parsed and have no effect.
- Only one task window can wait for a parent at a time.
- `tests/twterm.h`'s terminal obeys a small VT100 subset and treats each byte as one Latin-1 character; it is the tests' alone.
- With an editor as parent the child gets `TERM=dumb`, and its pty keeps the size of 80 × 25.
- The old-form copy relies on `kill(pid, 0)` to see whether the waiting copy is alive. A reused process number could misdirect the handover.
- The `throwback` program broadcasts instead of sending to `DDEUtils$ThrowbackTask`. It sends Linux paths, not RISC OS names. It never sends InfoForFile or InfoDetails, it drops `note:` lines, and its choice of the compiled file is a heuristic.
- The throwback library supports one session per process and is not reentrant.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), and its [component table](../01-high-level-design.md#16-the-components)
- [The glossary](../glossary.md)
- [wimpd, the window server](../key/K01-wimpd.md): message delivery, task start and system variables
- [The Wimp protocol](../key/K02-wimp-protocol.md): message layout and [recorded messages](../key/K02-wimp-protocol.md#86-recorded-messages-and-slow-tasks)
- [The Wimp client](../key/K03-libriscos-wimp.md): polling and poll words
- [The OS layer](../key/K04-libriscos-os.md): the command line, arguments, variables and the line editor
- [The SWI layer](../key/K05-swi-layer.md): the SWI table
- [RISC_OSLib and RISC OS's own C programs](../key/K09-risc-oslib.md): how Edit and StrongED run
- [ROSAPPS](../key/K14-rosapps.md): the shell as a task window parent and throwback receiver
- [BBC BASIC](../key/K15-bbc-basic.md)
- [Sound](../key/K16-sound.md): the bell
- [Build, packaging and test](../key/K20-build-test.md)
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md)
- [Language runtimes](M08-languages.md)
- [Development tools](M09-dev-tools.md)
- [RISC OS's applications](M10-riscos-apps.md)
