# The system and time

This chapter describes the modules that give access to the operating system and the clock: `os`, `init`, `timer` and `calendar`. Running other programs, which on ROSLIN needs care, is described in [The environment and processes](../riscos/03-environment-and-processes.md).

## The os module

| Function | Returns |
|---|---|
| `os:getenv()` | Every environment variable, as `"NAME=value"` strings |
| `os:getenv(Name)` | The value, or `false` |
| `os:getenv(Name, Default)` | The value, or `Default` |
| `os:putenv(Name, Value)`, `os:unsetenv(Name)` | Sets or removes a variable for this emulator and the programs it starts |
| `os:env()` | Every variable, as `{Name, Value}` pairs |
| `os:type()` | `{unix, linux}` |
| `os:version()` | The Linux kernel's version, as `{Major, Minor, Release}` |
| `os:getpid()` | The emulator's process number, as a string |
| `os:find_executable(Name)` | The full path of a program on `PATH`, or `false` |
| `os:system_time/0,1`, `os:perf_counter/0,1` | The time, and a high-resolution counter |
| `os:set_signal(Signal, Option)` | How the emulator treats a signal; see [The environment and processes](../riscos/03-environment-and-processes.md#signals) |
| `os:cmd(Command)` | The output of a command run by `/bin/sh`. ROSLIN has no `/bin/sh`, so this does not work |

```erlang
Home = os:getenv("HOME", "/home"),
case os:getenv("ROSLIN_TASKWINDOW") of
    "1" -> interactive;
    false -> batch
end.
```

## The init module

`init` is the first process. It starts and stops the system.

| Function | Does |
|---|---|
| `init:stop()`, `init:stop(Status)` | Stops every application in order and ends the emulator |
| `init:restart()` | Stops every application and starts them again, in the same emulator |
| `init:get_plain_arguments()` | The plain arguments of the command line, as strings |
| `init:get_argument(Flag)` | `{ok, [[Value, ...]]}` for each `-Flag Value ...` given |
| `init:get_arguments()` | Every flag given |
| `init:script_id()` | The boot script's name and version |

```erlang
%% *Erl -noshell -s report main -extra in.csv out.txt
main() ->
    [In, Out] = init:get_plain_arguments(),
    run(In, Out),
    init:stop().
```

## The timer module

| Function | Does |
|---|---|
| `timer:sleep(Ms)` | Waits |
| `timer:apply_after(Ms, M, F, Args)` | Calls a function once, after a delay |
| `timer:apply_interval(Ms, M, F, Args)`, `timer:apply_repeatedly/4` | Calls a function repeatedly |
| `timer:send_after(Ms, Pid, Msg)`, `timer:send_interval(Ms, Pid, Msg)` | Sends a message after a delay, or repeatedly |
| `timer:cancel(TRef)` | Stops a timer |
| `timer:tc(Fun)`, `timer:tc(M, F, Args)` | `{Microseconds, Value}`, the time a call took |
| `timer:seconds(N)`, `timer:minutes(N)`, `timer:hours(N)`, `timer:hms(H, M, S)` | A time in milliseconds |

For one message after a delay, `erlang:send_after/3` is lighter than `timer:send_after/3`, because it does not use the timer server.

```erlang
{Micro, Result} = timer:tc(fun() -> lists:sum(lists:seq(1, 1000000)) end),
io:format("~p in ~p ms~n", [Result, Micro div 1000]).
```

## Clocks

Erlang has two kinds of time:

- **Monotonic time**, from `erlang:monotonic_time/0,1`, only goes forward, and is suitable for measuring how long something takes and for timeouts.
- **System time**, from `erlang:system_time/0,1` and `os:system_time/0,1`, is the time of day, and can jump when the clock is set.

```erlang
erlang:system_time(second)                     % seconds since 1970
calendar:system_time_to_rfc3339(erlang:system_time(second))
                                               % "2026-11-22T14:05:09+00:00"
```

ROSLIN sets its clock from the network when it starts. The emulator follows the system clock's changes smoothly by default, so monotonic time stays steady.

## The calendar module

`calendar` works on dates as `{Year, Month, Day}`, times as `{Hour, Minute, Second}`, and date-times as `{Date, Time}`. OTP 29's `calendar` is faster, and handles years before 1.

| Function | Returns |
|---|---|
| `local_time()`, `universal_time()` | The current date-time |
| `local_time_to_universal_time_dst(DT)`, `universal_time_to_local_time(DT)` | Between local time and UTC |
| `day_of_the_week(Date)` | 1 for Monday to 7 for Sunday |
| `is_leap_year(Y)`, `last_day_of_the_month(Y, M)` | Calendar facts |
| `valid_date(Date)` | Whether a date exists |
| `date_to_gregorian_days(Date)`, `gregorian_days_to_date(N)` | Days counted from year 0 |
| `datetime_to_gregorian_seconds(DT)`, `gregorian_seconds_to_datetime(N)` | Seconds counted from year 0 |
| `time_difference(DT1, DT2)` | The difference, as `{Days, Time}` |
| `iso_week_number(Date)` | `{Year, Week}` |
| `system_time_to_rfc3339(T)`, `system_time_to_rfc3339(T, Options)` | An RFC 3339 date-time string |
| `rfc3339_to_system_time(String)` | A system time from such a string |
| `system_time_to_local_time(T, Unit)`, `system_time_to_universal_time(T, Unit)` | A date-time from a system time |

```erlang
{Date, {H, M, _}} = calendar:local_time(),
Days = calendar:date_to_gregorian_days(2027, 1, 1) - calendar:date_to_gregorian_days(Date),
io:format("~p days to the new year, at ~2..0B:~2..0B~n", [Days, H, M]).
```

The time zone is that of the machine, taken from `TZ` or the system's zone file.

## See also

- [The erlang module](01-erlang-module.md#time)
- [The environment and processes](../riscos/03-environment-and-processes.md)
