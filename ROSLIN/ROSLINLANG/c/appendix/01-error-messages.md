# Error messages

This appendix collects the messages a C or C++ programmer meets on ROSLIN: from `*CC` and `*C++`, from make, from `!Code`, from the compiler and the linker, and from a running program. Each table lists the messages and their causes, with what to do.

## *CC and *C++

In these, `CC` is `C++` for `*C++`.

| Message | Cause |
|---|---|
| `Syntax: *CC [<options>] <source>... [-o <program>]` | No source was given |
| `CC: -o needs a value` | `-o` was the last word; likewise for `-I`, `-L`, `-D`, `-include` and the others that take a value |
| `CC: <option> is refused: the target is the SDK's own` | `-target`, `--target`, `-B`, `--sysroot` or `-isysroot` was given |
| `CC: <name> is not there` | A file named on the line does not exist, by its Linux or its RISC OS name |
| `CC: the C compiler is in ROSLIN's SDK (/roslin/sdk: usr/bin/clang), and this machine has none` | The machine has no SDK, or `ROSLIN$SDK` names the wrong place |
| `CC: a desktop program is linked with ROSLIN's libraries, which are in the SDK (/roslin/sdk: roslin/lib), and this machine's has none` | The SDK has no `roslin/lib` |
| `CC: the source is not c.<name> or <name>/c: give -o <program>` | The program's name cannot be derived from the first source's: name it with `-o` |
| `CC: -c makes an object of c.<name> or <name>/c: give -o <object> for <leaf>` | As above, for an object |
| `CC: the program would be written over <leaf>` | The program's name is a file on the line |
| `CC: <source> did not compile` | The compiler or the linker failed; its messages above give the reason |
| `Escape` | Escape was pressed while it ran |

## make

Every message of the SDK's make starts `Make: `. A failed build ends with status 2.

| Message | Cause |
|---|---|
| `Make: there is no Makefile here (-f names one, -C a directory)` | No `Makefile`, `makefile`, `GNUmakefile` or `Makefile,fe1` in the directory |
| `Make: <file> has no targets` | The Makefile has no rules |
| `Make: there is no rule to make <target>` | A target named on the line, or the default, has no rule and is not a file |
| `Make: there is no rule to make <file>, which <target> needs` | A prerequisite is missing: a misspelt file, or one that should be generated |
| `Make: <file>, line <n>: neither a rule nor an assignment (a rule's colon wants a space after it)` | A line make cannot read; often a recipe line that starts with spaces where its rule was never begun, or `a:b` with no space |
| `Make: <file>, line <n>: <directive> is not supported` | `define`, `undefine` or `vpath`: use GNU make (`gmake`) |
| `Make: <file>, line <n>: else without if`, `endif without if`, `the condition is not understood` | A conditional is wrong |
| `Make: <file>: an if has no endif` | A conditional is not closed |
| `Make: the variable <name> refers to itself` | `X = $(X) more`: use `X += more` or `:=` |
| `Make: the command gave status <n>` | A recipe line failed: its own messages give the reason |
| `Make: the command stopped on signal <n>` | A recipe's program faulted, or was stopped |
| `Make: <program>: No such file or directory` | A recipe's program is not on `PATH`; or the line needs a shell (a pipe, `&&`, a redirection) and the machine has no `/bin/sh` |
| `Make: <target> is up to date` | Nothing needed to be done |
| `Make: <target> depends on itself (dropped)` | A rule names its own target as a prerequisite |
| `Make: <option> is not an option (-f, -C, -n, -k, -B, -s, -j)` | An option the SDK's make does not take |

## !Code

| Message | Cause |
|---|---|
| `This file has no main(): it is not a program of its own (a project builds it with others)` | Run or Build of a file with no `main`: open the project, or the file with `main` |
| `Save the file first: Build and Run work from its file` | A new document has not been saved |
| `Build: failed; N errors; M warnings (F8 goes to each)` | The build failed: F8 moves to each problem |
| `A desktop program is linked with ROSLIN's libraries, which are in the SDK (/roslin/sdk): this machine has none` | No SDK |
| `Throwback: N errors; M warnings` | A compile elsewhere sent its errors to `!Code` |
| `Not built: copy the project to Home first (see Output)` | The project is in the SDK, or in a directory that cannot be written |

## The compiler

clang writes each message as `<file>:<line>:<column>: error: <text>` (or `warning:`, or `note:` for more about the previous message), with the source line and a mark under the position. `!Code`, `*CC` and throwback read these lines. Read the first error first, because later ones are often its consequences.

