# The *Pascal command

The command is available as soon as the Filer has seen `!Pascal`. Type it in a task window.

```
*Pascal FILE [ARGUMENTS]
*Pascal -c FILE
*Pascal -build OUT FILE
```

The first form compiles the program in `FILE` and runs it. The second only compiles it, and prints nothing if the program is correct. The third [builds it](#building).

`FILE` is a name relative to the current directory, such as `Hello` or `Programs.Hello`, a full desktop name, such as `HostFS::Home.$.Programs.Hello`, or a Linux name, such as `/home/user/Programs/Hello`. The type may be omitted.

## Arguments

Anything after the file's name is passed to the program, which reads it with `ParamCount` and `ParamStr`. An argument that contains spaces is enclosed in double quotes.

```pascal args one "two three"
program Args;
var i: Integer;
begin
  for i := 1 to ParamCount do
    Writeln(i, ': ', ParamStr(i))
end.
```

`*Pascal Args one "two three"` writes:

```text
1: one
2: two three
```

## Errors

An error in the program is reported on one line, with the file, the line, the column and [what is wrong](../appendix/01-error-messages.md):

```text
Hello:4:11: error: Type mismatch
```

The compiler stops at the first error, so only one error is ever reported.

## Building

`*Pascal -build OUT FILE` creates a program `OUT`, which runs without `!Pascal`. `OUT` is a Linux name. End it with `,fe6` so that it is also a program on the desktop.

```
*Pascal -build Hello,fe6 Programs.Hello
```

`OUT` contains the source, the units and the included files it uses, together with the compiler. It is therefore large, and anyone can read the source in it. As usual, the program is compiled each time it starts, and it runs equally fast. It runs only on a machine with the same kind of processor.

Give it arguments after its name. `ParamStr(0)` is then the name of `OUT`.

The editor does the same with [Build for](03-the-editor.md#building).

## The status

`Sys$ReturnCode` contains the program's status after it has ended.

| Status | When |
|---|---|
| 0 | it ran to its end |
| the number given to `Halt` | it called [`Halt`](../library/05-memory-and-the-program.md#halt) |
| the error's number | it ended with a [run-time error](../appendix/01-error-messages.md#while-it-runs) |
| 1 | it did not compile |
| 2 | the command was wrong |

Only the lowest 8 bits of the number are used, so `Halt(256)` gives 0.

## Options for testing

| Command | What it does |
|---|---|
| `*Pascal --emit-llvm FILE` | writes the program in the form passed to the compiler's back end, LLVM |
| `*Pascal -c --asm-target NAME FILE` | checks the [`asm` blocks](../language/11-assembler.md) for the processor `aarch64` or `x86_64`. A ROSLIN machine can check only for its own |

These environment variables change how a program is compiled and run. They are Linux environment variables, not system variables, and are read from the environment in which `*Pascal` is started.

| Variable | What it does |
|---|---|
| `PASCAL_UNITS` | additional directories searched for units, separated by `:` |
| `PASCAL_HEAP` | how many bytes `New` and `GetMem` may allocate. 16777216 if it is not set |
| `PASCAL_CHECKS` | `all` checks ranges everywhere, as `{$R+}` does |
| `PASCAL_OPT` | the level of optimisation, from 0 to 3. It is 1 if it is not set |
