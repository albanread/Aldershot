# Privilege and cells

## Introduction and Overview

RISC OS has one user and no login, and ROSLIN keeps this. The machine starts into the desktop, and the desktop's programs all run as one Linux user with the same rights. Linux's process protection keeps programs apart from each other's memory. ROSLIN adds privilege separation where a program reads data from outside the machine, and rules about what may be run without being asked.

This chapter describes, for a programmer:

- who runs as whom, and how roslin-init gives a program exactly the rights it needs;
- what an application may see and change;
- what may be run or booted without being asked;
- how refusals are reported;
- *cells*: sandboxes made from Linux namespaces, and the calls of `libriscos/riscos_cell.h` that start a program in one.

The code is `init/drop.c` (starting a program as another user), `init/desktop.c` (the users of the desktop and of soundd), `libriscos/cell.c` and `libriscos/cell_helpers.c` (cells), and `libriscos/os.cpp` (the rules on running and booting).

## Technical details

### Who runs as whom

| Program | Runs as | What it keeps |
|---|---|---|
| roslin-init, the heat guard, the control shell | root | everything |
| The DHCP client (`roslin-init --dhcp`) | user 103 | `CAP_NET_ADMIN`, `CAP_NET_RAW`, `CAP_NET_BIND_SERVICE` |
| The SNTP client (`roslin-init --sntp`) | user 104 | `CAP_SYS_TIME` |
| roslin-netd | user 103 | `CAP_NET_ADMIN`, `CAP_NET_RAW`, `CAP_SYS_CHROOT` |
| roslin-btd | user 107 | `CAP_NET_ADMIN`, `CAP_NET_BIND_SERVICE` |
| roslin-present | chrooted in the Mesa root `/roslin/gl` | `no_new_privs` |
| The keyring's keeper | root | its memory locked, and not dumpable |
| The service manager, `roslin-services` | root | an exact capability set and `no_new_privs` |
| A service | its own user, 20000 to 29999, in a cell | no capabilities, only the parts of Home its description names |
| The mount service, `roslin-shares serve` | root | `CAP_SYS_ADMIN` and `CAP_DAC_READ_SEARCH` only, and `no_new_privs` |
| soundd | user 102 | no capabilities, and `no_new_privs` |
| beatdropd, an Apple Silicon Mac's speakers | user 106 | `CAP_SYS_RAWIO`, `CAP_SYS_NICE`, `CAP_IPC_LOCK` |
| `roslin-media serve`, films by the Mac's video hardware in ROSLIN's own QEMU | user 108 | no capabilities, and the film ports |
| wimpd, the desktop's tasks, applications, engines | the desktop's user, 1000 | no capabilities, and `no_new_privs` |
| A cell (`roslin-fetch`, `roslin-tls`, confined engines and helpers) | its own namespaces; uid 200 when made by root | no capabilities, a system call filter, only the descriptors handed to it |

With `roslin.priv=off` on the kernel command line, the network programs, the desktop and soundd run as root. Chapter *Booting* gives the other cases in which the desktop or soundd runs as root.

### Starting a program with fewer rights

roslin-init starts each network-facing program with `roslin_spawn_as()`, declared in `init/drop.h`:

```
pid_t roslin_spawn_as(char *const argv[], char *const env[], unsigned uid, unsigned gid, unsigned long long caps, int io);
```

The program runs as user *uid* and group *gid* (its only group), with the capabilities *caps* and no others, permanently. The capabilities are placed in its ambient set, so that they survive `exec`, because ROSLIN's file systems carry no file capabilities. Every other capability is dropped from the bounding set, and `no_new_privs` is set. *env* is its whole environment. *io* selects its standard descriptors: `ROSLIN_IO_NULL` the null device, `ROSLIN_IO_LOG` standard error to the kernel's log, `ROSLIN_IO_OUT(fd)` standard output to a pipe, `ROSLIN_IO_ERR_OUT` standard error to standard output. A program started this way is never given the console, so that a program taken over cannot read what is typed there. The call returns the process number, or -1.

This call belongs to roslin-init. An application does not start programs as other users. Instead it asks a service that is allowed to do the work.

### What an application may see and change

Every application has the same rights:

| Place | An application |
|---|---|
| The system, `/roslin` (applications, resources, the SDK) | reads and runs; it is mounted read-only |
| Home, `/home` | reads and writes |
| Shares and removable discs the filer shows | reads and writes |
| The EFI partition, raw discs, the services' own state | nothing |
| Other applications | Wimp messages, as on RISC OS; it may start any program, which runs as the same user |

One application is not protected from another, because each can read and change every file in Home, as on RISC OS. The protection is of another kind. A program that reads outside data runs in a cell, so that the data cannot become an application, and nothing runs from a place where it was not put.

