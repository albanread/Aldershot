# Exceptions, storage and processes

This chapter describes the ISO modules that deal with exceptions, the end of the program, dynamic storage, the clock and processes. [Exceptions and termination](../language/09-exceptions.md) explains how exceptions work in the language.

## EXCEPTIONS

`EXCEPTIONS` lets a module raise its own exceptions and lets a handler find out which exception it is handling.

### EXCEPTIONS.ExceptionSource

```
TYPE ExceptionSource;
```

An opaque value that identifies where exceptions come from. Each module that raises exceptions allocates its own source, so a handler can tell its exceptions from others.

### EXCEPTIONS.ExceptionNumber

```
TYPE ExceptionNumber = CARDINAL;
```

The number of an exception, chosen by the module that raises it.

### EXCEPTIONS.AllocateSource

```
PROCEDURE AllocateSource (VAR newSource: ExceptionSource);
```

Assigns `newSource` a value that no other source has. Sources are numbered from 1 in the order they are allocated. Call it once, in the module's body.

```modula2
BEGIN
  EXCEPTIONS.AllocateSource(empty)
END Queues.
```

### EXCEPTIONS.RAISE

```
PROCEDURE RAISE (source: ExceptionSource; number: ExceptionNumber; message: ARRAY OF CHAR);
```

Raises an exception with the given source, number and message. Control passes to the nearest handler. The message is limited to 256 bytes.

```modula2
IF q^.head = NIL THEN EXCEPTIONS.RAISE(empty, 1, "Queues.Take: the queue is empty") END
```

### EXCEPTIONS.CurrentNumber

```
PROCEDURE CurrentNumber (source: ExceptionSource): ExceptionNumber;
```

The number of the exception being handled. In this implementation it returns the current exception's number whatever `source` is given, so test the source first with `IsCurrentSource`.

```modula2
IF EXCEPTIONS.IsCurrentSource(src) AND (EXCEPTIONS.CurrentNumber(src) = 7) THEN ... END
```

### EXCEPTIONS.GetMessage

```
PROCEDURE GetMessage (VAR text: ARRAY OF CHAR);
```

Copies the message of the exception being handled into `text`, truncated if it is too long. Outside a handler, `text` is the empty string.

```modula2
EXCEPTIONS.GetMessage(msg); WriteString("Caught: "); WriteString(msg)
```

### EXCEPTIONS.IsCurrentSource

```
PROCEDURE IsCurrentSource (source: ExceptionSource): BOOLEAN;
```

`TRUE` if the program is handling an exception raised from `source`.

### EXCEPTIONS.IsExceptionalExecution

```
PROCEDURE IsExceptionalExecution (): BOOLEAN;
```

`TRUE` if the program is handling an exception, that is, if it is running an `EXCEPT` part.

## M2EXCEPTION

`M2EXCEPTION` names the language exceptions, which the compiler's checks raise.

### M2EXCEPTION.M2Exceptions

```
TYPE M2Exceptions = (indexException, rangeException, caseSelectException, invalidLocation,
                     functionException, wholeValueException, wholeDivException, realValueException,
                     realDivException, complexValueException, complexDivException, protException,
                     sysException, coException, exException);
```

