# C strings, memory and utilities

This chapter describes the C library's functions for strings and blocks of memory (`string.h`), for characters (`ctype.h`), and the general utilities of `stdlib.h`: memory, converting strings to numbers, sorting and searching, random numbers, the environment and ending the program.

## Strings

A C string is an array of `char` ended by `'\0'` (see [Pointers, arrays and memory](../language/07-pointers-arrays-and-memory.md#strings)). The functions below find a string's end by that byte. None of them knows the size of the array that holds a string, so the program must keep within it.

| Function | Does |
|---|---|
| `size_t strlen(const char *s)` | The length, not counting the ending |
| `int strcmp(const char *a, const char *b)` | Compares: less than, equal to or more than 0 |
| `int strncmp(a, b, n)` | Compares at most `n` characters |
| `int strcasecmp(a, b)`, `strncasecmp` | Compares ignoring case (`strings.h`) |
| `char *strchr(const char *s, int c)`, `strrchr` | The first, or last, `c` in `s`; `NULL` if none |
| `char *strstr(const char *s, const char *t)` | The first `t` in `s` |
| `size_t strspn(s, set)`, `strcspn(s, set)` | The length of the start of `s` made of characters in `set`, or of none in it |
| `char *strpbrk(s, set)` | The first character of `s` that is in `set` |
| `char *strtok_r(char *s, const char *sep, char **save)` | Splits `s` into words at `sep`, changing `s` |
| `char *strdup(const char *s)`, `strndup(s, n)` | A copy, from `malloc` |
| `char *strcpy(char *to, const char *from)`, `strcat(to, from)` | Copy, and append, with no limit: avoid them |
| `char *strncpy(to, from, n)` | Copies at most `n` bytes, and does not end `to` if `from` is longer: avoid it |
| `char *strerror(int e)` | The message for an `errno` value |

The safe way to copy or join strings into an array is `snprintf`, which knows the array's size and always ends the string:

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char path[64];
    const char *dir = "/home/projects/c", *leaf = "Tea";
    int n = snprintf(path, sizeof path, "%s/%s", dir, leaf);
    if (n < 0 || (size_t)n >= sizeof path) {
        fprintf(stderr, "the path is too long\n");
        return 1;
    }
    char *slash = strrchr(path, '/');
    printf("%s, in %.*s\n", slash + 1, (int)(slash - path), path);
    return 0;
}
```

This program splits a line into words:

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char line[] = "green, black,herbal ,oolong";
    char *save = NULL;
    for (char *w = strtok_r(line, ", ", &save); w; w = strtok_r(NULL, ", ", &save))
        printf("[%s]\n", w);
    return 0;
}
```

## Memory blocks

| Function | Does |
|---|---|
| `void *memcpy(void *to, const void *from, size_t n)` | Copies `n` bytes; the two must not overlap |
| `void *memmove(void *to, const void *from, size_t n)` | Copies `n` bytes, which may overlap |
| `void *memset(void *p, int c, size_t n)` | Sets `n` bytes to `c` |
| `int memcmp(const void *a, const void *b, size_t n)` | Compares `n` bytes |
| `void *memchr(const void *p, int c, size_t n)` | The first byte `c` |
| `void *memmem(const void *h, size_t hn, const void *n, size_t nn)` | The first run of bytes equal to another |

`memset(&s, 0, sizeof s)` clears a structure before it is filled, as the ROSLIN samples do with their window blocks.

## Characters

`ctype.h`'s functions take an `int` holding an `unsigned char`'s value, or `EOF`. Pass a `char` through `(unsigned char)` first. Otherwise a byte above 127 is a negative number on a machine where `char` is signed, and the behaviour is undefined:

| Function | True for |
|---|---|
| `isalpha` | A letter |
| `isdigit` | A digit 0 to 9 |
| `isalnum` | A letter or digit |
| `isspace` | A space, tab, new line, return, form feed or vertical tab |
| `isupper`, `islower` | A capital letter, a lower-case letter |
| `isxdigit` | A hexadecimal digit |
| `ispunct` | Punctuation |
| `isprint`, `isgraph` | Printable; printable and not a space |
| `iscntrl` | A control character |

`toupper(c)` and `tolower(c)` change case. They handle ASCII's letters only, so text in UTF-8 needs `wctype.h`'s functions on wide characters, or a library.

## Numbers from strings

| Function | Converts |
|---|---|
| `long strtol(const char *s, char **end, int base)` | An integer, in base 2 to 36, or 0 for C's prefixes (`0x`, `0`) |
| `unsigned long strtoul`, `long long strtoll`, `strtoull` | The same, wider or unsigned |
| `double strtod(const char *s, char **end)` | A floating value; `strtof`, `strtold` |
| `int atoi(const char *s)`, `atol`, `atof` | The same with no checking: avoid them for input |

`strtol` and its relatives report where they stopped, through `end`, and set `errno` to `ERANGE` when the number is too large. A careful program checks both:

```c
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>

/* Reads a whole decimal number from s into *out; 0 on success, -1 if s is not one. */
static int read_int(const char *s, long *out)
{
    char *end;
    errno = 0;
    long v = strtol(s, &end, 10);
    if (end == s || *end != '\0' || errno == ERANGE) return -1;
    *out = v;
    return 0;
}

int main(int argc, char **argv)
{
    long n;
    if (argc < 2 || read_int(argv[1], &n) != 0) {
        fprintf(stderr, "usage: squares <number>\n");
        return 1;
    }
    for (long i = 1; i <= n; i++) printf("%ld\n", i * i);
    return 0;
}
```

## Memory

`malloc`, `calloc`, `realloc`, `free` and `aligned_alloc` are described in [Pointers, arrays and memory](../language/07-pointers-arrays-and-memory.md#the-heap).

## Sorting and searching

```c
void qsort(void *base, size_t n, size_t size, int (*cmp)(const void *, const void *));
void *bsearch(const void *key, const void *base, size_t n, size_t size, int (*cmp)(const void *, const void *));
```

`qsort` sorts an array of `n` elements of `size` bytes, by a comparison function that returns less than, equal to or more than 0. `bsearch` finds an element in a sorted array. An example is in [Functions](../language/06-functions.md#pointers-to-functions).

## Random numbers

`rand()` returns a number from 0 to `RAND_MAX` (2147483647 on ROSLIN), from a sequence that `srand(seed)` starts. The same seed produces the same sequence, which is useful in games and tests. `rand() % n` is slightly uneven for large `n`. For anything beyond games, use `getrandom()` (`sys/random.h`), which reads the kernel's secure random numbers, or C++'s `<random>`.

## Integers

| Function | Does |
|---|---|
| `int abs(int)`, `labs`, `llabs` | The absolute value |
| `div_t div(int a, int b)`, `ldiv` | Quotient and remainder together |

## The environment and the program's end

| Function | Does |
|---|---|
| `char *getenv(const char *name)` | An environment variable's value, or `NULL`. RISC OS's system variables are read with `os_read_var()` instead |
| `int setenv(name, value, overwrite)`, `unsetenv(name)` | Sets and removes one (POSIX) |
| `void exit(int status)` | Ends the program: runs the `atexit` functions, flushes and closes the streams |
| `void _Exit(int status)` | Ends it immediately, with nothing run or flushed |
| `void abort(void)` | Ends it with SIGABRT, as a failed `assert` does |
| `int atexit(void (*f)(void))` | Registers a function to run at `exit` |
| `int system(const char *cmd)` | Runs a command through `/bin/sh`, which a ROSLIN root does not have |

## See also

- [C input and output](02-c-input-and-output.md)
- [C mathematics and time](04-c-mathematics-and-time.md)
