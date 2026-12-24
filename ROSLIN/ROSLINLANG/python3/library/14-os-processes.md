# Processes and file descriptors

This chapter continues [the os module](13-os-module.md). It describes the functions of `os` for processes, process groups and sessions, the functions that work on file descriptors, and the module's constants.

## Processes

#### os.system

```python
os.system(command)
```

Runs a command line through the Linux shell `/bin/sh`, waits for it, and returns its wait status. It runs Linux programs, not RISC OS `*` commands. `subprocess.run()` is usually better.

On an installed machine `/bin/sh` is a small shell, busybox, which has `ls`, `cat`, `grep` and many other commands built in. They are not separate programs. Where there is no `/bin/sh`, Python runs the SDK's `bash`, which has no such commands built in.

```python
import os
status = os.system("exit 3")
print(os.waitstatus_to_exitcode(status))    # 3
```

#### os.kill

```python
os.kill(pid, signal, /)
```

Sends a signal to a process. Signal 0 only tests that the process exists.

Errors: `ProcessLookupError`, `PermissionError`.

#### os.waitstatus_to_exitcode

```python
os.waitstatus_to_exitcode(status)
```

Converts a wait status, as from `os.system()` or `os.waitpid()`, to an exit code. For a process ended by a signal, it returns the negative signal number.

#### os.fork

```python
os.fork()
```

Creates a copy of the process. It returns 0 in the child and the child's process number in the parent. A program that uses threads should use `subprocess` or `multiprocessing` instead.

#### os.execv

```python
os.execv(path, args, /)
```

Replaces the current program with another. `args` is its argument list, starting with its own name. `os.execvp()` searches `PATH`, and `os.execve()` takes an environment.

#### os.waitpid

```python
os.waitpid(pid, options, /)
```

Waits for a child process, and returns `(pid, status)`.

#### os.times

```python
os.times()
```

Returns the processor times used, as a named tuple of `user`, `system`, `children_user`, `children_system` and `elapsed`, in seconds.

#### os.abort

```python
os.abort()
```

Ends the process immediately with the signal `SIGABRT`, without running clean-up code. In a task window the exit status is 134.

#### os.execl

```python
os.execl(path, arg0, arg1, ...)
```

Replaces the process with the program `path`, given its arguments one by one. The `exec` functions never return. `execle()` takes an environment as its last argument, and `execlp()` and `execlpe()` look the program up on `PATH`.

```python
import os, sys
os.execl(sys.executable, "python3", "-c", "print(6 * 7)")    # 42
```

#### os.execle

```python
os.execle(path, arg0, arg1, ..., env)
```

Works as `os.execl()`, with the environment `env` for the new program.

#### os.execlp

```python
os.execlp(file, arg0, arg1, ...)
```

Works as `os.execl()`, looking `file` up on `PATH`.

#### os.execlpe

```python
os.execlpe(file, arg0, arg1, ..., env)
```

Works as `os.execlp()`, with the environment `env`.

#### os.execve

```python
os.execve(path, args, env)
```

Works as `os.execv()`, with the environment `env` for the new program.

#### os.execvp

```python
os.execvp(file, args)
```

Works as `os.execv()`, looking `file` up on `PATH`.

```python
import os
os.execvp("python3", ["python3", "-V"])
```

#### os.execvpe

```python
os.execvpe(file, args, env)
```

Works as `os.execvp()`, with the environment `env`.

#### os.spawnv

```python
os.spawnv(mode, path, args)
```

Runs a program in a new process. With `os.P_WAIT` it waits and returns the exit status, and with `os.P_NOWAIT` it returns the process number. `spawnve`, `spawnvp`, `spawnvpe`, `spawnl`, `spawnle`, `spawnlp` and `spawnlpe` vary as the `exec` functions do. `subprocess` is usually better.

```python
import os, sys
print(os.spawnv(os.P_WAIT, sys.executable, [sys.executable, "-c", "pass"]))    # 0
```

#### os.posix_spawn

```python
os.posix_spawn(path, argv, env, *, file_actions=(), setpgroup=None, resetids=False, setsid=False, setsigmask=(), setsigdef=(), scheduler=None)
```

