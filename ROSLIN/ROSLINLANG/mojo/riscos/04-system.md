# riscos.system

`riscos.system` reaches the parts of RISC OS that are not files or windows: `*` commands, the command line the program was run with, system variables, the time and date, the keyboard and the hourglass. Its calls are the kernel's and the Territory Manager's SWIs, and each function names the SWI it uses.

```mojo
from riscos import system


def main() raises:
    system.set_var("MyApp$Greeting", "Hello")
    print(system.read_var("MyApp$Greeting"))
    print(system.date_text())                    # 10:30:15 05-Oct-2026
    var t0 = system.monotonic_time()
    system.sleep(50)                             # half a second
    print(system.monotonic_time() - t0, "centiseconds")
```

## Star commands

### cli

```
cli(command: String) raises -> None
```

Runs a `*` command, as BBC BASIC's `OSCLI` does (OS_CLI). The command may start with `*`, and may contain system variables, which are translated as on the command line. The command's error is raised, or `The command failed` if it has no text.

On ROSLIN the command is run by libriscos's command line, which recognises ROSLIN's built-in commands, aliases, and programs and Obey files by name. See ROSLIN's star commands manual for the list.

```mojo
from riscos import system


def main() raises:
    system.cli("Set MyApp$Dir <Wimp$ScrapDir>")
    system.cli("Echo <MyApp$Dir>")
```

