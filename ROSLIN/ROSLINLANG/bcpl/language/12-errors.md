# Errors

Errors arise at three stages: while the program is compiled, while it is linked with its library modules, and while it runs. BCPL has no exceptions. A program detects a failure from the values that routines return, and handles it in ordinary code. This chapter describes each kind of error and the ways a program can respond. [Messages](../appendix/01-messages.md) lists every message.

## The stages

```mermaid
flowchart TD
    lex["Reading the text"] -->|"a bad character, number or string"| e1["One lexical error"]
    lex --> parse["Parsing"]
    parse -->|"a construct out of place"| e2["One syntax error"]
    parse --> check["Checking"]
    check -->|"a rule broken"| e3["Errors listed"]
    check --> link["Linking"]
    link -->|"a name with no definition"| e4["no such routine"]
    link --> run["Running"]
    run -->|"a SWI error, a fault"| e5["The program stops"]
```

## Compile errors

The compiler reports a compile error as `<file>:<line>: error: <message>` and does not run the program. The `*BCPL` command then ends with status 1 and the message `BCPL: the program did not compile`.

- **Lexical errors** concern the characters of the text: a bad number, an unclosed string, a stray character. The message starts `lex: `. The compiler stops at the first one.
- **Syntax errors** concern the arrangement of tokens, such as a missing `TO` in a `FOR` loop. Most state what was expected and what was found, for example ``expected `TO` in FOR loop, got `DO` ``. The compiler stops at the first one.
- **Checking errors** concern rules that the parser cannot see, such as visibility in classes. The compiler lists all of them, up to 50.

The line number is where the compiler noticed the problem, which may be after the real mistake. A missing `$)` is reported as ``unterminated block — expected `$)` `` at the line of the `$(` that was left open.

## Link errors

After compiling, the compiler links the program with its library modules and checks that every name that is called has a definition. The names that have none are listed together:

```text
Prog:0: error: no such routine: wrtie, maths_sqaure
```

When only one name is missing, the command reports it at the line where the program first uses it, as `Prog:7: error: no such name: wrtie`.

The usual causes are a misspelt name, a procedure declared inside a block, a top-level `LET` or `STATIC` used as a variable, and a `MANIFEST` whose value is not a plain number. A program without `START` is reported as `the program has no START`.

## Run-time errors

A run-time error stops the program. Its message is written on the standard output, and `*BCPL` adds `BCPL: the program stopped with an error` and ends with status 1.

| Message | Cause |
|---|---|
| `<text> (error &<number>)` | `SYS` or `SYSN` called a SWI that returned an error. The text and number are the SWI's. |
| `SYSN: no SWI is called <name>` | `SYSN` or `XSYSN` was given a name that is not a SWI. |
| ``BCPL: the program stopped: line 12: nil has no `name` `` | The program used an object that is nil, has been freed or is of the wrong class. See [classes and objects](14-classes-and-objects.md#errors). |
| `BCPL: the program stopped: <reason>` | The run-time system met a condition it could not handle. |

### Faults

A fault is an access to memory that the program does not own, or an instruction that the processor refuses. The compiler catches it and stops the program with a message that names the signal, the address and the program counter:

```text
BCPL: the program stopped: it used a zero pointer (signal 11, address &0, pc &7F3A1C0420)
```

The common causes are:

- `HD` or `TL` of the empty list;
- `!p` or `p!i` where `p` is 0 or a number rather than an address;
- using a vector after `FREEVEC`, or a list after `FREELIST`;
- a subscript far beyond the end of a vector.

Writing a little beyond the end of a vector does not always fault, but can overwrite other data instead. Keep subscripts within the vector's size.

### Internal errors

`BCPL: internal error: <reason>` means the compiler itself failed while compiling the program. The program does not run. The command adds `BCPL: the program could not be started`, and the exit status is 1. Simplify the construct named in the reason, or write it another way.

## Handling errors in a program

BCPL programs handle failures by testing results.

### Files

`FINDINPUT`, `FINDOUTPUT` and `FINDAPPEND` return 0 when the file cannot be opened. Test the result before using it:

```bcpl
LET out = FINDOUTPUT("<Wimp$ScrapDir>.Log")
IF out = 0 DO $( WRITES("Cannot open the log*N"); RETURN $)
```

### SWIs

`SYS` stops the program when a SWI returns an error. To handle the error yourself, call the SWI with `XSYS` or `XSYSN`, which return the address of the error block, or 0 when there was no error. `ERRNUM` and `ERRTEXT` read the block:

```bcpl
LET START() BE $(
    LET r = VEC 9
    LET e = 0
    r!0 := "NoSuchCommand"
    e := XSYSN("OS_CLI", r)
    TEST e = 0 THEN WRITES("It worked*N")
    ELSE WRITEF("Error &%x: %s*N", ERRNUM(e), ERRTEXT(e))
$)
```

See [SWI calls](../riscos/01-swi-calls.md).

### Ending with a status

A program that fails can report the failure to whatever ran it by ending with a non-zero exit status, through [`STOP`](../library/06-time-and-program-control.md#stop) or the result of a `START` function:

```bcpl
LET START() = VALOF $(
    LET f = FINDINPUT("Data")
    IF f = 0 RESULTIS 2           // exit status 2: no data
    // ... use the file ...
    ENDSTREAM(f)
    RESULTIS 0
$)
```

## See also

- [Messages](../appendix/01-messages.md)
- [The *BCPL command](../guide/02-the-bcpl-command.md#exit-status)
- [SWI calls](../riscos/01-swi-calls.md)
