# System and time

`System` gives access to the operating system: the environment, the command line, running programs, the clock and the end of the program. `Date`, `Time`, `NaiveDateTime`, `DateTime` and `Duration` represent dates and times. This chapter lists them. Running other programs on ROSLIN, where there is no command shell, is described in more detail in [The environment and processes](../riscos/03-environment-and-processes.md).

## System

| Function | Returns |
|---|---|
| `System.get_env(name, default \\ nil)` | An environment variable |
| `System.fetch_env(name)`, `System.fetch_env!(name)` | `{:ok, v}` or `:error`; or the value or an error |
| `System.get_env()` | Every variable, as a map |
| `System.put_env(name, value)`, `System.delete_env(name)` | Sets or removes one, for this emulator and the programs it starts |
| `System.argv()` | The script's arguments |
| `System.cmd(program, args, opts \\ [])` | `{output, status}`: runs a program, with no shell |
| `System.shell(command)` | Runs a command line in a shell; ROSLIN has none, so this fails |
| `System.find_executable(name)` | A program's path on `PATH`, or `nil` |
| `System.halt(status \\ 0)` | Ends the emulator immediately |
| `System.stop(status \\ 0)` | Stops every application, then ends |
| `System.at_exit(fun)` | A function to run when a script ends |
| `System.version()`, `System.otp_release()` | `"1.20.5"`, `"29"` |
| `System.pid()` | The emulator's Linux process number |
| `System.user_home()`, `System.tmp_dir()` | The home and temporary directories |
| `System.monotonic_time(unit)` | A time that only goes forward, for measuring |
| `System.system_time(unit)`, `System.os_time(unit)` | The time since 1970 |
| `System.schedulers_online()` | The number of schedulers |

```elixir
{out, 0} = System.cmd("ls", ["-l", "/home/Documents"])
home = System.get_env("HOME", "/home")
```

## Dates and times

| Type | Holds | Literal |
|---|---|---|
| `Date` | A day | `~D[2026-11-22]` |
| `Time` | A time of day | `~T[14:05:09.104]` |
| `NaiveDateTime` | A day and time, with no zone | `~N[2026-11-22 14:05:09]` |
| `DateTime` | A day and time in a zone | `~U[2026-11-22 14:05:09Z]` |
| `Duration` | An amount of years, months, weeks, days, hours, minutes, seconds | `Duration.new!(hour: 2)` |

### Now

```elixir
Date.utc_today()
Time.utc_now()
DateTime.utc_now()
NaiveDateTime.local_now()
DateTime.now("Etc/UTC")
```

Elixir has only the `Etc/UTC` time zone built in. Others need a time zone database, such as the `tz` or `tzdata` package. `NaiveDateTime.local_now/0` returns the machine's local time with no zone, from the system's clock and its zone setting.

### Working with them

| Function | Returns |
|---|---|
| `Date.new(y, m, d)`, `Date.from_iso8601(text)` | A date |
| `Date.add(date, days)`, `Date.diff(a, b)` | A later date; the days between two dates |
| `Date.day_of_week(date)` | 1 for Monday to 7 for Sunday |
| `Date.beginning_of_month(date)`, `Date.end_of_month(date)` | The month's first and last days |
| `Date.range(first, last)` | The days between, as an enumerable |
| `DateTime.add(dt, amount, unit)`, `DateTime.diff(a, b, unit)` | A later time; the difference |
| `DateTime.shift(dt, duration)`, `Date.shift(date, duration)` | Moved by a `Duration` or keyword list |
| `DateTime.to_unix(dt)`, `DateTime.from_unix(n)` | Seconds since 1970 |
| `DateTime.to_iso8601(dt)`, `DateTime.from_iso8601(text)` | ISO 8601 text |
| `Calendar.strftime(value, format)` | Formatted text: `"%d %b %Y %H:%M"` |
| `Date.compare(a, b)`, `DateTime.compare(a, b)` | `:lt`, `:eq` or `:gt` |
| `DateTime.before?(a, b)`, `DateTime.after?(a, b)` | Order |

```elixir
Date.diff(~D[2027-01-01], Date.utc_today())
Calendar.strftime(DateTime.utc_now(), "%d %b %Y %H:%M")    # "22 Nov 2026 14:05"
Date.shift(~D[2026-01-31], month: 1)                        # ~D[2026-02-28]
```

Compare dates and times with their modules' `compare/2`, never with `<` and `>`, which compare their fields as maps.

## Timing

```elixir
{micro, result} = :timer.tc(fn -> Enum.sum(1..1_000_000) end)
Process.sleep(500)
```
