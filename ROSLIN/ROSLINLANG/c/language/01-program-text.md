# Program text

This chapter describes how a C or C++ program is written down: the files it is made of, how they are put together, and the smallest pieces of its text, which are characters, comments, names, keywords and literals. It covers C17, which `*CC` and `!Code` compile, and notes where C++ differs.

## Source files and translation units

A program is written in *source files* (`.c` for C, `.cpp` for C++) and *header files* (`.h`). The compiler compiles each source file separately. First the preprocessor replaces each `#include` line with the text of the header it names, and expands macros. The result is a *translation unit*. The compiler turns each translation unit into an object file, and the linker joins the objects and the libraries into one program.

Each source file must therefore declare everything it uses. A header contains the declarations that several source files share: the prototypes of functions, the types and the constants. A source file contains the definitions, which are the functions' bodies and the variables. [Declarations and storage](03-declarations-and-storage.md#linkage) describes how names are shared between translation units.

## The program's start

A program starts in its function `main`, which has one of these forms:

```c
int main(void)
{
    return 0;
}
```

```c
#include <stdio.h>

int main(int argc, char **argv)
{
    for (int i = 0; i < argc; i++)
        printf("argument %d: %s\n", i, argv[i]);
    return 0;
}
```

`argc` is the number of arguments, and `argv` is an array of them as strings. `argv[0]` is the program's own name, `argv[1]` to `argv[argc - 1]` are the words after it, and `argv[argc]` is a null pointer. `main`'s result is the program's exit status: 0 (or `EXIT_SUCCESS`) for success, and anything else (`EXIT_FAILURE` is 1) for failure. Reaching the end of `main` without a `return` returns 0. `exit(status)`, from `stdlib.h`, ends the program from anywhere.

On ROSLIN the exit status of a program run at a task window's prompt is kept in `Sys$ReturnCode`, and an Obey file stops at a program that fails.

## Characters

A source file is text. Its letters, digits and punctuation are ASCII, but strings and comments may contain UTF-8, which the compiler passes through unchanged. Lines end with a line feed, and a carriage return before it is ignored.

A backslash at the very end of a line joins the next line to it, before anything else is done. Macros of more than one line are written in this way.

## Comments

```c
/* A comment of C's first kind, which may run
   over several lines. It does not nest. */
int width; // A comment to the end of the line.
```

A comment counts as a space. Comments inside a string are part of the string.

## Names

A name (an *identifier*) is a letter or `_`, followed by letters, digits and `_`. Case matters, so `count`, `Count` and `COUNT` are three different names. A name may be of any length.

Names that start with `_` and a capital letter, or with two underscores, are reserved for the compiler and the libraries everywhere, and names that start with `_` are reserved at file scope. The names of the standard library's functions and macros are also reserved. A program should avoid all of these.

By convention, macros and constants are written in capitals (`MAX_NOTES`), and everything else in lower case with underscores (`note_count`). ROSLIN's own libraries give every name a prefix: `wimp_`, `ro_`, `os_`, `dk_`, `gamepane_`.

## Keywords

These are C17's keywords, which cannot be used as names:

| | | | | |
|---|---|---|---|---|
| `auto` | `break` | `case` | `char` | `const` |
| `continue` | `default` | `do` | `double` | `else` |
| `enum` | `extern` | `float` | `for` | `goto` |
| `if` | `inline` | `int` | `long` | `register` |
| `restrict` | `return` | `short` | `signed` | `sizeof` |
| `static` | `struct` | `switch` | `typedef` | `union` |
| `unsigned` | `void` | `volatile` | `while` | `_Alignas` |
| `_Alignof` | `_Atomic` | `_Bool` | `_Complex` | `_Generic` |
| `_Imaginary` | `_Noreturn` | `_Static_assert` | `_Thread_local` | |

The headers define friendlier names for some of them: `bool`, `true` and `false` (`stdbool.h`), `alignas` and `alignof` (`stdalign.h`), `noreturn` (`stdnoreturn.h`), `static_assert` (`assert.h`), `thread_local` (`threads.h`). In C23 (`-std=c23`) these are keywords themselves, as are `nullptr`, `constexpr`, `typeof` and `typeof_unqual`.

