# System services

This chapter shows how a Forth program uses common RISC OS services through SWIs: the time, system variables, `*` commands, and information about the machine. Each example uses the SWI words of [SWI calls](01-swi-calls.md). The Machine example in `!Forth.Examples` combines most of them.

The SWIs here are RISC OS's, provided on ROSLIN by libriscos. When ROSLIN does not provide a SWI, the call returns an error, which `sys` prints and `xsys` returns.

## Time

`OS_ReadMonotonicTime` returns the time since the machine started, in centiseconds (hundredths of a second). It is the usual clock for timing a piece of work.

```forth
\ needs RISC OS: it calls a SWI
: ticks ( -- cs ) 0 swi" OS_ReadMonotonicTime" sys r0 ;
: timed ( xt -- ) ticks >r execute ticks r> - ." took " . ." cs" cr ;
: busy ( -- ) 10000000 0 do loop ;
' busy timed
```

For the date and the time of day, Forth's own [`time&date`](../library/09-console-and-time.md#timedate) is the simplest. RISC OS also provides the time as a five-byte number of centiseconds since 1900, read by `OS_Word` 14 with reason 3, and `OS_ConvertDateAndTime` converts that to text in a format of your choice:

```forth
\ needs RISC OS: it calls a SWI
create time5 8 allot
create buf 256 allot
: now ( -- ) 3 time5 c!  14 time5 2 swi" OS_Word" sys ;
: .time ( -- ) now  time5 buf 255 z" %24:%MI:%SE" 4 swi" OS_ConvertDateAndTime" sys  buf zcount type ;
.time
```

[`ms`](../library/09-console-and-time.md#ms) waits for a number of milliseconds.

## System variables

A system variable is a named string that RISC OS keeps for every program, such as `Wimp$ScrapDir` or `Forth$Dir`. Names may contain `$`, and the case of letters does not matter.

`OS_ReadVarVal` reads one. In R0 it takes the name, in R1 a buffer, in R2 the buffer's size, in R3 0 and in R4 3, which asks for the value as a string with any variables in it expanded. It returns the value's length in R2. A variable that does not exist causes an error, so call it with `xsys`:

```forth
\ needs RISC OS: it calls a SWI
create buf 256 allot
: var ( z-name -- c-addr u ) buf 255 0 3 5 swi" OS_ReadVarVal" xsys if 0 0 else buf r2 then ;
: .var ( z-name -- ) dup zcount type ."  = " var dup if type else 2drop ." (unset)" then cr ;
z" Forth$Dir" .var
z" NoSuch$Variable" .var
```

`OS_SetVarVal` sets one. In R0 it takes the name, in R1 the value, in R2 the value's length, in R3 0 and in R4 the type, 0 for a string:

```forth
\ needs RISC OS: it calls a SWI
: setvar ( z-name c-addr u -- ) 0 0 5 swi" OS_SetVarVal" sys ;
z" Forth$Last" s" sieve" setvar
```

## Running commands

`OS_CLI` runs a `*` command, given as a zero-terminated string. A command that fails returns an error.

```forth
\ needs RISC OS: it calls a SWI
: cli ( z-cmd -- ) 1 swi" OS_CLI" sys ;
z" Set Forth$Greeting Hello" cli
z" Filer_OpenDir <Forth$Dir>" cli
```

Use it to run any command that the task window would accept, such as `Filer_OpenDir` to open a directory viewer or `WimpTask` to start another program.

## The machine

`OS_Byte` is an old SWI with many reasons, chosen by R0. Reason 135 returns the screen mode in R2:

```forth
\ needs RISC OS: it calls a SWI
: mode ( -- n ) 135 0 0 3 swi" OS_Byte" sys r2 ;
```

`OS_ReadModeVariable` returns a property of the screen mode. With -1 in R0 for the current mode and the variable's number in R1, it returns the value in R2. Variable 11 is the width in pixels less one, and 12 is the height in pixels less one:

```forth
\ needs RISC OS: it calls a SWI
: mode-var ( n -- x ) -1 swap 2 swi" OS_ReadModeVariable" sys r2 ;
: .screen ( -- ) 11 mode-var 1+ . ." by " 12 mode-var 1+ . ." pixels" cr ;
```

`OS_ReadMemMapInfo` returns the page size in R0 and the number of pages in R1:

```forth
\ needs RISC OS: it calls a SWI
: .memory ( -- ) 0 swi" OS_ReadMemMapInfo" sys r0 r1 * 1024 / 1024 / . ." MB" cr ;
```

## Sound

Forth has no sound words of its own. ROSLIN's music service plays ABC tunes, MIDI files and single notes through the `Synth_` SWIs, such as `Synth_Load`, `Synth_Play` and `Synth_Note`, and a program in the game pane can play its own tunes and effects through `GamePane_Tune`, `GamePane_Music` and `GamePane_Effect`. Their registers are described in ROSLIN's specification of those modules.
