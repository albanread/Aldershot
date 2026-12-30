# The os module

The `os` module provides a portable interface to the operating system. On ROSLIN that system is Linux, so every function of `os` for Linux is present. This chapter describes its functions for directories, files and the environment, and [Processes and file descriptors](14-os-processes.md) describes the rest. Every path is a Linux path. [File names and file types](../riscos/02-file-names-and-types.md) explains how Linux paths relate to RISC OS names.


## Directories

#### os.getcwd

```python
os.getcwd()
```

Returns the current directory's Linux path. In a task window, `*Dir` sets it before Python starts.

```python
import os
print(os.getcwd())
```

#### os.chdir

```python
os.chdir(path)
```

Changes the current directory of the Python process. The task window's own current directory does not change.

Errors: `FileNotFoundError`, `NotADirectoryError`, `PermissionError`.

#### os.listdir

```python
os.listdir(path=".")
```

Returns a list of the names in a directory, in no particular order, without `.` and `..`. The names are Linux names, with any `,xxx` type suffix.

```python
import os
for name in sorted(os.listdir("/home")):
    print(name)
```

#### os.scandir

```python
os.scandir(path=".")
```

Returns an iterator of `os.DirEntry` objects, one for each name in a directory. Each entry has `name`, `path`, and the methods `is_file()`, `is_dir()`, `is_symlink()` and `stat()`, which use information from the directory listing where they can. It is faster than `listdir()` followed by `stat()`. Use it in a `with` statement to close the directory.

```python
import os
with os.scandir("/home") as it:
    for entry in it:
        if entry.is_file():
            print(entry.name, entry.stat().st_size)
```

#### os.mkdir

```python
os.mkdir(path, mode=0o777, *, dir_fd=None)
```

Creates a directory.

Errors: `FileExistsError` if it exists, `FileNotFoundError` if its parent does not.

#### os.makedirs

```python
os.makedirs(name, mode=0o777, exist_ok=False)
```

Creates a directory and any missing parents. With `exist_ok=True`, an existing directory is not an error.

```python
import os
os.makedirs("/home/Projects/game/data", exist_ok=True)
```

#### os.rmdir

```python
os.rmdir(path)
```

Removes an empty directory.

Errors: `OSError: [Errno 39] Directory not empty`.

#### os.removedirs

```python
os.removedirs(name)
```

Removes an empty directory, then each parent in turn while it is empty.

#### os.walk

```python
os.walk(top, topdown=True, onerror=None, followlinks=False)
```

Walks a tree of directories. For each directory it yields a tuple `(dirpath, dirnames, filenames)`. With `topdown=True`, removing names from `dirnames` stops the walk from entering them.

```python
import os
total = 0
for dirpath, dirnames, filenames in os.walk("/home/Projects"):
    dirnames[:] = [d for d in dirnames if not d.startswith(".")]
    for name in filenames:
        total += os.path.getsize(os.path.join(dirpath, name))
print(total, "bytes")
```

## Files

#### os.remove

```python
os.remove(path, *, dir_fd=None)
```

Deletes a file. `os.unlink()` is the same.

Errors: `FileNotFoundError`, `IsADirectoryError`, `PermissionError`.

#### os.unlink

```python
os.unlink(path, *, dir_fd=None)
```

The same as `os.remove()`.

#### os.rename

```python
os.rename(src, dst)
```

Renames a file or directory. On Linux it replaces an existing file at `dst`. Renaming changes a file's RISC OS type when it changes the `,xxx` suffix.

```python
import os
os.rename("/home/notes", "/home/notes,fff")     # the file becomes a Text file
```

#### os.replace

```python
os.replace(src, dst)
```

Renames, replacing `dst` if it exists, in one step. Writing a new file and then replacing the old one with it means that no reader ever sees a half-written file.

#### os.stat

```python
os.stat(path, *, dir_fd=None, follow_symlinks=True)
```

Returns an `os.stat_result` describing a file:

| Attribute | Meaning |
|---|---|
| `st_mode` | The type and permission bits, which the `stat` module decodes |
| `st_size` | The size in bytes |
| `st_mtime`, `st_atime`, `st_ctime` | The modification, access and status-change times, in seconds since 1970 |
| `st_mtime_ns` and the others | The same, in nanoseconds |
| `st_ino`, `st_dev`, `st_nlink` | The inode, device and number of links |
| `st_uid`, `st_gid` | The owner and group |

```python
import os, time
s = os.stat("/home/notes.txt")
print(s.st_size, time.ctime(s.st_mtime))
```

Errors: `FileNotFoundError`.

#### os.lstat

```python
os.lstat(path)
```