| Message | Meaning, and what to do |
|---|---|
| `use of undeclared identifier 'x'` | A name not declared here: misspelt, declared later, or its header not included |
| `call to undeclared function 'f'; ISO C99 and later do not support implicit function declarations` | A function called before it is declared: include its header, or declare it first |
| `'riscos_wimp.h' file not found` | The include path lacks ROSLIN's headers: in a Makefile, add `-I$(SDK)/roslin/include -I$(SDK)/roslin/include/riscosc` |
| `expected ';' after expression`, `expected '}'` | A missing `;` or brace, at or just before the place marked |
| `incompatible pointer types passing 'X *' to parameter of type 'Y *'` | The wrong pointer type: often a missing `&`, or one too many |
| `incompatible integer to pointer conversion` | An integer where a pointer is expected: often an undeclared function, which C17 assumed to return `int` |
| `format specifies type 'int' but the argument has type 'long'` | A `printf` conversion that does not match its argument: `%ld` for `long`, `%zu` for `size_t` |
| `variable 'x' is uninitialized when used here` | Read before it was assigned a value |
| `comparison of integers of different signs` | A signed and an unsigned compared: see [Types](../language/02-types.md#integers) |
| `implicit conversion loses integer precision` | A wider value stored in a narrower type |
| `cast to pointer from integer of different size` | An `int` cast to a pointer: on ROSLIN pointers are 64 bits. `-Wno-int-to-pointer-cast` silences it in the desktop templates, where `declaritive.h` does this on purpose |
| `no matching function for call to 'f'` | C++: no overload takes these arguments; the notes list the candidates and why each failed |
| `no member named 'x' in 'Y'` | Misspelt, or not a member of that type |
| `cannot bind non-const lvalue reference to an rvalue` | C++: a temporary passed where a `T &` is expected: take `const T &` |
| `call to deleted constructor of 'T'` | C++: an object copied that cannot be (`std::unique_ptr`, a stream): move it with `std::move`, or pass a reference |
| `the constraints are not satisfied` | C++: a type that does not meet a template's concept; the notes say which requirement failed |
| `'auto' not allowed in function prototype` | `auto` parameters need C++20 or later |
| `no member named 'println' in namespace 'std'` | `<print>` not included, or the program compiled as earlier than C++23 |

## The linker

| Message | Meaning, and what to do |
|---|---|
| `undefined symbol: f`, `undefined reference to 'f'` | A function declared and called but never defined: a source file missing from the link, or a library not named. For ROSLIN's calls (`wimp_`, `ro_`, `os_`, `dk_`, `_swix`), link `-lroslin` and the desktop's libraries |
| `undefined symbol: operator new`, `__cxa_...`, `std::...` | A C++ program linked without the C++ library: link with `clang++`, or add `-lc++ -lc++abi -lunwind` |
| `undefined symbol: main` | No source in the link has `main` |
| `duplicate symbol: f` | Two files define the same name: make one `static`, or define a variable in one file and declare it `extern` in a header |
| `unable to find library -lfoo` | No `libfoo.a` in the directories `-L` names, or the SDK's |
| `undefined symbol: _DYNAMIC` | A static link with `-fsanitize=address`, `leak`, `thread` or `memory`: these need a dynamically linked program. See [the sanitizers](../guide/06-debugging.md#the-sanitizers) |

## A running program

| Message | Meaning |
|---|---|
| `SWI &<number> not known` (&1E6) | A SWI that ROSLIN does not answer. The program's SWI log names it |
| `... is not on ROSLIN` | A SWI that ROSLIN answers in part was asked for the part it does not do |
| `Internal error: abort on data transfer at &<address>` (&80000002) | A program linked with `lowmem.o` (RISC_OSLib's) read or wrote through a bad pointer |
| `Internal error: undefined instruction at &<address>` (&80000000) | The same, for an illegal instruction, or a trapping sanitizer's check |
| `Divide by zero` (&80000020) | An integer division by zero, in such a program |
| `Uncaught trap: ...` | A 32-bit-clean program read or wrote an address from &80000000 up |
| The program ends, `Sys$ReturnCode` 139 | Any other program ended by SIGSEGV: it read or wrote through a bad pointer. Debug it with F5 |
| The program ends, `Sys$ReturnCode` 134 | SIGABRT, from `abort()`: a failed `assert` (whose message is on standard error), an uncaught C++ exception, or libc++'s hardening |
| `This came from the network. Move it out of Downloads before you run it.` | A program in `Downloads` cannot be run |
| `Illegal task handle`, `Bad parent window`, `Wimp transfer out of range` | RISC OS's Wimp errors, for a bad handle or block |
| An error box from Declaritive when a window is made | A window's spec is invalid: the message reports what is wrong and where, and the program ends |

The `WE_` numbers that `riscos_wimp.h`'s calls return are listed in `wimpd_proto.h`, and `wimp_error_message(n)` returns each one's text.

## See also

- [Debugging](../guide/06-debugging.md)
- [Command reference](02-command-reference.md)
