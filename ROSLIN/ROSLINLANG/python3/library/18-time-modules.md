# Time and date modules

This chapter describes the `time` module, which reads clocks and converts times, and the `datetime` module, which represents dates, times and intervals as objects. Times in both are counted from the Linux **epoch**, 00:00:00 UTC on 1 January 1970, unless an entry says otherwise. RISC OS counts its time stamps from 1900 instead, and [File names and file types](../riscos/02-file-names-and-types.md#date-stamps) shows how to convert them.

## time

### Clocks

#### time.time

```python
time.time()
```

Returns the current time as a float, in seconds since the epoch. It follows the system clock, which can be changed, so its value can jump.

```python
import time
start = time.time()
print(time.ctime(start))
```

#### time.time_ns

```python
time.time_ns()
```

Returns the current time as an integer number of nanoseconds since the epoch.

#### time.monotonic

```python
time.monotonic()
```

Returns the value of a clock that never goes backwards, in seconds. Its starting point is not defined, so only differences between readings are meaningful. It is the clock to use for timeouts and frame timing, and the `gamepane` module uses it.

```python
import time
deadline = time.monotonic() + 5
while time.monotonic() < deadline:
    time.sleep(0.5)
```

#### time.monotonic_ns

```python
time.monotonic_ns()
```

Works as `monotonic()`, but returns integer nanoseconds.

#### time.perf_counter

```python
time.perf_counter()
```

Returns the value of the clock with the highest resolution, in seconds, for measuring short durations.

```python
import time
t0 = time.perf_counter()
sum(range(1_000_000))
print(f"{time.perf_counter() - t0:.4f} s")
```

#### time.perf_counter_ns

```python
time.perf_counter_ns()
```

Works as `perf_counter()`, but returns integer nanoseconds.

#### time.process_time

```python
time.process_time()
```

Returns the processor time used by the process, in seconds, not counting time spent asleep.

#### time.process_time_ns

```python
time.process_time_ns()
```

Works as `process_time()`, but returns integer nanoseconds.

#### time.thread_time

```python
time.thread_time()
```

Returns the processor time used by the current thread, in seconds. `thread_time_ns()` returns nanoseconds.

#### time.get_clock_info

```python
time.get_clock_info(name)
```

Returns information about a clock, named `"time"`, `"monotonic"`, `"perf_counter"`, `"process_time"` or `"thread_time"`. The result has the attributes `implementation`, `monotonic`, `adjustable` and `resolution`.

```python
import time
print(time.get_clock_info("monotonic").resolution)
```

#### time.clock_gettime

```python
time.clock_gettime(clk_id, /)
```

Returns the time of a Linux clock, such as `time.CLOCK_REALTIME`, `time.CLOCK_MONOTONIC`, `time.CLOCK_MONOTONIC_RAW`, `time.CLOCK_BOOTTIME`, `time.CLOCK_PROCESS_CPUTIME_ID` or `time.CLOCK_THREAD_CPUTIME_ID`. `clock_gettime_ns()` returns nanoseconds, and `clock_getres()` returns the resolution.

#### time.sleep

```python
time.sleep(secs, /)
```

Pauses the program for the given number of seconds, which can be a float. A signal handler that raises an exception, such as the one for Escape, interrupts the sleep.

```python
import time
for n in (3, 2, 1):
    print(n)
    time.sleep(1)
```

#### time.clock_gettime_ns

```python
time.clock_gettime_ns(clk_id, /)
```

Works as `time.clock_gettime()`, but returns a whole number of nanoseconds.

```python
import time
print(time.clock_gettime_ns(time.CLOCK_MONOTONIC))
```

#### time.clock_getres

```python
time.clock_getres(clk_id, /)
```

Returns the resolution of a Linux clock, in seconds.

```python
import time
print(time.clock_getres(time.CLOCK_MONOTONIC))
```

#### time.clock_settime

```python
time.clock_settime(clk_id, time, /)
```

Sets a Linux clock. Only a program with the right privileges can set `CLOCK_REALTIME`, and any other call raises `PermissionError`. `time.clock_settime_ns()` takes nanoseconds.

#### time.clock_settime_ns

```python
time.clock_settime_ns(clk_id, time, /)
```

Works as `time.clock_settime()`, with the time in nanoseconds.

#### time.thread_time_ns

```python
time.thread_time_ns()
```

Works as `time.thread_time()`, but returns a whole number of nanoseconds.

```python
import time
print(time.thread_time_ns())
```

#### time.CLOCK_REALTIME

```python
time.CLOCK_REALTIME
```

A clock number for `time.clock_gettime()` and its relatives. This is the wall clock, the time since the epoch, which can be set and can jump.

```python
import time
print(time.clock_gettime(time.CLOCK_REALTIME))
```

#### time.CLOCK_MONOTONIC

```python
time.CLOCK_MONOTONIC
```

A clock number for `time.clock_gettime()` and its relatives. This clock never goes backwards, and counts from an unspecified start. It does not count time while the machine is suspended.

```python
import time
print(time.clock_gettime(time.CLOCK_MONOTONIC))
```

#### time.CLOCK_MONOTONIC_RAW

```python
time.CLOCK_MONOTONIC_RAW
```

A clock number for `time.clock_gettime()` and its relatives. It is like `CLOCK_MONOTONIC`, but without the gradual corrections that keep that clock in step with network time.

```python
import time
print(time.clock_gettime(time.CLOCK_MONOTONIC_RAW))
```

#### time.CLOCK_BOOTTIME

```python
time.CLOCK_BOOTTIME
```

A clock number for `time.clock_gettime()` and its relatives. It is like `CLOCK_MONOTONIC`, but also counts time while the machine is suspended.

```python
import time
print(time.clock_gettime(time.CLOCK_BOOTTIME))
```

#### time.CLOCK_TAI

```python
time.CLOCK_TAI
```

A clock number for `time.clock_gettime()` and its relatives. This is international atomic time, which differs from `CLOCK_REALTIME` by the leap seconds, when the system knows them.

```python
import time
print(time.clock_gettime(time.CLOCK_TAI))
```

#### time.CLOCK_PROCESS_CPUTIME_ID

```python
time.CLOCK_PROCESS_CPUTIME_ID
```

A clock number for `time.clock_gettime()` and its relatives. This is the processor time used by the whole process.

```python
import time
print(time.clock_gettime(time.CLOCK_PROCESS_CPUTIME_ID))
```

#### time.CLOCK_THREAD_CPUTIME_ID

```python
time.CLOCK_THREAD_CPUTIME_ID
```

A clock number for `time.clock_gettime()` and its relatives. This is the processor time used by the calling thread.

```python
import time
print(time.clock_gettime(time.CLOCK_THREAD_CPUTIME_ID))
```

### Converting times

#### time.struct_time

The type of the values that `localtime()`, `gmtime()` and `strptime()` return, which is a named tuple.

| Index | Attribute | Values |
|---|---|---|
| 0 | `tm_year` | The year, such as 2026 |
| 1 | `tm_mon` | 1 to 12 |
| 2 | `tm_mday` | 1 to 31 |
| 3 | `tm_hour` | 0 to 23 |
| 4 | `tm_min` | 0 to 59 |
| 5 | `tm_sec` | 0 to 61 |
| 6 | `tm_wday` | 0 to 6; Monday is 0 |
| 7 | `tm_yday` | 1 to 366 |
| 8 | `tm_isdst` | 1 in summer time, 0 otherwise, -1 if unknown |
| | `tm_zone`, `tm_gmtoff` | The zone's name, and its offset from UTC in seconds |

#### time.localtime

```python
time.localtime(secs=None)
```

Converts seconds since the epoch, or the current time, to a `struct_time` in local time.

```python
import time
t = time.localtime()
print(t.tm_hour, t.tm_min, t.tm_zone)
```

#### time.gmtime

```python
time.gmtime(secs=None)
```

Converts seconds since the epoch, or the current time, to a `struct_time` in UTC.

#### time.mktime

```python
time.mktime(t, /)
```

Converts a `struct_time` or a 9-tuple in local time to seconds since the epoch. It is the inverse of `localtime()`.

#### time.ctime

```python
time.ctime(secs=None)
```

Returns a time as a string of the form `'Wed Nov 18 14:30:00 2026'`.

#### time.asctime

```python
time.asctime(t=None)
```

Returns a `struct_time` as a string in the same form as `ctime()`.

#### time.strftime

```python
time.strftime(format, t=None)
```

Returns a time, by default the current local time, formatted according to the codes in `format`. The table of [format codes](#format-codes) lists them.

```python
import time
print(time.strftime("%H:%M:%S"), time.strftime("%a,%d %b %Y"))
```

#### time.strptime

```python
time.strptime(string, format="%a %b %d %H:%M:%S %Y")
```

Reads a time from a string according to the codes in `format`, and returns a `struct_time`.

```python
import time
t = time.strptime("18 Nov 2026", "%d %b %Y")
print(t.tm_yday)     # 322
```

Errors: `ValueError: time data '...' does not match format '...'`.

### Time zone values

| Name | Meaning |
|---|---|
| `time.timezone` | The local zone's offset west of UTC in seconds, outside summer time |
| `time.altzone` | The same, in summer time |
| `time.daylight` | Non-zero if the zone has summer time |
| `time.tzname` | A pair of the zone's names, outside and in summer time |

#### time.timezone

```python
time.timezone
```

The offset of the local time zone west of UTC, in seconds, outside summer time. A zone east of Greenwich has a negative value. `time.tzset()` updates it after `TZ` changes.

```python
import time
print(time.timezone / 3600)    # 0.0 in London
```

#### time.altzone

```python
time.altzone
```

The offset of the local summer time west of UTC, in seconds. It is the same as `timezone` for a zone without summer time. `time.tzset()` updates it after `TZ` changes.

```python
import time
print(time.altzone / 3600)    # -1.0 in London
```

#### time.daylight

```python
time.daylight
```

Non-zero if the local time zone has summer time at some time of year. `time.tzset()` updates it after `TZ` changes.

```python
import time
print(time.daylight)
```

#### time.tzname

```python
time.tzname
```

A tuple of two strings: the local zone's name outside summer time, and its name in summer time. `time.tzset()` updates it after `TZ` changes.

```python
import time
print(time.tzname)    # ('GMT', 'BST') in London
```

#### time.tzset

```python
time.tzset()
```

Reads the `TZ` environment variable again and resets the values above.

### Format codes

These codes work in `time.strftime()`, `time.strptime()`, `datetime.strftime()`, `datetime.strptime()`, and the format specifications of `datetime` objects in f-strings.

| Code | Meaning | Example |
|---|---|---|
| `%a`, `%A` | Weekday, short and full | `Wed`, `Wednesday` |
| `%w` | Weekday as a number, Sunday 0 | `3` |
| `%d` | Day of the month, two digits | `18` |
| `%b`, `%B` | Month name, short and full | `Nov`, `November` |
| `%m` | Month, two digits | `11` |
| `%y`, `%Y` | Year, two digits and in full | `26`, `2026` |
| `%H`, `%I` | Hour, 24-hour and 12-hour clock | `14`, `02` |
| `%p` | AM or PM | `PM` |
| `%M` | Minute | `30` |
| `%S` | Second | `05` |
| `%f` | Microseconds, six digits (`datetime` only) | `000123` |
| `%z`, `%Z` | UTC offset and zone name | `+0000`, `UTC` |
| `%j` | Day of the year | `322` |
| `%U`, `%W` | Week of the year, weeks starting Sunday or Monday | `46` |
| `%G`, `%V`, `%u` | ISO 8601 year, week and weekday | `2026`, `47`, `3` |
| `%c`, `%x`, `%X` | The locale's date and time, date, and time | |
| `%F`, `%T` | `%Y-%m-%d` and `%H:%M:%S` | `2026-11-18`, `14:30:05` |
| `%%` | A `%` sign | `%` |

RISC OS writes the system variable `Sys$Date` in the form `%a,%d %b`, and `Sys$Time` as `%H:%M:%S`. The same codes produce the same forms in Python.

## datetime

The `datetime` module's classes represent dates and times as objects that can be compared, added to and formatted.

| Class | Represents |
|---|---|
| `date` | A date: year, month and day |
| `time` | A time of day, with an optional zone |
| `datetime` | A date and a time |
| `timedelta` | A duration |
| `timezone` | A fixed offset from UTC |
| `tzinfo` | The base class of time zones |

A `datetime` or `time` with a zone is **aware**, and one without is **naive**. Comparing or subtracting an aware and a naive value raises `TypeError`.

#### datetime.date

```python
datetime.date(year, month, day)
```

Creates a date. `date.today()` returns today's date, and `date.fromisoformat("2026-11-18")` reads the ISO form.

| Attribute or method | Result |
|---|---|
| `year`, `month`, `day` | The parts |
| `weekday()`, `isoweekday()` | The weekday: Monday is 0, or 1 |
| `isoformat()` | `'2026-11-18'` |
| `strftime(format)` | The date formatted by the [format codes](#format-codes) |
| `replace(year=..., month=..., day=...)` | A copy with parts changed |
| `toordinal()`, `date.fromordinal(n)` | Days since 1 January of year 1 |
| `isocalendar()` | The ISO year, week and weekday |
| `d1 - d2` | A `timedelta` |
| `d + timedelta` | A later date |

```python
from datetime import date, timedelta
d = date(2026, 11, 18)
print(d.strftime("%A %d %B"), d + timedelta(days=30), (date(2027, 1, 1) - d).days)
# Wednesday 18 November 2026-12-18 44
```

Errors: `ValueError: day is out of range for month`.

#### datetime.time

```python
datetime.time(hour=0, minute=0, second=0, microsecond=0, tzinfo=None, *, fold=0)
```

Creates a time of day.

```python
from datetime import time
print(time(14, 30).isoformat(), time.fromisoformat("09:05:00").hour)    # 14:30:00 9
```

#### datetime.datetime

```python
datetime.datetime(year, month, day, hour=0, minute=0, second=0, microsecond=0, tzinfo=None, *, fold=0)
```

Creates a date and time.

| Method | Result |
|---|---|
| `datetime.now(tz=None)` | Now, in local time, or in the zone `tz` |
| `datetime.fromtimestamp(t, tz=None)` | The time `t`, in seconds since the epoch |
| `datetime.fromisoformat(s)` | The time that an ISO 8601 string represents |
| `datetime.strptime(s, format)` | The time read from `s` by the format codes |
| `datetime.combine(date, time)` | A `datetime` made from the two parts |
| `dt.timestamp()` | Seconds since the epoch |
| `dt.date()`, `dt.time()` | The parts |
| `dt.isoformat(sep="T")` | `'2026-11-18T14:30:00'` |
| `dt.strftime(format)` | Formatted by the format codes |
| `dt.astimezone(tz)` | The same moment in another zone |
| `dt.replace(...)` | A copy with parts changed |

```python
from datetime import datetime, timezone
now = datetime.now()
print(f"{now:%Y-%m-%d %H:%M}")
utc = datetime.now(timezone.utc)
print(utc.isoformat(timespec="seconds"))
print(datetime.fromtimestamp(0, timezone.utc))    # 1970-01-01 00:00:00+00:00
```

#### datetime.timedelta

```python
datetime.timedelta(days=0, seconds=0, microseconds=0, milliseconds=0, minutes=0, hours=0, weeks=0)
```

Creates a duration, which is stored as days, seconds and microseconds. Durations can be added, subtracted, multiplied by numbers and divided. `total_seconds()` returns the whole duration in seconds.

```python
from datetime import timedelta
lap = timedelta(minutes=1, seconds=30)
print(lap * 3, (lap * 3).total_seconds())     # 0:04:30 270.0
```

#### datetime.timezone

```python
datetime.timezone(offset, name=None)
```

Creates a time zone with a fixed offset, a `timedelta`, from UTC. `timezone.utc` is UTC. For zones with summer time, use `zoneinfo.ZoneInfo("Europe/London")`, which reads the system's time zone database. If the database is not installed, it raises `zoneinfo.ZoneInfoNotFoundError`.

```python
from datetime import datetime, timezone, timedelta
cet = timezone(timedelta(hours=1), "CET")
print(datetime(2026, 1, 1, 12, tzinfo=cet).astimezone(timezone.utc))    # 2026-01-01 11:00:00+00:00
```

### datetime constants

`datetime.MINYEAR` is 1 and `datetime.MAXYEAR` is 9999. `datetime.UTC` is the same as `timezone.utc`.

#### datetime.MINYEAR

```python
datetime.MINYEAR
```

The smallest year a `date` or `datetime` can have: 1.

```python
import datetime
print(datetime.MINYEAR)    # 1
```

#### datetime.MAXYEAR

```python
datetime.MAXYEAR
```

The largest year a `date` or `datetime` can have: 9999.

```python
import datetime
print(datetime.MAXYEAR)    # 9999
```

#### datetime.UTC

```python
datetime.UTC
```

The UTC time zone, which is the same object as `datetime.timezone.utc`.

```python
from datetime import datetime, UTC
print(datetime.now(UTC).tzname())    # UTC
```

#### datetime.tzinfo

```python
datetime.tzinfo
```

The abstract base class of time zones. A subclass defines `utcoffset()`, `dst()` and `tzname()`. `datetime.timezone` and `zoneinfo.ZoneInfo` are subclasses that are ready to use.

```python
from datetime import tzinfo, timezone
print(issubclass(timezone, tzinfo))    # True
```

## calendar

The `calendar` module prints calendars and answers questions about them. For example, `calendar.month(2026, 11)` returns one month as text, `calendar.isleap(2028)` is `True`, and `calendar.monthrange(2026, 2)` returns the weekday of the first day and the number of days. `*Python3 -m calendar 2026` prints a whole year.

```python
import calendar
print(calendar.month(2026, 11))
```

#### calendar.month

```python
calendar.month(theyear, themonth, w=0, l=0)
```

Returns a month's calendar as a multi-line string. `w` is the width of each date column, and `l` is the number of lines for each week.

```python
import calendar
print(calendar.month(2026, 11))
```

#### calendar.prmonth

```python
calendar.prmonth(theyear, themonth, w=0, l=0)
```

Prints the calendar that `calendar.month()` returns.

```python
import calendar
calendar.prmonth(2026, 12)
```

#### calendar.calendar

```python
calendar.calendar(year, w=2, l=1, c=6, m=3)
```

Returns a whole year's calendar as a multi-line string, with `m` months in each row and `c` spaces between them.

```python
import calendar
print(calendar.calendar(2027))
```

#### calendar.prcal

```python
calendar.prcal(year, w=2, l=1, c=6, m=3)
```

Prints the calendar that `calendar.calendar()` returns.

```python
import calendar
calendar.prcal(2027, m=4)
```

#### calendar.isleap

```python
calendar.isleap(year)
```

Returns `True` if `year` is a leap year.

```python
import calendar
print(calendar.isleap(2028), calendar.isleap(2100))    # True False
```

#### calendar.leapdays

```python
calendar.leapdays(y1, y2)
```

Returns the number of leap years from `y1` up to, but not including, `y2`.

```python
import calendar
print(calendar.leapdays(2000, 2030))    # 8
```

#### calendar.weekday

```python
calendar.weekday(year, month, day)
```

Returns the day of the week of a date, from 0 for Monday to 6 for Sunday.

```python
import calendar
print(calendar.weekday(2026, 11, 18))    # 2
```

#### calendar.monthrange

```python
calendar.monthrange(year, month)
```

Returns a pair: the weekday of the month's first day, as a `calendar.Day`, and the number of days in the month.

```python
import calendar
print(calendar.monthrange(2026, 2))    # (calendar.SUNDAY, 28)
```

#### calendar.monthcalendar

```python
calendar.monthcalendar(year, month)
```

Returns the month as a list of weeks. Each week is a list of seven day numbers, starting with Monday, with 0 for the days outside the month.

```python
import calendar
print(calendar.monthcalendar(2026, 11)[0])    # [0, 0, 0, 0, 0, 0, 1]
```

#### calendar.weekheader

```python
calendar.weekheader(n)
```

Returns a line of the weekday names, each cut to `n` characters.

```python
import calendar
print(calendar.weekheader(2))    # Mo Tu We Th Fr Sa Su
```

#### calendar.setfirstweekday

```python
calendar.setfirstweekday(firstweekday)
```

Sets the day on which each week starts in the module's calendars, from 0 for Monday, the default, to 6 for Sunday.

```python
import calendar
calendar.setfirstweekday(calendar.SUNDAY)
print(calendar.weekheader(2))    # Su Mo Tu We Th Fr Sa
```

#### calendar.firstweekday

```python
calendar.firstweekday()
```

Returns the day on which each week starts, as `setfirstweekday()` set it.

```python
import calendar
print(calendar.firstweekday())    # 0
```

#### calendar.timegm

```python
calendar.timegm(tuple)
```

Returns the seconds since the epoch for a time tuple in UTC, such as `time.gmtime()` returns. It is the inverse of `time.gmtime()`.

```python
import calendar, time
print(calendar.timegm(time.gmtime(0)))    # 0
```

#### calendar.month_name

```python
calendar.month_name
```

A sequence of the month names in the current locale. Index 1 is January, and index 0 is an empty string.

```python
import calendar
print(calendar.month_name[11])    # November
```

#### calendar.month_abbr

```python
calendar.month_abbr
```

A sequence of the short month names, such as `Nov`. Index 0 is an empty string.

```python
import calendar
print(calendar.month_abbr[11])    # Nov
```

#### calendar.day_name

```python
calendar.day_name
```

A sequence of the weekday names. Index 0 is Monday.

```python
import calendar
print(calendar.day_name[2])    # Wednesday
```

#### calendar.day_abbr

```python
calendar.day_abbr
```

A sequence of the short weekday names. Index 0 is `Mon`.

```python
import calendar
print(calendar.day_abbr[6])    # Sun
```

#### calendar.Calendar

```python
calendar.Calendar(firstweekday=0)
```

A calendar that returns data rather than text. Its methods include `itermonthdates(year, month)`, `itermonthdays(year, month)`, `monthdatescalendar(year, month)` and `yeardatescalendar(year)`.

```python
import calendar
c = calendar.Calendar()
print(len(c.monthdatescalendar(2026, 11)))    # 6
```

#### calendar.TextCalendar

```python
calendar.TextCalendar(firstweekday=0)
```

A calendar that produces plain text. `formatmonth(year, month)` and `formatyear(year)` return the text, and `prmonth()` and `pryear()` print it.

```python
import calendar
print(calendar.TextCalendar(calendar.SUNDAY).formatmonth(2026, 11))
```

#### calendar.HTMLCalendar

```python
calendar.HTMLCalendar(firstweekday=0)
```

A calendar that produces HTML tables. `formatmonth(year, month)` returns one month and `formatyear(year)` returns a year.

```python
import calendar
html = calendar.HTMLCalendar().formatmonth(2026, 11)
```

#### calendar.LocaleTextCalendar

```python
calendar.LocaleTextCalendar(firstweekday=0, locale=None)
```

A `TextCalendar` that takes its names from the given locale.

#### calendar.LocaleHTMLCalendar

```python
calendar.LocaleHTMLCalendar(firstweekday=0, locale=None)
```

An `HTMLCalendar` that takes its names from the given locale.

#### calendar.Month

```python
calendar.Month
```

An enumeration of the months, from `calendar.JANUARY`, 1, to `calendar.DECEMBER`, 12. Each member is also an integer.

```python
import calendar
print(calendar.NOVEMBER.name, int(calendar.NOVEMBER))    # NOVEMBER 11
```

#### calendar.Day

```python
calendar.Day
```

An enumeration of the weekdays, from `calendar.MONDAY`, 0, to `calendar.SUNDAY`, 6. The names `calendar.MONDAY` to `calendar.SUNDAY` are its members.

```python
import calendar
print(calendar.weekday(2026, 11, 18) == calendar.WEDNESDAY)    # True
```

#### calendar.IllegalMonthError

```python
calendar.IllegalMonthError
```

The exception raised for a month number outside 1 to 12. It derives from `ValueError`.

```python
import calendar
try:
    calendar.monthrange(2026, 13)
except calendar.IllegalMonthError as e:
    print(e)    # bad month number 13; must be 1-12
```

#### calendar.IllegalWeekdayError

```python
calendar.IllegalWeekdayError
```

The exception raised for a weekday number outside 0 to 6. It derives from `ValueError`.

## See also

- [The module catalogue](10-module-catalogue.md#data-types)
- [File names and file types](../riscos/02-file-names-and-types.md#date-stamps)
