# Shared libraries

## Introduction and Overview

On RISC OS a module or a kernel facility does work that many programs share. For example, the Worker module runs compute jobs, an image filing system makes an archive look like a directory, and ImpressionSpell checks spelling. ROSLIN has no modules. Instead, libriscos has small libraries that each program links in, and each runs inside the program that calls it. None of them is a service process, and nothing is shared between programs.

This chapter describes:

- *workers*, a pool of compute threads in the program's own process (`libriscos/riscos_workers.h`);
- *archives*, which make a Zip, Tar or other packed file act as a directory (`libriscos/riscos_archive.h`);
- *spelling* (`libriscos/riscos_spell.h`);
- *automation*, the socket through which a script reaches an open ROSAPPS document (`libriscos/riscos_automate.h`);
- the *fault identifier*, which writes a program's build ID into its fault lines (`libriscos/faultid.h`);
- how ROSLIN's programs are linked, and where their debugging data is kept.

Cells, the sixth of these libraries, are described in chapter *Privilege and cells*.

## Technical details

### How programs are linked

ROSLIN's Linux programs are linked against musl in one of two ways:

- Most of the desktop's programs are linked on the shared library `libroslin.so.0`, which contains libriscos, Declaritive, the look and Skia. The library and musl's loader are in `/roslin/lib`. The Makefile's `SHARED_PROGS` lists these programs.
- The others are static, with libriscos linked in from `lib.a`, and need nothing from the root file system. Among them are wimpd, soundd, roslin-init, the installer, the test suites, the 32-bit-clean programs, runarm32, and the programs that `*CC` and `*C++` make.

The programs that run inside the glibc Mesa root (the presenter, the GPU helpers and the WebKit engine) are linked against that root's libraries. On the Mac every program links `lib.a`. ROSLIN's own source describes the shared library in `docs/DYNLOAD.md`.

Every Linux link goes through `tools/zigwrap/zig`, which adds a GNU build ID to the program. With `ROSLIN_DEBUG=split`, the default, the debugging data is split off each program after the link and kept on the build machine under its build ID, in `out/<cpu>/debug/.build-id`, and the program installed on a machine is stripped. A stripped program runs the same code. `ROSLIN_DEBUG=full` leaves the debugging data in.

A fault line that ends with a build ID and offsets can be given to `tools/symbolise.sh` on the build machine, which prints the function, file and line of each offset.

### Workers

On BOX every task shares one Worker module. On ROSLIN each program that submits a job has its own pool of threads, inside its own process, started at its first job. There is no daemon. A job writes to the program's own memory, as any thread of the program does.

```mermaid
sequenceDiagram
    participant P as Program thread
    participant Q as Pool
    participant T as Pool thread
    P->>Q: worker_submit
    Q->>T: the job
    T->>T: run the kernel
    T->>Q: results and status
    T-->>P: poll word and wake byte
    P->>P: Wimp_Poll gives WR_POLLWORD
    P->>Q: worker_completed, worker_result
```

*A job from submission to Wimp_Poll*

1. The program submits a job with `worker_submit()` or `worker_submit_fn()`: a kernel, up to 16 argument words, a poll word (or NULL) and a tag.
2. On the first job the pool starts one thread for each online processor but one, and at least one.
3. A pool thread takes the job from the queue and runs its kernel.
4. When the kernel returns, the thread stores the results, adds one to the poll word, and writes a byte to the pool's wake descriptor (`worker_wake_fd()`).
5. A program waiting in `wimp_poll()` with that word (`wimp_poll_word()`, Volume 2) is woken and receives `WR_POLLWORD` (13). The program sets the word to 0 and collects each finished job with `worker_completed()` and `worker_result()`.

A *kernel* is the function a job runs, either the built-in `mandel_row` (`WORKER_KERNEL_MANDEL_ROW`, 1) or a `worker_kernel_fn` the program supplies. A kernel should check its cancel flag from time to time, and stop if it is not 0.

A fault in a job, in a 32-bit-clean program, fails that job with `WORKER_E_FAULT`, and the pool and the program continue. In a program built without `libriscos/lowmem.c` there is no such recovery.

At most 4096 jobs may be held at once, whether queued, running, or finished and not yet read.

A job's status is one of these:

| Status | Value |
|---|---|
| `WORKER_QUEUED` | 0 |
| `WORKER_RUNNING` | 1 |
| `WORKER_DONE` | 2 |
| `WORKER_FAILED` | 3 |
| `WORKER_CANCELLED` | 4 |

