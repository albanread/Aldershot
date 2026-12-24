# Declarations and storage

A declaration introduces a name and states what it is: a variable of a type, a function, or a type defined by the program. This chapter describes how declarations are written and read, where a name can be seen (its scope), how names are shared between source files (linkage), how long a variable lives (its storage duration), the qualifiers `const`, `volatile` and `restrict`, `typedef`, and how variables are given their initial values.

## Declarations and definitions

```c
int count;                              /* a variable */
double area(double w, double h);        /* a function's declaration: its prototype */
struct point { int x, y; };             /* a type */
```

A *definition* is the declaration that creates the thing itself: a variable's storage, or a function's body. A name may be declared many times but defined only once in the whole program. A function's prototype, without its body, is only a declaration, and `extern int count;` declares a variable that is defined elsewhere.

## Reading a declaration

A declaration is a type followed by *declarators*, each of which is the name together with what is done to it: `*` before it for a pointer, `[n]` after it for an array, `(...)` after it for a function. Read from the name outwards, taking what is on the right before what is on the left, and brackets first:

| Declaration | Reads as |
|---|---|
| `int *p;` | `p` is a pointer to `int` |
| `int a[10];` | `a` is an array of 10 `int` |
| `int *a[10];` | `a` is an array of 10 pointers to `int` |
| `int (*p)[10];` | `p` is a pointer to an array of 10 `int` |
| `int f(void);` | `f` is a function returning `int` |
| `int *f(void);` | `f` is a function returning a pointer to `int` |
| `int (*f)(void);` | `f` is a pointer to a function returning `int` |
| `const char *s;` | `s` is a pointer to `const char`: the characters may not be changed through it |
| `char *const s;` | `s` is a constant pointer to `char`: `s` may not be changed |
| `void (*handlers[4])(int);` | `handlers` is an array of 4 pointers to functions taking an `int` and returning nothing |

One declaration may declare several names, each with its own declarator: in `int *p, q;`, `p` is a pointer and `q` an `int`. Declaring one name on each line avoids this mistake.

## Scope

A name can be used from its declaration to the end of its *scope*:

| Declared | Scope |
|---|---|
| Outside every function | File scope: to the end of the translation unit |
| Inside a block `{ }` | Block scope: to the end of the block |
| In a `for`'s first clause | The loop |
| As a function's parameter | The function's body |
| A label (for `goto`) | The whole function |

A name in an inner scope hides the same name in an outer one. Structure, union and enumeration tags (`struct point`) have their own name space, separate from ordinary names, and members belong to their structure's name space.

## Linkage

*Linkage* determines whether a name at file scope means the same thing in other translation units:

| Declared at file scope | Linkage | Seen from |
|---|---|---|
| A function, or a variable, with no keyword or with `extern` | External | Every translation unit that declares it |
| With `static` | Internal | This translation unit only |

A program of several files shares a function or variable by declaring it in a header, which every file that uses it includes, and defining it in one source file:

```c
/* counter.h: what counter.c gives the rest of the program */
#ifndef COUNTER_H
#define COUNTER_H

extern int counter_total;               /* a variable defined in counter.c */
void counter_add(int n);                /* a function defined in counter.c */

#endif
```

```c
/* counter.c */
#include "counter.h"

int counter_total;                      /* the definition */
static int calls;                       /* this file's own */

void counter_add(int n)
{
    counter_total += n;
    calls++;
}
```

Make everything `static` that other files do not need, because the linker then cannot confuse it with another file's name, and the compiler can optimise it better. Two definitions of the same external name are an error at link time (`duplicate symbol`), and so is a name that is declared and used but never defined (`undefined reference`).

A C++ program that calls functions written in C, or a header that both languages include, declares them with C's linkage, so that their names are not mangled with their types as C++'s are:

```c
#ifdef __cplusplus
extern "C" {
#endif

void counter_add(int n);

#ifdef __cplusplus
}
#endif
```

Every header in ROSLIN's SDK does this, so C++ programs can use them unchanged.

## Storage duration

