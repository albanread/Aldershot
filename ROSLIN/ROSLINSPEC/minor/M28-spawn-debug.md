# M28 Starting programs and the debug channel

`ros_spawn` is libriscos's one way for an application to start another program. The program runs in a session and process group of its own, it is always waited for, and its end can be watched from a poll loop. The debug channel is a Unix socket on which every ROSLIN program that a starter launches reports its start, its Wimp task, its errors, its faults and its end, and on which one named program can be held before its `main` until a debugger has attached. !Code uses both to run and debug the programs its user builds.

## 1. Purpose

This document specifies `ros_spawn` and the debug channel: what a starter asks for, what the child gets, what lines the channel carries and when they are sent.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `libriscos/riscos_spawn.h` | 85 | The interface of `ros_spawn` |
| `libriscos/spawn.cpp` | 225 | `ros_spawn`, `ros_spawn_status`, `ros_spawn_wait`, `ros_spawn_end`, `ros_spawn_close` |
| `libriscos/riscos_debug.h` | 53 | The interface of the debug channel |
| `libriscos/rosdebug.cpp` | 225 | The program's side, made at start-up by a constructor, and the starter's `ros_debug_listen` |
| `apps/code/engine/src/spawn.rs` | 215 | !Code's engine: how it starts a program and listens on the channel |
| `tests/spawntest.cpp` | 416 | The suite |

The following terms are used throughout.

- The **starter** is the program that calls `ros_spawn`.
- The **program** is what it starts.
- A **run** is the program and every process it starts in turn.

## 2. Context

```mermaid
flowchart LR
    S["Starter, for example !Code's engine"]
    P["The program"]
    H["A host application: !GraphTask, !GamePane"]
    C["Its children"]
    D["A debugger"]
    S -- "ros_spawn: own session, pipes" --> P
    S -- "ros_debug_listen: socket" --- Ch["Debug channel"]
    P -- "hello, task, error, log, signal, bye" --> Ch
    H -- "the same, on its own connection" --> Ch
    C -- "the same" --> Ch
    Ch -- "go" --> P
    D -- "attaches by the pid of waiting" --> P
```

libriscos is linked into every ROSLIN program, so every program in a run takes part in the channel without any code of its own. The variable that names the channel is inherited, so the channel hears from the program, from an application that hosts it, and from what either starts.

## 3. Behaviour

### 3.1 Starting a program

`ros_spawn(s, r, err, n)` takes a `struct ros_spawn` and fills a `struct ros_spawned`.

1. A program named without a `/` is looked for in `$PATH`.
2. The child's environment is the starter's, with the pairs `s->env` gives added or put in place. When `s->debug_sock` is given, `ROSLIN_DEBUG_SOCK` names it. When `s->debug_wait` is given too, `ROSLIN_DEBUG_WAIT` names the program that is to wait. A `ROSLIN_DEBUG_WAIT` inherited from the starter is dropped, so only the program named waits, once.
3. Each of the child's descriptors 0, 1 and 2 is the starter's own (`ROS_SPAWN_INHERIT`), `/dev/null` (`ROS_SPAWN_NULL`), a new pipe (`ROS_SPAWN_PIPE`), or a descriptor of the starter's numbered 3 or more.
4. Everything the child needs is made before `fork`. Between `fork` and `exec` the child calls only `setsid`, `dup2`, `chdir`, the resetting of signals to their defaults, `execve` and `_exit`, which are safe in a copy of a program with threads.
5. The child calls `setsid()`, so its process number is also its process group's and its session's.
6. The child resets SIGPIPE, SIGINT, SIGQUIT, SIGTERM and SIGCHLD to their defaults.
7. A failed `exec` is reported to the starter through a pipe that `exec` would close (`O_CLOEXEC`). `ros_spawn` then returns -1 with the reason in `err` at once.
8. A thread of libriscos's waits for the child with `waitpid` on its process number and writes its status to the pipe whose reading end is `r->ended`. The child never stays a zombie, whether or not the starter asks how it ended.

`r->ended` becomes readable when the program has ended, so a Wimp poll loop or a shell's loop can watch it with its other descriptors. `ros_spawn_status` says whether the program has ended without waiting, and gives `waitpid`'s status. The status is -1 if another part of the starter took it with `waitpid(-1)`. `ros_spawn_wait` waits up to a given number of milliseconds. `ros_spawn_end` sends SIGTERM to the program's whole process group, then SIGKILL if it has not ended after the grace time given. `ros_spawn_close` closes the starter's descriptors. The program goes on, and is still waited for.

### 3.2 The channel's starter side

`ros_debug_listen(path, err, n)` makes a Unix stream socket at `path`, replacing any that is there, sets its mode to 0600 and listens. The folder that holds it is made with mode 0700 when it is made there. The starter accepts a connection for each process of the run. A connection's end is that process's end.

### 3.3 The channel's program side

