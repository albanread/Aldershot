# C mathematics and time

This chapter describes the C library's mathematics (`math.h`), time and dates (`time.h`), error numbers (`errno.h`), signals (`signal.h`), non-local jumps (`setjmp.h`) and locales (`locale.h`).

## Mathematics

`math.h`'s functions take and return `double`. Each has a `float` form ending `f` (`sqrtf`) and a `long double` form ending `l` (`sqrtl`). `tgmath.h` chooses among them by the argument's type. The mathematics library is part of musl's `libc.a` on ROSLIN, so `-lm` is accepted but not needed.

| Function | Returns |
|---|---|
| `sqrt(x)`, `cbrt(x)` | Square root, cube root |
| `pow(x, y)` | x to the power y |
| `exp(x)`, `exp2(x)`, `expm1(x)` | e to the x, 2 to the x, e to the x less 1 |
| `log(x)`, `log2(x)`, `log10(x)`, `log1p(x)` | Natural logarithm, base 2, base 10, log of 1 + x |
| `sin`, `cos`, `tan` | Trigonometry, in radians |
| `asin`, `acos`, `atan`, `atan2(y, x)` | The inverses; `atan2` the angle of the point (x, y), with its quadrant |
| `sinh`, `cosh`, `tanh`, `asinh`, `acosh`, `atanh` | Hyperbolic functions |
| `hypot(x, y)` | The length of (x, y), without overflow |
| `fabs(x)` | The absolute value |
| `floor(x)`, `ceil(x)` | Down, up, to an integer |
| `trunc(x)` | Towards zero |
| `round(x)`, `lround(x)` | To the nearest, halves away from zero; `lround` returns a `long` |
| `rint(x)`, `nearbyint(x)` | To the nearest in the current rounding mode |
| `fmod(x, y)`, `remainder(x, y)` | Remainders |
| `modf(x, &ip)`, `frexp`, `ldexp` | Parts of a floating value |
| `fmin`, `fmax`, `fdim`, `fma(x, y, z)` | Least, greatest, positive difference, x × y + z in one rounding |
| `copysign(x, y)`, `nextafter(x, y)` | x with y's sign; the next value towards y |
| `erf`, `erfc`, `tgamma`, `lgamma` | Error and gamma functions |
| `isnan`, `isinf`, `isfinite`, `isnormal`, `signbit`, `fpclassify` | Testing a value (macros) |

The constants `M_PI`, `M_E`, `M_SQRT2`, `M_LN2` and the like are defined with `-std=gnu17` (or `_DEFAULT_SOURCE`), and `INFINITY` and `NAN` are always defined. C++ has `std::numbers::pi` (`<numbers>`).

```c
#include <math.h>
#include <stdio.h>

int main(void)
{
    for (int deg = 0; deg <= 90; deg += 30) {
        double r = deg * M_PI / 180;
        printf("%2d degrees: sin %.4f, cos %.4f\n", deg, sin(r), cos(r));
    }
    printf("hypot(3, 4) = %g, round(2.5) = %g, floor(-2.5) = %g\n", hypot(3, 4), round(2.5), floor(-2.5));
    return 0;
}
```

On AArch64 a `long double` is computed in software, and is much slower than a `double`.

## Time

| Type or function | Is |
|---|---|
| `time_t time(time_t *t)` | Seconds since 1 January 1970, UTC. `time_t` is 64 bits |
| `int clock_gettime(clockid_t c, struct timespec *t)` | A clock to the nanosecond: `CLOCK_REALTIME`, the date and time; `CLOCK_MONOTONIC`, which never goes backwards, for measuring intervals |
| `clock_t clock(void)` | Processor time used by the program; divide by `CLOCKS_PER_SEC` |
| `struct tm *gmtime_r(const time_t *t, struct tm *out)` | The time as UTC's year, month, day, hour ... |
| `struct tm *localtime_r(const time_t *t, struct tm *out)` | The same in local time |
| `time_t mktime(struct tm *tm)` | The reverse, from local time |
| `size_t strftime(char *buf, size_t n, const char *fmt, const struct tm *tm)` | Formats a time |
| `double difftime(time_t a, time_t b)` | `a - b`, in seconds |
| `int nanosleep(const struct timespec *t, struct timespec *left)` | Waits; `sleep(s)` and `usleep(us)` in `unistd.h` |

`struct tm` has `tm_year` (years since 1900), `tm_mon` (0 to 11), `tm_mday` (1 to 31), `tm_hour`, `tm_min`, `tm_sec`, `tm_wday` (0 is Sunday) and `tm_yday`. Use the `_r` forms, which write to the caller's structure, because `gmtime` and `localtime` return a shared one.