Starts a program in a new process and returns its process number, without copying this process first. `os.posix_spawnp()` looks the program up on `PATH`.

```python
import os
pid = os.posix_spawn("/bin/echo", ["echo", "hi"], os.environ)
os.waitpid(pid, 0)
```

#### os.posix_spawnp

```python
os.posix_spawnp(path, argv, env, **kwargs)
```

Works as `os.posix_spawn()`, looking the program up on `PATH`.

#### os.popen

```python
os.popen(cmd, mode='r', buffering=-1)
```

Runs a Linux shell command and returns a file object connected to its standard output, or to its standard input with mode `"w"`. It is built on `subprocess.Popen`.

```python
import os
with os.popen("echo $((6 * 7))") as p:
    print(p.read().strip())    # 42
```

#### os.wait

```python
os.wait()
```

Waits for any child process to end, and returns its process number and wait status.

#### os.waitid

```python
os.waitid(idtype, id, options, /)
```

Waits for a child, chosen by `os.P_PID`, `os.P_PGID`, `os.P_ALL` or `os.P_PIDFD`, and returns a result with `si_pid`, `si_status` and `si_code`, or `None` with `os.WNOHANG`.

#### os.wait3

```python
os.wait3(options)
```

Works as `os.waitpid(-1, options)`, and also returns the child's resource use.

#### os.wait4

```python
os.wait4(pid, options)
```

Works as `os.waitpid()`, and also returns the child's resource use.

#### os.WIFEXITED

```python
os.WIFEXITED(status)
```

Returns `True` if a wait status shows that the process ended by itself. `os.WEXITSTATUS()` then returns its exit status.

```python
import os
pid = os.fork()
if pid == 0:
    os._exit(3)
_, st = os.waitpid(pid, 0)
print(os.WIFEXITED(st), os.WEXITSTATUS(st))    # True 3
```

#### os.WEXITSTATUS

```python
os.WEXITSTATUS(status)
```

Returns the exit status from a wait status.

#### os.WIFSIGNALED

```python
os.WIFSIGNALED(status)
```

Returns `True` if a wait status shows that a signal ended the process. `os.WTERMSIG()` returns the signal's number, and `os.WCOREDUMP()` reports whether a core file was written.

#### os.WTERMSIG

```python
os.WTERMSIG(status)
```

Returns the number of the signal that ended the process.

#### os.WCOREDUMP

```python
os.WCOREDUMP(status, /)
```

Returns `True` if the process left a core file when it ended.

#### os.WIFSTOPPED

```python
os.WIFSTOPPED(status)
```

Returns `True` if a wait status shows that the process is stopped. `os.WSTOPSIG()` returns the signal that stopped it.

#### os.WSTOPSIG

```python
os.WSTOPSIG(status)
```

Returns the number of the signal that stopped the process.

#### os.WIFCONTINUED

```python
os.WIFCONTINUED(status)
```

Returns `True` if a wait status shows that a stopped process continued after `SIGCONT`.

#### os.killpg

```python
os.killpg(pgid, signal, /)
```

Sends a signal to every process in a process group.

#### os.getpgid

```python
os.getpgid(pid)
```

Returns the process group of a process.

```python
import os
print(os.getpgid(0))
```

#### os.getpgrp

```python
os.getpgrp()
```

Returns the process group of this process.

#### os.setpgid

```python
os.setpgid(pid, pgrp, /)
```

Moves a process into a process group.

#### os.setpgrp

```python
os.setpgrp()
```

Makes this process the leader of a new process group.

#### os.getsid

```python
os.getsid(pid, /)
```

Returns the session of a process.

#### os.setsid

```python
os.setsid()
```

Makes this process the leader of a new session, with no controlling terminal.

#### os.tcgetpgrp

```python
os.tcgetpgrp(fd, /)
```

Returns the foreground process group of the terminal on `fd`. `os.tcsetpgrp()` sets it.

#### os.tcsetpgrp

```python
os.tcsetpgrp(fd, pgid, /)
```

Sets the foreground process group of a terminal.

#### os.times_result

```python
os.times_result
```

The type of the result of `os.times()`.

#### os.uname_result

```python
os.uname_result
```

The type of the result of `os.uname()`.

#### os.terminal_size