### What may be run without being asked

- The filer runs an application's `!Boot` only when the application lies under a trusted root: the system's `Apps`, the home, or the roots that `Choices/Boot` lists. Elsewhere it loads only the application's `!Sprites`. Chapter *Booting* describes trusted roots.
- Nothing that runs code is run, booted or obeyed from inside the home's `Downloads` folder, archives included. `ro_download_refused()` (chapter *The program environment*) tests a file.
- wimpd obeys its control requests (moving the pointer, typing keys, taking pictures of the screen) only when it was started with `--control`, which roslin-init passes only with `roslin.control` on the kernel command line or in developer mode. In developer mode the GPU presenter draws a red glow at the edges of the screen. Chapter *Building and testing* describes the control connection.
- wimpd's socket has mode 0600 from the moment it is made, and wimpd accepts a connection only from its own user or root (`SO_PEERCRED`), so a program of another user, such as the DHCP client, cannot be a task.
- wimpd accepts requests on its presenter socket only from its own user, and only the layer list request.
- The keyring's keeper names each client by its executable's full path, gives a manager's rights only to the connection that roslin-init hands to !Keyring, and refuses interpreters.

### How a refusal is reported

A refusal is reported in RISC OS's words. A write to a file the system owns reports `The file is locked`, as a locked file does on RISC OS. Any other refusal by Linux (permission denied, operation not permitted) is reported by libriscos as `Access not allowed`. An error box shows neither a Linux error number nor a Linux path. A program written for ROSLIN should report errors the same way.

### Cells