The calls return 0, or `WORKER_ERRBASE` (0xC0180) plus an error code, the same numbers as BOX's module:

| Code | Name | Code | Name |
|---|---|---|---|
| 0 | `WORKER_E_BADJOB` | 8 | `WORKER_E_BADRANGE` |
| 1 | `WORKER_E_BADKERNEL` | 9 | `WORKER_E_BADPOLLWORD` |
| 2 | `WORKER_E_BADARGS` | 10 | `WORKER_E_NOTHREADS` |
| 3 | `WORKER_E_BADBUFFER` | 11 | `WORKER_E_BADREASON` |
| 4 | `WORKER_E_NOTDONE` | 12 | `WORKER_E_NOTWINDOW` |
| 5 | `WORKER_E_CANCELLED` | 13 | `WORKER_E_NOSPACE` |
| 6 | `WORKER_E_FAULT` | 14 | `WORKER_E_BADCODE` |
| 7 | `WORKER_E_TOOMANY` | 15 | `WORKER_E_NOKERNELS` |

A RISC OS program reaches the same pool through the Worker SWIs (chapter *System SWIs*).

### Archives

An archive library takes the place of RISC OS's image filing systems, and is called when a path enters an archive. The library is SparkFS and its codecs, in `libriscos/sparkbox.c`. Zip and Tar are read and written. Spark and PK arc, ArcFS, LHA, ARJ, Zoo, StuffIt, Cabinet, cpio and PackDir are read only.

