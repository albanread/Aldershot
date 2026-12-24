# Workers, text and maths

This chapter covers three small modules of the riscos package. `riscos.workers` runs jobs on the processor's other cores. `riscos.text` writes numbers as RISC OS and BBC BASIC write them. `riscos.maths` gives BBC BASIC's names to a few mathematical functions.

## Workers

`riscos.workers` provides the Worker SWIs (&C0180 upwards) in Mojo. A program submits jobs, each to a kernel with up to sixteen argument words, and is notified through a pollword when they finish. Meanwhile its poll loop continues, so its windows stay responsive.

On ROSLIN the Worker SWIs are answered by libriscos's own pool of threads (`riscos_workers.h`), inside the program. This has the following consequences:

- There is one kernel, `KERNEL_MANDEL_ROW`, which computes a row of the Mandelbrot set. Application kernels cannot be loaded, so [`load_kernel`](#load_kernel) raises `Application kernels are not on ROSLIN yet`.
- The threads belong to the program, so they can reach all its memory. Memory therefore does not need to be shared with them, but [`SharedMemory`](#sharedmemory) keeps the program working unchanged, and its window address is the address it was given.
- A finished job writes its results, then its status, then adds one to its pollword, and wakes the program from Wimp_Poll.

```mojo
from riscos import workers


def main() raises:
    var i = workers.info()
    print(i.threads, "worker threads;", i.queued, "queued,", i.running, "running")
```

### Constants

| Constant | Value | Meaning |
|---|---|---|
| `KERNEL_MANDEL_ROW` | 1 | The built-in kernel: one row of the Mandelbrot set |
| `QUEUED` | 0 | A job's status: waiting to run |
| `RUNNING` | 1 | Running |
| `DONE` | 2 | Finished; its result can be collected |
| `FAILED` | 3 | Failed; `result` raises its error |
| `CANCELLED` | 4 | Cancelled |
| `MANDEL_COUNTS` | 0 | mandel_row's output: each pixel's iteration count, `max_iter` inside the set |
| `MANDEL_COLOUR` | 1 | Each pixel a colour &00BBGGRR from a smooth ramp, black inside |
| `MANDEL_PALETTE` | 2 | Each pixel `palette[count]`, from a palette of `max_iter` + 1 words |

The module also defines the SWI numbers `Worker_Submit` (&C0180), `Worker_Status` (&C0181), `Worker_Result` (&C0182), `Worker_Cancel` (&C0183), `Worker_Info` (&C0184), `Worker_Completed` (&C0185), `Worker_ShareMemory` (&C0186), `Worker_LoadKernel` (&C0187) and `Worker_UnloadKernel` (&C0188).

See also: [Info](#info).

### Info

```
struct Info(Copyable, Movable)
```

The pool's state, from Worker_Info.

| Field | Meaning |
|---|---|
| `threads` | How many worker threads there are |
| `limit` | The maximum the program has asked to use, or 0 for all |
| `queued` | Jobs waiting |
| `running` | Jobs running |

See also: [info](#info-1).

### info

```
info() -> Info
```

The pool's size and state (Worker_Info 0).

See also: [Info](#info), [set_limit](#set_limit).

### set_limit

```
set_limit(threads: Int) -> None
```

Uses at most this many threads at once, or all of them with 0 (Worker_Info 1).

See also: [info](#info-1), [Args.add](#argsadd).

### Args

```
Args()
```

A job's arguments: up to sixteen 32-bit words, which Worker_Submit copies. Words past the sixteenth are ignored.

#### Args.add

```
a.add(value: Int) -> None
```

Adds a word.

See also: [set_limit](#set_limit), [Args.add_fixed](#argsadd_fixed).

#### Args.add_fixed

```
a.add_fixed(x: Float64) -> None
```

Adds a number as 32.32 fixed point, in two words: the whole part (signed), then the fraction. mandel_row takes its coordinates this way.

See also: [Args.add](#argsadd), [Args.set](#argsset).

#### Args.set

```
a.set(index: Int, value: Int) -> None
```

Changes word `index`.

See also: [Args.add_fixed](#argsadd_fixed), [submit](#submit).

### submit

```
submit(kernel: Int, args: Args, pollword: Int = 0, tag: Int = 0) raises -> Int
```

Queues a job and returns its handle, which is never 0 (Worker_Submit). `pollword` is the address of a word to which one is added when the job finishes, or 0. `tag` is the program's own number for the job, which `result` returns. It raises an error for an unknown kernel, or for arguments that the kernel rejects.

mandel_row's arguments are eleven words:

| Word | Meaning |
|---|---|
| 0 | The address of the row's output, word aligned |
| 1 | The row's width in pixels, 1 to 16384 |
| 2 | The maximum number of iterations, 1 to 1048576 |
| 3 | The output: `MANDEL_COUNTS`, `MANDEL_COLOUR` or `MANDEL_PALETTE`, plus 4 for coordinates as doubles instead of fixed point |
| 4 | The palette's address for `MANDEL_PALETTE`, otherwise 0 |
| 5, 6 | The x of the row's first pixel, in fixed point |
| 7, 8 | The step in x from one pixel to the next |
| 9, 10 | The row's y |

Its results are the total number of iterations (two words, low first), the number of points inside the set, and the time taken in microseconds.

See also: [Args.set](#argsset), [status](#status).

### status

```
status(job: Int) raises -> Int
```

A job's status: `QUEUED`, `RUNNING`, `DONE`, `FAILED` or `CANCELLED` (Worker_Status).

See also: [submit](#submit), [Result](#result).

### Result

```
struct Result(Copyable, Movable)
```

A finished job's `tag` and its eight result words, `words`, a `List[Int]`.

See also: [status](#status), [result](#result-1).

### result

```
result(job: Int) raises -> Result
```

A finished job's tag and results (Worker_Result). The job is then discarded. A job that failed or was cancelled raises its error, and one that has not finished raises `Worker job not finished`.

See also: [Result](#result), [cancel](#cancel).

### cancel

```
cancel(job: Int) -> None
```

Removes a job from the queue, or stops it if it is running (Worker_Cancel). Its handle is not valid afterwards.

See also: [result](#result-1), [completed](#completed).

### completed

```
completed(pollword: Int = 0) -> Int
```

The next finished job not yet collected, among those submitted with this pollword (0 for any of the program's), or 0 if there is none (Worker_Completed).

See also: [cancel](#cancel), [SharedMemory.window_of](#sharedmemorywindow_of).

### SharedMemory

```
SharedMemory(start: Int, length: Int) raises
```

Part of the program's memory shared with the workers, until the `SharedMemory` is destroyed (Worker_ShareMemory 0 and 1). On BOX the workers run outside the program and need a window onto its memory. On ROSLIN they are the program's own threads, so the window is the memory itself.

The fields are `start`, the memory's address, and `window`, its address in the window.

#### SharedMemory.window_of

```
shared.window_of(address: Int) -> Int
```

The address in the window of a byte of the shared memory. This is the address to pass to a job and to `use_pollword`. On ROSLIN it is the same address.

See also: [completed](#completed), [load_kernel](#load_kernel).

### load_kernel

```
load_kernel(file_name: String) raises -> Int
```

Loads an application kernel from a kernel file (Worker_LoadKernel). On ROSLIN it raises `Application kernels are not on ROSLIN yet`, because a kernel file is code for BOX's 32-bit machine.

See also: [SharedMemory.window_of](#sharedmemorywindow_of), [unload_kernel](#unload_kernel).

### unload_kernel

```
unload_kernel(kernel: Int) -> None
```

Unloads an application kernel, cancelling its jobs (Worker_UnloadKernel). On ROSLIN no kernel can have been loaded.

See also: [load_kernel](#load_kernel).

### Worker errors

| Number | Text |
|---|---|
| &C0180 | Bad worker job handle |
| &C0181 | Unknown worker kernel |
| &C0182 | Bad arguments for the worker kernel |
| &C0183 | Bad buffer for a worker job |
| &C0184 | Worker job not finished |
| &C0185 | Worker job cancelled |
| &C0186 | Worker job failed: abort on data transfer |
| &C0187 | Too many worker jobs |
| &C0188 | Bad worker range |
| &C0189 | Bad pollword for a worker job |
| &C018A | No worker threads |
| &C018B | Bad Worker reason code |
| &C018C | Not a Worker shared window |
| &C018D | No room for a worker job |
| &C018E | Bad worker kernel code |
| &C018F | Application kernels are not on ROSLIN yet |

### Using workers from a desktop program

The Workers example that comes with ROSLIN draws the Mandelbrot set in a window, with one job for each row. In outline:

1. It creates a sprite of 32 bits a pixel and a pollword in the same memory, and shares that memory.
2. It calls `desk.use_pollword(shared.window_of(pollword))`.
3. It submits one job for each row, with the row's address in the sprite as the output, and the row's number as the tag.
4. In `pollword_non_zero`, it sets the pollword back to 0 first, then collects every finished job with `completed` and `result`, and asks for the rows they wrote to be redrawn.
5. In `redraw`, it plots the sprite.

```mojo
from riscos import workers
from riscos.workers import Args
from riscos.swi import alloc, free, addr, words


def main() raises:
    var w = 64
    var row = alloc(w * 4)
    var poll = alloc(4)
    var a = Args()
    a.add(addr(row))
    a.add(w)
    a.add(256)
    a.add(workers.MANDEL_COUNTS)
    a.add(0)
    a.add_fixed(-2.0)
    a.add_fixed(3.0 / Float64(w))
    a.add_fixed(0.0)
    var job = workers.submit(workers.KERNEL_MANDEL_ROW, a, addr(poll), 7)
    while words(addr(poll))[0] == 0:
        pass
    var res = workers.result(job)
    print("tag", res.tag, "iterations", res.words[0], "inside", res.words[2])
    free(row)
    free(poll)
```

## Text

`riscos.text` formats numbers for programs that display them.

```mojo
from riscos.text import fixed, hex, pad_left, to_int


def main():
    print(fixed(3.14159, 2))           # 3.14
    print(hex(0xA6E, 3))               # &A6E
    print(pad_left(String(42), 6))     #     42
    print(to_int("&FF"), to_int("0x10"), to_int("  -12"))
```

### fixed

```
fixed(x: Float64, places: Int = 2) -> String
```

A number with a given number of decimal places, rounded half away from zero, as BASIC's `STR$` does with `@%` set to a fixed format. The whole part must fit in a 64-bit integer. `print` and `String` write a `Float64` in full instead.

See also: [hex](#hex).

### hex

```
hex(n: Int, digits: Int = 8) -> String
```

A number in hexadecimal with `&` in front, as RISC OS writes it. For example, `hex(255, 2)` is `&FF`. The low `digits` × 4 bits are written, in upper case. This is `riscos.text.hex`, whereas the standard library's built-in `hex` writes `0xff`.

See also: [fixed](#fixed), [pad_left](#pad_left).

### pad_left

```
pad_left(s: String, width: Int) -> String
```

The string with spaces in front, to make it `width` bytes long.

See also: [hex](#hex), [pad_right](#pad_right).

### pad_right

```
pad_right(s: String, width: Int) -> String
```

The string with spaces after it, to make it `width` bytes long.

See also: [pad_left](#pad_left), [to_int](#to_int).

### to_int

```
to_int(s: String) -> Int
```

The number at the start of a string: decimal, or hexadecimal after `&` or `0x`, with an optional `-` before it. Leading spaces are skipped, and reading stops at the first character that is not a digit. A string with no number returns 0, and the function never raises.

See also: [pad_right](#pad_right).

## Maths

`riscos.maths` gives BBC BASIC's names to some of the standard library's mathematics. `std.math` has the rest, as [numbers and mathematics](../library/02-numbers-and-mathematics.md#stdmath) describes.

```mojo
from riscos.maths import power, radians, degrees, PI


def main():
    print(power(2.0, 0.5), radians(180.0), degrees(PI / 2.0))
```

### PI

```
comptime PI = 3.141592653589793
```

BBC BASIC's `PI`.

See also: [power](#power).

### power

```
power(x: Float64, y: Float64) -> Float64
```

`x` to the power `y`: BASIC's `x^y`. It is `std.math.pow`.

See also: [PI](#pi), [exp2](#exp2).

### exp2

```
exp2(x: Float64) -> Float64
```

2 to the power `x`. It is `std.math.exp2`.

See also: [power](#power), [radians](#radians).

### radians

```
radians(degrees: Float64) -> Float64
```

Degrees as radians: BASIC's `RAD`.

See also: [exp2](#exp2), [degrees](#degrees).

### degrees

```
degrees(radians: Float64) -> Float64
```

Radians as degrees: BASIC's `DEG`.

See also: [radians](#radians).

## See also

- [Desktop applications: pollwords](07-desktop-applications.md#desktopuse_pollword)
- [Numbers and mathematics](../library/02-numbers-and-mathematics.md)
- [Strings: conversions](../library/03-strings.md#conversions)