| Duration | Which variables | Lives |
|---|---|---|
| Automatic | Declared in a block, without `static` | From the block's start to its end. Not set to anything unless initialised |
| Static | Declared at file scope, or with `static` in a block | The whole program. Set to zero unless initialised |
| Thread | Declared `_Thread_local` (`thread_local`) | One copy for each thread, for as long as the thread runs |
| Allocated | Made by `malloc` and freed by `free` | Until freed |

A `static` variable in a function keeps its value between calls:

```c
int next_id(void)
{
    static int id;                      /* 0 at the start, kept between calls */
    return ++id;
}
```

An automatic variable that has not been given a value contains whatever was in its memory before. Reading it is a mistake that `-Wall` often catches (`-Wuninitialized`).

Static storage matters on ROSLIN for one more reason: a RISC OS block that holds an address must be in static storage, which lies below 4 GB, not on the stack. See [Calling SWIs](../riscos/02-calling-swis.md#32-bit-words-in-blocks).

## Qualifiers

| Qualifier | Means |
|---|---|
| `const` | The object is not changed through this name. A `const` variable must be initialised |
| `volatile` | Every read and write is done as written, for memory that something else may change: a poll word, a shared canvas, a signal handler's flag |
| `restrict` | For a pointer: no other pointer reaches what this one does, while it is in use, so the compiler may optimise |
| `_Atomic` | Read and written as a whole, safely between threads |

`const` applies to what is on its left, or to what is on its right if nothing is on its left, so `const char *` and `char const *` are the same: a pointer to constant characters. Pass pointers to what a function only reads as `const`, because this tells the caller and the compiler checks it.

```c
#include <stddef.h>

size_t count_spaces(const char *s)
{
    size_t n = 0;
    for (; *s; s++)
        if (*s == ' ') n++;
    return n;
}
```

## typedef

`typedef` gives a type another name. It is written as a declaration, with the new name where a variable's would be:

```c
#include <stdint.h>

typedef uint32_t colour;                        /* &BBGGRR00 */
typedef struct point { int x, y; } point;       /* point may now be used without struct */
typedef void handler(int reason);               /* a function type */
typedef handler *handler_ptr;                   /* a pointer to such a function */
```

## Initialisers

A variable may be given an initial value where it is declared:

```c
#include <stdint.h>

struct rect { int x0, y0, x1, y1; };

int width = 640;
double ratio = 16.0 / 9.0;
int primes[] = {2, 3, 5, 7, 11};                /* the size, 5, from the list */
char name[16] = "Tea";                          /* the rest of the array is zero */
struct rect box = {0, 0, 100, 50};
struct rect frame = {.x1 = 640, .y1 = 480};     /* designated: the rest are zero */
int lookup[256] = {['a'] = 1, ['e'] = 1};       /* designated elements */
uint8_t zeroes[64] = {0};                       /* all zero */
```

A static variable's initialiser must be a constant the compiler can work out. An automatic variable's initialiser may be any expression. Members and elements not named in an initialiser are zero.

A *compound literal* creates an unnamed object in an expression: `(struct rect){0, 0, 10, 10}`, or `(int[]){1, 2, 3}`.

## Constants

C has three ways to name a constant:

```c
#define MAX_NOTES 200                   /* a macro: text, replaced by the preprocessor */
enum { CELL = 96, SIZE = 8 * CELL };    /* an enumeration constant: an int */
static const double pi = 3.14159265358979323846;   /* a constant variable */
```

An enumeration constant is an `int` that the compiler knows, so it can size an array and label a `case`. A `const` variable in C is not a constant expression, and cannot size an array at file scope, although in C++, and with C23's `constexpr`, it can. `math.h` defines `M_PI` with `_DEFAULT_SOURCE` or `-std=gnu17`.

## Variable-length arrays

C99 allows the size of an automatic array to be decided as the program runs, as in `double row[n];`. Its storage is on the stack, so a large or untrusted `n` can overflow it. C11 made such arrays optional and C++ does not have them, so prefer `malloc` for any size that is not small and known.

## See also

- [Types](02-types.md)
- [Functions](06-functions.md)
- [Pointers, arrays and memory](07-pointers-arrays-and-memory.md)