```python
os.terminal_size
```

The type of the result of `os.get_terminal_size()`, with the fields `columns` and `lines`.

#### os.waitid_result

```python
os.waitid_result
```

The type of the result of `os.waitid()`.

## File descriptors

The functions below work on Linux file descriptors, small integers, rather than file objects.

#### os.open

```python
os.open(path, flags, mode=0o777, *, dir_fd=None)
```

Opens a file and returns a descriptor. `flags` combine `os.O_RDONLY`, `os.O_WRONLY`, `os.O_RDWR`, `os.O_CREAT`, `os.O_EXCL`, `os.O_TRUNC`, `os.O_APPEND` and others with `|`.

#### os.read

```python
os.read(fd, n, /)
```

Reads up to `n` bytes from a descriptor. It returns as soon as some bytes are available, so under GraphTask `os.read(0, 64)` returns the keys typed so far.

#### os.write

```python
os.write(fd, data, /)
```

Writes bytes to a descriptor, and returns the number written.

#### os.close

```python
os.close(fd)
```

Closes a descriptor.

#### os.pipe

```python
os.pipe()
```

Creates a pipe, and returns its two descriptors `(read_end, write_end)`.

#### os.dup

```python
os.dup(fd, /)
```

Returns a new descriptor for the same open file. `os.dup2(fd, fd2)` makes `fd2` a copy of `fd`.

#### os.isatty

```python
os.isatty(fd, /)
```

Returns `True` if the descriptor is a terminal.

#### os.set_blocking

```python
os.set_blocking(fd, blocking, /)
```

Sets whether reads and writes on the descriptor wait. `os.get_blocking(fd)` returns the setting.

#### os.fspath

```python
os.fspath(path)
```

Returns the string or bytes form of a path object, such as a `pathlib.Path`.

#### os.fdopen

```python
os.fdopen(fd, *args, **kwargs)
```

Returns a file object for an open descriptor. It takes the arguments of `open()` after the descriptor.

```python
import os
r, w = os.pipe()
with os.fdopen(w, "w") as f:
    f.write("hi")
print(os.read(r, 2))    # b'hi'
```

#### os.fstat

```python
os.fstat(fd)
```

Works as `os.stat()`, for an open descriptor.

```python
import os, sys
print(os.fstat(sys.stdin.fileno()).st_mode)
```

#### os.fstatvfs

```python
os.fstatvfs(fd, /)
```

Works as `os.statvfs()`, for an open descriptor.

#### os.fsync

```python
os.fsync(fd)
```

Writes every buffered change of a file to the disc before it returns. For a file object, call its `flush()` first, then `os.fsync(f.fileno())`.

```python
import os
with open("/home/save.json", "w") as f:
    f.write("{}")
    f.flush()
    os.fsync(f.fileno())
```

#### os.fdatasync

```python
os.fdatasync(fd)
```

Works as `os.fsync()`, but need not write the file's times.

#### os.ftruncate

```python
os.ftruncate(fd, length, /)
```

Works as `os.truncate()`, for an open descriptor.

#### os.lseek

```python
os.lseek(fd, position, whence, /)
```

Moves the position of a descriptor, from the start (`os.SEEK_SET`), the current position (`os.SEEK_CUR`) or the end (`os.SEEK_END`), and returns the new position.

```python
import os
fd = os.open("/home/data,ffd", os.O_RDONLY)
print(os.lseek(fd, 0, os.SEEK_END))    # the size
os.close(fd)
```

#### os.pread

```python
os.pread(fd, n, offset, /)
```

Reads up to `n` bytes from the given offset, without moving the descriptor's position.

#### os.pwrite

```python
os.pwrite(fd, str, offset, /)
```

Writes bytes at the given offset, without moving the descriptor's position.

#### os.readv

```python
os.readv(fd, buffers, /)
```

Reads into several writable buffers in turn, and returns the number of bytes read.

#### os.writev

```python
os.writev(fd, buffers, /)
```

Writes several buffers in turn, and returns the number of bytes written.

#### os.preadv

```python
os.preadv(fd, buffers, offset, flags=0, /)
```

Works as `os.readv()`, from the given offset.

#### os.pwritev