See also: [exit](#exit).

### exit

```
exit(code: Int = 0) -> None
```

Ends the program immediately, with a return code (OS_Exit with "ABEX" in R1 and the code in R2). On ROSLIN standard output is flushed first, and the code becomes the process's exit status.

See also: [cli](#cli).

## The command line

### command_line

```
command_line() -> String
```

The command that ran the program, as OS_GetEnv returns it: the program's name, then its arguments. On ROSLIN it is built from the process's own arguments, joined with spaces.

See also: [arg_count](#arg_count).

### arg_count

```
arg_count() -> Int
```

How many words the command line has, the program's name being the first: C's `argc`. Double quotes group words.

See also: [command_line](#command_line), [arg](#arg).

### arg

```
arg(n: Int) -> String
```

Word `n` of the command line: 0 is the program, 1 its first argument. A word beyond the end returns `""`.

See also: [arg_count](#arg_count), [args](#args).

### args

```
args() -> List[String]
```

Every word of the command line, the program's name first: C's `argv`.

```mojo
from riscos import system


def main():
    print(system.arg_count(), "words")
    for w in system.args():
        print("[" + w + "]")
```

See also: [std.sys.argv](../library/06-system-and-files.md#argv).

## System variables

A system variable is a named value that RISC OS keeps for every program: `Wimp$ScrapDir`, `Obey$Dir`, `Sys$Time` and an application's own `MyApp$Dir`. Names ignore case. On ROSLIN they are kept by libriscos and shared between ROSLIN's programs.

### read_var

```
read_var(name: String) -> String
```

A variable's value as text (OS_ReadVarVal with R4 = 3). A number is returned in decimal, and a macro is expanded. A variable that is not set returns `""`. The name may contain wildcards, and the first match is returned. The value is at most 1023 bytes.

See also: [var_exists](#var_exists).

### var_exists

```
var_exists(name: String) -> Bool
```

Whether a variable is set.

See also: [read_var](#read_var), [set_var](#set_var).

### set_var

```
set_var(name: String, value: String) raises -> None
```

Sets a variable to a string (OS_SetVarVal, type 0), as `*Set` does.

See also: [var_exists](#var_exists), [set_var_macro](#set_var_macro).

### set_var_macro

```
set_var_macro(name: String, value: String) raises -> None
```

Sets a variable to a macro, which is translated each time it is read (type 2), as `*SetMacro` does.

See also: [set_var](#set_var), [set_var_number](#set_var_number).

### set_var_number

```
set_var_number(name: String, value: Int) raises -> None
```

Sets a variable to a number (type 1), as `*SetEval` does.

See also: [set_var_macro](#set_var_macro), [unset_var](#unset_var).

### unset_var

```
unset_var(name: String) -> None
```

Deletes a variable, as `*Unset` does. A variable that is not set is not an error.

See also: [set_var_number](#set_var_number), [gstrans](#gstrans).

### gstrans

```
gstrans(text: String) -> String
```

A string with its system variables (`<Name>`) and `|` escapes translated, as `*Echo` translates them (OS_GSTrans). If the translation fails, the text is returned unchanged. The result is at most 1023 bytes.

```mojo
from riscos import system


def main() raises:
    system.set_var_number("MyApp$Count", 3)
    system.set_var_macro("MyApp$Path", "<MyApp$Dir>.")
    print(system.read_var("MyApp$Count"), system.var_exists("MyApp$Count"))
    print(system.gstrans("Scrap is <Wimp$ScrapDir>|M"))
    system.unset_var("MyApp$Count")
```

See also: [unset_var](#unset_var).

## Time

### monotonic_time

```
monotonic_time() -> Int
```

Centiseconds since the machine started (OS_ReadMonotonicTime): BBC BASIC's `TIME`, without the means to set it. Use it to time things. On ROSLIN it comes from Linux's monotonic clock, as a 32-bit value, so it wraps round after about 248 days. Subtract two readings to obtain an interval.

See also: [sleep](#sleep).

### sleep

```
sleep(centiseconds: Int) -> None
```

Waits for a time, by reading `monotonic_time` until it has passed. The program does nothing else meanwhile, and uses its processor while it waits. A Wimp program should ask for a null event at a time instead. See [want_null_events](07-desktop-applications.md#desktopwant_null_events).

See also: [monotonic_time](#monotonic_time), [utc_time](#utc_time).

### utc_time

```
utc_time() -> Tuple[Int, Int]
```

The current time as RISC OS keeps it: centiseconds since the start of 1900, in five bytes (OS_Word 14, reason 3). The result is the low four bytes as a word, then the fifth byte.

See also: [sleep](#sleep), [date_text](#date_text).

### date_text

```
date_text(format: String = "") -> String
```

The current date and time, as text. With no format it is the territory's standard form, `10:30:15 05-Oct-2026` (Territory_ConvertStandardDateAndTime). A format has the `%` codes of `Sys$DateFormat` (Territory_ConvertDateAndTime). It returns `""` if the conversion fails.

| Code | Meaning | Code | Meaning |
|---|---|---|---|
| `%24` | Hour, 00 to 23 | `%DY` | Day of the month, 01 to 31 |
| `%12` | Hour, 01 to 12 | `%ST` | The day's suffix: `st`, `nd`, `rd` or `th` |
| `%MI` | Minutes, 00 to 59 | `%MN` | Month, 01 to 12 |
| `%SE` | Seconds, 00 to 59 | `%M3` | Month, three letters |
| `%CS` | Centiseconds, 00 to 99 | `%MO` | Month in full |
| `%AM`, `%PM` | `am` or `pm` | `%CE` | Century: the year's first two digits |
| `%WE` | Day of the week in full | `%YR` | The year's last two digits |
| `%W3` | Day of the week, three letters | `%DN` | Day of the year, 001 to 366 |
| `%WN` | Day of the week as a number, 1 (Sunday) to 7 | `%WK` | Week of the year, 00 to 53 |
| `%TZ` | The time zone's name | `%%` | A `%` sign |

A `Z` after the `%` omits leading zeros, so `%ZDY` produces `5` rather than `05`. The codes ignore case, an unknown code writes nothing, and the time is the local time.

```mojo
from riscos import system


def main():
    print(system.date_text())
    print(system.date_text("%24:%MI:%SE"))
    print(system.date_text("%WE, %DY %MO %CE%YR"))
```

See also: [utc_time](#utc_time), [time_text](#time_text).

### time_text

```
time_text(low: Int, high: Int, format: String = "") -> String
```

A five-byte time, such as `utc_time` returns or a file's date stamp contains, as text, either in the standard form or with a format as for `date_text`.

See also: [date_text](#date_text).

## The hourglass

The hourglass replaces the pointer while a program is busy.

### hourglass_on

```
hourglass_on() -> None
```

Shows the hourglass, after a short delay (Hourglass_On).

See also: [hourglass_off](#hourglass_off).

### hourglass_off

```
hourglass_off() -> None
```

Removes the hourglass (Hourglass_Off). Calls to `hourglass_on` and `hourglass_off` should be paired.

See also: [hourglass_on](#hourglass_on), [hourglass_percentage](#hourglass_percentage).

### hourglass_percentage

```
hourglass_percentage(percent: Int) -> None
```

Shows a percentage under the hourglass (Hourglass_Percentage).

```mojo
from riscos import system


def main():
    system.hourglass_on()
    for p in range(0, 101, 10):
        system.hourglass_percentage(p)
        system.sleep(5)
    system.hourglass_off()
```

See also: [hourglass_off](#hourglass_off).

## The keyboard

These functions read the keyboard as a program without windows does. A Wimp program receives keys as events instead. See [WimpApp.key](07-desktop-applications.md#wimpappkey).

### inkey

```
inkey(centiseconds: Int) -> Int
```

Waits up to the given time for a key, and returns its code, or -1 if none arrived (OS_Byte 129): BBC BASIC's `INKEY` with a positive argument. Escape returns 27. On ROSLIN, a program that is not a Wimp task reads the key from its standard input, to which `!GraphTask` and a task window send typed keys. `inkey(0)` tests for a key without waiting. In a Wimp task, keys arrive through Wimp_Poll instead, and `inkey` always returns -1.

See also: [key_down](#key_down).

### key_down

```
key_down(key: Int) -> Bool
```

Whether a key is currently held down. `key` is its negative INKEY number, such as -99 for Space or -26 for the left arrow (OS_Byte 129 with R2 = &FF, BASIC's `INKEY(-n)`). On ROSLIN this scan is answered by libriscos, both inside and outside a Wimp task.

See also: [inkey](#inkey), [get_key](#get_key).

### get_key

```
get_key() -> Int
```

Waits for a key and returns its code (OS_ReadC): BASIC's `GET`. Escape returns 27, and the Escape condition is cleared (OS_Byte 126). On ROSLIN the key is read from standard input, and at the end of the input the result is 27.

See also: [key_down](#key_down), [escape_pressed](#escape_pressed).

### escape_pressed

```
escape_pressed() -> Bool
```

Whether Escape has been pressed since the last check. The condition is cleared (OS_Byte 126).

```mojo
from riscos import system


def main():
    print("Press a key within five seconds")
    var k = system.inkey(500)
    if k < 0:
        print("no key")
    else:
        print("key", k)
```

See also: [get_key](#get_key).

## SWI numbers

The module defines these constants: `OS_ReadC` (&04), `OS_CLI` (&05), `OS_Byte` (&06), `OS_Word` (&07), `OS_GetEnv` (&10), `OS_Exit` (&11), `OS_ReadVarVal` (&23), `OS_SetVarVal` (&24), `OS_ReadMonotonicTime` (&42), `Territory_ConvertDateAndTime` (&4304B) and `Territory_ConvertStandardDateAndTime` (&4304C).

## See also

- [riscos.files](03-files.md)
- [System, time and files](../library/06-system-and-files.md)
- [SWIs on ROSLIN](12-swis-on-roslin.md#the-kernel)
