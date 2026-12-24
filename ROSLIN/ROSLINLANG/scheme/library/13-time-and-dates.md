# Time and dates

Chez Scheme keeps time in time objects and calendar dates in date objects, in the style of SRFI 19. A time object has a type, a number of seconds and a number of nanoseconds. Its type is one of these.

| Type | Meaning |
|---|---|
| `time-utc` | Seconds since 1 January 1970, UTC. |
| `time-monotonic` | A clock that never runs backwards, for measuring intervals. |
| `time-duration` | A length of time, for `sleep` and arithmetic. |
| `time-process` | Processor time used by the process. |
| `time-thread` | Processor time used by the thread. |
| `time-collector-cpu`, `time-collector-real` | Processor and real time spent collecting. |

A date object contains a calendar date and time of day, with a time zone offset.

## Time objects

### `current-time`

```scheme
(current-time)
(current-time type)
```

`current-time` returns the current time as a time object of `type`: `time-utc` (the default, seconds and nanoseconds since 1970), `time-monotonic` (a clock that never runs backwards), `time-process` (processor time of the process), `time-thread` (processor time of the thread), `time-duration` or `time-collector-cpu` and `time-collector-real` (time spent collecting).

Returns a time object.

```scheme
(time-second (current-time))         ; seconds since 1 January 1970
(define t0 (current-time 'time-monotonic))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-difference`](#time-difference), [`current-date`](#current-date), [`make-time`](#make-time).

### `make-time`

```scheme
(make-time type nanosecond second)
```

`make-time` creates a time object. `type` is a time type such as `time-duration` or `time-utc`, and `nanosecond` is from 0 to 999999999. The game pane library uses it to create a duration of 16666667 ns, one sixtieth of a second.

Returns a time object.

```scheme
(make-time 'time-duration 500000000 1)   ; one and a half seconds
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sleep`](#sleep), [`time-second`](#time-second).

### `time?`

```scheme
(time? obj)
```

`time?` returns `#t` when `obj` is a time object.

Returns `#t` or `#f`.

```scheme
(time? (current-time))               ; => #t
```

See also: [`make-time`](#make-time).

### `time-type`

```scheme
(time-type time)
```

`time-type` returns the type of a time object, a symbol.

Returns a symbol.

```scheme
(time-type (current-time))           ; => time-utc
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`set-time-type!`](#set-time-type).

### `time-second`

```scheme
(time-second time)
```

`time-second` returns the seconds of a time object, an exact integer.

Returns an exact integer.

```scheme
(time-second (make-time 'time-duration 0 5))   ; => 5
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-nanosecond`](#time-nanosecond).

### `time-nanosecond`

```scheme
(time-nanosecond time)
```

`time-nanosecond` returns the nanoseconds of a time object, from 0 to 999999999.

Returns a non-negative exact integer.

```scheme
(time-nanosecond (make-time 'time-duration 250 0))   ; => 250
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-second`](#time-second).

### `set-time-type!`

```scheme
(set-time-type! time type)
```

`set-time-type!` changes the type of a time object.

Returns an unspecified value.

```scheme
(set-time-type! t 'time-duration)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-type`](#time-type).

### `set-time-second!`

```scheme
(set-time-second! time int)
```

`set-time-second!` changes the seconds of a time object.

Returns an unspecified value.

```scheme
(set-time-second! t 10)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-second`](#time-second).

### `set-time-nanosecond!`

```scheme
(set-time-nanosecond! time n)
```

`set-time-nanosecond!` changes the nanoseconds of a time object.

Returns an unspecified value.

```scheme
(set-time-nanosecond! t 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-nanosecond`](#time-nanosecond).

### `copy-time`

```scheme
(copy-time time)
```

`copy-time` returns a new time object equal to `time`.

Returns a time object.

```scheme
(copy-time (current-time))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-time`](#make-time).

## Comparing and computing with times

### `time=?`

```scheme
(time=? time1 time2)
```

`time=?` returns `#t` when two time objects of the same type are equal.

Returns `#t` or `#f`.

```scheme
(time=? (make-time 'time-duration 0 1) (make-time 'time-duration 0 1))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time<?`](#time-2).

### `time<?`

```scheme
(time<? time1 time2)
```

`time<?` returns `#t` when the first time object is earlier than the second.

Returns `#t` or `#f`.

```scheme
(time<? (make-time 'time-duration 0 1) (make-time 'time-duration 0 2))   ; => #t
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time=?`](#time-1), [`time>?`](#time-4).

### `time<=?`

```scheme
(time<=? time1 time2)
```

`time<=?` returns `#t` when the first time object is not later than the second.

Returns `#t` or `#f`.

```scheme
(time<=? t1 t2)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time<?`](#time-2).

### `time>?`

```scheme
(time>? time1 time2)
```

`time>?` returns `#t` when the first time object is later than the second.

Returns `#t` or `#f`.

```scheme
(time>? t2 t1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time<?`](#time-2).

### `time>=?`

```scheme
(time>=? time1 time2)
```

`time>=?` returns `#t` when the first time object is not earlier than the second.

Returns `#t` or `#f`.

```scheme
(time>=? t2 t1)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time>?`](#time-4).

### `time-difference`

```scheme
(time-difference time1 time2)
```

`time-difference` returns a new duration, `time1` minus `time2`. Both must have the same type.

Returns a time object of type `time-duration`.

```scheme
(define t0 (current-time 'time-monotonic))
(define t1 (current-time 'time-monotonic))
(time-nanosecond (time-difference t1 t0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`add-duration`](#add-duration), [`time-difference!`](#time-difference-1).

### `time-difference!`

```scheme
(time-difference! time1 time2)
```

`time-difference!` is like `time-difference`, but may reuse `time1` for the result.

Returns a time object.

```scheme
(time-difference! t1 t0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-difference`](#time-difference).

### `add-duration`

```scheme
(add-duration time duration)
```

`add-duration` returns a new time object, `time` plus `duration`.

Returns a time object.

```scheme
(add-duration (current-time) (make-time 'time-duration 0 60))   ; a minute from now
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`subtract-duration`](#subtract-duration).

### `add-duration!`

```scheme
(add-duration! time duration)
```

`add-duration!` is like `add-duration`, but may reuse `time`.

Returns a time object.

```scheme
(add-duration! t (make-time 'time-duration 0 1))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`add-duration`](#add-duration).

### `subtract-duration`

```scheme
(subtract-duration time duration)
```

`subtract-duration` returns a new time object, `time` minus `duration`.

Returns a time object.

```scheme
(subtract-duration (current-time) (make-time 'time-duration 0 3600))   ; an hour ago
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`add-duration`](#add-duration).

### `subtract-duration!`

```scheme
(subtract-duration! time duration)
```

`subtract-duration!` is like `subtract-duration`, but may reuse `time`.

Returns a time object.

```scheme
(subtract-duration! t (make-time 'time-duration 0 1))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`subtract-duration`](#subtract-duration).

## Waiting

### `sleep`

```scheme
(sleep duration)
```

`sleep` pauses the thread for `duration`, a time object of type `time-duration`. In the IDE the window stays responsive meanwhile, because the engine runs separately, and Escape stops the sleep at the next timer tick after it.

Returns an unspecified value.

```scheme
(sleep (make-time 'time-duration 0 2))   ; two seconds
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-time`](#make-time), [`gp-wait`](../riscos/05-game-pane.md#gp-wait).

## Dates

### `current-date`

```scheme
(current-date)
(current-date offset)
```

`current-date` returns the current date and time as a date object, in the local time zone, or with the zone `offset` seconds east of UTC.

Returns a date object.

```scheme
(date-year (current-date))           ; => 2026
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`make-date`](#make-date), [`date-and-time`](#date-and-time).

### `make-date`

```scheme
(make-date nanosecond second minute hour day month year)
(make-date nanosecond second minute hour day month year offset)
```

`make-date` creates a date object from its fields. The last argument is the time zone's offset from UTC in seconds east. Without it, the local zone is used.

Returns a date object.

```scheme
(define d (make-date 0 0 30 9 18 11 2026 0))
(date-hour d)                        ; => 9
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`date->time-utc`](#date-time-utc).

### `date?`

```scheme
(date? obj)
```

`date?` returns `#t` when `obj` is a date object.

Returns `#t` or `#f`.

```scheme
(date? (current-date))               ; => #t
```

See also: [`make-date`](#make-date).

### `date->time-utc`

```scheme
(date->time-utc date)
```

`date->time-utc` converts a date object to a time object of type `time-utc`.

Returns a time object of type `time-utc`.

```scheme
(time-second (date->time-utc (make-date 0 0 0 0 1 1 1970 0)))   ; => 0
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time-utc->date`](#time-utc-date).

### `time-utc->date`

```scheme
(time-utc->date time)
(time-utc->date time offset)
```

`time-utc->date` converts a time object of type `time-utc` to a date, in the local time zone or with the given offset.

Returns a date object.

```scheme
(date-year (time-utc->date (make-time 'time-utc 0 0) 0))   ; => 1970
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`date->time-utc`](#date-time-utc).

### `date-and-time`

```scheme
(date-and-time)
(date-and-time date)
```

`date-and-time` returns the date and time as a string in a fixed form, such as `"Wed Nov 18 09:30:00 2026"`.

Returns a string.

```scheme
(date-and-time)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date).

#### `date-nanosecond`

```scheme
(date-nanosecond date)
```

`date-nanosecond` returns the nanoseconds, 0 to 999999999, from a date object.

Returns the field's value.

```scheme
(date-nanosecond (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-second`

```scheme
(date-second date)
```

`date-second` returns the second, 0 to 61, from a date object.

Returns the field's value.

```scheme
(date-second (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-minute`

```scheme
(date-minute date)
```

`date-minute` returns the minute, 0 to 59, from a date object.

Returns the field's value.

```scheme
(date-minute (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-hour`

```scheme
(date-hour date)
```

`date-hour` returns the hour, 0 to 23, from a date object.

Returns the field's value.

```scheme
(date-hour (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-day`

```scheme
(date-day date)
```

`date-day` returns the day of the month, 1 to 31, from a date object.

Returns the field's value.

```scheme
(date-day (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-month`

```scheme
(date-month date)
```

`date-month` returns the month, 1 to 12, from a date object.

Returns the field's value.

```scheme
(date-month (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-year`

```scheme
(date-year date)
```

`date-year` returns the year, for example 2026, from a date object.

Returns the field's value.

```scheme
(date-year (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-week-day`

```scheme
(date-week-day date)
```

`date-week-day` returns the day of the week, 0 for Sunday to 6 for Saturday, from a date object.

Returns the field's value.

```scheme
(date-week-day (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-year-day`

```scheme
(date-year-day date)
```

`date-year-day` returns the day of the year, 0 to 365, from a date object.

Returns the field's value.

```scheme
(date-year-day (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-dst?`

```scheme
(date-dst? date)
```

`date-dst?` returns whether daylight-saving time is in force, `#t` or `#f`, from a date object.

Returns the field's value.

```scheme
(date-dst? (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-zone-offset`

```scheme
(date-zone-offset date)
```

`date-zone-offset` returns the time zone's offset from UTC, in seconds east, from a date object.

Returns the field's value.

```scheme
(date-zone-offset (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

#### `date-zone-name`

```scheme
(date-zone-name date)
```

`date-zone-name` returns the time zone's name as a string, or `#f` when it is not known, from a date object.

Returns the field's value.

```scheme
(date-zone-name (current-date))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`current-date`](#current-date), [`make-date`](#make-date).

## Clocks and statistics

### `real-time`

```scheme
(real-time)
```

`real-time` returns the real time elapsed since the engine started, in milliseconds.

Returns a non-negative exact integer.

```scheme
(real-time)
```

See also: [`cpu-time`](#cpu-time), [`current-time`](#current-time).

### `cpu-time`

```scheme
(cpu-time)
```

`cpu-time` returns the processor time the engine has used, in milliseconds.

Returns a non-negative exact integer.

```scheme
(cpu-time)
```

See also: [`real-time`](#real-time).

### `statistics`

```scheme
(statistics)
```

`statistics` returns an sstats record of the system's counts so far: processor and real time, bytes allocated, and the collector's counts and times. `sstats-difference` subtracts two of them.

Returns an sstats record.

```scheme
(define before (statistics))
(iota 100000)
(sstats-print (sstats-difference (statistics) before))
```

See also: [`sstats-difference`](#sstats-difference), [`sstats-print`](#sstats-print), [`time`](../language/03-expressions-and-control.md#time).

### `make-sstats`

```scheme
(make-sstats cpu real bytes gc-count gc-cpu gc-real gc-bytes)
```

`make-sstats` creates an sstats record from its seven fields.

Returns an sstats record.

```scheme
(define z (make-time 'time-duration 0 0))
(make-sstats z z 0 0 z z 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics).

### `sstats?`

```scheme
(sstats? obj)
```

`sstats?` returns `#t` when `obj` is an sstats record.

Returns `#t` or `#f`.

```scheme
(sstats? (statistics))               ; => #t
```

See also: [`statistics`](#statistics).

### `sstats-difference`

```scheme
(sstats-difference sstats1 sstats2)
```

`sstats-difference` returns an sstats record of the differences, field by field, of two records, which is the cost of what happened between them.

Returns an sstats record.

```scheme
(sstats-difference (statistics) before)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`sstats-print`](#sstats-print).

### `sstats-print`

```scheme
(sstats-print sstats)
(sstats-print sstats port)
```

`sstats-print` writes an sstats record in the form that `time` uses.

Returns an unspecified value.

```scheme
(sstats-print (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`time`](../language/03-expressions-and-control.md#time).

### `display-statistics`

```scheme
(display-statistics)
(display-statistics port)
```

`display-statistics` writes a summary of the system's time and memory use since it started.

Returns an unspecified value.

```scheme
(display-statistics)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics).

#### `sstats-cpu`

```scheme
(sstats-cpu sstats)
```

`sstats-cpu` returns the processor time, as a time object of type `time-duration`, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-cpu (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-cpu!`](#set-sstats-cpu).

#### `sstats-real`

```scheme
(sstats-real sstats)
```

`sstats-real` returns the elapsed real time, as a time object of type `time-duration`, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-real (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-real!`](#set-sstats-real).

#### `sstats-bytes`

```scheme
(sstats-bytes sstats)
```

`sstats-bytes` returns the number of bytes allocated, an exact integer, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-bytes (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-bytes!`](#set-sstats-bytes).

#### `sstats-gc-count`

```scheme
(sstats-gc-count sstats)
```

`sstats-gc-count` returns the number of collections, an exact integer, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-gc-count (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-gc-count!`](#set-sstats-gc-count).

#### `sstats-gc-cpu`

```scheme
(sstats-gc-cpu sstats)
```

`sstats-gc-cpu` returns the processor time spent collecting, as a time object, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-gc-cpu (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-gc-cpu!`](#set-sstats-gc-cpu).

#### `sstats-gc-real`

```scheme
(sstats-gc-real sstats)
```

`sstats-gc-real` returns the real time spent collecting, as a time object, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-gc-real (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-gc-real!`](#set-sstats-gc-real).

#### `sstats-gc-bytes`

```scheme
(sstats-gc-bytes sstats)
```

`sstats-gc-bytes` returns the number of bytes reclaimed by collections, an exact integer, from an sstats record such as `statistics` or `sstats-difference` returns.

Returns the field's value.

```scheme
(sstats-gc-bytes (statistics))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`statistics`](#statistics), [`set-sstats-gc-bytes!`](#set-sstats-gc-bytes).

#### `set-sstats-cpu!`

```scheme
(set-sstats-cpu! sstats value)
```

`set-sstats-cpu!` sets the processor time in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-cpu! s (make-time (quote time-duration) 0 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-cpu`](#sstats-cpu), [`make-sstats`](#make-sstats).

#### `set-sstats-real!`

```scheme
(set-sstats-real! sstats value)
```

`set-sstats-real!` sets the elapsed real time in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-real! s (make-time (quote time-duration) 0 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-real`](#sstats-real), [`make-sstats`](#make-sstats).

#### `set-sstats-bytes!`

```scheme
(set-sstats-bytes! sstats value)
```

`set-sstats-bytes!` sets the number of bytes allocated in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-bytes! s 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-bytes`](#sstats-bytes), [`make-sstats`](#make-sstats).

#### `set-sstats-gc-count!`

```scheme
(set-sstats-gc-count! sstats value)
```

`set-sstats-gc-count!` sets the number of collections in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-gc-count! s 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-gc-count`](#sstats-gc-count), [`make-sstats`](#make-sstats).

#### `set-sstats-gc-cpu!`

```scheme
(set-sstats-gc-cpu! sstats value)
```

`set-sstats-gc-cpu!` sets the processor time spent collecting in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-gc-cpu! s (make-time (quote time-duration) 0 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-gc-cpu`](#sstats-gc-cpu), [`make-sstats`](#make-sstats).

#### `set-sstats-gc-real!`

```scheme
(set-sstats-gc-real! sstats value)
```

`set-sstats-gc-real!` sets the real time spent collecting in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-gc-real! s (make-time (quote time-duration) 0 0))
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-gc-real`](#sstats-gc-real), [`make-sstats`](#make-sstats).

#### `set-sstats-gc-bytes!`

```scheme
(set-sstats-gc-bytes! sstats value)
```

`set-sstats-gc-bytes!` sets the number of bytes reclaimed by collections in an sstats record.

Returns an unspecified value.

```scheme
(define s (statistics))
(set-sstats-gc-bytes! s 0)
```

Errors: An argument of the wrong type raises a condition of type `&assertion`, whose message names the procedure.

See also: [`sstats-gc-bytes`](#sstats-gc-bytes), [`make-sstats`](#make-sstats).
