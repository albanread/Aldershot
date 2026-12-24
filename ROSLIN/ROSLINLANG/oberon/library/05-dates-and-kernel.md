# Dates and Kernel

## Dates

| | |
|---|---|
| `Now(date, time)`, `NowUTC(date, time)` | local, and at Greenwich without summer time |
| `Seconds()` | the seconds since the start of 1970 |
| `Number(date)`, `FromNumber(n, date)` | a day's number, and back, for adding days |
| `Valid(date)` | whether there is such a day |
| `DayOfWeek(date)` | 0 is Monday |
| `ToString(date, s)`, `TimeToString(time, s)` | as 2026-12-07 and 19:05:00 |

```oberon
MODULE UseDates;
  IMPORT Out, Dates;
  VAR d: Dates.Date; s: ARRAY 16 OF CHAR;
BEGIN
  d.year := 2026; d.month := 12; d.day := 7;
  Dates.FromNumber(Dates.Number(d) + 30, d);
  Dates.ToString(d, s); Out.String(s); Out.Int(Dates.DayOfWeek(d), 3); Out.Ln
END UseDates.
```

```text
2027-01-06  2
```

## Kernel

This module concerns the program, and where it runs.

| | |
|---|---|
| `ArgCount()`, `Arg(i, s)` | the words after the program's name, numbered from 1 |
| `Variable(name, s, there)` | one of its environment variables |
| `Time()` | the milliseconds since the program started |
| `Wait(ms)` | waits for that long |
| `Collect` | frees unused memory immediately |
| `Used()` | the bytes of memory in use |
| `Stop(why)` | ends the program as a trap does, with your message |
| `OnTrap(p)` | `p`, a `PROCEDURE [ccall]`, is called when a trap has ended the program, so that it can save what would be lost |
| `TrapText(s)` | within `p`, the trap's message |
