# Time

[clock](#clock) reads the time, converts times to and from text, and does date arithmetic. [time](#time) and [timerate](#timerate) measure how long a script takes. Timers and delays, [after](../language/12-events.md#after) and [timer](../language/12-events.md#timer), are described in [The event loop](../language/12-events.md).

Times are counted in seconds from the epoch, 00:00:00 UTC on 1 January 1970. Time zones come from the time zone files that `!Tcl` includes in `lib/tcl9.1/tzdata`, and the local zone from the `TZ` environment variable or the system's setting.

RISC OS counts time differently, as a five-byte number of centiseconds since 00:00:00 on 1 January 1900. [riscos::file info](../riscos/02-the-riscos-package.md#riscosfile) returns a file's date in that form. To convert, subtract 2208988800 seconds:

```tcl
set unixSeconds [expr {$centiseconds / 100 - 2208988800}]
```

## The clock command

### clock

```tcl
clock subcommand ?arg ...?
```

#### clock add

```tcl
clock add timeVal ?count unit ...? ?-option value ...?
```

Returns `timeVal` with each `count unit` added, in order. The units are `seconds`, `minutes`, `hours`, `days`, `weekdays`, `weeks`, `months` and `years`, in the singular or plural. Adding months or years keeps the day of the month where it can, and moves to the month's last day where it cannot. `weekdays` skips Saturdays and Sundays. The options are `-gmt`, `-locale` and `-timezone`, as for [clock format](#clock-format), and decide what a day is when a zone changes its clocks.

```tcl
clock add [clock seconds] 1 week 2 days
clock add [clock scan 2026-01-31 -format %Y-%m-%d] 1 month    ;# 28 February
```

See also: [clock](#clock), [clock clicks](#clock-clicks).

#### clock clicks

```tcl
clock clicks ?-milliseconds|-microseconds?
```

Returns a high-resolution counter, with no fixed start, for timing. With an option it counts milliseconds or microseconds since the epoch.

See also: [clock](#clock), [clock add](#clock-add), [clock format](#clock-format).

#### clock format

```tcl
clock format timeVal ?-format string? ?-gmt boolean? ?-locale name? ?-timezone zone?
```

Returns the time `timeVal` as text.

| Option | Meaning |
|---|---|
| `-format string` | The layout, made of the format groups below and other text. The default is `%a %b %d %H:%M:%S %Z %Y`. |
| `-gmt boolean` | Use UTC. The same as `-timezone :UTC`. |
| `-locale name` | The language of month and day names, such as `en` or `fr`. The default is `C`, which is English. `current` takes it from the environment. |
| `-timezone zone` | The time zone: a name such as `:Europe/London`, `:UTC` or `:localtime`, or an offset such as `+0100` |

| Group | Produces |
|---|---|
| `%a` `%A` | The weekday's name, short or full |
| `%b` `%B` | The month's name, short or full. `%h` is the same as `%b`. |
| `%c` | The date and time in the locale's form |
| `%C` | The century, two digits |
| `%d` `%e` | The day of the month, two digits, or padded with a space |
| `%D` | `%m/%d/%Y` |
| `%g` `%G` | The ISO 8601 week-based year, two or four digits |
| `%H` `%k` | The hour from 00 to 23, or padded with a space |
| `%I` `%l` | The hour from 01 to 12, or padded with a space |
| `%j` | The day of the year, three digits |
| `%J` | The Julian Day Number |
| `%m` | The month, two digits |
| `%M` | The minute, two digits |
| `%N` | The month, padded with a space |
| `%p` `%P` | `AM` or `PM`, in upper or lower case |
| `%r` `%R` | The time in the locale's 12-hour form; `%H:%M` |
| `%s` | Seconds since the epoch |
| `%S` | The second, two digits |
| `%T` | `%H:%M:%S` |
| `%u` `%w` | The weekday as a number: 1 to 7 from Monday, or 0 to 6 from Sunday |
| `%U` `%V` `%W` | The week of the year: from Sunday, ISO 8601, or from Monday |
| `%x` `%X` | The date or time in the locale's form |
| `%y` `%Y` | The year, two or four digits |
| `%z` `%Z` | The zone's offset, such as `+0100`, or its name, such as `BST` |
| `%Ec` `%EC` `%EE` `%Ex` `%EX` `%Ey` `%EY` `%Ej` `%EJ` | Locale-specific alternative forms, such as other eras and calendars |
| `%O`x | The group `%`x in the locale's alternative digits |
| `%n` `%t` `%%` | A newline, a tab, a `%` |

```tcl
clock format [clock seconds] -format "%Y-%m-%d %H:%M"
clock format 0 -gmt 1                         ;# Thu Jan 01 00:00:00 GMT 1970
clock format [clock seconds] -format %A -locale fr
```

See also: [clock](#clock), [clock clicks](#clock-clicks), [clock microseconds](#clock-microseconds).

#### clock microseconds

```tcl
clock microseconds
```

Returns the time in microseconds since the epoch.

See also: [clock](#clock), [clock format](#clock-format), [clock milliseconds](#clock-milliseconds).

#### clock milliseconds

```tcl
clock milliseconds
```

Returns the time in milliseconds since the epoch.

See also: [clock](#clock), [clock microseconds](#clock-microseconds), [clock monotonic](#clock-monotonic).

#### clock monotonic

```tcl
clock monotonic
```

Returns a monotonic clock in microseconds. It has no fixed start and never goes backwards, so it is suitable for measuring intervals.

See also: [clock](#clock), [clock milliseconds](#clock-milliseconds), [clock scan](#clock-scan).

#### clock scan

```tcl
clock scan inputString ?-format string? ?-base time? ?-gmt boolean? ?-locale name? ?-timezone zone? ?-validate boolean?
```

Reads a date or time from text and returns it in seconds. With `-format`, the input must follow that layout, using the format groups of [clock format](#clock-format). Without it, Tcl reads a free form: ISO 8601 dates, times such as `14:30`, words such as `today`, `tomorrow`, `next monday` and `3 days ago`.

| Option | Meaning |
|---|---|
| `-base time` | The date that a time of day alone refers to. The default is today. |
| `-validate boolean` | Whether an impossible date, such as 31 February, is an error. The default is 1. With 0, it is moved into range. |
| `-gmt`, `-locale`, `-timezone` | As for [clock format](#clock-format) |

```tcl
clock scan "2026-11-18 09:30" -format "%Y-%m-%d %H:%M"
clock scan "tomorrow"
```

Errors: `input string does not match supplied format`. `unable to convert date-time string "x": syntax error`.

See also: [clock](#clock), [clock monotonic](#clock-monotonic), [clock seconds](#clock-seconds).

#### clock seconds

```tcl
clock seconds
```

Returns the time in seconds since the epoch.

On ROSLIN the RISC OS system variable `Sys$Time` also contains the time, as text. Read it with `$env(Sys\$Time)` or [riscos::var get](../riscos/02-the-riscos-package.md#riscosvar).

See also: [clock](#clock), [clock scan](#clock-scan).

## Measuring

### time

```tcl
time script ?count?
```

Runs `script` `count` times, by default once, and returns the average time per run as text in the form `N microseconds per iteration`.

```tcl
time { lsort [lseq 10000] } 10
```

On ROSLIN, `Time` with a capital letter is RISC OS's `*Time` command, which prints the date and time. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [timerate](#timerate).

### timerate

```tcl
timerate ?-direct? ?-overhead estimate? ?-calibrate? script ?time? ?maxCount?
```

Runs `script` repeatedly for about `time` milliseconds, by default 1000, or at most `maxCount` times, and returns a list that describes its speed: the microseconds per run, the runs per second, the number of runs and the total time.

| Option | Meaning |
|---|---|
| `-direct` | Run the script directly, without compiling it into a loop |
| `-overhead estimate` | Subtract `estimate` microseconds from each run |
| `-calibrate` | Measure the overhead of the measurement itself, and use it for later calls |

```tcl
timerate { string repeat x 100 } 500
```

See also: [time](#time-1).

## See also

- [The event loop](../language/12-events.md)
- [Numbers and mathematics](05-numbers.md)
