# Glossary

This glossary explains the terms used in this manual. Each entry names the chapter that has more.

## A to C

**Address.** The location of something in memory. `@X` is the address of X. See [Pointers](language/08-pointers.md#addresses).

**Argument.** A value passed to a program after its name, or to a procedure in its brackets. See [The *Pascal command](guide/02-the-pascal-command.md#arguments).

**Array.** Values of one type, selected by an index. See [Arrays](language/04-structured-types.md#arrays).

**Assignment.** Giving a variable a value, with `:=`.

**Block.** The declarations and the statements of a program or a procedure.

**Compiler.** The program that translates Pascal into machine code. On ROSLIN it also runs the result.

**Constant.** A name for a value that is known before the program runs. A constant with a type is a variable. See [Typed constants](language/02-programs-and-declarations.md#typed-constants).

**Control variable.** The variable that a [`for`](language/06-statements.md#for) counts with.

**Current point.** In `Graph`, the position from which `LineTo` continues. See [Lines](riscos/02-graphics.md#lines).

## D to I

**Declaration.** A statement of what a name is, before it is used. See [Programs and declarations](language/02-programs-and-declarations.md).

**Dialect.** A variety of Pascal. See [Differences](appendix/03-differences.md).

**Directive.** A comment that begins with `$`, for the compiler. See [Directives](language/10-directives.md).

**Enumeration.** A type that is a list of names. See [Enumerations](language/03-simple-types.md#enumerations).

**Field.** One of the values in a record.

**File type.** RISC OS's number for the kind of a file. Pascal's is &A89. See [Files and their names](riscos/01-files-and-names.md#types).

**File variable.** The variable through which a program reads and writes a file. See [Files](library/02-files.md).

**Function.** A procedure that returns a value. See [Procedures and functions](language/07-procedures-and-functions.md).

**GraphTask.** The application that shows what a program draws. See [Graphics](riscos/02-graphics.md).

**Heap.** The memory from which `New` and `GetMem` allocate. See [How much there is](library/05-memory-and-the-program.md#how-much-there-is).

**Implementation.** The part of a unit that others do not see. See [Units](language/09-units.md).

**Index.** The value that selects an element of an array, or a character of a string.

**Interface.** The part of a unit that others can use. See [Units](language/09-units.md).

## L to R

**Linux name.** A file's name in Linux's form, with `/` between its parts. See [Files and their names](riscos/01-files-and-names.md).

**nil.** The pointer to nothing. See [nil](language/08-pointers.md#nil).

**Ordinal type.** A type whose values can be counted, such as `Integer` and `Char`. See [What can be counted](language/03-simple-types.md#what-can-be-counted).

**Parameter.** A variable of a procedure that receives its value in the call. See [Parameters](language/07-procedures-and-functions.md#parameters).

**Pointer.** A value that gives the location of another. See [Pointers](language/08-pointers.md).

**Procedure.** A named group of statements. See [Procedures and functions](language/07-procedures-and-functions.md).

**Range check.** A check, made while the program runs, that an index or a value is within its range. See [Range checks](language/10-directives.md#range-checks).

**Record.** Values of different types, each with its own name. See [Records](language/04-structured-types.md#records).

**Run-time error.** A mistake that ends the program while it runs. See [While it runs](appendix/01-error-messages.md#while-it-runs).

## S to W

**Set.** Some of the values of a type, each once. See [Sets](language/04-structured-types.md#sets).

**Stack.** The memory for the variables of procedures that have not ended. See [Procedures that call themselves](language/07-procedures-and-functions.md#procedures-that-call-themselves).

**Statement.** One thing that a program does. See [Statements](language/06-statements.md).

**Status.** The number that a program returns when it ends. See [The status](guide/02-the-pascal-command.md#the-status).

**Subrange.** A part of an ordinal type, such as `1..12`. See [Subranges](language/03-simple-types.md#subranges).

**Task window.** A desktop window in which a command runs. Double-clicking a Pascal program opens one.

**Unit.** A file of declarations that programs use. See [Units](language/09-units.md).

**Var parameter.** A parameter that is the caller's variable itself. See [Parameters](language/07-procedures-and-functions.md#parameters).

**Variant.** One of the alternative forms that the end of a record can take. See [Variants](language/04-structured-types.md#variants).

**VDU codes.** The characters that RISC OS's screen obeys. `Graph` writes them. See [Drawing with VDU codes](riscos/03-windows-and-system-calls.md#drawing-with-vdu-codes).
