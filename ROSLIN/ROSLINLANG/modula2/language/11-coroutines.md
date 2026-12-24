# Coroutines

A [coroutine](../glossary.md#c) is a procedure that runs with its own stack and can pass control to another coroutine and later be resumed where it stopped. Modula-2 programs use coroutines for generators, simulations and simple schedulers. Only one coroutine runs at a time, and control passes only when a coroutine calls `TRANSFER`, so there is no pre-emption and no parallel execution. This chapter describes the two forms that this implementation provides: the PIM form in `SYSTEM` and the ISO form in `COROUTINES`.

## The PIM form

The module `SYSTEM` exports the type `PROCESS` and the procedures `NEWPROCESS` and `TRANSFER`.

### NEWPROCESS

```
NEWPROCESS(body: PROC; workspace: ADDRESS; size: CARDINAL; VAR p: PROCESS)
```

Creates a new coroutine that will run the procedure `body`, and stores its handle in `p`. The coroutine does not start until a `TRANSFER` passes control to it.

| Parameter | Meaning |
|---|---|
| `body` | A parameterless procedure declared at the outer level of a module |
| `workspace` | The address of an area for the coroutine's stack. It is accepted for compatibility and not used. |
| `size` | The requested size of the stack, in bytes. The run-time system gives the coroutine its own stack of this size, or of 64 KB if that is larger. |
| `p` | Receives the new coroutine |

```modula2
FROM SYSTEM IMPORT NEWPROCESS, TRANSFER, ADR, PROCESS;
VAR main, gen: PROCESS; wsp: ARRAY [0..16383] OF CARDINAL8;
...
NEWPROCESS(Generator, ADR(wsp), SIZE(wsp), gen);
```

#### Errors

- `NEWPROCESS expects 4 arguments (proc, workspace, size, VAR cor)`

### TRANSFER

```
TRANSFER(VAR from: PROCESS; to: PROCESS)
```

Stops the running coroutine, stores it in `from`, and resumes the coroutine `to` where it last stopped, or at its start if it has not run yet. A later `TRANSFER` to the value stored in `from` resumes the first coroutine just after its `TRANSFER`.

The main program is also a coroutine. The first `TRANSFER` from the main program stores it in `from`.

```modula2
MODULE Coroutines;
FROM SYSTEM IMPORT NEWPROCESS, TRANSFER, ADR, PROCESS;
FROM STextIO IMPORT WriteString, WriteLn;
FROM SWholeIO IMPORT WriteInt;
VAR main, gen: PROCESS; value: INTEGER; wsp: ARRAY [0..16383] OF CARDINAL8;

PROCEDURE Generator;
VAR i: INTEGER;
BEGIN
  FOR i := 1 TO 5 DO value := i * 10; TRANSFER(gen, main) END;
  value := -1; TRANSFER(gen, main)
END Generator;

BEGIN
  NEWPROCESS(Generator, ADR(wsp), SIZE(wsp), gen);
  LOOP
    TRANSFER(main, gen);
    IF value < 0 THEN EXIT END;
    WriteInt(value, 4)
  END;
  WriteLn
END Coroutines.
```

This prints `  10  20  30  40  50`.

The sequence diagram shows how control passes between the two coroutines in this program. Only one of them runs at a time.

```mermaid
sequenceDiagram
    participant M as Main program
    participant G as Generator
    M->>G: TRANSFER(main, gen)
    Note over G: value := 10
    G->>M: TRANSFER(gen, main)
    Note over M: WriteInt(value, 4)
    M->>G: TRANSFER(main, gen)
    Note over G: the loop goes on to 50, then value := -1
    G->>M: TRANSFER(gen, main)
    Note over M: value is negative, so EXIT
```

#### Errors

- `TRANSFER expects 2 arguments (VAR from, to)`

### PROCESS

```
TYPE PROCESS
```

The type of a coroutine handle in the PIM form, exported by `SYSTEM`. It is the same size as an address and holds the same values as `COROUTINES.COROUTINE`, so the two forms can be mixed.

## The ISO form

The module `COROUTINES` is provided by the compiler. It exports the types `COROUTINE` and `INTERRUPTSOURCE` and the procedures below.

### NEWCOROUTINE

```
NEWCOROUTINE(body: PROC; workspace: ADDRESS; size: CARDINAL; VAR c: COROUTINE [; prot: PROTECTION])
```

Creates a new coroutine, as `NEWPROCESS` does. The optional fifth argument, the protection level, is accepted and has no effect.

```modula2
FROM SYSTEM IMPORT ADR;
FROM COROUTINES IMPORT COROUTINE, NEWCOROUTINE, TRANSFER;
CONST Room = 32768;
VAR main, primes: COROUTINE; primeRoom: ARRAY [0..Room-1] OF CARDINAL8;
...
NEWCOROUTINE(Primes, ADR(primeRoom), SIZE(primeRoom), primes);
```

#### Errors

- `NEWCOROUTINE expects 4 or 5 arguments`

### COROUTINES.TRANSFER

```
TRANSFER(VAR from: COROUTINE; to: COROUTINE)
```

The same as `SYSTEM.TRANSFER`.

### CURRENT

```
CURRENT(): COROUTINE
```

Returns the coroutine that is running.

#### Errors

- `CURRENT expects no arguments`

### COROUTINE

```
TYPE COROUTINE
```

The type of a coroutine handle in the ISO form.

### INTERRUPTSOURCE

```
TYPE INTERRUPTSOURCE
```

The type of an interrupt source. It exists for compatibility, because ROSLIN programs have no interrupt sources.

### The procedures for interrupts

`IOTRANSFER`, `ATTACH`, `DETACH`, `IsATTACHED`, `HANDLER`, `LISTEN`, `PROT` and `COROUTINEDONE` are declared by `COROUTINES` for programs that handle device interrupts. A call of any of them causes the compile error `Not yet implemented`. The same applies to `SYSTEM.IOTRANSFER` and `SYSTEM.GetCurrentCoroutineId`.

## Generators

A common use of coroutines is a generator, which is a coroutine that produces a sequence of values and returns one at a time. The example `Generators` runs two side by side:

```modula2
PROCEDURE Fibs;
VAR a, b, t: INTEGER;
BEGIN
  a := 0; b := 1;
  LOOP fibValue := b; TRANSFER(fibs, main); t := a + b; a := b; b := t END
END Fibs;

PROCEDURE NextFib (): INTEGER;
BEGIN TRANSFER(main, fibs); RETURN fibValue END NextFib;
```

Each call of `NextFib` resumes `Fibs`, which computes one more value and transfers back.

## Things to know

- A coroutine body must not run to its end. If it does, control passes back to the main program's coroutine. Write the body as a loop that transfers back when it has no more to do.
- Exceptions do not pass from one coroutine to another. Handle them inside the coroutine.
- The ISO module `Processes` has no implementation in this library, and `Semaphores` counts but never suspends a coroutine. See [Exceptions, storage and processes](../library/08-exceptions-and-storage.md#processes).

## See also

- [SYSTEM and COROUTINES](../library/02-system-and-coroutines.md)
- The example programs `Coroutines` and `Generators`, in [The example programs](../guide/09-examples.md)