C++ adds its own keywords to C's: `alignas`, `alignof`, `and`, `bool`, `catch`, `char8_t`, `char16_t`, `char32_t`, `class`, `co_await`, `co_return`, `co_yield`, `concept`, `consteval`, `constexpr`, `constinit`, `const_cast`, `decltype`, `delete`, `dynamic_cast`, `explicit`, `export`, `false`, `friend`, `mutable`, `namespace`, `new`, `noexcept`, `not`, `nullptr`, `operator`, `or`, `private`, `protected`, `public`, `reinterpret_cast`, `requires`, `static_assert`, `static_cast`, `template`, `this`, `thread_local`, `throw`, `true`, `try`, `typeid`, `typename`, `using`, `virtual`, `wchar_t`, `xor` and a few more. `final`, `override`, `import` and `module` have a special meaning only in particular places.

## Integer literals

| Form | Base | Example |
|---|---|---|
| A digit 1 to 9, then digits | Decimal | `255` |
| `0x` or `0X`, then hexadecimal digits | Hexadecimal | `0xFF` |
| `0`, then octal digits | Octal | `0377` |
| `0b` or `0B`, then binary digits | Binary (C23 and C++14, and clang in C17 as an extension) | `0b11111111` |

All four examples are 255. Beware that a leading zero makes a number octal, so `010` is 8.

A suffix gives the type: `u` or `U` for unsigned, `l` or `L` for long and `ll` or `LL` for long long, combined as `ul` or `ull`. Without a suffix, a decimal literal has the first of the types `int`, `long` and `long long` that can hold it, and a hexadecimal or octal one may also be unsigned. C++14 and C23 allow `'` between digits, as in `1'000'000`.

On ROSLIN, RISC OS's `&FF` is written `0xFF` in C.

## Floating literals

A floating literal has a decimal point, an exponent, or both: `3.14`, `1e6` (a million), `2.5e-3`, `.5`, `10.`. It is a `double`, unless the suffix `f` makes it a `float` (`1.5f`) or `l` makes it a `long double`. A hexadecimal floating literal, such as `0x1.8p3` (1.5 times 2 to the 3rd, so 12), specifies a value exactly.

## Character literals

A character literal is a character in single quotes: `'A'`, `'7'`, `' '`. In C it is an `int` holding the character's code, which is 65 for `'A'`. In C++ it is a `char`.

Escape sequences stand for characters that cannot be typed, or that would end the literal:

| Escape | Character | Code |
|---|---|---|
| `\n` | Line feed, the end of a line | 10 |
| `\r` | Carriage return | 13 |
| `\t` | Tab | 9 |
| `\0` | The null character, which ends a string | 0 |
| `\\` | Backslash | 92 |
| `\'`, `\"` | Quotes | 39, 34 |
| `\a`, `\b`, `\f`, `\v` | Bell, backspace, form feed, vertical tab | 7, 8, 12, 11 |
| `\ooo` | The character with octal code ooo, up to three digits | |
| `\xhh` | The character with hexadecimal code hh | |
| `\u1234`, `\U0001F600` | A Unicode character, by its code point | |

`L'x'` is a wide character (`wchar_t`, 32 bits on ROSLIN), `u'x'` a `char16_t`, `U'x'` a `char32_t`, and `u8'x'` a UTF-8 character.

## String literals

A string literal is characters in double quotes: `"Hello"`. It is an array of `char` with a null character added at the end, so `"Hello"` has six elements. Adjacent literals are joined into one, which is how a long string is written over several lines:

```c
static const char spec[] =
    "{'type':'window','title':'Tea',"
    "'body':{'type':'text','text':'Hello'}}";
```

A string literal must not be changed, because it may be shared and kept in memory that cannot be written. `const char *` is the right type for a pointer to one.

`u8"..."` is a UTF-8 string, `u"..."` and `U"..."` strings of `char16_t` and `char32_t`, and `L"..."` a wide string. C++ also has raw strings, in which backslashes and quotes stand for themselves: `R"(C:\no\escapes "here")"`.

## Tokens and spaces

The compiler reads the text as *tokens*: names, keywords, literals and punctuation. Spaces, tabs, new lines and comments separate tokens and are otherwise ignored, except inside the preprocessor's lines, which end at the end of the line. A program is therefore laid out for its reader. `!Code` lays C and C++ out with four spaces to a level, and its Format (Ctrl-Shift-F) reformats a file in that style.

## See also

- [Types](02-types.md)
- [The preprocessor](09-the-preprocessor.md)
