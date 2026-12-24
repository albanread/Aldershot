# Date and time

`Date` is a day of the calendar and `Time` is a time of day, to the second. Both read the system clock through the C library, using `clock_gettime` for the time and `localtime_r` for the local offset from UTC. For timing code, use `Smalltalk microsecondClock` (see [`SystemDictionary`](01-kernel.md#systemdictionary)) or `Time millisecondsToRun:`.

```smalltalk
Transcript showCr: Date today printString , ' ' , Time now printString.
Transcript showCr: (Date today addDays: 30) dayOfWeek.
Transcript showCr: (Time millisecondsToRun: [ 100000 timesRepeat: [ 3 + 4 ] ]) printString , ' ms'
```

## Date

### Date

- Superclass: `Object`.
- Instance variables: `dayOfMonth`, `monthIndex`, `year`.
- Defined in: `30_date_time.mst`, `81_clock_completion.mst`.

A `Date` holds a day of the month, a month number and a year, in the proleptic Gregorian calendar. Dates convert to and from a count of days since 1 January 1970, which makes adding days and finding the day of the week exact. Day names and month names are symbols, such as `#Monday` and `#January`.

#### today

```smalltalk
Date today
Date todayUTC
```

Answer the current date, in local time or in UTC.

#### newDay:month:year:

```smalltalk
Date newDay: 18 month: #November year: 2026
Date newDay: 18 monthIndex: 11 year: 2026
```

Answer the date with the day, the month (a name or a number from 1) and the year.

#### addDays:

```smalltalk
aDate addDays: n
aDate subtractDays: n
aDate subtractDate: anotherDate
```

Answer the date n days later or earlier, or the number of days between two dates.

```smalltalk
| d |
d := Date newDay: 1 month: #March year: 2028.
(d subtractDays: 1) dayOfMonth.                                "29"
d subtractDate: (Date newDay: 1 month: #January year: 2028)    "60"
```

Class side of `Date`:

| Message | What it does |
|---|---|
| `dayOfWeek: dayName` | Answers the index, 1 for Monday to 7 for Sunday, of a day name such as `#Friday`. |
| `daysOfWeek` | Answers the day names from `#Monday` to `#Sunday`. |
| `epochDaysForDay: d monthIndex: m year: y` | Answers the number of days from 1 January 1970 to the date. |
| `fromEpochDays: epochDays` | Answers the date that is the given number of days after 1 January 1970. |
| `fromEpochSeconds: epochSeconds` | Answers the date of an instant given in seconds since 1 January 1970. |
| `indexOfMonth: aName` | Answers the index, 1 to 12, of a month name such as `#March`. |
| `monthsOfYear` | Answers the month names from `#January` to `#December`. |
| `nameOfDay: dayIndex` | Answers the name of day 1 (Monday) to 7 (Sunday). |
| `nameOfMonth: index` | Answers the name of month 1 to 12. |
| `newDay: d month: m year: y` | Answers the date of a day, a month name and a year. |
| `newDay: d monthIndex: m year: y` | Answers the date of a day, a month number and a year. |
| `today` | Answers today's date in local time. |
| `todayUTC` | Answers today's date in UTC. |

Instance side of `Date`:

| Message | What it does |
|---|---|
| `< other` | Answers true when the receiver is the earlier date. |
| `<= other` | Compares dates. |
| `= other` | Answers true for the same date. |
| `> other` | Answers true when the receiver is the later date. |
| `>= other` | Compares dates. |
| `addDays: n` | Answers the date n days later. |
| `asEpochDays` | Answers the number of days since 1 January 1970. |
| `dayOfMonth` | Answers the day of the month. |
| `dayOfWeek` | Answers the name of the day of the week. |
| `dayOfWeekIndex` | Answers the day of the week, 1 for Monday to 7 for Sunday. |
| `dayOfYear` | Answers the day of the year, from 1. |
| `daysInMonth` | Answers the number of days in the date's month. |
| `hash` | Answers a hash of the day, month and year. |
| `isLeapYear` | Answers true when the date's year is a leap year. |
| `month` | Answers the month name. |
| `monthIndex` | Answers the month number, 1 to 12. |
| `printOn: s` | Writes the date as `November 18, 2026`. |
| `subtractDate: aDate` | Answers the number of days from the argument to the receiver. |
| `subtractDays: n` | Answers the date n days earlier. |
| `year` | Answers the year. |

Internal methods, used by the class itself: `setDay:monthIndex:year:`.

## Time

### Time

- Superclass: `Object`.
- Instance variables: `seconds`.
- Class variables: `ClockBuffer`, `TmBuffer`.
- Defined in: `30_date_time.mst`, `81_clock_completion.mst`.

A `Time` holds a number of seconds since midnight. Its class side also answers the system clock. `secondsSinceEpoch` and `millisecondClockValue` count from 1 January 1970 in UTC.

#### now

```smalltalk
Time now
Time nowUTC
```

Answer the time of day, in local time or in UTC.

#### millisecondsToRun:

```smalltalk
Time millisecondsToRun: aBlock
```

Evaluates the block and answers how many milliseconds it took, measured by the monotonic clock.

Class side of `Time`:

| Message | What it does |
|---|---|
| `fromEpochSeconds: epochSeconds` | Answers the time of day of an instant given in seconds since 1 January 1970. |
| `fromSeconds: s` | Answers the time that is the given number of seconds after midnight. |
| `localOffsetSeconds` | Answers the current local offset from UTC, in seconds. |
| `localSecondsSinceEpoch` | Answers `secondsSinceEpoch` shifted into local time. |
| `millisecondClockValue` | Answers the milliseconds since 1 January 1970, UTC. |
| `millisecondsToRun: aBlock` | Evaluates the block and answers how many milliseconds it took. |
| `now` | Answers the current time of day, in local time. |
| `nowUTC` | Answers the current time of day, in UTC. |
| `secondsSinceEpoch` | Answers the seconds since 1 January 1970, UTC. |

Internal methods, used by the class itself: `clockBufferAddress`, `ffiClockGettime:timespec:`, `ffiLocaltimeR:tm:`, `ffiMmapAddr:length:prot:flags:fd:offset:`, `tmBufferAddress`.

Instance side of `Time`:

| Message | What it does |
|---|---|
| `< other` | Answers true when the receiver is the earlier time. |
| `<= other` | Compares times. |
| `= other` | Answers true for the same time. |
| `> other` | Answers true when the receiver is the later time. |
| `>= other` | Compares times. |
| `addTime: amt` | Answers the time later by the argument, a `Time` or anything that answers `asSeconds`. |
| `asSeconds` | Answers the seconds since midnight. |
| `hash` | Answers a hash of the seconds. |
| `hour` | Answers the hour, 0 to 23. |
| `minute` | Answers the minute, 0 to 59. |
| `minutes` | Answers the whole minutes since midnight. |
| `printOn: s` | Writes the time as hour, minute and second separated by colons, without leading zeros. |
| `second` | Answers the second, 0 to 59. |
| `subtractTime: amt` | Answers the time earlier by the argument. |

Internal methods, used by the class itself: `initSeconds:`.