```python
os.pwritev(fd, buffers, offset, flags=0, /)
```

Works as `os.writev()`, at the given offset.

#### os.readinto

```python
os.readinto(fd, buffer, /)
```

Reads into a writable buffer, such as a `bytearray`, and returns the number of bytes read.

```python
import os
r, w = os.pipe()
os.write(w, b"abc")
buf = bytearray(8)
print(os.readinto(r, buf), buf[:3])    # 3 bytearray(b'abc')
```

#### os.sendfile

```python
os.sendfile(out_fd, in_fd, offset, count)
```

Copies `count` bytes from one descriptor to another inside the system, without passing them through Python, and returns the number copied.

#### os.dup2

```python
os.dup2(fd, fd2, inheritable=True)
```

Makes `fd2` a copy of `fd`, closing `fd2` first if it was open, and returns `fd2`.

```python
import os, sys
log = os.open("/home/log.txt", os.O_WRONLY | os.O_CREAT | os.O_APPEND)
os.dup2(log, sys.stderr.fileno())
```

#### os.closerange

```python
os.closerange(fd_low, fd_high, /)
```

Closes every descriptor from `fd_low` up to, but not including, `fd_high`, ignoring errors.

#### os.get_inheritable

```python
os.get_inheritable(fd, /)
```

Returns whether a descriptor is passed on to programs that this process runs. Descriptors that Python opens are not, by default.

#### os.set_inheritable

```python
os.set_inheritable(fd, inheritable, /)
```

Sets whether a descriptor is passed on to programs that this process runs.

#### os.get_blocking

```python
os.get_blocking(fd, /)
```

Returns `False` if the descriptor is in non-blocking mode.

#### os.device_encoding

```python
os.device_encoding(fd)
```

Returns the encoding of a terminal on `fd`, or `None` if it is not a terminal.

#### os.ttyname

```python
os.ttyname(fd, /)
```

Returns the device name of the terminal on `fd`, such as `/dev/pts/3`.

```python
import os
print(os.ttyname(0))    # in a task window
```

#### os.ctermid

```python
os.ctermid()
```

Returns the name of the process's controlling terminal.

#### os.openpty

```python
os.openpty()
```

Creates a pseudo-terminal and returns its two descriptors, the controlling end and the terminal end.

#### os.forkpty

```python
os.forkpty()
```

Forks a child whose controlling terminal is a new pseudo-terminal. It returns `(0, fd)` in the child and `(pid, fd)` in the parent.

#### os.login_tty

```python
os.login_tty(fd, /)
```

Makes the terminal on `fd` the controlling terminal and the standard streams of this process, after starting a new session.

#### os.posix_openpt

```python
os.posix_openpt(oflag, /)
```

Opens the controlling end of a new pseudo-terminal. `os.grantpt()`, `os.unlockpt()` and `os.ptsname()` then prepare and name the terminal end.

#### os.grantpt

```python
os.grantpt(fd, /)
```

Grants access to the terminal end of a pseudo-terminal.

#### os.unlockpt

```python
os.unlockpt(fd, /)
```

Unlocks the terminal end of a pseudo-terminal.

#### os.ptsname

```python
os.ptsname(fd, /)
```

Returns the device name of the terminal end of a pseudo-terminal.

#### os.lockf

```python
os.lockf(fd, cmd, len, /)
```

Locks or unlocks part of an open file, with `os.F_LOCK`, `os.F_TLOCK`, `os.F_ULOCK` or `os.F_TEST`.

#### os.fchmod

```python
os.fchmod(fd, mode)
```

Works as `os.chmod()`, for an open descriptor.

#### os.fchown

```python
os.fchown(fd, uid, gid)
```

Works as `os.chown()`, for an open descriptor.

## Constants

| Name | Value on ROSLIN | Meaning |
|---|---|---|
| `os.name` | `'posix'` | The family of the system |
| `os.sep` | `'/'` | The separator of path components |
| `os.altsep` | `None` | No other separator |
| `os.extsep` | `'.'` | The separator of a file name's extension |
| `os.pathsep` | `':'` | The separator of paths in `PATH` |
| `os.linesep` | `'\n'` | The line end of the system |
| `os.devnull` | `'/dev/null'` | The file that discards what is written to it |
| `os.curdir`, `os.pardir` | `'.'`, `'..'` | The current and parent directories |

