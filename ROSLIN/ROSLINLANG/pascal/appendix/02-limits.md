# Limits

## Not there

- Windows, SWIs, `*` commands, sound and the mouse: see [Windows and system calls](../riscos/03-windows-and-system-calls.md).
- Applications with an icon. [A program](../guide/02-the-pascal-command.md#building) can be built, and contains its source.
- Objects and classes.
- `Break` and `Continue`, and `Exit` with a value.
- Procedures and functions as parameters or in variables.
- `const` parameters, and arrays of any length as parameters.
- Functions with a record, an array or a set as their result.
- Strings of more than 255 characters.
- Exceptions. An [exit procedure](../library/05-memory-and-the-program.md#exit-procedures) can deal with an error, but the program still ends.
- `Mark` and `Release`. Use `Dispose`.
- `F^` for a file, with `Get` and `Put`.
- `external` procedures and object files, and C's functions.
- `inline`, `absolute` at an address, and `Ptr`. They were specific to the machines of their time. Use [the assembler](../language/11-assembler.md) instead.
- A debugger.

```pascal wrong
program NoBreak;
var i: Integer;
begin
  for i := 1 to 10 do
    if i = 5 then Break
end.
```

```text
5:19: error: Unknown identifier: BREAK
```

## Numbers

| What | How much |
|---|---|
| `Integer` | -32768 to 32767 |
| the largest whole number | 9223372036854775807, in an `Int64` |
| real numbers | about 16 digits, to 1.8E308 |
| characters in a string | 255 |
| values in a set's type | 256, with the numbers 0 to 255 |
| one array | 2 GB |
| memory for `New` and `GetMem` | 16 MB, unless [`PASCAL_HEAP`](../guide/02-the-pascal-command.md#options-for-testing) is set |
| memory for procedures' variables | 64 MB |
| files nested inside each other, with `{$I}` | 15 |

## To be careful with

- A pointer to memory that has been freed, or one that was never assigned a value, is not always detected: see [nil](../language/08-pointers.md#nil).
- A sum that is too large for its size wraps round and no error is reported, even with `{$R+}`: see [The size of a sum](../language/05-expressions.md#the-size-of-a-sum).
- An index outside an array is detected only with [`{$R+}`](../language/10-directives.md#range-checks).
- `and` and `or` always evaluate both sides.
- After an error with `{$I-}`, nothing is written until `IOResult` has been called: see [Files](../library/02-files.md#when-it-goes-wrong).
- The variables of a procedure have no value at first.
