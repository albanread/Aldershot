# The preprocessor

Before a source file is compiled, the *preprocessor* reads it and acts on the lines that start with `#`. It includes headers, replaces macros, and keeps or omits parts of the file according to conditions. This chapter describes each directive, macros and their traps, conditional compilation, and the names the compiler defines, including those that tell a program it is on ROSLIN.

## #include

```c
#include <stdio.h>                      /* a system header: searched in the system's directories */
#include "declaritive.h"                /* the program's own, or ROSLIN's: searched beside the file first */
```

`#include` is replaced by the whole text of the header. `<...>` searches the directories given by `-isystem` and the system's own (the SDK's `usr/include`, libc++'s, clang's). `"..."` searches the including file's own directory first, then the directories given by `-iquote` and `-I`, then the system's. `*CC`, `*C++` and `!Code` pass `-isystem` for ROSLIN's `roslin/include` and its `riscosc`, so `"declaritive.h"`, `"riscos_wimp.h"` and `"swis.h"` are found either way.

In RISC OS's layout of sources, `#include "orbit.h"` finds the header `h.orbit` beside the `c` directory. See [the RISC OS layout](../guide/03-building-programs.md#the-risc-os-layout).

### Include guards

A header may be included twice into one translation unit, directly or through another header. Guard each header so that its body is read once:

```c
#ifndef TEA_TIMER_H
#define TEA_TIMER_H

int timer_minutes(const char *tea);

#endif
```

`#pragma once` at the top of a header does the same, and clang understands it.

## Macros

```c
#define MAX_NOTES 200
#define SQUARE(x) ((x) * (x))
#define MIN(a, b) ((a) < (b) ? (a) : (b))
```

`#define` defines a macro. Wherever its name appears afterwards, as a whole token and not inside a string, it is replaced by its text. A macro with brackets immediately after its name takes arguments, each of which is substituted in its text. `#undef NAME` removes a macro.

A macro is text, not a function, and three rules avoid its traps:

- put brackets round each argument and round the whole, because without them `SQUARE(a + 1)` would be `a + 1 * a + 1`;
- never pass an argument with a side effect, because `MIN(i++, j)` increases `i` twice when it is the smaller;
- write a macro of several statements as `do { ... } while (0)`, so that it is one statement after an `if`.

```c
#include <stdio.h>

#define LOG(...) do { fprintf(stderr, "tea: " __VA_ARGS__); fputc('\n', stderr); } while (0)

void example(int minutes)
{
    if (minutes > 10)
        LOG("a long brew: %d minutes", minutes);
}
```

`...` in a macro's parameters takes any number of arguments, which `__VA_ARGS__` stands for in its text.

A `static inline` function or an `enum` constant is usually better than a macro, because it has a type, its arguments are evaluated once, and the debugger knows it.

### # and ##

In a macro's text, `#x` turns the argument `x` into a string literal, and `a ## b` joins two tokens into one:

```c
#include <stdio.h>

#define SHOW(expr) printf(#expr " = %d\n", (expr))
#define FIELD(name) int name##_count

struct counts { FIELD(red); FIELD(green); };    /* int red_count; int green_count; */

int main(void)
{
    SHOW(6 * 7);                        /* prints: 6 * 7 = 42 */
    return 0;
}
```

## Conditional compilation

```c
#if defined(__aarch64__)
    /* AArch64 only */
#elif defined(__x86_64__)
    /* x86-64 only */
#else
#error "an unknown processor"
#endif
```

`#if` keeps the lines up to the matching `#elif`, `#else` or `#endif` when its constant expression is non-zero, and omits them otherwise. `defined(NAME)` is 1 if `NAME` is a macro. `#ifdef NAME` and `#ifndef NAME` are short for `#if defined(NAME)` and its opposite. `#error` stops the compilation with a message, and `#warning` prints one and continues.

A macro may be defined on the compiler's command line: `-DDEBUG` defines `DEBUG` as 1, `-DLEVEL=3` as 3, and `-UNAME` undefines one. `-DNDEBUG` turns `assert` off.

## Other directives

| Directive | Does |
|---|---|
| `#line 100 "file.c"` | Sets the line number and file name of the next line, for source that a program generates |
| `#pragma once` | Includes this header once only |
| `#pragma clang diagnostic push`, `ignored "-W..."`, `pop` | Turns a warning off for some lines |
| `#pragma pack(1)` | Packs the structures that follow, until `#pragma pack()` |
| `__has_include(<header>)` | In `#if`: 1 if the header can be found |
| `#embed "file"` | C23: the bytes of a file, as a list of numbers |

## Predefined names

| Macro | Value |
|---|---|
| `__FILE__`, `__LINE__` | The current source file's name, and the line |
| `__func__` | The current function's name (a variable, not a macro) |
| `__DATE__`, `__TIME__` | When it was compiled |
| `__STDC_VERSION__` | `201710L` for C17, `202311L` for C23 |
| `__cplusplus` | `202302L` for C++23; not defined in C |
| `__linux__`, `__unix__` | 1: every ROSLIN program is a Linux program |
| `__aarch64__` or `__x86_64__` | The processor |
| `__clang__`, `__clang_major__` | The compiler is clang, version 22 |
| `__CHAR_UNSIGNED__` | Defined when plain `char` is unsigned: on AArch64 |
| `__OPTIMIZE__` | Defined when optimising |
| `__has_builtin(name)`, `__has_attribute(name)`, `__has_feature(name)` | In `#if`: whether clang has a built-in, an attribute or a feature |

Unlike other C libraries, musl defines no macro that identifies it. A program can tell that it is built for ROSLIN by the headers it can find:

```c
#if __has_include("riscos_wimp.h")
#include "riscos_wimp.h"
#define HAVE_ROSLIN 1
#else
#define HAVE_ROSLIN 0
#endif
```

## Seeing the preprocessor's work

`clang -E prog.c` prints the translation unit after preprocessing, with every header and macro expanded, which shows what a puzzling macro expanded to. `clang -dM -E -x c /dev/null` lists every macro the compiler defines.

## See also

- [Program text](01-program-text.md)
- [Building programs](../guide/03-building-programs.md)
