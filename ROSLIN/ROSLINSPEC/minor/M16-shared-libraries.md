# M16 Shared libraries: cells, workers, archives, spelling, automation

This component is a set of small libraries inside libriscos that ROSLIN programs link in. Each one does work that, on RISC OS or on [BOX](../glossary.md#b), a shared module or a kernel facility does. Cells start a program in a sandbox. Workers give a process a pool of compute threads. Archives make a Zip, Tar or other packed file act as a directory. Spelling answers ImpressionSpell's calls. Automation names the socket through which a script reaches an open document. The fault identifier writes a program's build ID into its fault lines. Each library runs inside the program that links it, and none of them is a service process. The archive library is the one that starts a helper: an archive is read in a cell.

## 1. Purpose

This document specifies the six libraries and the interfaces they give other components. It covers these sources:

- Cells: `libriscos/riscos_cell.h`, `libriscos/cell.c` and `libriscos/cell_helpers.c`.
- Workers: `libriscos/riscos_workers.h`, `libriscos/workers.cpp` and the SWI veneer `libriscos/swix_workers.c`.
- Archives: `libriscos/riscos_archive.h`, the dispatch in `libriscos/os.cpp`, the program's side `libriscos/arccell.c`, the archive reader `roslin-archive` (`libriscos/arcengine.c`, `libriscos/sparkbox.c`), what they say to each other `libriscos/arcwire.h`, the headers in `rlib/sparkbox/`, and the archive paths in `libriscos/swix_fs.c`.
- Spelling: `libriscos/riscos_spell.h` and `libriscos/swix_spell.c`.
- Automation: `libriscos/riscos_automate.h`, with its server in `libriscos/riscos_automate.hpp`, the shell's use of it in `apps/rosapp/automate.inc` and its client in `apps/tcl/roshost.cpp`. !Draft (`apps/draft/draft.cpp`) uses the same server.
- The fault identifier: `libriscos/faultid.h`.

The reader is assumed to know Linux and C well. RISC OS terms are explained where they first appear, or linked to the [glossary](../glossary.md).

## 2. Context

A SWI is a RISC OS system call, identified by a number (see [SWI](../glossary.md#s)). On ROSLIN, libriscos answers SWIs inside the calling process, as [the SWI layer](../key/K05-swi-layer.md) describes. A module is a piece of RISC OS loaded into shared memory (see [module](../glossary.md#m)). ROSLIN has no modules. The libraries in this document stand where a module would stand, but each one runs in the process of the program that calls it.

Several of the libraries need a [32-bit-clean process](../glossary.md#t). This is a 64-bit Linux process whose addresses all lie below 2 GB, so that RISC OS C code that keeps pointers in 32-bit integers works. `libriscos/lowmem.c` makes such a process, as [the SWI layer](../key/K05-swi-layer.md#8-behaviour) describes.

```mermaid
flowchart LR
    rosapps["ROSAPPS shell"] -->|"engines"| cell["Cells"]
    url["URL_GetURL, AcornSSL"] -->|"roslin-fetch, roslin-tls"| cell
    media["roslin-media"] -->|"media helper"| cell
    prog["RISC OS C program"] -->|"Worker SWIs"| workers["Workers"]
    workers -->|"pollword, pipe"| poll["Wimp_Poll in libriscos"]
    filer["Filer"] -->|"ro_archive calls"| arch["Archive dispatch"]
    fs["FileSwitch SWIs"] -->|"ro_archive calls"| arch
    arch --> cellside["arccell.c"]
    cellside -->|"socket, archive descriptor"| spark["roslin-archive in a cell: SparkFS"]
    stronged["StrongED"] -->|"Spell SWIs"| spell["Spelling"]
    tcl["Tcl rosapps package"] -->|"Unix socket"| auto["Automation server in the shell"]
    wimp["wimp_initialise, wimpd"] -->|"faultid_install"| fid["Fault identifier"]
    cell --> linux["Linux kernel"]
```

The libraries relate to other components as follows.

- [ROSAPPS](../key/K14-rosapps.md) starts engines in cells when an application asks for one, and hosts the automation server in every shell.
- [System SWIs](../key/K08-swi-system.md) start the network helpers in cells, and send FileSwitch calls on archive names to the archive library.
- [The Filer](../key/K18-filer.md) links the archive library, so that an archive opens as a directory.
- [RISC OS's applications](M10-riscos-apps.md) include StrongED, which links the spelling objects and calls the Spell SWIs.
- [Language runtimes](M08-languages.md) include Tcl, whose `rosapps` package is the automation client.
- [The Wimp client](../key/K03-libriscos-wimp.md) delivers the Worker pool's wake-up as a pollword event, and installs the fault identifier.
- [Build and test](../key/K20-build-test.md) stages SparkFS, adds build IDs at link time and keeps the debugging data that the fault identifier's lines refer to.

## 3. Behaviour

### 3.1 Cells

A cell is a sandboxed process (see [cell](../glossary.md#c)). It has its own mount, PID, IPC and UTS namespaces. It has its own network namespace unless its starter asks for the network. Its root is a read-only tree built in a tmpfs, holding only what its starter binds in. It has no capabilities, it has `no_new_privs` set, and a seccomp filter limits its system calls. It holds only the descriptors its starter hands it, and its environment is exactly the one its starter gives. Programs that read untrusted bytes run in cells. The user never sees a cell.

#### 3.1.1 Making a cell

`riscos_cell_spawn()` makes a cell from three processes. Process A is the porter. It makes the namespaces and waits. Process B is process 1 of the cell's PID namespace. It builds the root, drops privileges and reaps. Process C is the program. The program is not process 1, because Linux gives process 1 special signal rules, under which `abort()` and `alarm()` would do nothing. After each `fork()` the code uses only system calls and `snprintf()`, because the starter may have threads.

```mermaid
sequenceDiagram
    participant S as Starter
    participant A as A, porter
    participant B as B, process 1
    participant C as C, program
    S->>A: fork
    A->>A: unshare namespaces, write uid and gid maps
    A->>B: fork
    B->>B: build the root, pivot_root
    B->>B: drop privileges, set the filter
    B->>C: fork
    C->>C: arrange descriptors, exec
    C-->>S: error pipe closes on exec
    C-->>B: exit status
    B-->>A: status pipe
    A-->>S: exits as the program did
```

The steps are as follows.

1. The starter makes an error pipe with `O_CLOEXEC`. It records its effective user, its effective group and its own process ID. It is "as root" when its effective user is 0.
2. The starter forks process A. With `RISCOS_CELL_BOUND`, A sets `PR_SET_PDEATHSIG` to `SIGKILL`, and exits with 127 if its parent has already changed. Without `RISCOS_CELL_INSIDE`, A opens the program with `O_PATH`, so that it can later run the program by descriptor from outside the cell's root. With `RISCOS_CELL_GROUP`, A makes a process group of its own and ignores `SIGHUP`, `SIGINT`, `SIGQUIT` and `SIGTERM`. When the cell's `files` is above the hard limit that A inherits, A raises that limit first.
3. A calls `unshare()` with `CLONE_NEWNS`, `CLONE_NEWPID`, `CLONE_NEWIPC` and `CLONE_NEWUTS`. It adds `CLONE_NEWNET` unless the cell has `RISCOS_CELL_NET`, and `CLONE_NEWUSER` unless the starter is root. As an ordinary user it writes `deny` to `/proc/self/setgroups`, and maps its user and its group to themselves, one ID each. A cell without `RISCOS_CELL_NET` has a network of its own that holds only the loopback interface. A brings that up, so that 127.0.0.1 in the cell is the cell itself.
4. A makes a status pipe and forks B. B sets `PR_SET_PDEATHSIG` to `SIGKILL`.
5. B builds the root, as [the next section](#312-the-root-of-a-cell) describes.
6. B drops its privileges. It drops every bounding capability from 0 to 63. As root it also sets its groups, its group and its user to the cell user, 200. It clears the ambient capabilities, sets every capability set to zero with `capset()`, and sets `PR_SET_NO_NEW_PRIVS`. It sets `PR_SET_PDEATHSIG` again, because a change of user clears it.
7. B sets `PR_SET_DUMPABLE` to 0. B still holds the starter's descriptors at this point, and a program of the same user could otherwise open `/proc/1/fd`. B then installs the seccomp filter.
8. B forks C. C changes to the cell's working directory, arranges its descriptors, resets signals 1 to 31 to `SIG_DFL` and unblocks every signal. It sets `RLIMIT_AS` and `RLIMIT_NOFILE` when the cell's `memory` and `files` are given. It then calls `execve()` on the program's path in the cell (with `RISCOS_CELL_INSIDE`), or `execveat()` with `AT_EMPTY_PATH` on the descriptor A opened. On failure it writes a fault record to the error pipe.
9. B closes every descriptor but the status pipe, and opens `/dev/null` on 0, 1 and 2. It reaps children until C ends, writes C's raw wait status to the pipe, and exits with C's exit code, or with 128 plus the signal number.
10. A drops its privileges in the same way, keeps only the status pipe and waits for B. It reads C's status and ends the same way: it re-raises the same signal with `SIG_DFL` and every signal unblocked, or it exits with the same code.
11. The starter reads the error pipe. End of file means that the exec closed the pipe, and the call returns A's process ID. A full fault record means that a step failed. The starter then reaps A, sets the text that `riscos_cell_why()` returns, and returns -1 with `errno` set.

The starter waits for and signals A like any child. A's exit status and terminating signal are the program's.

#### 3.1.2 The root of a cell

B builds the cell's root in these steps.

1. It makes `/` recursively private (`MS_REC|MS_PRIVATE`).
2. It opens the source of every bind with `O_PATH`, but for a link and an empty folder, which have none. A missing source fails the cell unless the bind is optional. For a bind with `RISCOS_BIND_SAME` it opens the path again and requires the same device and inode as the starter's descriptor, or else the cell fails with `ESTALE`. It opens `/dev/null`, `/dev/zero`, `/dev/full`, `/dev/random` and `/dev/urandom` with `O_PATH`, and it opens the cell's root directory if one is given.
3. It mounts a staging tmpfs of 4 MB, mode 0755, `nosuid` and `nodev`, on the first of `/tmp`, `/run`, `/mnt`, `/var`, `/opt` and `/media` that accepts it, and changes into it.
4. It binds each entry of the given root directory read-only, `nosuid` and `nodev`. It skips `.`, `..`, `dev`, `proc` and `tmp`. It copies symbolic links as symbolic links.
5. It mounts a 64 KB tmpfs as `dev`, `nosuid` and `noexec`, and binds the five device nodes into it, `nosuid` and `noexec`. It makes `dev/shm` a tmpfs of the cell's `tmp_mb` megabytes, mode 1777, `nosuid`, `nodev` and `noexec`. It makes `dev/fd`, `dev/stdin`, `dev/stdout` and `dev/stderr` links into `/proc/self/fd`.
6. It mounts `tmp` as a tmpfs of `tmp_mb` megabytes, mode 1777, `nosuid` and `nodev`. With `RISCOS_CELL_GRANTS` it mounts `granted` as a 64 KB tmpfs, `nosuid`, `nodev` and `noexec`.
7. It applies each of the caller's binds. The place in the cell must be non-empty and must not contain `..`. A link bind becomes a symbolic link to its source. An empty folder is a tmpfs of 64 KB, mode 0755, `nosuid`, `nodev` and `noexec`. In a cell made by root, a bind that is both a device and owned becomes a new node for the same character device, mode 0600, which belongs to the cell's user. A writable owned bind is an idmapped mount. Every other bind is `nosuid`. It is read-only unless it is writable, and a writable bind is `noexec`. It is `nodev` unless it is a device bind, and a device bind is `noexec`.
8. It mounts a fresh `proc`, `nosuid`, `nodev` and `noexec`. It then makes the empty folders, `dev` and the root read-only.
9. It calls `pivot_root(".", ".")` and detaches the old root with `umount2()` and `MNT_DETACH`. When `pivot_root()` fails, as it does on an initramfs root, it moves the tree onto `/` with `MS_MOVE` and calls `chroot()`. It then changes to `/` and sets the host name to `riscos`.

Mount attributes are set with `mount_setattr()` where the kernel has it. A bind gets its attributes recursively, with `AT_RECURSIVE`. The final read-only change to an empty folder, to `dev` and to the root applies to that one mount only. On `ENOSYS` the code remounts with `MS_BIND|MS_REMOUNT`. If the kernel refuses that, it adds `nosuid`, `nodev` and `noexec`, which are the flags that a user namespace cannot clear.

#### 3.1.3 Descriptors in the program

C arranges its descriptors in these steps.

1. It refuses more than 64 descriptors, or a target number above 1000, with `EINVAL`.
2. It moves every source, and its own error pipe and program descriptor, above the highest target with `F_DUPFD_CLOEXEC`.
3. It closes descriptors 0 to the highest target, then calls `dup2()` for each source onto its target. This clears `FD_CLOEXEC` on the targets.
4. For each of 0, 1 and 2 that is not named, it opens `/dev/null`: read-only for 0 and write-only for 1 and 2.
5. It closes every descriptor above the highest target except its own two. It uses `close_range()` (system call 436) over the gaps, or else a loop up to `_SC_OPEN_MAX`, capped at 65536.

#### 3.1.4 The seccomp filter

The filter is a classic BPF program of at most 128 instructions. To "end" the cell here means to kill the process with `SECCOMP_RET_KILL_PROCESS`, so that it dies by `SIGSYS`. With `RISCOS_CELL_QUIET` an ending call fails with `EPERM` instead, and the program goes on.

| Calls | Result |
|---|---|
| A wrong architecture (not `AUDIT_ARCH_AARCH64` 0xC00000B7 or `AUDIT_ARCH_X86_64` 0xC000003E) | Kill |
| On x86_64, any call numbered 0x40000000 or above (the x32 calls) | Kill |
| `kexec_load`, `kexec_file_load`, `init_module`, `finit_module`, `delete_module`, `reboot`, `swapon`, `swapoff`, `open_by_handle_at`, `settimeofday`, `clock_settime`, `acct` | End |
| `mount`, `umount2`, `pivot_root`, `chroot`, `unshare`, `setns`, `open_tree`, `move_mount`, `fsopen`, `fsconfig`, `fsmount`, `fspick`, `mount_setattr` | End, unless `RISCOS_CELL_NEST` |
| `clone` whose flags hold any of `CLONE_NEWNS`, `NEWCGROUP`, `NEWUTS`, `NEWIPC`, `NEWUSER`, `NEWPID`, `NEWNET` or `NEWTIME` | End, unless `RISCOS_CELL_NEST` |
| `ptrace`, `process_vm_readv`, `process_vm_writev`, `add_key`, `request_key`, `keyctl`, `perf_event_open`, `userfaultfd`, `kcmp`, `bpf` | `EPERM` |
| `clone3` | `ENOSYS`, so that the C library falls back to `clone` and its flags can be inspected |
| `ioctl` with request 0x5412 (`TIOCSTI`) | `EPERM`, so that a cell cannot type into a terminal it was handed |
| Everything else | Allowed |

#### 3.1.5 Granting a folder

`riscos_cell_grant()` shows one of the starter's folders in a running cell at `/granted/NAME`. PID is the process number that `riscos_cell_spawn()` returned. The cell must have been made with `RISCOS_CELL_GRANTS`, so that its `/granted` is a writable tmpfs, and the starter must be root or the user that made the cell. The steps are:

1. The starter checks the name. It must be non-empty, contain no `/` and not start with `.`.
2. The starter makes a close-on-exec error pipe and forks a child. The child does steps 3 to 7, so that the starter's own mount namespace is unchanged.
3. The child opens `/proc/PID/ns/mnt`. If it is not root, it also enters the cell's user namespace (`setns()` on `/proc/PID/ns/user`), which that user made and so has every capability in, and makes a copy of its own mounts there with `unshare(CLONE_NEWNS)`. The copy ends with the child.
4. It clones the folder's mount tree with `open_tree()` and `OPEN_TREE_CLONE|AT_RECURSIVE`, and makes the clone read-only, `nosuid`, `nodev`, `noexec` and private with `mount_setattr()`.
5. It enters the cell's mount namespace with `setns()`.
6. It makes the directory `/granted/NAME`, mode 0755, if it does not exist.
7. It attaches the clone there with `move_mount()` and `MOVE_MOUNT_F_EMPTY_PATH`, and exits with 0.
8. The starter reads the error pipe and reaps the child. A fault record, or an exit status other than 0, makes the call return -1.

The cell can read all of the folder, and every folder in it, until the cell ends: a grant is not taken back. A symbolic link that leads out of the folder leads nowhere in the cell. `/granted` itself belongs to the cell's maker, so a cell that an ordinary user made can add names to that tmpfs, which nothing outside the cell sees.

#### 3.1.6 Without cells

On a system other than Linux there are no cells. `riscos_cell_kind()` returns 0, and `riscos_cell_grant()` fails with the text `grant: this system has no cells`. `riscos_cell_spawn()` forks, arranges the descriptors as in [the descriptor steps](#313-descriptors-in-the-program), and calls `execve()` with the given environment, or with `PATH=/bin`, `HOME=/` and `TMPDIR=/tmp`. A failure is reported through the same close-on-exec pipe, and the child exits with 127. The program then runs with no sandbox.

#### 3.1.7 The network helpers

`riscos_cell_helper()` starts roslin-fetch and roslin-tls, the programs that fetch URLs and run TLS sessions.

1. A program name without `/` is searched along `$PATH`, or `/roslin/bin:/bin` when `PATH` is unset.
2. The CA bundle is `$ROSLIN_CA_BUNDLE` when that is set and not empty, or else `/roslin/Apps/!NetSurf/Resources/ca-bundle.txt` if it can be read, or else none. With no bundle, the helper's TLS library uses its own default.
3. The environment is `ROSLIN_CA_BUNDLE=/ca-bundle.txt` when there is a bundle (the host path when there are no cells), `ROSLIN_TLS_TRACE=1` if the starter has `ROSLIN_TLS_TRACE` set, and `PATH=/bin`.
4. The CA bundle is bound at `/ca-bundle.txt`, optionally. With `RISCOS_CELL_NET` the name-lookup binds from `riscos_cell_net_binds()` are added. The cell has no root directory of its own, and its `/tmp` is 16 MB.
5. The helper is started with `riscos_cell_spawn()`, with the caller's descriptors and flags.

`riscos_cell_net_binds()` gives up to three binds. If `/etc/resolv.conf` is an absolute symbolic link whose target is not directly under `/`, it binds the target's directory, optionally, and makes `/etc/resolv.conf` a link to the same target, so that the cell sees a new DHCP lease. Otherwise it binds `/etc/resolv.conf` optionally. It always adds `/etc/hosts`, optionally.

`URL_GetURL` (`libriscos/swix_url.c`) starts roslin-fetch with the network. Its descriptors are a request pipe on 0, a reply pipe on 1 and an error pipe on 2. `AcornSSL` (`libriscos/swix_ssl.c`) starts roslin-tls with no network. It hands a `SOCK_SEQPACKET` control socket on 3, the starter's descriptor 2 on 2, and the certificate-exceptions file on 4, or `/dev/null` there when that file cannot be opened. The TLS session's network socket reaches the helper later, over the control socket. [System SWIs](../key/K08-swi-system.md) specify both callers.

#### 3.1.8 Other cells

- **ROSAPPS engines.** When an application's `AppConfig` sets `cell`, the shell (`apps/rosapp/rosapp.cpp`) binds the application's directory at `/app` and the system's font set read-only at `/res/Fonts`, adds the name-lookup binds if `cell_net` is set, and gives the environment `cell_env` plus `PATH=/bin`, `HOME=/tmp`, `TMPDIR=/tmp`, `ROSLIN_HOME=/tmp` and `ROSLIN_RES=/res`. The flags are `RISCOS_CELL_GRANTS`, with `RISCOS_CELL_NET` when the network is asked for. The cell's `/tmp` is 256 MB. `rosapps_open_cell()` hands the engine's socket on 3, its page buffer on 4, descriptor 1 on 1 and a stderr pipe on 2. When the user opens a file beside a document, `rosapps_grant()` grants its folder as `/granted/N`, where N counts from 1 and is reused for the same folder. An engine whose program makes its own cell (`cell_own`) is started plainly, and the shell grants to its one child process, the cell. [ROSAPPS](../key/K14-rosapps.md#810-files-for-a-celled-engine) specifies this use.
- **The media helper.** `apps/rosapp/roslin-media.cpp` starts the media helper of !Movies in a `RISCOS_CELL_BOUND` cell whose root is the Mesa root (`$ROSLIN_GL_ROOT` or `/roslin/gl`). It needs cells, the helper, the Mesa root and a render node from `/dev/dri/renderD128` to `renderD135`. As root it makes a private copy of the node, owned by 200:200, in a folder under `/run`. As an ordinary user it uses the node, or `$ROSLIN_MEDIA_NODE` if that has the same device number. It binds the node as a device, an empty folder over `/run`, `/home` and `/root`, and `/host` optionally. It hands over descriptors 0 and 2, and gives an environment of its own in which `HOME`, `TMPDIR`, the caches and GStreamer's registry all lie in `/tmp`. The cell has no network, and its `/tmp` is 64 MB. With the word `mac` in place of a helper, in our QEMU on a Mac, it makes no cell. It hands its socket to roslin-init's service `roslin-media serve`, which uses the Mac's video hardware (`apps/rosapp/mac_media.h`).
- **Programs that start cells themselves.** !Browser's `hop` runs the web engine in one ([web and documents](M11-web-documents.md)), and !Postbag runs its mail engine in one. The archive reader, !Trammel's picture reader, the reader of 3D models (`declaritive/decl_3d_model.c`) and the finder of network printers (`libriscos/mdnscell.c`) each read a stranger's bytes in a cell. The service manager runs services in cells ([services](../key/K21-services.md)).

#### 3.1.9 The life of a cell

```mermaid
stateDiagram-v2
    [*] --> Porter : starter forks A
    Porter --> Building : A unshares and forks B
    Building --> Confined : B drops privileges and sets the filter
    Confined --> Running : C execs the program
    Building --> Failed : a step fails
    Confined --> Failed : exec fails
    Failed --> [*] : starter returns -1
    Running --> Ended : the program exits or dies
    Running --> Killed : A is killed, or a BOUND starter dies
    Ended --> [*] : B and A exit as the program did
    Killed --> [*] : the kernel ends every process in the cell
```

When A dies, B dies through `PR_SET_PDEATHSIG`. When B, process 1 of the PID namespace, dies, the kernel kills every process in the namespace.

### 3.2 Workers

The Worker pool runs computation jobs on threads of the program's own process. It does the work of BOX's shared Worker module. On ROSLIN there is no daemon, and nothing is shared between processes.

A kernel, in this library, is the function a job runs. It is either the built-in `mandel_row`, number 1, or a `worker_kernel_fn` that the program supplies. A [pollword](../glossary.md#p) is a 32-bit word that a program hands to Wimp_Poll, the call through which a task waits for events. A finished job adds 1 to its pollword, and Wimp_Poll returns event 13, `WR_POLLWORD`.

#### 3.2.1 Submitting and finishing a job

```mermaid
sequenceDiagram
    participant P as Program thread
    participant Q as Pool, under mu
    participant T as Pool thread
    participant W as Wimp_Poll
    P->>Q: worker_submit
    Q->>Q: start the pool on the first job
    Q->>T: signal work
    T->>T: run the kernel without the lock
    T->>Q: store results, then status
    Q->>Q: add 1 to the pollword
    T->>W: one byte to the wake pipe
    W-->>P: WR_POLLWORD
    P->>Q: worker_completed, worker_result
```

1. `worker_submit()` checks that there are 0 to 16 argument words, and that the argument pointer is not NULL when there are any. For the built-in kernel it requires kernel number 1 and at least 11 argument words, and checks the arguments, as [the kernel section](#323-the-mandel_row-kernel) describes. `worker_submit_fn()` refuses a NULL function with `WORKER_E_BADKERNEL`.
2. On the first job the pool starts, under the pool's mutex `mu`. It makes a wake pipe, non-blocking and close-on-exec, and starts one detached thread for each online processor but one, and at least one. If the pipe cannot be made or no thread starts, the call fails with `WORKER_E_NOTHREADS`.
3. If 4096 jobs are already held (queued, running, or finished and not yet read), the call fails with `WORKER_E_TOOMANY`. Otherwise the job gets the next handle, which is never 0, joins the job table and the back of the queue, and the call signals the condition variable `work`.
4. A pool thread waits while the queue is empty, or while the number of running jobs has reached a non-zero limit. It takes the front job, marks it running, releases the lock, sets its fault trap with `sigsetjmp()` and runs the kernel. The kernel gets a pointer to the job's cancel flag.
5. When the kernel returns, or when a fault brings the thread back to its trap, the thread takes the lock again. It stores the error and then the status: done for 0, cancelled for `WORKER_E_CANCELLED`, and failed for anything else. It adds the job to the order of finished jobs.
6. Still under the lock, it adds 1 to the pollword atomically and broadcasts `finished` and `work`. After releasing the lock it writes one byte to the wake pipe. A full pipe is ignored.
7. In a RISC OS program, `swi_poll()` in `libriscos/swix.c` has registered the pollword with `wimp_poll_word()` when Wimp_Poll's R0 has bit 22 set and R3 is not zero. It registers the word in R3 together with `worker_wake_fd()` and `worker_wake_drain()`. The poll returns `WR_POLLWORD`. The program sets the word to zero, calls `worker_completed()` until it returns 0, and calls `worker_result()` for each job.

The pollword is incremented under the lock so that `worker_cancel()` returns only after the increment. The program may then free the word.

#### 3.2.2 The life of a job

```mermaid
stateDiagram-v2
    [*] --> Queued : worker_submit
    Queued --> Running : a pool thread takes it
    Queued --> Cancelled : worker_cancel
    Running --> Done : the kernel returns 0
    Running --> Failed : an error or a fault
    Running --> Cancelled : the kernel sees the cancel flag
    Done --> [*] : worker_result without keep
    Failed --> [*] : worker_result without keep
    Cancelled --> [*] : worker_cancel forgets it
```

- `worker_cancel()` on a queued job removes it from the queue and marks it cancelled. On a running job it sets the cancel flag and waits on `finished` until the status changes. In every case it then forgets the job, so that its handle is then invalid. A job that has already finished is forgotten in the same way. It returns `WORKER_E_BADJOB` for an unknown handle.
- `worker_completed()` returns each finished job once, among those with the given pollword, or any finished job when the pollword is NULL.
- `worker_result()` gives a finished job's tag and eight result words, and forgets the job unless `keep` is set. For a failed job it returns the job's error if that lies within the Worker error range, and `WORKER_E_FAULT` otherwise. For a cancelled job it returns `WORKER_E_CANCELLED`. For a queued or running job it returns `WORKER_E_NOTDONE`.
- `worker_set_limit()` sets how many jobs may run at once. A value of 0 or less means no limit.

#### 3.2.3 The mandel_row kernel

The built-in kernel computes one row of the Mandelbrot set, with the argument and result layout of BOX's `mandel_row`.

| Argument word | Meaning |
|---|---|
| 0 | Address of the output buffer, one word per pixel |
| 1 | Width, 1 to 16384 pixels |
| 2 | Most iterations, 1 to 2^20 |
| 3 | Flags. Bits 0-1 are the output kind (3 is refused). Bit 2 (`MR_DOUBLES`) makes the coordinates doubles. No bit above bit 2 may be set |
| 4 | Address of the palette, used for output kind 2 |
| 5-6 | x0, the first point's real part |
| 7-8 | dx, the step between points |
| 9-10 | y, the imaginary part |

Each coordinate is a 32.32 fixed-point pair (the signed integer part, then the fraction over 2^32), or with `MR_DOUBLES` a double split into its low and high words. The buffer must be non-zero and 4-byte aligned. With output kind 2 the palette must be non-zero and aligned. The coordinates must be finite.

| Output kind | Pixel value |
|---|---|
| 0 | The iteration count, or the most iterations for a point inside the set |
| 1 | A smooth colour ramp `&00BBGGRR` with bailout 256, and 0 inside the set |
| 2 | `palette[n]`, and `palette[most iterations]` inside the set |

The bailout is 4 for kinds 0 and 2. The results are the total iterations as a 64-bit pair in words 0 and 1, the count of points inside the set in word 2, and the elapsed time in microseconds by `CLOCK_MONOTONIC` in word 3. The kernel reads the cancel flag every 64 pixels and returns `WORKER_E_CANCELLED` when it is set.

The buffer and palette are 32-bit addresses in argument words. The caller must therefore be a 32-bit-clean process.

#### 3.2.4 A fault in a job

Each pool thread has its own jump buffer, which is armed only while a kernel runs. The fault handler of `libriscos/lowmem.c` calls the weak function `worker_fault()` for a fault on a thread other than the program's own. If that thread is running a job, `worker_fault()` jumps back to the trap with `siglongjmp()`, and the job fails with `WORKER_E_FAULT`. The pool and the program continue. If the thread is not running a job, `worker_fault()` returns and the handler ends the program. A program built without lowmem has no such recovery.

#### 3.2.5 The Worker SWIs

`libriscos/swix_workers.c` answers BOX's Worker SWIs. It is in `lib.a`, and the list of `libriscos/swix_tables.c` registers them with `swix_register()` in every program, static or on `libroslin.so`.

| SWI | Number | Entry | Exit |
|---|---|---|---|
| Worker_Submit | &C0180 | R1 kernel, R2 arguments, R3 count, R4 pollword, R5 tag | R0 job |
| Worker_Status | &C0181 | R0 job | R0 status, R1 tag |
| Worker_Result | &C0182 | R0 job, R1 bit 0 keep | R0 tag, R1-R8 results |
| Worker_Cancel | &C0183 | R0 job | |
| Worker_Info | &C0184 | R0 = 0 reads. R0 = 1 sets the limit to R1 | R0 threads, R1 limit, R2 queued, R3 running, R4 300, R5 183 on aarch64 or 62 on x86_64 |
| Worker_Completed | &C0185 | R0 pollword or 0 | R0 job or 0 |
| Worker_ShareMemory | &C0186 | R0 = 0 with R1 start and R2 length, both non-zero | R0 = R1. R0 = 1 and R0 = 2 do nothing |
| Worker_LoadKernel | &C0187 | | Always `WORKER_E_NOKERNELS` |
| Worker_UnloadKernel | &C0188 | | Always `WORKER_E_BADKERNEL` |

Worker_Info and Worker_ShareMemory with any other reason give `WORKER_E_BADREASON`. Worker_ShareMemory with reason 0 and a zero start or length gives `WORKER_E_BADRANGE`. Before the pool starts, Worker_Info reports the number of threads the pool would start. R4 is the interface version and R5 is the ELF machine number.

### 3.3 Archives

On RISC OS an image filing system makes an archive file look like a directory. FileSwitch, RISC OS's file switch, calls into it through its image entries: Open, GetBytes, Close, File and Func. On ROSLIN the archive library does this work, with a reader in a cell. A path that passes through an archive file is split into the archive's path and an inner name. The inner name is the RISC OS form of the object's name inside the archive, such as `docs.big/bin`. An empty inner name means the archive's root.

#### 3.3.1 The dispatch

`libriscos/os.cpp` holds one pointer to a registered library. `arccell.c` registers its eight functions from a constructor when the program starts. Without a registered library every call fails with `This program has no archive library`, or on the Mac with `Archives are not read on the Mac: the archive library needs memory below 2 GB`.

`ro_archive_split()` splits a path in these steps.

1. It requires an absolute path.
2. It checks each prefix of the path in turn with `stat()`. A prefix that does not exist may still match a typed name, so `a` may be `a,a91`.
3. The first prefix that is not a directory must be a regular file whose file type the library accepts as an archive.
4. The rest of the path is the inner name. Its trailing `/` is removed, and `/` and `.` are swapped, so that Linux separators become RISC OS separators.

#### 3.3.2 The archive reader

An archive is a stranger's file and SparkFS is C of the 1990s, so no program that uses archives runs it. `libriscos/arccell.c`, which the Filer and `!Ferry` link, starts `roslin-archive` for each archive in use, in a [cell](#31-cells) with no network, an empty root and no Home (`RISCOS_CELL_BOUND`, no binds, 768 MB of address space). It opens the archive itself, as the user, and hands over that descriptor (4) and a socket (3); for writing only when something is to be written. `libriscos/arcwire.h` gives the messages: a greeting with the archive's leaf name, type and date, then questions and answers. The reader is looked for beside the program and in `/roslin/bin`, never along PATH.

Up to 8 readers run at once; the one longest unused makes way. A reader is stopped and another started when the archive's modification time, inode, device or size has changed.

The program's side takes the reader to be the stranger's:

- An answer's kind, count and length must be what the question may have.
- A name in a list must be one leaf in RISC OS form that stays in the directory it is copied to. `//` (Linux's `..`), `/`, `^`, `$`, `@`, `%`, `&` and `\` alone, a name with a `.` in it (Linux's `/`) or a control character, and an empty name are left out of the list. The call still succeeds, and its error text then says how many were left out, so that a program copying a directory out does not call it whole.
- A file may not be longer than its entry said, as programs make room by the entry.
- A long job must say once a second that it goes on. A reader silent for 30 s, or working for 600 s, is stopped.
- A reader that dies or lies gives an error on that question. One that had ended since its last answer is started again, once, for a question that changes nothing.

The Filer and `!Ferry` check each name again before they write a file, and open it so that a link is not followed. Both copy a directory out with everything in it, go on past an object that cannot be copied, and say that some was left out.

SparkFS is David Pilling's image filing system for RISC OS, with ten codecs: Zip, Tar, Spark, Lzh, ARJ, Cabinet, CPIO, Zoo, StuffIt and PackDir. Zip and Tar are read and written. Spark and PK arc, ArcFS, LHA, ARJ, Zoo, StuffIt, Cabinet, cpio and PackDir are read only. The build stages its C sources, which were written for 32-bit RISC OS, with `tools/sparkfs-stage.py`, which also applies our mends, `rlib/sparkbox/patches/hardening.patch`: the published sources trust an archive's lengths, offsets and tables, and `tests/arcfuzz` found where. The sources in `third_party` stay as published. Each source is compiled with `rlib/sparkbox/prefix.h` included first. That header makes `long` an `int`, packs structures to 4 bytes and defines RISC OS's compiler macros in place of Linux's. [Build and test](../key/K20-build-test.md) describes the staging.

SparkFS keeps pointers in `int` and expects RISC OS's memory. Its static data lies in the program's image, which a static Linux program has at 16 MB. `sparkbox.c` gives it the rest of its memory below 2 GB, mapped with `MAP_FIXED_NOREPLACE|MAP_NORESERVE` when the reader starts:

| Region | Address | Size |
|---|---|---|
| Heap | 0x60000000 | 192 MB |
| Stack of the low thread | 0x6C000000 | 4 MB, with a 64 KB no-access guard at the bottom |
| Dynamic area | 0x70000000 | at most 128 MB |

If any mapping fails the reader ends, and the program's call fails.

The heap is a first-fit allocator with an address-ordered free list and a 16-byte header. A block is split when at least 64 bytes remain, and free blocks are joined. The build renames SparkFS's `malloc()`, `free()`, `calloc()` and `realloc()` to these functions. `sbx_malloc()` refuses a request larger than the heap, `sbx_calloc()` checks for overflow, and `sbx_realloc()` never shrinks a block.

The whole reader runs on one thread, whose stack lies in the low region. In the program a mutex lets one calling thread in at a time.

#### 3.3.3 Opening an archive

```mermaid
sequenceDiagram
    participant C as Caller
    participant A as arccell.c
    participant R as roslin-archive, in a cell
    participant S as SparkFS
    C->>A: ro_archive_list
    A->>A: find the archive's reader, or open the archive and start one
    A->>R: greeting, then the question
    R->>S: Func 21, a new image, the first time
    R->>S: Func 15, repeatedly
    S-->>R: entry records
    R-->>A: answer
    A->>A: check it, leave out names that do not stay
    A-->>C: entries, caller frees them
```

1. The reader first initialises SparkFS. It runs the commands `SparkFSImage 1`, `SparkFSTruncate 255`, `SparkFSBuffers 32` and `SparkFSMemory 0K 32768K`, initialises each codec, and sets StuffIt to read the data fork. Codec errors are logged only under `ROSLIN_SWI_TRACE`.
2. The archive must be a regular file of at most 4 GB. Otherwise the error is `Archive '%s' not found`, or that it is too large.
3. The reader calls image entry Func 21 with a handle for the archive's file and a buffer size of 1024. The image handle comes back in R1.
4. A question that writes needs the archive open for writing. A reader that has it for reading only is stopped, and another is started.
5. After any write, directory creation or deletion, the reader closes the image with Func 22 before it answers. The archive on disc is complete when the call returns.

A directory listing calls image entry Func 15 repeatedly. R1 holds the name, R2 a 16 KB buffer, R3 the count of 32 entries, R4 the position, R5 the buffer size and R6 the image handle. Each record is five words (load, exec, length, attributes and type) followed by the name, ended by a zero byte and padded to 4 bytes. The calls go on until the position comes back as -1, or until a call returns no entries and leaves the position unchanged.

To read one catalogue entry (`ro_archive_info()`), the library calls image entry File 5. An object type of 0 gives 0xD6, `'%s' not found in the archive`. The entry's name is the leaf of the inner name.

To read a file, the library asks image entry File 5 for the object's catalogue entry, which must report type 1, a file. It opens the object with R0 0, R1 the name and R3 200, which returns a handle, a buffer unit (1024 by default) and an extent. It reads whole units in parts of up to 64 KB into the low heap, closes the object, and answers with the bytes, which the program's side puts in an ordinary `malloc()` buffer for the caller. A failed allocation gives an error that says so.

To write a file, the library copies the bytes into the low heap and calls image entry File 0 with the name, the load and exec words, and the start and end of the bytes. To make a directory it calls File 8, and to delete an object it calls File 6. Each of the three then closes the image, as step 5 describes, whether or not the entry gave an error.

#### 3.3.4 SWIs that SparkFS makes

SparkFS makes RISC OS SWIs. No other file, directory or program can be reached by them. The build renames `_swix()`, `_swi()`, `_kernel_swi()`, `_kernel_osfile()`, `_kernel_oswrch()` and `_kernel_last_oserror()` to functions in `sparkbox.c`, which answer them as follows.

| SWI | Answer |
|---|---|
| &445C0 to &445FF | Passed to `SparkFS_swi()`, through which codecs register |
| OS_FSControl 12, 14, 16, 36 | Accepted |
| OS_FSControl 35 | Records the image type in R1, up to 64 types. This is how `ro_archive_type()` knows an archive type |
| OS_FSControl 37 | Copies the name back unchanged |
| OS_Args 7 | The RISC OS name of an open image's file, or 0xDE `Channel` |
| OS_ReadVarVal | 0x124, `System variable not found` |
| OS_Byte 161 | Returns 0 |
| OS_ReadMemMapInfo | Page size 4096, and the dynamic area's maximum divided by 4096 |
| OS_ReadDynamicArea | Returns 0, 0 |
| OS_DynamicArea 0, 1, 2 | Creates, deletes or reads the one area, number 256, at 0x70000000, whose maximum is the smaller of R5 and 128 MB (128 MB when R5 is -1). A second create gives 0x1E6 |
| OS_ChangeDynamicArea | Area 256 only, and any other area gives 0x1E6. Growing past the maximum gives 0x1C0, `Unable to move memory` |
| OS_AddCallBack, OS_RemoveCallBack | Up to 16 callbacks, run after each image entry |
| OS_Claim, OS_Release, OS_CallEvery, OS_RemoveTickerEvent, OS_ServiceCall | Do nothing |
| MimeMap_Translate (&50B00) with R0 = 3, R2 = 0 | Maps an extension to a file type through the table in `libriscos/exttypes.h`, else 0x1E6 `No mapping` |
| OS_Find, OS_GBPB, OS_File 5 and 17, the other OS_Args | On the archive's own file, by its descriptor. Any other name is not found |
| OS_Word 14,3, OS_ConvertDateAndTime | The time in UTC, and a date's parts |
| MessageTrans_ErrorLookup | A plain sentence for the code's error number |
| Anything else | 0x1E6 `SWI &... is not in the archive reader` |

`sbx_swix()` supports input registers only, and a register mask above 0x3FF gives an error. `sbx_swi()` aborts the program.

#### 3.3.5 Archives from RISC OS programs

`libriscos/swix_fs.c` lets a RISC OS program use names inside archives.

1. For an OS_File or OS_Find name that does not resolve to a Linux file, and for an OS_GBPB 10 name that is not a Linux directory, `in_archive()` converts the name with `ro_host_path()` and tries `ro_archive_split()`. OS_File and OS_Find use the archive only when the inner name is not empty.
2. If that fails, it treats the name as RISC OS form. It takes the longest existing directory prefix, then walks the `.`-separated parts, with `/` standing for `.`. It tries typed names of the form `name,xxx`, until it finds a regular file of an archive type.
3. OS_GBPB 10 (read directory entries) writes records of 20 bytes plus the name, padded to 4 bytes, from the position in R4 for R3 entries. It sets R3 to the number of records written and R4 to the next position, or -1 at the end. It stops early when the next record would not fit the buffer size in R5. A listing that fails gives 0xD6 with the library's text.
4. OS_Find on an archive member opens it for reading only. It reads the whole file into memory and opens it with `fmemopen()`. An empty file opens `/dev/null`. The handle comes from the same table of 64 slots as ordinary files, numbered 1 to 63. A member that is not found gives 0xD6 `File '%s' not found` when bit 3 of R0 is set, and a handle of 0 otherwise.

| OS_File reasons | Work |
|---|---|
| 0, 10 | Save. Reason 10 takes the file type from R2 and stamps the load and exec words with the current time in centiseconds since 1900 |
| 5, 13, 17, 20, 21, 23 | Read the catalogue entry. An object that is not found gives an object type of 0 |
| 6 | Delete, and return the object's catalogue entry |
| 8 | Make a directory, unless the object exists |
| 12, 14, 16, 255 | Load at the address in R2. Reasons 16 and 255 with a non-zero low byte in R3 ask to load at the file's own address, which is refused |

R0 holds the object type, 1 for a file and 2 for a directory. R2 to R5 hold the load word, the exec word, the length and the attributes. R6 holds the file type: 0x1000 for a directory, the type in the load word when the load word's top 12 bits are 0xFFF, and &FFD otherwise.

### 3.4 Spelling

The spelling library answers the SWIs of ImpressionSpell, the RISC OS spelling module, which StrongED calls. It checks words and gives suggestions with roslin-lang, the checker that every ROSLIN program uses ([K04](../key/K04-libriscos-os.md) 8.15).

#### 3.4.1 The word list

The word list is roslin-lang's, for the English chosen in `Choices.Language`. `ro_spell_ready()` asks roslin-lang for one common word, and returns -1 when there are no word lists.

#### 3.4.2 Checking and suggesting

A word is known when it is in the ignore list, or in one of the user dictionaries 1 to 8, or when roslin-lang knows it. The ignore list and the dictionaries are compared without regard to case.

`ro_spell_suggest()` has two modes.

- **Typo** (Spell_Typo) gives roslin-lang's suggestions, best first.
- **Fuzzy** (Spell_Fuzzy) gives the same list without its first word.

Up to 16 are written to the caller's buffer, as many as fit, each ended by the given terminator, which is CR for the SWIs. The call returns the number of bytes used.

A word added with Spell_AddWord, and every word of a dictionary that is loaded, is also learnt by roslin-lang, so every program knows it. A word given to Spell_AddToIgnore is ignored by roslin-lang too, until the program ends.

#### 3.4.3 User dictionaries

A user dictionary is a file of type &D84, laid out exactly as RISC OS 5.30's ImpressionSpell lays it out.

| Offset | Size | Content |
|---|---|---|
| 0 | 12 bytes | The dictionary's name in upper case, ended by a zero byte when it is shorter than 12 characters |
| 12 | 4 bytes | The lowest offset that any list uses |
| 16 | 12 bytes | `ForeignUDict` |
| 28 | 26 × 4 bytes | One offset for each letter's list, or 0 for none |

The file's size is a multiple of 8192 bytes. Each list holds the words that start with its letter, without that letter, in upper case and sorted. Words are separated by byte 2, and the last word is ended by byte 1. Lists are packed downward from the end of the file in the order in which their letters were first used. The file's last byte stays 0.

Loading converts the name with `ro_file_path()`, reads up to 1 MB into a static buffer, and requires at least 132 bytes with `ForeignUDict` at offset 16. A dictionary of the same name that is already loaded is reused, and the file's words are added to it. The name comes from offset 0, cut at a CR, or else from the leaf name up to `,`. The letter order is rebuilt from the offsets, highest first. Words are lower-cased with their first letter put back, and one-letter entries are skipped.

Saving sorts the words without regard to case, records the letter order, packs the lists from the top, writes the lowest offset at 12, and writes the whole file. Words of one letter, and words that do not start with a letter, are not written. The name is written in upper case, cut to 12 characters. Saving converts the path with `ro_host_path()`, and adds `,d84` to the Linux path if the leaf name has no `,`.

#### 3.4.4 The Spell SWIs

`libriscos/swix_spell.c` registers these SWIs from a constructor, as StrongED 4.70a22 calls them.

| SWI | Number | Entry | Exit |
|---|---|---|---|
| Spell_Typo | &80080 | R0 word, R1 buffer, R2 buffer size | R3 bytes used |
| Spell_Fuzzy | &80082 | R0 word, R1 buffer, R2 buffer size | R3 bytes used |
| Spell_CheckWord | &80083 | R0 word | R0 non-zero if the word is known |
| Spell_AddWord | &80084 | R0 word, R1 user dictionary number | |
| Spell_CreateUser | &80088 | R0 name | R0 dictionary number |
| Spell_LoadUser | &80089 | R0 file name | R0 dictionary number |
| Spell_GetDictionaryName | &8008D | R0 dictionary number | R0 address of the name, or -1 |
| Spell_AddToIgnore | &80091 | R0 word | |
| Spell_ImpressionInfo | &80095 | | |
| Spell_SaveDictionaryWithPath | &80098 | R0 dictionary number or name, R1 file name | |

Spell_GetDictionaryName returns the address of the dictionary's name cut to 32 bits, or -1. Spell_SaveDictionaryWithPath takes in R0 either a number from 1 to 8 or a dictionary's name, matched without regard to case. Spell_ImpressionInfo does nothing and returns no error. Spell_CreateUser returns the number of an existing dictionary of the same name.

### 3.5 Automation

Automation lets a script reach a document that someone has open in a ROSAPPS shell. A ROSAPPS shell is the generic application that hosts an engine process, as [ROSAPPS](../key/K14-rosapps.md#57-the-automation-socket) describes. `libriscos/riscos_automate.h` fixes the names and the line protocol. `libriscos/riscos_automate.hpp` is the server. Each shell runs it through `apps/rosapp/automate.inc`, and !Draft, which is not a ROSAPPS shell, runs it too. Tcl's `rosapps` package is the client, in `apps/tcl/roshost.cpp`.

#### 3.5.1 Names

- The automation directory is the wimpd socket path with `.auto` added. The wimpd socket path is `$ROSLIN_WIMPD`, or `/run/roslin/wimp/sock` on Linux (`/tmp/roslin-wimpd.sock` on the Mac, which has no `/run`) when that is unset or empty.
- `automate_dir()` names the directory, and makes it with mode 0700 when asked. It accepts the directory only when `lstat()` shows a directory, not a link, owned by the effective user, with no group or other permission bits.
- `automate_socket()` names a shell's socket `<dir>/<pid>.sock`. The name must be shorter than 100 bytes, because a socket name must fit `sockaddr_un`, which holds 104 bytes on the Mac.

#### 3.5.2 The protocol

Each line ends with a newline. A tap or rec line may arrive between a request and its answer.

| Request | Answer |
|---|---|
| `list` | `doc K WINDOW STATE APP` for each document, then `end`. K is the document's number in the shell, WINDOW its Wimp handle, STATE 1 when its engine runs or 2 when it has ended (or has no session), and APP the shell's application name |
| `command K LINE` | Sends LINE to document K's engine as if from the shell, without recording it. Answers `ok` |
| `tap K 1` or `tap K 2` | Starts tapping with 1, and stops with any other value. Answers `ok`. While on, each line the shell takes from K's engine arrives as `tap K LINE` |
| `record K 1` or `record K 2` | Starts recording with 1, and stops with any other value. Answers `ok`. While on, each line the shell sends K's engine arrives as `rec K LINE` |
| `last K KIND` | `last LINE`, the engine's most recent line of that kind (props, doc, title, modified or inspect), or `none` |

A document that does not exist, or that has no engine session, gives `error no such document`, or `none` for `last`. Any other request word, for a document that exists, gives `error not a request`.

While the screen is locked, every request is answered `error the screen is locked`, and no tap or rec line is sent. The server reads the lock's state from the file that `ROSLIN_LOCK_STATE` names, at most four times a second. Without that file the screen counts as open.

#### 3.5.3 The server in a shell

```mermaid
sequenceDiagram
    participant T as Tcl script
    participant S as Shell, poll thread
    participant E as Engine
    T->>S: connect to pid.sock
    S->>S: check SO_PEERCRED uid
    T->>S: list
    S-->>T: doc lines, end
    T->>S: tap 1 1
    S-->>T: ok
    E->>S: a line
    S-->>T: tap 1 LINE
    T->>S: command 1 LINE
    S->>E: LINE, not recorded
    S-->>T: ok
```

1. Once the shell is a Wimp task, `auto_start()` makes the directory with `automate_dir()`. It removes any old socket of its name, binds a new one, sets its mode to 0600 and listens with a backlog of 4. The socket is non-blocking and close-on-exec. The shell registers `line_sent()` (`apps/rosapp/keep.inc`) with `rosapps_on_send()`, so that it sees each line the program sends an engine. `line_sent()` passes each line to `auto_sent()`, but for the lines that keep a copy of unsaved work. It registers its listening descriptor with `wimp_poll_word()`, so that a connection wakes Wimp_Poll. If the directory is refused or any of these steps fails, the shell runs without automation.
2. On `WR_POLLWORD` or `WR_NULL` the shell runs `auto_service()`. It accepts every pending connection. It refuses a peer whose user, by `SO_PEERCRED` (`getpeereid()` on the Mac), is not its own, and refuses more than 8 clients. It makes each accepted socket non-blocking and close-on-exec, and registers it with `wimp_poll_word()`, so that a request also wakes Wimp_Poll.
3. It reads lines from each client, removes a trailing CR and handles each request. A client that sends more than 1 MB without a newline is dropped, and so is a client that closes its end.
4. Each line the shell takes from an engine goes to the clients tapping that document. Each line the program sends an engine goes to the clients recording it.
5. Writes are non-blocking. A write that would block is retried up to 200 times with 1 ms pauses, about 0.2 s in all. A client that still does not read is marked dead and dropped, so that it cannot hold up the shell. Dead clients are removed at the end of `auto_service()`.
6. `auto_stop()` removes the poll words, closes every socket and removes the socket's name.

#### 3.5.4 The client in Tcl

Tcl reaches the shells through its ROSApps SWIs, which [language runtimes](M08-languages.md) describe. ROSApps_Enumerate (&C0207), ROSApps_Command (&C0208), ROSApps_Tap (&C0209) and ROSApps_Record (&C020A) work over the sockets. ROSApps_Last (&C020B) works on a session of Tcl's own or on a remote one.

1. ROSApps_Enumerate with R0 = 0 checks the directory with `automate_dir()`, lists the `<pid>.sock` names in it, and connects to each shell it is not already connected to. It removes a socket whose connection is refused with `ECONNREFUSED`, because its shell has gone. It sends `list` to each shell and records the documents. Each later call with the context from the previous call gives the next document: R1 its session number, R2 its window, R3 its state and R4 its application's name. R0 is -1 when there are no more.
2. A remote document's session number is 0x1000 plus its index in the client's list of every document it has seen. The number is stable for the life of the tclsh process. ROSApps_Last treats a session number below 0x1000 as one of Tcl's own sessions.
3. The client waits at most 2 s for an answer, pumping the socket 50 ms at a time. It retries a send for up to 2 s.
4. Tap and rec lines are queued per connection, and ROSApps_Tap and ROSApps_Record with R1 = 0 read them. Stopping a tap or a recording empties that document's queue.

A cell cannot see the automation directory, because it has a root of its own.

### 3.6 The fault identifier

A build ID is the GNU ELF note that names a build, added at link time (see [build ID](../glossary.md#b)). `libriscos/faultid.h` writes a program's build ID and image offsets into its fault lines. An offset is a fault address minus the start of the loaded image, so it does not depend on where the image was loaded. `tools/symbolise.sh` turns an ID and offsets into function, file and line, using the debugging data that [build and test](../key/K20-build-test.md) keeps under `out/<cpu>/debug/.build-id`.

Every function is `static` and lives in the header, so that `lowmem.c`, `runarm32.c` and the tests need no library. The functions used on the signal path use no stdio and no heap. `faultid_line()` and the working `faultid_install()` exist only on Linux, in a file built with `_GNU_SOURCE` or as C++. On the Mac `faultid_install()` installs nothing, and `faultid_where()` and `faultid_of_file()` write nothing.

1. `faultid_install(name)` keeps up to 47 characters of the name, and installs `faultid_line()` with `SA_SIGINFO` for `SIGSEGV`, `SIGBUS`, `SIGILL`, `SIGFPE` and `SIGABRT`. It does so only where the current handler is `SIG_DFL` without `SA_SIGINFO`, so that lowmem's handler and a sanitizer's handler stay in place. `wimp_initialise()` calls it with the task's name, and wimpd calls it with `wimpd`.
2. On a fault, `faultid_line()` takes the program counter from the signal context: `pc`, with `x30` as the caller, on aarch64, and `RIP` on x86_64. It writes `<name>: signal NN at pc &PC, address &ADDR:`, where NN is the signal number in two digits and the addresses are in lower-case hexadecimal, then the output of `faultid_where()` to descriptor 2. When the program has a debug channel (`libriscos/riscos_debug.h`), it writes the same line there after the word `signal` and the number. It then restores `SIG_DFL` and raises the signal again, so that the program ends as it would have.
3. `faultid_image()` walks the program headers from `getauxval(AT_PHDR)`, taking the load bias from `PT_PHDR`. The image spans the `PT_LOAD` segments, with its start rounded down to 4 KB. The build ID is the first `NT_GNU_BUILD_ID` note (type 3, name `GNU`) in a `PT_NOTE` segment.
4. `faultid_where()` writes ` build <hex>`, or ` build none`, then ` offsets`. It writes each non-zero address as ` &<offset>` when it lies inside the image, and as ` (&<address>)` otherwise.

An example of the identifier's part of a line is `build 40f76ce046708973ea3943745e4aad2d38125dfa offsets &117b30 &1180aa`.

`faultid_of_file()` reads the build ID of an ELF64 file as hexadecimal text. It reads up to 1024 bytes of each `PT_NOTE` segment in turn, and stops at the first build ID that fits the caller's buffer. It returns 1 when it finds one and 0 otherwise. It is not safe in a signal handler. `libriscos/rosapps.cpp` uses it to add the engine's build ID, or `(no build ID)`, to the report of an engine that ended.

## 4. Requirements

### 4.1 Cells

- **M16-R01** `riscos_cell_spawn()` shall start the program in new mount, PID, IPC and UTS namespaces, and in a new network namespace unless `RISCOS_CELL_NET` is set.
- **M16-R02** A cell made by a starter that is not root shall be made in a new user namespace that maps only the starter's own user and group.
- **M16-R03** A cell made by root shall run its program as user 200 and group 200.
- **M16-R04** The program in a cell shall have an empty bounding set, no capabilities and `no_new_privs` set.
- **M16-R05** A cell's root shall be read-only, and shall hold only the given root's entries, the given binds, `dev`, `proc`, `tmp` and, with grants, `granted`.
- **M16-R06** Every bind into a cell shall be `nosuid`, and a writable bind shall also be `noexec`.
- **M16-R07** The program in a cell shall hold only the descriptors named in its `riscos_cell`, with 0, 1 and 2 open on `/dev/null` when they are not named.
- **M16-R08** The program in a cell shall have exactly the environment given, or `PATH=/bin`, `HOME=/` and `TMPDIR=/tmp` when none is given.
- **M16-R09** The seccomp filter shall end the cell on a module, reboot, kexec, swap, clock or `acct` call, and on a mount or namespace call unless `RISCOS_CELL_NEST` is set.
- **M16-R10** With `RISCOS_CELL_QUIET`, a call that would end the cell shall instead fail with `EPERM`.
- **M16-R11** The filter shall refuse `ptrace`, `process_vm_readv`, `process_vm_writev`, the key calls, `perf_event_open`, `userfaultfd`, `kcmp`, `bpf` and the `TIOCSTI` ioctl with `EPERM`.
- **M16-R12** The filter shall answer `clone3` with `ENOSYS`.
- **M16-R13** The process number that `riscos_cell_spawn()` returns shall exit with the program's exit status, or die by the signal that ended the program.
- **M16-R14** When the cell cannot be made, `riscos_cell_spawn()` shall return -1 with `errno` set, shall not run the program, and `riscos_cell_why()` shall name the failed step.
- **M16-R15** A cell with `RISCOS_CELL_BOUND` shall end when its starter ends.
- **M16-R16** Killing the process that `riscos_cell_spawn()` returned shall end every process in the cell.
- **M16-R17** `riscos_cell_grant()` shall attach the folder read-only, `nosuid`, `nodev` and `noexec` at `/granted/NAME`, for root and for the ordinary user that made the cell, and shall refuse a name that is empty, holds `/` or starts with `.`.
- **M16-R18** `riscos_cell_helper()` shall give the helper only the CA bundle at `/ca-bundle.txt` and, with the network, the name-lookup files.
- **M16-R19** On a system without cells, `riscos_cell_kind()` shall return 0 and `riscos_cell_spawn()` shall start the program with the same descriptors and environment.

### 4.2 Workers

- **M16-R20** The Worker pool shall start, on the first job, one thread for each online processor but one, and at least one.
- **M16-R21** Jobs shall start in the order in which they were submitted.
- **M16-R22** No more jobs than the limit set by `worker_set_limit()` shall run at once, when the limit is greater than 0.
- **M16-R23** `worker_submit()` shall refuse a job with `WORKER_E_TOOMANY` while 4096 jobs are held.
- **M16-R24** A finished job shall store its results before its status, and shall add 1 to its pollword before it writes a byte to the wake pipe.
- **M16-R25** A fault in a job's kernel shall fail that job with `WORKER_E_FAULT`, and the pool and the program shall continue.
- **M16-R26** `worker_cancel()` shall return only after a running job has stopped, and the job's handle shall then be invalid.
- **M16-R27** The `mandel_row` kernel shall refuse a width outside 1 to 16384 or a most-iterations value outside 1 to 2^20 with an error.
- **M16-R28** Worker_LoadKernel shall always fail with `WORKER_E_NOKERNELS`.

### 4.3 Archives

- **M16-R29** `ro_archive_split()` shall split an absolute path at the first part that is a regular file of an archive type, and shall give the rest as a RISC OS name.
- **M16-R30** SparkFS shall run only in `roslin-archive`, on its one thread, in a cell with no network and no files but the archive, given as a descriptor. One reader shall read one archive.
- **M16-R31** SparkFS's heap, stack and dynamic area shall lie below 2 GB, and every call shall fail with an error when they cannot be mapped.
- **M16-R51** The program's side shall believe nothing the reader says beyond [the checks](#332-the-archive-reader): it shall leave out of a list any name that is not one leaf that stays in its directory, and shall refuse a file longer than its entry.
- **M16-R52** A reader that dies, lies or is silent shall cost the program an error, never a fault or an endless wait.
- **M16-R32** After an archive write, directory creation or deletion returns, the archive file on disc shall hold the change.
- **M16-R33** A reader shall be started again, and its image opened again, when its file's modification time, inode, device or size has changed.
- **M16-R34** OS_Find on an archive member shall open it for reading only.
- **M16-R35** An OS_File reason not listed in [the archive reasons](#335-archives-from-risc-os-programs) shall fail with error 0x1E6 on a name inside an archive.

### 4.4 Spelling

- **M16-R36** The spelling library shall take its word list and its suggestions from roslin-lang.
- **M16-R37** `ro_spell_check()` shall accept a word in the ignore list, in a user dictionary or in roslin-lang's word list, whatever its case.
- **M16-R38** `ro_spell_suggest()` shall give at most 16 suggestions, best first.
- **M16-R39** Saving a user dictionary that was loaded from an ImpressionSpell file shall give the same file, byte for byte.
- **M16-R40** A saved user dictionary shall be a multiple of 8192 bytes, with `ForeignUDict` at offset 16.

### 4.5 Automation

- **M16-R41** A shell shall use the automation directory only when it is a directory, not a link, owned by the effective user, with no group or other permissions.
- **M16-R42** A shell's automation socket shall have mode 0600.
- **M16-R43** A shell shall refuse a connection from a process of another user.
- **M16-R44** A shell shall hold at most 8 automation clients.
- **M16-R45** A shell shall drop a client that does not read within about 0.2 s, and shall not wait longer for it.
- **M16-R46** Lines sent with `command` shall not be sent to recording clients.
- **M16-R47** A shell shall remove its automation socket when it stops.
- **M16-R53** While the screen is locked, a shell shall refuse every automation request and shall send no tap or rec line.

### 4.6 The fault identifier

- **M16-R48** A fault line shall carry the program's build ID, or `build none`, and each address as an offset into the image or, outside it, as an absolute address.
- **M16-R49** `faultid_install()` shall not replace a handler that is already installed.
- **M16-R50** After writing a fault line, `faultid_line()` shall re-raise the signal with its default action.

## 5. Interfaces

### 5.1 Provided

#### 5.1.1 Cells

| Interface | Kind | Description |
|---|---|---|
| `riscos_cell_spawn(cell, prog, argv)` | C function | Starts PROG in a cell and returns a process number, or -1 |
| `riscos_cell_grant(pid, folder, name)` | C function | Attaches FOLDER read-only at `/granted/NAME`. Returns 0 or -1 |
| `riscos_cell_why()` | C function | This thread's text for the last failure, for a log only |
| `riscos_cell_kind()` | C function | 0 for no cells, 1 for user namespaces, 2 for root with user 200 |
| `riscos_cell_net_binds(out)` | C function | Fills up to 3 name-lookup binds. Its strings are this thread's, valid until the next call |
| `riscos_cell_helper(name, prog, argv, fds, nfds, flags)` | C function | Starts a network helper in a cell |
| `RISCOS_CELL_UID`, `RISCOS_CELL_GID` | Constants | 200 |

The `struct riscos_cell` fields are:

| Field | Meaning |
|---|---|
| `name` | A name for log lines |
| `flags` | The cell flags below |
| `root` | A directory whose entries become the read-only root, or NULL for an empty root |
| `binds`, `nbinds` | What else the cell sees |
| `fds`, `nfds` | The descriptors handed over, as pairs of `from` and `to` |
| `env` | The whole environment, or NULL |
| `cwd` | The working directory in the cell, or NULL for its root |
| `tmp_mb` | The size of `/tmp` and of `/dev/shm` in megabytes, with 0 meaning 64 |
| `uid`, `gid` | For a cell made by root, its user and group, with 0 meaning `RISCOS_CELL_UID` and `RISCOS_CELL_GID` |
| `memory`, `files` | The program's `RLIMIT_AS` in bytes and `RLIMIT_NOFILE`, with 0 meaning none set |

| Cell flag | Value | Meaning |
|---|---|---|
| `RISCOS_CELL_NET` | 1 | The cell has the machine's network |
| `RISCOS_CELL_NEST` | 2 | The program may make namespaces and mounts inside the cell |
| `RISCOS_CELL_QUIET` | 4 | A forbidden call fails, and the cell goes on |
| `RISCOS_CELL_INSIDE` | 8 | PROG is a path inside the cell's root |
| `RISCOS_CELL_GRANTS` | 16 | Folders may be granted while the cell runs |
| `RISCOS_CELL_BOUND` | 32 | The cell ends when its starter ends |
| `RISCOS_CELL_GROUP` | 64 | The cell is a process group of its own, which the starter signals to stop it. The porter and the cell's process 1 ignore `SIGHUP`, `SIGINT`, `SIGQUIT` and `SIGTERM`, so that the program alone takes them |

| Bind flag | Value | Meaning |
|---|---|---|
| `RISCOS_BIND_RW` | 1 | Writable, and never executable |
| `RISCOS_BIND_OPTIONAL` | 2 | Left out without error if the source does not exist |
| `RISCOS_BIND_DEVICE` | 4 | The source is a device node |
| `RISCOS_BIND_LINK` | 8 | Nothing is bound: the place becomes a symbolic link to the source |
| `RISCOS_BIND_EMPTY` | 16 | Nothing is bound: an empty folder hides what the root has at the place. Later binds may go inside it |
| `RISCOS_BIND_OWNED` | 32 | With `RISCOS_BIND_RW`, for a cell made by root: an idmapped mount through which the folder's owner is shown to the cell as its own user, and what the cell makes there is the owner's. With `RISCOS_BIND_DEVICE`, for a cell made by root: a node of the cell's own for the same device, which its user may open. A cell made by an ordinary user gets a plain bind of the device |
| `RISCOS_BIND_SAME` | 64 | The source is written `N:PATH`, where N is a descriptor of the starter's, open on what it found at PATH. It is bound only if PATH still leads to that file or folder. Otherwise the cell is not made |

The fields `uid`, `gid`, `memory` and `files`, and the flags `RISCOS_CELL_GROUP`, `RISCOS_BIND_EMPTY`, `RISCOS_BIND_OWNED` and `RISCOS_BIND_SAME`, are used by the service manager ([services, the firewall and the BEAM runtimes](../key/K21-services.md)). !Browser also uses `RISCOS_BIND_EMPTY` and `RISCOS_BIND_OWNED`, and !Postbag uses `RISCOS_BIND_OWNED`.

#### 5.1.2 Workers

| Interface | Kind | Description |
|---|---|---|
| `worker_submit()`, `worker_submit_fn()` | C functions | Submit a job with a built-in kernel or a program's function |
| `worker_status()`, `worker_result()`, `worker_cancel()`, `worker_completed()` | C functions | Follow and finish jobs |
| `worker_info()`, `worker_set_limit()` | C functions | Read the pool's counts and set the limit |
| `worker_wake_fd()`, `worker_wake_drain()` | C functions | The wake pipe's read end (-1 before the first job), and the function that empties it |
| `worker_error_message()` | C function | The text of an error |
| `worker_fault()` | C hook | Called by lowmem's fault handler on a non-program thread |
| Worker_Submit to Worker_UnloadKernel, &C0180 to &C0188 | SWIs | See [the Worker SWIs](#325-the-worker-swis) |

Every call returns 0 or `WORKER_ERRBASE` (0xC0180) plus an error code:

| Code | Name | Code | Name |
|---|---|---|---|
| 0 | `BADJOB` | 8 | `BADRANGE` |
| 1 | `BADKERNEL` | 9 | `BADPOLLWORD` |
| 2 | `BADARGS` | 10 | `NOTHREADS` |
| 3 | `BADBUFFER` | 11 | `BADREASON` |
| 4 | `NOTDONE` | 12 | `NOTWINDOW` |
| 5 | `CANCELLED` | 13 | `NOSPACE` |
| 6 | `FAULT` | 14 | `BADCODE` |
| 7 | `TOOMANY` | 15 | `NOKERNELS` |

A job's status is `WORKER_QUEUED` 0, `WORKER_RUNNING` 1, `WORKER_DONE` 2, `WORKER_FAILED` 3 or `WORKER_CANCELLED` 4.

#### 5.1.3 Archives

| Interface | Kind | Description |
|---|---|---|
| `ro_archive_available()` | C function | 1 if a library is registered |
| `ro_archive_type(filetype)` | C function | 1 if the library opens files of this type, such as &A91 Zip or &C46 Tar |
| `ro_archive_split()` | C function | Splits a Linux path into the archive and the inner name |
| `ro_archive_list()`, `ro_archive_info()`, `ro_archive_read()` | C functions | List a directory, read an entry, read a file's bytes. The caller frees the buffers |
| `ro_archive_write()`, `ro_archive_mkdir()`, `ro_archive_delete()` | C functions | Change the archive |
| `ro_archive_close(archive)` | C function | Closes one archive, or all with NULL |
| `ro_archive_register(lib)` | C function | Registers a library's eight functions |
| OS_File, OS_Find, OS_GBPB 10 on archive names | SWI behaviour | See [archives from RISC OS programs](#335-archives-from-risc-os-programs) |

The calls return 0, or -1 with the error text in the caller's buffer. An `ro_archive_entry` holds the leaf name (256 bytes, RISC OS form), the load and exec words, the length, the attributes, and the type (1 a file, 2 a directory).

#### 5.1.4 Spelling

| Interface | Kind | Description |
|---|---|---|
| `ro_spell_ready()` | C function | Returns 0 if there is a word list, or -1 |
| `ro_spell_check()`, `ro_spell_suggest()` | C functions | Check a word, and give suggestions |
| `ro_spell_create_user()`, `ro_spell_user_name()`, `ro_spell_add_word()`, `ro_spell_ignore()` | C functions | Manage user dictionaries and the ignore list |
| `ro_spell_load_user()`, `ro_spell_save_user()` | C functions | Read and write &D84 files |
| Spell SWIs, &80080 to &80098 | SWIs | See [the Spell SWIs](#344-the-spell-swis) |

#### 5.1.5 Automation and the fault identifier

| Interface | Kind | Description |
|---|---|---|
| `automate_dir(out, n, make)` | C inline function | Names, and optionally makes, the automation directory, and checks it |
| `automate_socket(dir, pid, out, n)` | C inline function | Names a shell's socket |
| `<dir>/<pid>.sock` | Unix stream socket | See [the protocol](#352-the-protocol) |
| `faultid_install(name)` | C function | Installs `faultid_line()` for each fault signal that has no handler |
| `faultid_line()` | Signal handler | Writes the fault line and re-raises the signal |
| `faultid_where()`, `faultid_image()`, `faultid_in_notes()` | C functions | Find the image and its build ID, and write them |
| `faultid_of_file()` | C function | Reads a file's build ID |
| `<name>: signal NN at pc &PC, address &ADDR: build ID offsets &O1 &O2` | Line on stderr | The input of `tools/symbolise.sh` |

### 5.2 Used

| From | What |
|---|---|
| Linux | `unshare()`, user, mount, PID, IPC, UTS and network namespaces, `pivot_root()`, `chroot()`, `mount_setattr()`, `open_tree()`, `move_mount()`, `setns()`, `close_range()`, `execveat()`, `prctl()`, `capset()`, seccomp BPF, and user namespaces open to ordinary users |
| Linux | `mmap()` with `MAP_FIXED_NOREPLACE`, POSIX threads, pipes, `sysconf(_SC_NPROCESSORS_ONLN)`, `SO_PEERCRED`, `getauxval()` and ELF notes |
| [The SWI layer](../key/K05-swi-layer.md) | `swix_register()`, `swix_fail()` and `swix_name()`. The 32-bit-clean process of `libriscos/lowmem.c`, whose fault handler calls `worker_fault()` and `faultid_where()` |
| [The Wimp client](../key/K03-libriscos-wimp.md#54-the-poll) | `wimp_poll_word()`, which lets Wimp_Poll wake on a descriptor and deliver `WR_POLLWORD`. `wimp_initialise()` calls `faultid_install()` |
| [The OS layer](../key/K04-libriscos-os.md) | `ro_file_type()`, `ro_type_of_leaf()`, `ro_host_path()`, `ro_file_path()`, `ro_canonical_name()` and `os_read_var()` |
| [System SWIs](../key/K08-swi-system.md) | FileSwitch in `libriscos/swix_fs.c`, which routes archive names. URL_GetURL and AcornSSL, which start the helpers |
| [ROSAPPS](../key/K14-rosapps.md) | `rosapps_open_cell()`, `rosapps_grant()`, `rosapps_on_send()`, `rosapps_info()` and `rosapps_last()` |
| [Build and test](../key/K20-build-test.md) | SparkFS staging and mending, symbol localising, build IDs at link time, split debugging data and `tools/symbolise.sh` |
| Third parties | roslin-lang, whose English lists are made with the help of SymSpell's frequency list (MIT). David Pilling's SparkFS, SparkLib and codecs. NetSurf's CA bundle |

## 6. Configuration and files

| Setting | Effect |
|---|---|
| `ROSLIN_CA_BUNDLE` | The CA bundle for the network helpers. Inside the cell it is set to `/ca-bundle.txt` |
| `ROSLIN_TLS_TRACE` | When set in the starter, `ROSLIN_TLS_TRACE=1` is passed into the helper's cell |
| `PATH` | Searched for a bare helper name. The default is `/roslin/bin:/bin` |
| `ROSLIN_GL_ROOT`, `ROSLIN_MEDIA_NODE`, `ROSLIN_MEDIA_LOG` | Read by roslin-media to build its cell |
| `AppConfig` fields `cell`, `cell_net`, `cell_env` | Whether a ROSAPPS engine runs in a cell, with what network and environment. See [ROSAPPS](../key/K14-rosapps.md#111-appconfig-fields) |
| `ROSLIN_SWI_TRACE` | `roslin-archive` traces every SWI and image entry and prints SparkFS's character output, on the program's own error output |
| `ROSLIN_ARCHIVE` | The archive reader's path. Without it: beside the program, then `/roslin/bin/roslin-archive`; never along PATH |
| `ROSLIN_RES` | The resource root that holds roslin-lang's word lists, `Language/en`. Its built-in default is `ROSLIN_DEFAULT_RES`, `res` |
| `ROSLIN_WIMPD` | The wimpd socket's path. The automation directory is this path with `.auto` added |
| `ROSLIN_LOCK_STATE` | The file in which wimpd writes the screen lock's state. The automation server refuses requests while it says `locked` |
| `ROSLIN_DEBUG` | How the build keeps debugging data. The default is `split` |
| `ROSLIN_DEBUG_OUT`, `ROSLIN_DEBUG_STORE`, `ROSLIN_DEBUG_PATH` | Where `tools/symbolise.sh` looks for debugging data: the build's `out` directory (default `out`), a store (default BOX's `caches/roslin-debug`), and a colon-separated list of further directories, each holding `.build-id` |
| Worker_Info R0 = 1, `worker_set_limit()` | The most Worker jobs that run at once |

Files used:

- `/roslin/Apps/!NetSurf/Resources/ca-bundle.txt`, the default CA bundle.
- `/etc/resolv.conf` and `/etc/hosts`, bound into cells that have the network.
- roslin-lang's word lists, `$ROSLIN_RES/Language/en`.
- User dictionary files of type &D84.
- `<ROSLIN_WIMPD>.auto/<pid>.sock`, one automation socket per shell.
- `out/<cpu>/debug/.build-id/<first two hex digits>/<rest>.debug`, where build and test keeps debugging data by build ID. `tools/symbolise.sh` also looks in the debug store and in each directory of `ROSLIN_DEBUG_PATH`.

## 7. Errors and limits

### 7.1 Errors

- **Cells.** Every failure while a cell is made is sent as an error number and a step down the close-on-exec pipe. The starter turns it into the text `cell NAME: STEP: strerror`. Steps include `private mounts`, `open PATH`, `a tmpfs for the root`, `namespaces`, `write /proc/self/uid_map`, `drop privileges`, `not dumpable`, `the filter`, `descriptors`, `chdir`, `exec PROG` and `move the root`. A grant reports `grant: a bad name`, `grant: open_tree`, a failure to make the tree read-only or to enter the cell's mounts, `move_mount`, or `grant: it did not finish`. Inside a cell a forbidden call raises `SIGSYS`, or gives `EPERM` with `RISCOS_CELL_QUIET`. A setup failure in A or B exits with 127.
- **Workers.** Calls return `WORKER_ERRBASE` plus a code. The SWI veneer turns a non-zero code into `swix_fail(code, worker_error_message(code))`. A fault in a kernel gives `Worker job failed: abort on data transfer`. A code outside the range gives `Worker error`.
- **Archives.** Calls return -1 with a text such as `Archive '%s' not found`, `'%s' not found in the archive`, `There is not enough memory for '%s'`, `The archive reader could not be started`, `The archive could not be read: it may be damaged`, `The archive could not be written: it may be damaged`, `The archive is too large: 4 GB is the most`, `The archive is damaged`, `The archive is write-protected`, `This program has no archive library` or, on the Mac, `Archives are not read on the Mac: the archive library needs memory below 2 GB`. SparkFS's own error text is copied out, because SparkFS reuses its error blocks. `libriscos/swix_fs.c` turns these into RISC OS errors.

| Number | Meaning |
|---|---|
| 0xC1 | The file could not be saved into the archive |
| 0xC3 | The object could not be deleted |
| 0xD6 | Not found, including a listing that fails |
| 0x101 | No room |
| 0x1E6 | Not done in an archive, no mapping, or a dynamic area that SparkFS may not have |
| 0xDE | No such channel |
| 0x124 | System variable not found |
| 0x1C0 | Unable to move memory |
| 0xC0 | Too many open files, or a member that could not be opened |
| 0 | A directory that could not be made |

OS_File with a reason not in [the archive reasons](#335-archives-from-risc-os-programs) gives 0x1E6 `OS_File %d is not done in an archive on ROSLIN`. OS_File loading at the file's own address gives `Loading '%s' at its own address is not on ROSLIN`. OS_File loading a member that is not found gives 0xD6 `File '%s' not found`. OS_Find for anything but reading gives `'%s' is in an archive: it is opened for reading only`.

- **Spelling.** When there is no word list, `ro_spell_ready()` returns -1 without a message. Every word is then unknown and there are no suggestions. The SWIs use error number 0 with the texts `No such user dictionary`, `Too many user dictionaries`, `Cannot load the dictionary %s` and `Cannot save the dictionary to %s`.
- **Automation.** Protocol errors are answered `error TEXT` or `none`. The Tcl client gives 0x1E6 `ROSApps: the document is not open any more`, or `ROSApps_Command: <answer>`.
- **The fault identifier.** On Linux it always writes a line, with `build none` when there is no build ID, and then the program ends by the same signal. On the Mac it installs no handler.

### 7.2 Limits

| Library | Limit | Value |
|---|---|---|
| Cells | Descriptors handed over | 64 |
| Cells | Highest target descriptor | 1000 |
| Cells | Binds | 64 |
| Cells | Filter length | 128 BPF instructions |
| Cells | Mount point paths | under 512 bytes |
| Cells | Staging tmpfs, `/dev`, `/granted` | 4 MB, 64 KB, 64 KB |
| Cells | `/tmp` and `/dev/shm` | `tmp_mb`, default 64 MB. Helpers 16 MB, ROSAPPS engines 256 MB, the media helper 64 MB |
| Cells | `riscos_cell_why()` text, fault step | 256 bytes, 120 bytes |
| Workers | Threads | online processors minus 1, at least 1 |
| Workers | Argument words, result words | 16, 8 |
| Workers | Jobs held | 4096 |
| Workers | `mandel_row` width, most iterations | 16384, 2^20 |
| Workers | Cancel check | every 64 pixels |
| Archives | Heap, stack, dynamic area | 192 MB, 4 MB, 128 MB (SparkFS asks for at most 32768 KB) |
| Archives | Readers running, image types, callbacks | 8, 64, 16 |
| Archives | A reader's address space, files | 768 MB, 64 |
| Archives | Objects in a directory, a file's length | 262144, 192 MB |
| Archives | A silent reader, a working one | stopped after 30 s, after 600 s |
| Archives | Paths, entry names | 1024 bytes, 256 bytes |
| Archives | Directory read per call | 16 KB, 32 entries |
| Archives | Read part | 64 KB |
| Archives | Open files from OS_Find | 63 at once, shared with ordinary files (handles 1 to 63) |
| Spelling | User dictionaries | 8, names of 64 bytes (12 in the file) |
| Spelling | Suggestions | 16 |
| Spelling | Dictionary file | read up to 1 MB, written in multiples of 8192 bytes |
| Automation | Socket name | under 100 bytes |
| Automation | Clients, backlog | 8, 4 |
| Automation | Unterminated line | 1 MB |
| Automation | Shell's send | about 0.2 s |
| Automation | Tcl's answer wait, send, pump | 2 s, 2 s, 50 ms |
| Fault identifier | Line buffer, name | 400 bytes, 48 bytes |
| Fault identifier | Note scan | 1024 bytes |

## 8. Verification

The suites are run by the test system that [build and test](../key/K20-build-test.md#14-verification) specifies.

| Suite | Source | What it checks |
|---|---|---|
| privtest | `tests/privtest.c` | Each property of a cell from inside it, once in a root-made cell and once as user 1000 through user namespaces. It checks the root's exact contents, that the machine's directories are absent, the read-only and writable places, the bind kinds, `/proc`, signals and `ptrace` towards the starter, capabilities, `no_new_privs`, the seccomp mode, the user, the network with and without `RISCOS_CELL_NET`, ending and quiet calls, `clone3`, descriptors, the environment, exit status and signal, killing from outside, `RISCOS_CELL_BOUND`, failure reasons, optional binds and the two helpers. On the Mac it checks `riscos_cell_kind()` and a plain start |
| rosapps-lowmem | `tests/lowtest.c`, `worker_faults()` | A `mandel_row` job with buffer 0xF0000000 fails with `WORKER_E_FAULT`, and the next job with a valid buffer finishes |
| spelltest | `tests/spelltest.cpp` | Known and unknown words, case, Typo and Fuzzy suggestions, the round trip of RISC OS 5.30's dictionary files in `tests/data/spell` byte for byte, and a new dictionary of 8192 bytes |
| ports-stronged | `tests/rosappstest.cpp` | StrongED's spelling window offers `definitely` for `definately`, and inserts it |
| stage4-archives | `tests/stage4test.cpp`, `tests/arcswi.c` | Archive types, listing and reading of fixtures, splitting, writing, directories and deletion in a Zip with its load and exec words kept, the Mac's error text, the FileSwitch SWIs on archive names from a RISC OS program, and the Filer opening an archive |
| arccelltest | `tests/arccelltest.c` | The program's side against a reader that lies: names that climb out, counts and lengths that are too great, a file that grows, silence, death. In a box also the true reader: what its cell can reach, and how long opening an archive takes |
| arcfuzz | `tests/arcfuzz` | On the Mac: the reader built for WebAssembly under the address sanitizer, given every packing method and then damaged archives |
| tcl-shell, tcl-workflow | `tests/rosappstest_tclshell.inc` | The shell's socket exists while it runs and is gone when it ends, and scripts drive !Workflows through Enumerate, Command, Tap and Record |
| svc-cell | `tests/rosappstest_fw.inc`, `try_svccell()` | Services in cells: the owned and the read-only binds of folders in Home, and a folder that is swapped for a link while the service starts |
| debugtest | `tests/debugtest.cpp`, `tests/debug-check.sh` | Build IDs in every debug mode, debugging data stored by ID, and `tools/symbolise.sh` resolving an ID and offset, a fault line from a log, and an address outside the image |

The requirements are covered as follows.

| Requirements | Suite |
|---|---|
| M16-R01 to M16-R19 | privtest |
| M16-R25 | rosapps-lowmem |
| M16-R29, M16-R32, M16-R34, M16-R35 | stage4-archives |
| M16-R30, M16-R33, M16-R51, M16-R52 | arccelltest, arcfuzz |
| M16-R36 to M16-R40 | spelltest, ports-stronged |
| M16-R41 to M16-R47 | tcl-shell, tcl-workflow |
| M16-R48 to M16-R50 | debugtest |

No suite checks M16-R20 to M16-R24, M16-R26 to M16-R28, M16-R31 or M16-R53 directly. These rest on review of the code.

## 9. Known limitations

- There are no cells on the Mac. Programs that would run in a cell start without a sandbox, with the same descriptors and environment.
- `riscos_cell_grant()` works only for root and for the user that made the cell, and a grant lasts until the cell ends.
- `libriscos/cell.c` builds only for aarch64 and x86_64.
- Workers are per process. There is no pool shared between processes as on BOX.
- Worker_LoadKernel does not load application kernels. Worker_ShareMemory returns the start address itself as the window, because the pool's threads already share the program's memory.
- The `mandel_row` kernel needs a 32-bit-clean caller, because its buffer and palette are 32-bit addresses.
- Job handles wrap at 2^32 without a check for a handle still in use, so a long-lived job's entry could be overwritten.
- The archive library runs only on Linux, because it needs fixed mappings from 0x60000000 to 0x78000000. There are no archives on the Mac.
- Only one archive call runs at a time in a process, though each archive has a reader of its own.
- A single byte changed in an archive may still give wrong data where the format has no checksum; the reader is safe with a damaged archive, not able to mend it.
- Inside archives, OS_Find opens files for reading only and loads the whole file into memory. Loading at a file's own address is refused.
- `sbx_swix()` supports input registers only, and `sbx_swi()` aborts.
- The spelling library is not thread-safe, and its user dictionary slots are never freed.
- ImpressionSpell leaves out of a user dictionary any word its own list knows and any word under three letters. The spelling library adds any non-empty word that is not already present.
- Spell_GetDictionaryName's address is valid only in a 32-bit-clean program. Spell_ImpressionInfo does nothing.
- Spelling covers English only.
- Automation works within one user only. A shell takes at most 8 scripts, and Tcl's remote session numbers belong to one tclsh process.
- The fault identifier gives no build ID on the Mac. On x86_64 it records only the program counter, with no caller address.

## 10. Related documents

- [High-level design](../01-high-level-design.md), in particular [cells](../01-high-level-design.md#103-cells) and [who runs as whom](../01-high-level-design.md#102-who-runs-as-whom).
- [Glossary](../glossary.md).
- [The SWI layer and the 32-bit-clean process](../key/K05-swi-layer.md): SWI registration, low memory and the fault handler.
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md): the poll and pollwords.
- [libriscos: the OS layer](../key/K04-libriscos-os.md): file types and names.
- [System SWIs](../key/K08-swi-system.md): FileSwitch, URL_GetURL and AcornSSL.
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md): celled engines, grants and the automation socket.
- [The Filer and Filer_Action](../key/K18-filer.md): archives as directories.
- [Build, packaging and test system](../key/K20-build-test.md): SparkFS staging, build IDs and debugging data.
- [Language runtimes](M08-languages.md): Tcl's `rosapps` package.
- [Development tools](M09-dev-tools.md): Mojo, whose Workers example uses the Worker SWIs.
- [RISC OS's applications](M10-riscos-apps.md): StrongED and its spelling window.
- [Web and documents](M11-web-documents.md): the browser, which uses nested cells and the network helpers.
- [runarm32](M14-runarm32.md): a user of the fault identifier.
- [BBC BASIC](../key/K15-bbc-basic.md): a user of the fault identifier.