| `strftime` | Output | | `strftime` | Output |
|---|---|---|---|---|
| `%Y` | 2026 | | `%H` | Hour, 00 to 23 |
| `%m` | Month, 01 to 12 | | `%M` | Minute |
| `%d` | Day, 01 to 31 | | `%S` | Second |
| `%b`, `%B` | Dec, December | | `%a`, `%A` | Sat, Saturday |
| `%F` | 2026-12-05 | | `%T` | 14:30:00 |
| `%j` | Day of the year | | `%Z` | The zone's name |

```c
#include <stdio.h>
#include <time.h>

int main(void)
{
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    time_t now = time(NULL);
    struct tm tm;
    char text[64];
    strftime(text, sizeof text, "%A %d %B %Y, %H:%M:%S", localtime_r(&now, &tm));
    printf("%s\n", text);
    clock_gettime(CLOCK_MONOTONIC, &t1);
    printf("that took %ld ns\n", (t1.tv_sec - t0.tv_sec) * 1000000000L + (t1.tv_nsec - t0.tv_nsec));
    return 0;
}
```

ROSLIN has no time zone database. The environment variable `TZ` specifies the zone in POSIX's form, such as `GMT0BST,M3.5.0/1,M10.5.0` for the United Kingdom. ROSLIN sets it when the machine starts, to the zone chosen in `!Network`. Without it, local time is UTC.

RISC OS's own clock, `OS_ReadMonotonicTime`, counts centiseconds since the machine started. A desktop program on the Wimp's SWIs uses it with `Wimp_PollIdle`.

## Errors: errno

Many of the C library's functions report a failure by their result (-1, `NULL`) and give the reason in `errno`, a number that the next call may change. Read it immediately after the failing call:

| `errno` | Means |
|---|---|
| `ENOENT` | No such file or directory |
| `EACCES`, `EPERM` | Not allowed |
| `EEXIST` | Already exists |
| `ENOTDIR`, `EISDIR` | Not a directory; is a directory |
| `ENOSPC` | The disc is full |
| `ENOMEM` | Out of memory |
| `EINVAL` | A bad argument |
| `EINTR` | Interrupted by a signal: try again |
| `EAGAIN` | Not ready now: try again later |
| `ERANGE` | A result out of range |
| `EPIPE` | Writing to a pipe or socket whose other end is closed |

`strerror(errno)` returns the message, and `perror("what")` prints it after the program's own words.

## Signals

A signal is Linux's notification to a process of an event: a fault (`SIGSEGV`, `SIGFPE`, `SIGILL`, `SIGBUS`), a request to end (`SIGTERM`, and `SIGINT`, which Escape in a task window sends), a child's end (`SIGCHLD`) or a write to a broken pipe (`SIGPIPE`). Most signals end the program unless it handles them:

```c
#include <signal.h>
#include <stdio.h>
#include <unistd.h>

static volatile sig_atomic_t stop;

static void on_interrupt(int sig)
{
    (void)sig;
    stop = 1;                           /* only set a flag: almost nothing else is safe here */
}

int main(void)
{
    struct sigaction sa = {0};
    sa.sa_handler = on_interrupt;
    sigaction(SIGINT, &sa, NULL);
    while (!stop) {
        printf("working; Escape stops\n");
        fflush(stdout);
        sleep(1);
    }
    printf("stopped cleanly\n");
    return 0;
}
```

A handler runs in the middle of whatever the program was doing, so it may call only *async-signal-safe* functions (`write`, `_exit`, not `printf` or `malloc`). The safe pattern is to set a `volatile sig_atomic_t` flag and return. `signal(SIGPIPE, SIG_IGN)` makes a write to a closed socket fail with `EPIPE` instead of ending the program, which every network program needs.

## setjmp and longjmp

`setjmp(buf)` saves the current position, and returns 0. A later `longjmp(buf, v)` from a function it called returns there again, with `v`. This is C's way of escaping from deep in a computation, as a parser does on an error. It does not free anything on the way, and the local variables changed after `setjmp` must be `volatile` to be read after the jump. In C++, use exceptions.

## Locales

`setlocale(LC_ALL, "")` takes the locale from the environment. Until a program calls it, the program runs in the "C" locale, whose decimal point is `.` and whose characters are bytes. Calling it with a UTF-8 locale lets `mbstowcs` and the wide-character functions read UTF-8. musl's named locales otherwise behave as "C": `printf` keeps `.` as the decimal point and `strcoll` compares as `strcmp`.

## See also

- [The C library](01-the-c-library.md)
- [Linux calls](05-linux-calls.md)