A program that wants archives links the objects of `out/<target>/sparkfs` (the Makefile's `sparkfs_objs`), which register themselves when the program starts. Without them, every call fails with `This program has no archive library`. On the Mac the library is not available, because it needs memory below 2 GB.

An archive is named by its Linux path. A name inside it is in RISC OS form: `docs.readme`, or `""` for the archive's root. libriscos's filing system SWIs use these calls when a name passes through a file that is an archive, so a RISC OS program reads an archive as a directory without knowing it.

### Spelling

The spelling calls answer from roslin-lang, the checker that every ROSLIN program uses, with the English the user chose in !Language. A *user dictionary* is a named list of words. There can be eight, numbered 1 to 8, read and saved in ImpressionSpell's own file format (type &D84). RISC OS programs get the same answers through ImpressionSpell's SWIs.

### Automation

On BOX the ROSApps module holds every application's sessions. On ROSLIN a session is in its shell's own process, so each ROSAPPS shell listens on its own Unix stream socket, and a script (Tcl's `rosapps` package) connects to it.

The sockets are in the directory `<wimpd's socket>.auto`, so that the shells found are those of this desktop, with `<pid>.sock` for each shell. The directory belongs to the desktop user, with mode 0700, and is refused if it belongs to anyone else, is a link, or is open to others. The shell accepts a connection only from a process of its own user. A cell has its own root and cannot see the directory.

## The calls

### Workers

### `worker_info_t`

**Definition**

```
typedef struct {
    int32_t threads, limit, queued, running;
} worker_info_t;
```

**Fields**

| Field | Meaning |
|---|---|
| `threads` | The pool's threads |
| `limit` | How many jobs may run at once; 0 for no limit |
| `queued` | Jobs waiting |
| `running` | Jobs running |

### `worker_submit()`

**Prototype**

```
int worker_submit(uint32_t kernel, const uint32_t *args, int nargs, volatile uint32_t *pollword, int32_t tag, uint32_t *job);
```

**On entry**

*kernel* is a built-in kernel's number. *args* are 0 to 16 argument words. *pollword* is a word to add one to when the job finishes, or NULL. *tag* is a value of the program's choosing.

**On exit**

Returns 0 with the job's handle in `*job` (never 0), or an error.

**Errors**

`WORKER_E_BADARGS`, `WORKER_E_BADKERNEL`, `WORKER_E_NOTHREADS` if the pool cannot start, `WORKER_E_TOOMANY` when 4096 jobs are held.

**Threads**

The pool's calls may be made from any of the program's threads.

**Use**

The built-in kernel `WORKER_KERNEL_MANDEL_ROW` computes one row of the Mandelbrot set, with the argument and result layout of BOX's `mandel_row`. Its buffer and palette are 32-bit addresses, so its caller must be a 32-bit-clean process.

**Related calls**

`worker_submit_fn()`, `worker_completed()`, `worker_result()`

### `worker_submit_fn()`

**Prototype**

```
typedef uint32_t worker_kernel_fn(const uint32_t *args, uint32_t *results, const volatile uint32_t *cancel);
int worker_submit_fn(worker_kernel_fn *fn, const uint32_t *args, int nargs, volatile uint32_t *pollword, int32_t tag,
                     uint32_t *job);
```

**On entry**

*fn* is the program's kernel. The other arguments are as `worker_submit()`.

**On exit**

As `worker_submit()`. A NULL *fn* returns `WORKER_E_BADKERNEL`.

**Use**

*fn* is called on a pool thread with the arguments, eight result words to fill, and the job's cancel flag. It returns 0 when done, or an error number.

**Example**

```
static uint32_t sum(const uint32_t *a, uint32_t *r, const volatile uint32_t *cancel)
{
    uint64_t t = 0;
    for (uint32_t i = a[0]; i < a[1]; i++) {
        if ((i & 0xFFFF) == 0 && *cancel) return WORKER_ERRBASE + WORKER_E_CANCELLED;
        t += i;
    }
    r[0] = (uint32_t)t, r[1] = (uint32_t)(t >> 32);
    return 0;
}

static volatile uint32_t done;
uint32_t args[2] = {0, 100000000}, job;
worker_submit_fn(sum, args, 2, &done, 7, &job);
```

**Related calls**

`worker_submit()`

### `worker_status()`

**Prototype**

```
int worker_status(uint32_t job, int *status, int32_t *tag);
```

**On exit**

Returns 0 with the job's status and tag, or `WORKER_E_BADJOB`.

### `worker_result()`

**Prototype**

```
int worker_result(uint32_t job, int keep, int32_t *tag, uint32_t results[8]);
```

**On exit**

Returns 0 with the tag and the eight result words. For a failed job it returns the job's error, or `WORKER_E_FAULT`; for a cancelled job `WORKER_E_CANCELLED`; for a job not yet finished `WORKER_E_NOTDONE`.

**Use**

The job is then discarded, unless *keep* is set.

### `worker_cancel()`

**Prototype**

```
int worker_cancel(uint32_t job);
```

**On exit**

Returns 0, or `WORKER_E_BADJOB` for an unknown handle.

**Use**

Removes a queued job from the queue, or asks a running one to stop and waits for it. In either case the job's handle is then invalid. The poll word has been updated by the time the call returns, so the program may then free it.

### `worker_completed()`

**Prototype**

```
uint32_t worker_completed(volatile uint32_t *pollword);
```

**On exit**

Returns the next finished job not returned before, among those with this poll word (NULL for any), or 0 if there is none.

### `worker_info()`

**Prototype**

```
void worker_info(worker_info_t *info);
void worker_set_limit(int threads);
```

**Use**

`worker_info()` reads the pool's counts. `worker_set_limit()` sets how many jobs may run at once, and 0 (or less) means no limit.

### `worker_wake_fd()`

**Prototype**

```
int worker_wake_fd(void);
void worker_wake_drain(void *ctx);
```

**On exit**

`worker_wake_fd()` returns the descriptor a finished job writes a byte to, or -1 before the first job.

**Use**

A program with its own poll loop (not `wimp_poll()`) waits on this descriptor, and empties it with `worker_wake_drain()`. Wimp_Poll in a RISC OS program registers both with `wimp_poll_word()` when R0 bit 22 is set.

### `worker_error_message()`

**Prototype**

```
const char *worker_error_message(int e);
```

**On exit**

Returns the text of error *e*.

### Archives

### `ro_archive_entry`

**Definition**

```
typedef struct {
    char name[256];
    uint32_t load, exec;
    uint32_t length, attr;
    int type;
} ro_archive_entry;
```

**Fields**

| Field | Meaning |
|---|---|
| `name` | The leaf name, in RISC OS form |
| `load`, `exec` | RISC OS's load and execution words: the type and date when `load` is &FFFtttdd |
| `length` | The length in bytes |
| `attr` | The access attributes |
| `type` | 1 a file, 2 a directory |

### `ro_archive_available()`

**Prototype**

```
int ro_archive_available(void);
int ro_archive_type(int filetype);
```

**On exit**

`ro_archive_available()` returns 1 if the archive library is linked into this program. `ro_archive_type()` returns 1 if the library opens files of *filetype* as archives (&A91 Zip, &C46 Tar and the rest).

### `ro_archive_split()`

**Prototype**

```
int ro_archive_split(const char *path, char *archive, size_t an, char *inner, size_t in);
```

**On entry**

*path* is a Linux path that may pass through an archive file (`/tmp/a.zip/docs/x`).

**On exit**

Returns 0 with the archive's path in *archive* and the RISC OS name inside it (`docs.x`, or `""`) in *inner*. Returns -1 if no part of the path is an archive file.

### `ro_archive_list()`

**Prototype**

```
int ro_archive_list(const char *archive, const char *inner, ro_archive_entry **entries, int *n, char *err, size_t en);
int ro_archive_info(const char *archive, const char *inner, ro_archive_entry *e, char *err, size_t en);
int ro_archive_read(const char *archive, const char *inner, void **data, size_t *len, char *err, size_t en);
```

**On exit**

Each returns 0, or -1 with the error's text in *err*. `ro_archive_info()` returns -1 if the object does not exist.

**Use**

`ro_archive_list()` lists a directory of the archive, and the caller frees `*entries`. An object whose name could not be made in a directory as one plain leaf name is left out of the list. The call still returns 0, and `err` then says how many were left out; it is empty when the list is whole. `ro_archive_info()` returns one object's catalogue entry. `ro_archive_read()` reads a file's bytes, and the caller frees `*data`.

### `ro_archive_write()`

**Prototype**

```
int ro_archive_write(const char *archive, const char *inner, const void *data, size_t len, uint32_t load, uint32_t exec,
                     char *err, size_t en);
int ro_archive_mkdir(const char *archive, const char *inner, char *err, size_t en);
int ro_archive_delete(const char *archive, const char *inner, char *err, size_t en);
void ro_archive_close(const char *archive);
```

**On exit**

Each returns 0, or -1 with the error's text in *err*.

**Use**

`ro_archive_write()` creates or replaces a file with its load and execution words. `ro_archive_mkdir()` creates a directory, and `ro_archive_delete()` removes an object. Changes have been written out by the time each call returns. Only Zip and Tar archives can be changed. `ro_archive_close()` closes the archive's file, or every archive with NULL.

### `ro_archive_register()`

**Prototype**

```
struct ro_archive_library {
    int (*type)(int filetype);
    int (*list)(const char *archive, const char *inner, ro_archive_entry **entries, int *n, char *err, size_t en);
    int (*info)(const char *archive, const char *inner, ro_archive_entry *e, char *err, size_t en);
    int (*read)(const char *archive, const char *inner, void **data, size_t *len, char *err, size_t en);
    int (*write)(const char *archive, const char *inner, const void *data, size_t len, uint32_t load, uint32_t exec,
                 char *err, size_t en);
    int (*mkdir)(const char *archive, const char *inner, char *err, size_t en);
    int (*remove)(const char *archive, const char *inner, char *err, size_t en);
    void (*close)(const char *archive);
};
void ro_archive_register(const struct ro_archive_library *lib);
```

**Use**

This is how the archive library registers itself. `libriscos/sparkbox.c` does so when the program starts. The `ro_archive_` calls then pass each call to it.

### Spelling

### `ro_spell_ready()`

**Prototype**

```
int ro_spell_ready(void);
int ro_spell_check(const char *word);
```

**On exit**

`ro_spell_ready()` returns 0 if there is a word list, otherwise -1. `ro_spell_check()` returns 1 if the word is known: in the list (letter case ignored), in a user dictionary, or among the ignored words.

### `ro_spell_suggest()`

**Prototype**

```
size_t ro_spell_suggest(const char *word, int typo, char *buf, size_t size, char end);
```

**On exit**

Returns the bytes used in *buf*, at most *size*.

**Use**

Writes up to 16 words similar to *word* into *buf*, best first, each ended by the character *end* (ImpressionSpell uses CR). With *typo* set they are all of roslin-lang's suggestions; otherwise the same list without its first word.

### `ro_spell_create_user()`

**Prototype**

```
int ro_spell_create_user(const char *name);
const char *ro_spell_user_name(int n);
int ro_spell_add_word(int n, const char *word);
int ro_spell_ignore(const char *word);
int ro_spell_load_user(const char *path);
int ro_spell_save_user(int n, const char *path);
```

**On exit**

`ro_spell_create_user()` returns the new dictionary's number, or that of an existing dictionary with that name, or 0 if there is no room. `ro_spell_user_name()` returns `""` if there is no dictionary *n*. `ro_spell_add_word()` and `ro_spell_save_user()` return 0 or -1. `ro_spell_load_user()` returns the dictionary's number, or 0.

**Use**

These calls manage user dictionaries and the ignored words. Files are in ImpressionSpell's format, type &D84.

### Automation

### `automate_dir()`

**Prototype**

```
static inline int automate_dir(char *out, size_t n, int make);
static inline int automate_socket(const char *dir, long pid, char *out, size_t n);
```

**On exit**

`automate_dir()` returns 0 if the directory exists and belongs to this user alone, with its name in *out*. Otherwise it returns -1, and nothing in the directory may be used. `automate_socket()` returns 0 with the socket's name, or -1 if the name is too long for a socket (`AUTOMATE_PATH_MAX`, 100).

**Use**

`automate_dir()` returns `$ROSLIN_WIMPD.auto`, or `/run/roslin/wimp/sock.auto` (`/tmp/roslin-wimpd.sock.auto` on the Mac), and creates it with mode 0700 when *make* is set. `automate_socket()` returns `<dir>/<pid>.sock` for the shell whose process is *pid*. Both are inline in the header.

### `list`

**Syntax**

`list`

**Answer**

`doc K WINDOW STATE APP` for each document, then `end`. K is the document's number in the shell, WINDOW its Wimp handle, STATE 1 running or 2 ended.

### `command`

**Syntax**

`command K LINE`

**Answer**

`ok` or `error TEXT`.

**Use**

Sends LINE to document K's engine as if from its shell. It is not recorded.

### `tap`

**Syntax**

`tap K 1|2`

**Answer**

`ok` or `error TEXT`.

**Use**

Starts (1) or stops (2) the tap. While it is on, each line the shell receives from K's engine is reported as `tap K LINE`.

### `record`

**Syntax**

`record K 1|2`

**Answer**

`ok` or `error TEXT`.

**Use**

As `tap`, for the lines the shell sends K's engine, which are reported as `rec K LINE`.

### `last`

**Syntax**

`last K KIND`

**Answer**

`last LINE`, or `none`.

**Use**

Returns the engine's most recent line of KIND: `props`, `doc`, `title`, `modified` or `inspect`. A `tap` or `rec` line may arrive between any request and its answer.

### The fault identifier

All of these are `static` in `libriscos/faultid.h`, so that a file built into a program by itself (`lowmem.c`, `runarm32.c`, a test) needs no library. The functions a signal handler calls use no stdio and no heap. On the Mac there is no build ID, so the functions write nothing and install nothing.

### `faultid_install()`

**Prototype**

```
static void faultid_install(const char *name);
```

**Use**

Installs `faultid_line()` for `SIGSEGV`, `SIGBUS`, `SIGILL`, `SIGFPE` and `SIGABRT`, but only where the current handler is the default, so that `lowmem.c`'s handler and a sanitizer's stay in place. Up to 47 characters of *name* are kept. `wimp_initialise()` calls it with the task's name.

**Related calls**

`faultid_line()`

### `faultid_line()`

**Prototype**

```
static void faultid_line(int sig, siginfo_t *si, void *ucv);
```

**Use**

The signal handler. It writes, to descriptor 2:

```
<name>: signal NN at pc &PC, address &ADDR: build <hex> offsets &O1 &O2
```
then restores the default action and raises the signal again, so that the program ends as it would have. An offset is the address minus the start of the program's image, so it is the same wherever the image was loaded.

### `faultid_where()`

**Prototype**

```
static size_t faultid_where(char *b, size_t n, const uintptr_t *pc, int count);
static void faultid_image(uintptr_t *start, uintptr_t *end, const uint8_t **id, size_t *idlen);
```

**Use**

`faultid_where()` writes ` build <hex>` (or ` build none`) and ` offsets`, then each non-zero address of *pc* as ` &<offset>` when it lies inside the image and ` (&<address>)` otherwise, and returns the length. `faultid_image()` returns the image's extent and its build ID.

### `faultid_of_file()`

**Prototype**

```
static int faultid_of_file(const char *path, char *hex, size_t n);
```

**On exit**

Returns 1 with the build ID of the ELF64 file *path* as hexadecimal text in *hex*, or 0.

**Use**

This call is not safe in a signal handler. The ROSAPPS link uses it to add an engine's build ID to the report of an engine that ended.

## Application notes

### Running a long computation without holding up the program

A desktop program on ROSLIN is pre-empted like any Linux process, so a long computation holds up no other task. It does hold up the program's own windows if it runs on the thread that polls. Submit it as a worker job with a poll word, and poll as usual. The poll returns `WR_POLLWORD` when a job is done.

### Turning a fault line into a source line

A fault line in the tasks log or on standard error, such as

```
myprog: signal 11 at pc &4a1f30, address &0: build 40f76ce046708973ea3943745e4aad2d38125dfa offsets &117b30 &1180aa
```

is turned into functions and lines on the build machine by `tools/symbolise.sh`, from the debugging data kept for that build.