As a program linked with libriscos starts, a constructor reads `ROSLIN_DEBUG_SOCK`. If it is set, the program connects and sends `hello PID PPID EXE`. The socket is marked close-on-exec, so a program it starts connects for itself.

The lines are text, one to a line, with words split by spaces and the last field the rest of the line:

| Direction | Line | When |
|---|---|---|
| program to starter | `hello PID PPID EXE` | As it starts |
| | `task HANDLE NAME` | When `wimp_initialise` makes it a Wimp task |
| | `error TEXT` | When it reports an error with `Wimp_ReportError` |
| | `log TEXT` | When it calls `ros_debug_log` |
| | `waiting PID` | When it waits before its `main` |
| | `signal N [TEXT]` | When it faults with signal N and ends |
| | `bye` | When it ends by `exit` |
| starter to program | `go` | After `waiting`: its `main` runs |

A line is sent whole or not at all. A starter that has gone is no fault of the program's: a failed send is ignored, without SIGPIPE.

### 3.4 Waiting for a debugger

If the program's path is the one `ROSLIN_DEBUG_WAIT` names, the constructor sends `waiting PID` and blocks until the channel says `go`, the channel closes, or a minute has passed. A debugger such as lldb-dap attaches by that process number in the meantime, and the starter then sends `go`. An application that hosts the program does not wait, because the variable names only the program.

### 3.5 Faults

The constructor installs a handler for SIGSEGV, SIGBUS, SIGILL, SIGFPE and SIGABRT where the program has no handler of its own. The handler sends `signal N` with `write` alone, restores the default action and raises the signal again, so the program still ends of it. When the program becomes a Wimp task, `wimp_initialise` calls `ros_debug_faults_to_faultid()`, which hands the faults to the fault identifier's handler ([shared libraries](M16-shared-libraries.md#36-the-fault-identifier)). That handler's line adds the program counter and the build ID.

## 4. Requirements

- **M28-R01** A program started by `ros_spawn` shall run in a session and process group of its own ([HLD-R04](../01-high-level-design.md#31-processes-and-sharing)).
- **M28-R02** Every program started by `ros_spawn` shall be waited for by libriscos, so that none stays a zombie.
- **M28-R03** Between `fork` and `exec`, the child shall call only functions that are safe in a copy of a program with threads.
- **M28-R04** A failed `exec` shall make `ros_spawn` return -1 with the reason, before it returns.
- **M28-R05** `ros_spawn_end` shall end the program's whole process group.
- **M28-R06** A program linked with libriscos shall do nothing on the channel unless `ROSLIN_DEBUG_SOCK` is set.
- **M28-R07** Only the program that `ROSLIN_DEBUG_WAIT` names shall wait, and it shall wait at most a minute.
- **M28-R08** A failure to write to the channel shall not end or slow the program.
- **M28-R09** The channel's socket shall be readable and writable only by its user.

## 5. Interfaces

### 5.1 Provided

`ros_spawn`, `ros_spawn_status`, `ros_spawn_wait`, `ros_spawn_end` and `ros_spawn_close` (`riscos_spawn.h`). `ros_debug_connected`, `ros_debug_log`, `ros_debug_event`, `ros_debug_task`, `ros_debug_faults_to_faultid` and `ros_debug_listen` (`riscos_debug.h`). The lines of section 3.3. All are exported by `libroslin.so.0` ([shared libraries](M16-shared-libraries.md)).

### 5.2 Used

| Component | What is used |
|---|---|
| [The Wimp client](../key/K03-libriscos-wimp.md) | `wimp_initialise` and `wimp_report_error` call `ros_debug_task` and `ros_debug_event` |
| [Shared libraries](M16-shared-libraries.md) | The fault identifier |
| [Development tools](M09-dev-tools.md) | !Code's engine is the main starter, and runs lldb-dap |

## 6. Configuration and files

| Name | Use |
|---|---|
| `ROSLIN_DEBUG_SOCK` | The channel's socket |
| `ROSLIN_DEBUG_WAIT` | The path of the program that waits for `go` |
| !Code's debug folder, with `chan.sock` | Where !Code's engine listens; the user's alone |

## 7. Errors and limits

`ros_spawn` fails, with the reason, when the program cannot be found or run, or when a pipe or `fork` cannot be made. A program waiting for `go` goes on after a minute without it. A pipe's other end is the starter's to read; a program whose output pipe is not read blocks as any writer to a full pipe does.

## 8. Verification

The `spawntest` suite covers the channel's lines from a plain program and from a Wimp task, the pipes, the environment and the status, the absence of zombies, faults, waiting for `go`, a program's own children on its channel, and the ending of a process group.

## 9. Known limitations

- Of the applications, !Code's engine and !Draft, for its own engine, start programs with `ros_spawn`. The others start programs their own way.
- `ros_spawn_status` cannot give a status that another part of the starter took with `waitpid(-1)`.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The glossary](../glossary.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [Development tools](M09-dev-tools.md)
- [Shared libraries](M16-shared-libraries.md)