The language exceptions. This implementation raises `indexException`, `caseSelectException`, `invalidLocation` and `wholeDivException`, and `SYSTEM.THROW(n)` raises the one with ordinal `n`. [Language exceptions](../language/09-exceptions.md#language-exceptions) lists the checks.

### M2EXCEPTION.M2Exception

```
PROCEDURE M2Exception (): M2Exceptions;
```

The language exception being handled. Call it only when `IsM2Exception()` is `TRUE`.

### M2EXCEPTION.IsM2Exception

```
PROCEDURE IsM2Exception (): BOOLEAN;
```

`TRUE` if the exception being handled is a language exception.

```modula2
EXCEPT
  IF M2EXCEPTION.IsM2Exception() AND
     (M2EXCEPTION.M2Exception() = M2EXCEPTION.wholeDivException) THEN
    WriteString("divided by zero"); WriteLn
  END;
  RETURN
```

## M2OOEXCEPTION

`M2OOEXCEPTION` names the exceptions of [classes](../language/10-classes.md#exceptions).

### M2OOEXCEPTION.M2OOExceptions

```
TYPE M2OOExceptions = (emptyException, abstractException, immutableException, guardException);
```

The exceptions. `immutableException` is never raised here, since the compiler finds each change to a `READONLY` variable.

### M2OOEXCEPTION.M2OOException

```
PROCEDURE M2OOException (): M2OOExceptions;
```

The one being handled. Call it only when `IsM2OOException()` is `TRUE`.

### M2OOEXCEPTION.IsM2OOException

```
PROCEDURE IsM2OOException (): BOOLEAN;
```

`TRUE` if the exception being handled is one of these.

## GeneralUserExceptions

`GeneralUserExceptions` provides two ready-made exceptions for programs that do not need their own source.

### GeneralUserExceptions.GeneralExceptions

```
TYPE GeneralExceptions = (problem, disaster);
```

The two general exceptions.

### GeneralUserExceptions.RaiseGeneralException

```
PROCEDURE RaiseGeneralException (exception: GeneralExceptions; text: ARRAY OF CHAR);
```

Raises `exception` with `text` as its message.

```modula2
IF n < 0 THEN GeneralUserExceptions.RaiseGeneralException(GeneralUserExceptions.problem, "negative count") END
```

### GeneralUserExceptions.IsGeneralException

```
PROCEDURE IsGeneralException (): BOOLEAN;
```

`TRUE` if the exception being handled is one of the general exceptions.

### GeneralUserExceptions.GeneralException

```
PROCEDURE GeneralException (): GeneralExceptions;
```

The general exception that is being handled. If there is no exception, it raises one with the message `No current exception`. If the exception is not a general one, the message is `Not general user exception source`.

## TERMINATION

### TERMINATION.IsTerminating

```
PROCEDURE IsTerminating (): BOOLEAN;
```

`TRUE` once the program has started to end, normally or by `HALT`, that is, while the module finalisers run.

### TERMINATION.HasHalted

```
PROCEDURE HasHalted (): BOOLEAN;
```

`TRUE` if the program is ending because of `HALT`.

```modula2
FINALLY
  IF TERMINATION.HasHalted() THEN WriteString("stopped early"); WriteLn END
END Main.
```

## Storage

`Storage` allocates and frees blocks of memory of a given size. The standard procedures `NEW` and `DISPOSE` do not use it, because they have their own allocator. Free a block with the module that allocated it.

### Storage.ALLOCATE

```
PROCEDURE ALLOCATE (VAR addr: SYSTEM.ADDRESS; amount: CARDINAL);
```

Allocates a block of at least `amount` bytes, set to zero, and stores its address in `addr`. If no memory is available, `addr` is `NIL`. The block is aligned to 16 bytes.

```modula2
Storage.ALLOCATE(a, SYSTEM.TSIZE(Node));
p := SYSTEM.CAST(NodePtr, a)
```

### Storage.DEALLOCATE

```
PROCEDURE DEALLOCATE (VAR addr: SYSTEM.ADDRESS; amount: CARDINAL);
```

Frees the block at `addr` and sets `addr` to `NIL`. `amount` is not needed, because the block records its own size. An `addr` of `NIL` raises the exception `nilDeallocation` with the message `Storage.DEALLOCATE: first argument is NIL`.

### Storage.Available

```
PROCEDURE Available (amount: CARDINAL): BOOLEAN;
```

`TRUE` if a block of `amount` bytes could be allocated now. It tries the allocation and frees the block again.

### Storage.StorageExceptions

```
TYPE StorageExceptions = (nilDeallocation, pointerToUnallocatedStorage, wrongStorageToUnallocate);
```

The exceptions of `Storage`.

### Storage.IsStorageException

```
PROCEDURE IsStorageException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `Storage`.

### Storage.StorageException

```
PROCEDURE StorageException (): StorageExceptions;
```

The `Storage` exception that is being handled.

## Collector

`Collector` is for the few programs that want a word with [the collector](../language/10-classes.md#the-collector), which takes the objects of `TRACED` classes when nothing refers to them.

### Collector.Collect

```
PROCEDURE Collect;
```

Runs it now. A moment when nobody is waiting is a good one.

### Collector.Used

```
PROCEDURE Used (): CARDINAL;
```

The bytes that `TRACED` objects take, with the collector's own tables.

### Collector.Collections

```
PROCEDURE Collections (): CARDINAL;
```

How often it has run.

## SysClock

`SysClock` reads the date and time in the ISO way. Its implementation module is written for Windows and imports the Win32 modules `Foundation` and `System_SystemInformation`, which the ROSLIN library does not contain. A program that imports `SysClock` therefore does not compile on ROSLIN, and the compiler reports `module "Foundation" not found in search path`. Read the time through RISC OS instead, as [System recipes](../riscos/06-system-recipes.md#the-time-and-date) shows.

The definition module declares these items.

### SysClock.DateTime

```
TYPE DateTime = RECORD
  year: CARDINAL; month: Month; day: Day; hour: Hour; minute: Min; second: Sec;
  fractions: Fraction; zone: UTCDiff; SummerTimeFlag: BOOLEAN
END;
```

A date and time. `Month` is 1 to 12, `Day` 1 to 31, `Hour` 0 to 23, `Min` and `Sec` 0 to 59, `Fraction` 0 to `maxSecondParts` (99), and `UTCDiff` -780 to 720 minutes.

### SysClock.CanGetClock

```
PROCEDURE CanGetClock (): BOOLEAN;
```

Whether the clock can be read.

### SysClock.CanSetClock

```
PROCEDURE CanSetClock (): BOOLEAN;
```

Whether the clock can be set.

### SysClock.IsValidDateTime

```
PROCEDURE IsValidDateTime (userData: DateTime): BOOLEAN;
```

Whether a `DateTime` is a real date and time.

### SysClock.GetClock

```
PROCEDURE GetClock (VAR userData: DateTime);
```

Reads the clock.

### SysClock.SetClock

```
PROCEDURE SetClock (userData: DateTime);
```

Sets the clock.

## Processes

`Processes` is the ISO module for processes scheduled by urgency. The library contains its definition module but no implementation, so a program that calls it cannot be started. Use [coroutines](../language/11-coroutines.md) instead. It declares the types `ProcessId`, `Parameter`, `Body`, `Urgency`, `Sources` and `ProcessesExceptions`, and these procedures.

### Processes.Create

```
PROCEDURE Create (procBody: Body; extraSpace: CARDINAL; procUrg: Urgency; procParams: Parameter; VAR procId: ProcessId);
```

### Processes.Start

```
PROCEDURE Start (procBody: Body; extraSpace: CARDINAL; procUrg: Urgency; procParams: Parameter; VAR procId: ProcessId);
```

### Processes.StopMe

```
PROCEDURE StopMe ();
```

### Processes.SuspendMe

```
PROCEDURE SuspendMe ();
```

### Processes.Activate

```
PROCEDURE Activate (procId: ProcessId);
```

### Processes.SuspendMeAndActivate

```
PROCEDURE SuspendMeAndActivate (procId: ProcessId);
```

### Processes.Switch

```
PROCEDURE Switch (procId: ProcessId; VAR info: Parameter);
```

### Processes.Wait

```
PROCEDURE Wait ();
```

### Processes.Attach

```
PROCEDURE Attach (eventSource: Sources);
```

### Processes.Detach

```
PROCEDURE Detach (eventSource: Sources);
```

### Processes.IsAttached

```
PROCEDURE IsAttached (eventSource: Sources): BOOLEAN;
```

### Processes.Handler

```
PROCEDURE Handler (eventSource: Sources): ProcessId;
```

### Processes.Me

```
PROCEDURE Me (): ProcessId;
```

### Processes.MyParam

```
PROCEDURE MyParam (): Parameter;
```

### Processes.UrgencyOf

```
PROCEDURE UrgencyOf (procId: ProcessId): Urgency;
```

### Processes.ProcessesException

```
PROCEDURE ProcessesException (): ProcessesExceptions;
```

### Processes.IsProcessesException

```
PROCEDURE IsProcessesException (): BOOLEAN;
```

## Semaphores

`Semaphores` provides counting semaphores. Because there is no process scheduler, a semaphore never makes a caller wait. Instead, `Claim` on a semaphore whose count is 0 raises an exception.

### Semaphores.SEMAPHORE

```
TYPE SEMAPHORE;
```

An opaque semaphore.

### Semaphores.Create

```
PROCEDURE Create (VAR s: SEMAPHORE; initialCount: CARDINAL);
```

Creates a semaphore with the count `initialCount`.

### Semaphores.Destroy

```
PROCEDURE Destroy (VAR s: SEMAPHORE);
```

Frees the semaphore and sets `s` to `NIL`.

### Semaphores.Claim

```
PROCEDURE Claim (s: SEMAPHORE);
```

Subtracts one from the count. If the count is 0, it raises an exception with the message `Semaphores.Claim: would block (no Processes scheduler)`.

### Semaphores.Release

```
PROCEDURE Release (s: SEMAPHORE);
```

Adds one to the count.

### Semaphores.CondClaim

```
PROCEDURE CondClaim (s: SEMAPHORE): BOOLEAN;
```

Subtracts one from the count and returns `TRUE` if the count is above 0. Otherwise it returns `FALSE`.

### Semaphores.IsSemaphoreException

```
PROCEDURE IsSemaphoreException (): BOOLEAN;
```

`TRUE` in a handler for an exception raised by `Semaphores`.

## See also

- [Exceptions and termination](../language/09-exceptions.md)
- [Coroutines](../language/11-coroutines.md)
- [Heap](11-data-utilities.md#heap)