#### os.name

```python
os.name
```

`'posix'`: the family of the system.

```python
import os
print(repr(os.name))
```

#### os.sep

```python
os.sep
```

`'/'`: the separator of path components.

```python
import os
print(repr(os.sep))
```

#### os.altsep

```python
os.altsep
```

`None`, because Linux has no other separator.

```python
import os
print(repr(os.altsep))
```

#### os.extsep

```python
os.extsep
```

`'.'`: the separator of a file name's extension.

```python
import os
print(repr(os.extsep))
```

#### os.pathsep

```python
os.pathsep
```

`':'`: the separator of the directories in `PATH`.

```python
import os
print(repr(os.pathsep))
```

#### os.defpath

```python
os.defpath
```

The search path used when there is no `PATH`, which is `'/bin:/usr/bin'`.

```python
import os
print(repr(os.defpath))
```

#### os.linesep

```python
os.linesep
```

`'\n'`: the line end of the system. Text files need no other, because Python writes `\n` unchanged on Linux.

```python
import os
print(repr(os.linesep))
```

#### os.devnull

```python
os.devnull
```

`'/dev/null'`: the file that discards what is written to it.

```python
import os
print(repr(os.devnull))
```

#### os.curdir

```python
os.curdir
```

`'.'`: the name of the current directory.

```python
import os
print(repr(os.curdir))
```

#### os.pardir

```python
os.pardir
```

`'..'`: the name of the parent directory.

```python
import os
print(repr(os.pardir))
```

#### os.O_RDONLY

```python
os.O_RDONLY
os.O_WRONLY
os.O_RDWR
os.O_APPEND
os.O_CREAT
os.O_EXCL
os.O_TRUNC
os.O_NONBLOCK
os.O_CLOEXEC
os.O_DIRECTORY
os.O_NOFOLLOW
```

The flags for `os.open()`, combined with `|`. One of the first three selects the access. The others request appending, creating, failing if the file exists, emptying it, non-blocking access, closing on `exec`, refusing anything but a directory, and refusing a symbolic link.

```python
import os
fd = os.open("/home/new.txt", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
os.close(fd)
```

#### os.F_OK

```python
os.F_OK
os.R_OK
os.W_OK
os.X_OK
```

The modes for `os.access()`: whether the file exists, and whether it can be read, written or run.

```python
import os
print(os.access("/home", os.W_OK))
```

#### os.SEEK_SET

```python
os.SEEK_SET
os.SEEK_CUR
os.SEEK_END
```

The values 0, 1 and 2 for the `whence` argument of `os.lseek()`.

```python
import os
print(os.SEEK_SET, os.SEEK_CUR, os.SEEK_END)    # 0 1 2
```

#### os.EX_OK

```python
os.EX_OK
os.EX_USAGE
os.EX_DATAERR
os.EX_NOINPUT
os.EX_SOFTWARE
os.EX_OSERR
os.EX_IOERR
os.EX_TEMPFAIL
os.EX_NOPERM
os.EX_CONFIG
```

Exit statuses with agreed meanings, for `sys.exit()`: 0 success, 64 a wrong command line, 65 bad data, 66 an input file missing, 70 an internal error, 71 a system error, 74 an input or output error, 75 a failure worth trying again, 77 no permission and 78 a configuration error. The others are `EX_NOUSER`, `EX_NOHOST`, `EX_UNAVAILABLE`, `EX_OSFILE`, `EX_CANTCREAT` and `EX_PROTOCOL`.

```python
import os, sys
if len(sys.argv) < 2:
    sys.exit(os.EX_USAGE)
```

#### os.P_WAIT

```python
os.P_WAIT
os.P_NOWAIT
```

The modes for the `spawn` functions: wait for the program and return its exit status, or return its process number immediately.

#### os.WNOHANG

```python
os.WNOHANG
os.WUNTRACED
os.WCONTINUED
```

The options for `os.waitpid()` and its relatives: return immediately if no child has ended, report stopped children, and report children that continued.

## See also

- [The os module](13-os-module.md)
- [Programs, processes and threads](20-processes-and-threads.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)