Works as `os.stat()`, but describes a symbolic link itself rather than what it points to.

#### os.chmod

```python
os.chmod(path, mode)
```

Changes a file's permission bits. On ROSLIN, a file without the owner's write permission shows as locked. [Access attributes](../riscos/02-file-names-and-types.md#access-attributes) explains how ROSLIN keeps a file's RISC OS attributes.

```python
import os, stat
os.chmod("/home/notes.txt", stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
```

#### os.utime

```python
os.utime(path, times=None, *, ns=None)
```

Sets a file's access and modification times, to now or to the given `(atime, mtime)` in seconds. ROSLIN computes a file's RISC OS date stamp from its modification time.

#### os.access

```python
os.access(path, mode)
```

Returns whether the process may use a file in the way that `mode` specifies: `os.F_OK` (it exists), `os.R_OK`, `os.W_OK` and `os.X_OK`.

#### os.symlink

```python
os.symlink(src, dst)
```

Creates a symbolic link at `dst` pointing to `src`.

#### os.readlink

```python
os.readlink(path)
```

Returns the target of a symbolic link.

#### os.link

```python
os.link(src, dst)
```

Creates a hard link.

#### os.getxattr

```python
os.getxattr(path, attribute, *, follow_symlinks=True)
```

Returns the value of an extended attribute of a file, as bytes. ROSLIN keeps a file's RISC OS access attributes in the extended attribute `user.riscos.attr`.

```python
import os
try:
    attr = os.getxattr("/home/notes.txt", "user.riscos.attr")[0]
    print("locked" if attr & 8 else "not locked")
except OSError:
    print("no attribute byte: the Linux mode bits decide")
```

Errors: `OSError: [Errno 61] No data available` when the file has no such attribute.

#### os.setxattr

```python
os.setxattr(path, attribute, value, flags=0, *, follow_symlinks=True)
```

Sets an extended attribute to a bytes value.

#### os.listxattr

```python
os.listxattr(path=None, *, follow_symlinks=True)
```

Returns a list of the names of a file's extended attributes.

#### os.removexattr

```python
os.removexattr(path, attribute, *, follow_symlinks=True)
```

Removes an extended attribute.

#### os.fwalk

```python
os.fwalk(top='.', topdown=True, onerror=None, *, follow_symlinks=False, dir_fd=None)
```

Works as `os.walk()`, but yields a fourth item, a file descriptor of each directory, which the loop can pass as `dir_fd` to other calls.

```python
import os
for root, dirs, files, fd in os.fwalk("/home/Projects"):
    print(root, len(files))
```

#### os.renames

```python
os.renames(old, new)
```

Renames a file or directory, creating any directories that `new` needs, and then removes the directories of `old` that are left empty.

```python
import os
os.renames("/home/in/a.txt", "/home/out/2026/a.txt")
```

#### os.truncate

```python
os.truncate(path, length)
```

Truncates a file, or extends it with zero bytes, to `length` bytes. `path` can also be an open file descriptor.

```python
import os
os.truncate("/home/log.txt", 0)
```

#### os.chown

```python
os.chown(path, uid, gid, *, dir_fd=None, follow_symlinks=True)
```

Changes the owner and group of a file by number. -1 leaves one of them unchanged. Usually only a privileged program can change the owner.

#### os.lchown

```python
os.lchown(path, uid, gid)
```

Works as `os.chown()`, but changes a symbolic link itself.

#### os.mkfifo

```python
os.mkfifo(path, mode=0o666, *, dir_fd=None)
```

Creates a named pipe, a file through which one process writes and another reads.

```python
import os
os.mkfifo("/tmp/feed")
```

#### os.mknod

```python
os.mknod(path, mode=0o600, device=0, *, dir_fd=None)
```

Creates a file-system node: an ordinary file, a named pipe, or a device file, which needs privileges.

#### os.major

```python
os.major(device, /)
```

Returns the major number of a device number, such as an `st_rdev` from `os.stat()`.

#### os.minor

```python
os.minor(device, /)
```

Returns the minor number of a device number.

#### os.makedev

```python
os.makedev(major, minor, /)
```

Creates a device number from its major and minor numbers.

#### os.statvfs

```python
os.statvfs(path)
```

Returns information about the file system that contains `path`, including `f_bsize`, the block size, `f_blocks`, the number of blocks, and `f_bavail`, the blocks free for ordinary users.

```python
import os
s = os.statvfs("/home")
print(s.f_bavail * s.f_frsize // 2**20, "MB free")
```

#### os.chroot

```python
os.chroot(path)
```

Makes `path` the root directory of the process. It needs privileges.

#### os.fchdir

```python
os.fchdir(fd)
```

Changes the current directory to the directory open on descriptor `fd`.

#### os.getcwdb

```python
os.getcwdb()
```

Works as `os.getcwd()`, but returns bytes.

```python
import os
print(os.getcwdb())
```

#### os.sync

```python
os.sync()
```

Asks the system to write every buffered change to the discs.

```python
import os
os.sync()
```

#### os.DirEntry

```python
os.DirEntry
```

The type of the entries that `os.scandir()` yields. Each has `name`, `path`, `is_dir()`, `is_file()`, `is_symlink()`, `is_junction()`, `stat()` and `inode()`, and most of these need no further system call.

```python
import os
with os.scandir("/home") as it:
    print([e.name for e in it if e.is_dir()])
```

#### os.stat_result

```python
os.stat_result
```

The type of the results of `os.stat()`, `os.lstat()` and `os.fstat()`. Its fields include `st_mode`, `st_ino`, `st_dev`, `st_nlink`, `st_uid`, `st_gid`, `st_size`, `st_atime`, `st_mtime`, `st_ctime`, their `_ns` forms, `st_blocks`, `st_blksize` and `st_rdev`.

```python
import os
print(os.stat("/home").st_mode)
```

#### os.statvfs_result

```python
os.statvfs_result
```

The type of the results of `os.statvfs()` and `os.fstatvfs()`.

#### os.PathLike

```python
os.PathLike
```

The abstract base class of objects that represent a path through a `__fspath__()` method. `pathlib.Path` is one.

```python
import os, pathlib
print(isinstance(pathlib.Path("/home"), os.PathLike))    # True
```

#### os.fsencode

```python
os.fsencode(filename)
```

Encodes a file name as the bytes that Linux uses, UTF-8 with the `surrogateescape` error handler.

```python
import os
print(os.fsencode("café.txt"))    # b'caf\xc3\xa9.txt'
```

#### os.fsdecode

```python
os.fsdecode(filename)
```

Decodes a file name from bytes, as `os.fsencode()` encodes it.

```python
import os
print(os.fsdecode(b"caf\xc3\xa9.txt"))    # café.txt
```

#### os.error

```python
os.error
```

Another name for `OSError`.

## The environment

#### os.environ

A mapping of the process's environment variables, from names to string values. Changing it changes the environment that child processes inherit. It is not the same as the RISC OS system variables. [The environment and processes](../riscos/03-environment-and-processes.md) explains the difference.

```python
import os
print(os.environ.get("HOME"))
os.environ["MY_SETTING"] = "1"        # seen by programs started from here
```

#### os.getenv

```python
os.getenv(key, default=None)
```

Returns the value of an environment variable, or `default`.

```python
import os
target = os.getenv("ROSLIN_TARGET", "none")
```

#### os.putenv

```python
os.putenv(key, value)
```

Sets an environment variable for child processes, without changing `os.environ`. Assigning to `os.environ` is usually better.

#### os.unsetenv

```python
os.unsetenv(key)
```

Removes an environment variable for child processes. `del os.environ[key]` also does this.

#### os.get_terminal_size

```python
os.get_terminal_size(fd=1)
```

Returns the size of the terminal on a file descriptor, as a named tuple `(columns, lines)`. In the Task window this is the window's size in characters. In a task window that an editor shows it is 80 by 25.

```python
import os
cols, lines = os.get_terminal_size()
print("-" * cols)
```

Errors: `OSError: [Errno 25] Inappropriate ioctl for device` when the descriptor is not a terminal, as under GraphTask. `shutil.get_terminal_size()` falls back to a default instead.

#### os.cpu_count

```python
os.cpu_count()
```

Returns the number of processors in the machine, or `None`.

#### os.uname

```python
os.uname()
```

Returns information about the system: `sysname` (`'Linux'`), `nodename`, `release`, `version` and `machine` (`'aarch64'` or `'x86_64'`).

#### os.urandom

```python
os.urandom(size, /)
```

Returns `size` random bytes from the system's secure source, suitable for keys.

```python
import os
print(os.urandom(8).hex())
```

#### os.getpid

```python
os.getpid()
```

Returns the process number of this program.

#### os.getppid

```python
os.getppid()
```

Returns the process number of the parent, which in a task window is the task window's command line.

#### os.getlogin

```python
os.getlogin()
```

Returns the name of the user logged in on the terminal. It can fail where there is no login terminal, so `getpass.getuser()` is more reliable.

#### os.getuid

```python
os.getuid()
```

Returns the user number of the process. `os.getgid()` returns the group number.

#### os.umask

```python
os.umask(mask, /)
```

Sets the mask of permission bits that new files do not get, and returns the old mask.

#### os.getenvb

```python
os.getenvb(key, default=None)
```

Works as `os.getenv()`, with bytes for the name and the value.

```python
import os
print(os.getenvb(b"HOME"))
```

#### os.environb

```python
os.environb
```

Works as `os.environ`, with bytes keys and values.

```python
import os
print(os.environb[b"HOME"])
```

#### os.reload_environ

```python
os.reload_environ()
```

Updates `os.environ` and `os.environb` from the process's environment, after a change made outside them, for example by C code.

#### os.get_exec_path

```python
os.get_exec_path(env=None)
```

Returns the list of directories, from `PATH`, that are searched for a program named without a `/`.

```python
import os
print(os.get_exec_path())
```

#### os.strerror

```python
os.strerror(code, /)
```

Returns the Linux message for an error number.

```python
import os, errno
print(os.strerror(errno.ENOENT))    # No such file or directory
```

#### os.getloadavg

```python
os.getloadavg()
```

Returns the system's average number of runnable processes over the last 1, 5 and 15 minutes.

```python
import os
print(os.getloadavg())
```

#### os.process_cpu_count

```python
os.process_cpu_count()
```

Returns the number of processors that this process may use, which can be fewer than `os.cpu_count()`.

```python
import os
print(os.process_cpu_count())
```

#### os.sysconf

```python
os.sysconf(name, /)
```

Returns a system setting by its name in `os.sysconf_names`, such as `"SC_PAGE_SIZE"` or `"SC_OPEN_MAX"`.

```python
import os
print(os.sysconf("SC_PAGE_SIZE"))    # 4096 on most machines
```

#### os.confstr

```python
os.confstr(name, /)
```

Returns a string setting of the system by its name in `os.confstr_names`, or `None`.

#### os.pathconf

```python
os.pathconf(path, name)
```

Returns a limit that applies to a file or directory, by its name in `os.pathconf_names`, such as `"PC_NAME_MAX"`.

```python
import os
print(os.pathconf("/home", "PC_NAME_MAX"))    # 255
```

#### os.fpathconf

```python
os.fpathconf(fd, name, /)
```

Works as `os.pathconf()`, for an open file descriptor.

#### os.getgid

```python
os.getgid()
```

Returns the real group number of the process. `os.getegid()` returns the effective one.

```python
import os
print(os.getgid())
```

#### os.getegid

```python
os.getegid()
```

Returns the effective group number of the process.

#### os.geteuid

```python
os.geteuid()
```

Returns the effective user number of the process.

```python
import os
print(os.geteuid())
```

#### os.getgroups

```python
os.getgroups()
```

Returns the list of supplementary group numbers of the process.

```python
import os
print(os.getgroups())
```

#### os.getgrouplist

```python
os.getgrouplist(user, group, /)
```

Returns the group numbers that the named user belongs to, with `group` included.

#### os.setuid

```python
os.setuid(uid, /)
```

Sets the user number of the process. `os.setgid()`, `os.seteuid()`, `os.setegid()`, `os.setreuid()`, `os.setregid()`, `os.setgroups()` and `os.initgroups()` set the other identities. All of them need privileges, except to drop them.

#### os.setgid

```python
os.setgid(gid, /)
```

Sets the group number of the process.

#### os.getpriority

```python
os.getpriority(which, who)
```

Returns the scheduling priority of a process (`os.PRIO_PROCESS`), a process group (`os.PRIO_PGRP`) or a user (`os.PRIO_USER`). `os.setpriority()` sets it.

```python
import os
print(os.getpriority(os.PRIO_PROCESS, 0))
```

#### os.setpriority

```python
os.setpriority(which, who, priority)
```

Sets a scheduling priority, from -20, the highest, to 19, the lowest. Only a privileged program can raise it.

#### os.nice

```python
os.nice(increment, /)
```

Adds `increment` to the process's niceness, which lowers its priority, and returns the new niceness.

```python
import os
print(os.nice(5))
```

#### os.sched_yield

```python
os.sched_yield()
```

Yields the processor so that other runnable threads and processes run first.

#### os.register_at_fork

```python
os.register_at_fork(*, before=None, after_in_parent=None, after_in_child=None)
```

Registers functions to call around `os.fork()`: before it, and after it in the parent and in the child.

```python
import os
os.register_at_fork(after_in_child=lambda: print("in the child"))
```

## See also

- [Processes and file descriptors](14-os-processes.md)
- [Files and paths](12-files-and-paths.md)
- [The environment and processes](../riscos/03-environment-and-processes.md)