A *cell* holds a process that reads bytes from outside (a web page, a packet, a stranger's file), and so must not be able to act as the desktop's user. The cell sees its own small root, with no Home, no system and no services' sockets. It sees no process but its own and only the descriptors its starter hands it, and a filter refuses the system calls it does not need. A cell is part of an application. Nobody using the desktop sees it, and it has no settings.

```mermaid
flowchart TD
    Starter[The starter]
    Porter[Porter: makes namespaces]
    One[Cell process 1: builds root]
    Prog[The program]
    Starter -->|fork| Porter
    Porter -->|fork| One
    One -->|fork and exec| Prog
```

*The processes that make a cell*

Three processes make a cell on Linux:

1. The *porter*, a child of the starter, creates the namespaces (and, for a starter that is not root, writes the user namespace's maps), then waits. It is the process the starter knows, and it ends with the program's exit status.
2. Process 1 of the cell's own process namespace builds the root in a tmpfs, enters it with `pivot_root`, drops every privilege, sets the filter, and then reaps. When it ends, the kernel ends every process in the cell.
3. The program's process closes every descriptor except those handed over, and execs the program.

The program is not process 1 of its namespace, because Linux gives process 1 its own rules for signals.

A cell is made in one of two ways, depending on the starter:

| Starter | How | `riscos_cell_kind()` |
|---|---|---|
| An ordinary user | User namespaces, with no privilege | 1 |
| root | The same namespaces made with root's rights, then a change to the cell's own user (`RISCOS_CELL_UID`, 200) with every capability dropped | 2 |
| The Mac's host build | No cell: the program is started with the same descriptors and environment | 0 |

A cell has the following:

- New user, mount, process, IPC and host-name namespaces, and a new network namespace unless `RISCOS_CELL_NET` is given.
- A root built in a tmpfs: the directory the starter names, read-only; a `/dev` with `null`, `zero`, `full`, `random`, `urandom` and a `shm`; its own `/proc`; its own `/tmp`; and what the binds name.
- Descriptors 0, 1 and 2 on the null device unless they are handed over; every other descriptor closed but those handed over.
- The environment the starter gives, or only `PATH=/bin`, `HOME=/` and `TMPDIR=/tmp`.
- `no_new_privs`, no capabilities, and a seccomp filter that refuses, among others, `mount`, `umount2`, `pivot_root`, `chroot`, `unshare`, `setns`, a `clone` that makes a namespace, `ptrace`, `process_vm_readv`, `process_vm_writev`, `kexec_load`, `init_module`, `finit_module`, `delete_module`, `reboot`, `swapon`, `add_key`, `request_key`, `keyctl`, `perf_event_open`, `open_by_handle_at`, `userfaultfd`, `bpf`, `settimeofday` and `clock_settime`. `clone3` answers "no such call", so that the C library falls back to `clone`, whose flags the filter can read.

A forbidden call ends the cell, unless `RISCOS_CELL_QUIET` is given, in which case it fails with "not permitted" and the cell continues. If a cell cannot be made, the program is not started and the call fails.

### Which programs run in cells

| Program | Network | Started by |
|---|---|---|
| `roslin-fetch`, the URL fetcher's helper | yes | URL_Fetcher (`libriscos/swix_url.c`) |
| `roslin-tls`, AcornSSL's helper | no | AcornSSL (`libriscos/swix_ssl.c`) |
| A ROSAPPS engine whose `AppConfig` asks for a cell | as it asks | the ROSAPPS link (`libriscos/rosapps.cpp`) |
| !Movies' media helper | no | `apps/rosapp/roslin-media.cpp`, bound to its launcher |
| A background service | as its description says | the service manager (`services/roslin-services.cpp`) |

### How a file reaches a cell

A file reaches a cell only as a descriptor that the application's shell opened, after the file was chosen by a drag, a save box or a double-click. The shell is a task of the desktop's user with Home's rights, and the engine is on the far side of its protocol. A cell made by root may also be granted a folder while it runs (`riscos_cell_grant()`), for what was opened, for example a page with its pictures beside it.

## The calls

### `riscos_cell`

**Definition**

```
struct riscos_cell_bind {
    const char *from;
    const char *to;
    unsigned flags;
};

struct riscos_cell_fd {
    int from;
    int to;
};

struct riscos_cell {
    const char *name;
    unsigned flags;
    const char *root;
    const struct riscos_cell_bind *binds;
    int nbinds;
    const struct riscos_cell_fd *fds;
    int nfds;
    char *const *env;
    const char *cwd;
    unsigned tmp_mb;
    uid_t uid;
    gid_t gid;
    long long memory;
    long files;
};
```

**Fields**

| Field | Meaning |
|---|---|
| `name` | A name for log lines; never shown |
| `flags` | The `RISCOS_CELL_` flags below |
| `root` | A directory whose contents become the cell's root, read-only; NULL for an empty root |
| `binds`, `nbinds` | What else the cell sees |
| `fds`, `nfds` | The descriptors handed over: the starter's `from` becomes `to` in the cell. At most 64 |
| `env` | The cell's whole environment; NULL for `PATH`, `HOME` and `TMPDIR` only |
| `cwd` | A path in the cell; NULL for its root |
| `tmp_mb` | The size of its `/tmp` and its `/dev/shm`, in megabytes; 0 means 64 |
| `uid`, `gid` | For a cell made by root, its user and group; 0 for `RISCOS_CELL_UID` and `RISCOS_CELL_GID` (200) |
| `memory` | The program's `RLIMIT_AS`, in bytes; 0 for none |
| `files` | The program's `RLIMIT_NOFILE`; 0 for none |

The flags of `riscos_cell` are these:

| Flag | Value | Meaning |
|---|---|---|
| `RISCOS_CELL_NET` | 1 | The cell has the machine's network; without it, none at all |
| `RISCOS_CELL_NEST` | 2 | It may make namespaces and mounts inside the cell. Only the browser uses this, for WebKit's own sandbox |
| `RISCOS_CELL_QUIET` | 4 | A forbidden call fails and the cell continues; without it the call ends the cell |
| `RISCOS_CELL_INSIDE` | 8 | The program's path is inside the cell's root; without it, it is a path the starter sees |
| `RISCOS_CELL_GRANTS` | 16 | Folders may be granted to it while it runs |
| `RISCOS_CELL_BOUND` | 32 | The cell ends when its starter does, however that ends |
| `RISCOS_CELL_GROUP` | 64 | The cell is a process group of its own, which the starter signals to stop it; the porter and process 1 ignore `SIGHUP`, `SIGINT`, `SIGQUIT` and `SIGTERM`, so the program alone takes them |

The flags of a bind are these:

| Flag | Value | Meaning |
|---|---|---|
| `RISCOS_BIND_RW` | 1 | Writable, and so never executable |
| `RISCOS_BIND_OPTIONAL` | 2 | Left out without error if `from` does not exist |
| `RISCOS_BIND_DEVICE` | 4 | `from` is a device node, such as the GPU's render node |
| `RISCOS_BIND_LINK` | 8 | Nothing is bound: `to` is made a symbolic link in the cell, pointing at `from` |
| `RISCOS_BIND_EMPTY` | 16 | Nothing is bound: an empty folder is created at `to`, hiding what the root has there. Later binds may be placed inside it |
| `RISCOS_BIND_OWNED` | 32 | With `RISCOS_BIND_RW`, for a cell made by root: the folder's owner is shown to the cell as its own user, and what the cell makes there is the owner's |
| `RISCOS_BIND_SAME` | 64 | `from` is `N:PATH`, where N is a descriptor the starter has open on what it found at PATH. It is bound only if PATH still leads to the same file or folder. Otherwise the cell is not made (`ESTALE`) |

**Use**

Describes a cell for `riscos_cell_spawn()`. A bind's `from` is the starter's path to a file or directory, and `to` its path in the cell, from the cell's root.

### `riscos_cell_spawn()`

**Prototype**

```
pid_t riscos_cell_spawn(const struct riscos_cell *cell, const char *prog, char *const argv[]);
```

**On entry**

*cell* describes the cell. *prog* is the program, a path the starter sees unless `RISCOS_CELL_INSIDE` is set. *argv* is its argument list.

**On exit**

Returns a process number, or -1 on failure.

**Errors**

On failure `riscos_cell_why()` reports which step failed, for a log.

**Threads**

May be called with other threads running, because after `fork` the child uses only system calls and `snprintf()`.

**Use**

Starts *prog* in a cell. The process number is waited for and signalled like any child's. It exits with the program's exit status, or dies by the signal that ended the program.

**Example**

```
struct riscos_cell_fd fds[] = {{doc_fd, 3}, {reply_fd, 4}};
struct riscos_cell c = {0};
c.name = "importer";
c.root = app_dir;
c.fds = fds;
c.nfds = 2;
char *argv[] = {"importer", NULL};
pid_t pid = riscos_cell_spawn(&c, importer_path, argv);
if (pid < 0) log_line("no cell: %s", riscos_cell_why());
```

**Related calls**

`riscos_cell_helper()`, `riscos_cell_kind()`, `riscos_cell_why()`

### `riscos_cell_grant()`

**Prototype**

```
int riscos_cell_grant(pid_t cell, const char *folder, const char *name);
```

**On entry**

*cell* is the number `riscos_cell_spawn()` returned, and the cell must have `RISCOS_CELL_GRANTS`. *folder* is one of the starter's directories, and *name* the name under which it is shown.

**On exit**

Returns 0, or -1, in which case `riscos_cell_why()` gives the reason.

**Use**

Shows *folder* read-only in the running cell as `/granted/NAME`. Use it only for what was opened, for example a page with its pictures beside it. The cell can then read the folder and every folder in it until the cell ends, but it can write nothing there and run nothing from it. The call enters the cell's namespaces, so the starter must be root, or the user that made the cell.

**Related calls**

`riscos_cell_spawn()`

### `riscos_cell_why()`

**Prototype**

```
const char *riscos_cell_why(void);
```

**On exit**

Returns why this thread's last `riscos_cell_spawn()` or `riscos_cell_grant()` failed.

**Use**

The text is for a log, and is never shown in an error box.

### `riscos_cell_kind()`

**Prototype**

```
int riscos_cell_kind(void);
```

**On exit**

Returns how this process would make a cell: 0 not at all (the system has no cells), 1 by user namespaces, 2 as root with the cell's own user.

### `riscos_cell_net_binds()`

**Prototype**

```
int riscos_cell_net_binds(struct riscos_cell_bind *out);
```

**On entry**

*out* has room for three binds.

**On exit**

Returns the number of binds written to *out*.

**Use**

Returns the binds that a cell with the network needs to look names up: the name servers' file and the hosts file. Where `/etc/resolv.conf` is a link into a folder that the DHCP client rewrites, the folder is bound and the link is recreated in the cell, so that the cell follows a new lease. The strings are valid until this thread's next call.

**Related calls**

`riscos_cell_helper()`

### `riscos_cell_helper()`

**Prototype**

```
pid_t riscos_cell_helper(const char *name, const char *prog, char *const argv[], const struct riscos_cell_fd *fds, int nfds, unsigned flags);
```

**On entry**

*name* names the cell for logs. *prog* is the helper, and a *prog* with no directory is searched for along `PATH`. *fds* and *nfds* are the descriptors to hand over, and *flags* the cell's flags.

**On exit**

As `riscos_cell_spawn()`.

**Use**

Starts a network helper (`roslin-fetch`, `roslin-tls`) in its cell. The helper sees the certificates, at the path its `ROSLIN_CA_BUNDLE` gives, and with `RISCOS_CELL_NET` the name servers, and nothing else. The SWI handlers that use it find the helper by an absolute path, or by `$ROSLIN_FETCH` and `$ROSLIN_TLS`, and never search `PATH` for it.

**Related calls**

`riscos_cell_spawn()`, `riscos_cell_net_binds()`

## Application notes

### When to use a cell

Use a cell for a helper process that parses data the program did not make: a document from another machine, a network reply, an archive. Hand the helper the document as an open descriptor and receive its answer over another descriptor or a pipe. Do not give it the network unless it needs it, and do not bind Home into it.

A program that only opens files that were chosen on the desktop, and works on them by name, does not need a cell, because it has Home's rights, as an application does on RISC OS.

### Cells on the Mac

On the Mac's host build there are no cells, and `riscos_cell_spawn()` starts the program without one, with the same descriptors and environment. A test that needs to know calls `riscos_cell_kind()`.
