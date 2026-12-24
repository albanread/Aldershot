# Error messages

## When a program is compiled

The message is one line with the file, the line, the column and one of these. The compiler stops at the first error. The position is where the compiler noticed the error, so the mistake itself may be just before it, often at the end of the line above. Names in a message are in capitals.

| Message | What it means |
|---|---|
| ... expected | the named sign or word is missing here. `';' expected` usually means a semicolon is missing at the end of the previous line, and `END expected` often means a semicolon before an `else` |
| Unknown identifier | there is no such name. Check the spelling, whether it is declared above, and `uses` |
| Duplicate identifier | the name is declared twice in one place. Case makes no difference |
| Type mismatch | a value does not fit where it is used. Assigning a real to a whole number needs `Round` or `Trunc` |
| Type mismatch: a var parameter needs a variable of the same type | [see there](../language/07-procedures-and-functions.md#parameters) |
| Operand types do not match operator | such as `'a' * 2`. With `and`, `or` and `=`, brackets may be missing |
| Boolean expression expected | an `if`, `while` or `until` needs a test |
| Integer expression expected, Ordinal expression expected, String expression expected and others | another kind of value is needed here |
| Variable expected | something that can be changed is needed, and not a value |
| Constant expected | the value must be known when the program is compiled |
| Constant out of range | it does not fit the type, or the array |
| Error in expression, Error in statement, Error in type | something is not allowed there at all |
| Error in statement: a function's value is not used | one of the library's functions is used as a statement |
| Illegal assignment | this cannot be assigned a value, such as a file, or a function's name outside the function |
| Division by zero | by a constant that is 0 |
| Error in integer constant, Error in real constant | a number is written incorrectly or is too large |
| String constant exceeds line | a quote is missing at the end of the string |
| Unexpected end of text | an `end` or the end of a comment is missing |
| Undefined FORWARD procedure | it is declared but has no body. In a unit, this also applies to one that is only in the interface |
| Invalid FOR control variable | [see there](../language/06-statements.md#for) |
| Invalid result type | a function cannot have an array, record or set as its result |
| Set base type out of range | a set's values must have numbers from 0 to 255 |
| Structure too large | an array has more than 2 GB |
| Cannot read or write variables of this type | such as a colour of your own, a record or a set |
| Undefined label, Label already defined, Label not within current block | [see there](../language/06-statements.md#goto) |
| Unit not found, File not found | [its file is not there](../language/09-units.md#where-the-file-is) |
| Bad unit or program name | the unit in the file has a different name from the file |
| Circular unit reference | two units use each other |
| Program expected (a unit is compiled by the program that uses it) | F5 or F9 in a unit |
| Invalid compiler directive, Misplaced conditional directive, ENDIF directive missing | a [directive](../language/10-directives.md) is wrong |
| asm: ... | an instruction is wrong, and this is the assembler's own message |

```pascal wrong
program Missing1;
begin
  Writeln('one')
  Writeln('two')
end.
```

```text
4:3: error: ';' expected
```

```pascal wrong
program Missing2;
var total: Integer;
begin
  totl := 3
end.
```

```text
4:3: error: Unknown identifier: TOTL
```

Some messages say that something belongs to the Amiga, or is not supported. [Limits](02-limits.md) explains these.

## While it runs

The program ends, and writes the number, its meaning, the file and the line. [The status](../guide/02-the-pascal-command.md#the-status) is the number.

| Number | Is | Usual cause |
|---|---|---|
| 50 | stack overflow | a procedure calls itself and never stops. Or a procedure has very large variables |
| 51 | range check | an index or a value is out of range, with [`{$R+}`](../language/10-directives.md#range-checks). Or `Round` or `Trunc` of a number that is too large |
| 52 | invalid memory access | a [`nil` pointer](../language/08-pointers.md#nil) was used. Without a line, a pointer that was invalid in another way |
| 55 | division by zero | |
| 56 | heap overflow | [`New`](../library/05-memory-and-the-program.md#how-much-there-is) has no more memory to allocate |
| 60 to 65, 202 to 224 | a file | [Files](../library/02-files.md#when-it-goes-wrong) lists them |

```pascal
program Zero;
var
  people, cakes: Integer;
begin
  cakes := 12;
  people := 0;
  Writeln(cakes div people)
end.
```

```text
Runtime error 55 (division by zero) at Zero:7
```

A program can [deal with an error itself](../library/05-memory-and-the-program.md#exit-procedures).
