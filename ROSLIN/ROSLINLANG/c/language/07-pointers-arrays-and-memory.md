# Pointers, arrays and memory

A pointer holds the address of an object in memory. C uses pointers to pass data that is to be changed, to step through arrays and strings, and to hold memory that a program allocates while it runs. This chapter describes pointers, arrays and the relation between them, strings, the heap, the lifetimes of objects, alignment, and the mistakes that the C language does not catch: undefined behaviour.

## Pointers

```c
#include <stdio.h>

int main(void)
{
    int n = 42;
    int *p = &n;                        /* p holds n's address */
    *p = 43;                            /* writes n through p */
    printf("n is %d, at %p\n", n, (void *)p);
    int *none = NULL;                   /* a null pointer: points at nothing */
    if (none == NULL) printf("none points nowhere\n");
    return 0;
}
```

`&x` is the address of `x`, and `*p` is the object `p` points at. A pointer has the type of what it points at, so an `int *` points at an `int`. `NULL` (from `stddef.h` or `stdio.h`; `nullptr` in C23 and C++) is a pointer that points at nothing. Reading or writing through a null pointer ends the program with SIGSEGV.

On ROSLIN a pointer is 8 bytes. A pointer is printed with `%p`, and converted to an integer with `uintptr_t` (`stdint.h`).

### Pointers to structures

`p->m` is the member `m` of the structure `p` points at, the same as `(*p).m`:

```c
struct point { int x, y; };

static void move(struct point *p, int dx, int dy)
{
    p->x += dx;
    p->y += dy;
}
```

### void pointers

A `void *` points at anything, and converts to and from any other object pointer without a cast in C. `malloc` returns one, and `qsort` and Declaritive's `ctx` take them. It cannot be followed until it is converted back to a typed pointer.

## Arrays

```c
int squares[5] = {0, 1, 4, 9, 16};
double grid[3][4];                      /* 3 rows of 4 */
```

An array is a sequence of elements of one type, adjacent in memory and numbered from 0: `squares[0]` to `squares[4]`. Its size is fixed when it is declared, and the program must keep indexes inside it, because C does not check them, and `squares[5]` reads or writes whatever lies beyond the array. clang's sanitizer (see [undefined behaviour](#undefined-behaviour)) catches some such mistakes while testing.

A two-dimensional array is an array of arrays, stored row after row: `grid[i][j]`.

### Arrays and pointers

In almost every expression, an array's name is converted to a pointer to its first element, so `squares` is `&squares[0]`. An array is therefore passed to a function as a pointer, and `a[i]` is defined as `*(a + i)`. The exceptions are `sizeof a`, which is the whole array's size, and `&a`, which is a pointer to the whole array.

## Pointer arithmetic

Adding an integer to a pointer moves it by that many *elements*, not bytes: if `p` points at `squares[1]`, `p + 2` points at `squares[3]`. Subtracting two pointers into one array gives the number of elements between them, a `ptrdiff_t`. A pointer may point one past an array's last element, to mark its end, but must not be followed there:

```c
#include <stddef.h>

static int sum(const int *begin, const int *end)
{
    int total = 0;
    for (const int *p = begin; p != end; p++) total += *p;
    return total;
}

int total_of_squares(void)
{
    int squares[5] = {0, 1, 4, 9, 16};
    return sum(squares, squares + 5);
}
```

Arithmetic that leaves the array (other than to one past its end) is undefined, as is using `<` to compare pointers into different objects.

## Strings

A string in C is an array of `char` ended by the null character, `'\0'`. Every string function relies on this ending to find the end, so a string's array must have room for it: `"Tea"` takes four bytes.

```c
#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[16] = "black";            /* 16 bytes; "black" and its ending fill 6 */
    size_t n = strlen(name);            /* 5: the ending is not counted */
    snprintf(name + n, sizeof name - n, " tea");   /* appends safely */
    printf("%s (%zu characters)\n", name, strlen(name));
    return 0;
}
```

The string functions are in `string.h` (see [C strings, memory and utilities](../library/03-c-strings-memory-and-utilities.md)). Writing past the end of a string's array is the commonest serious mistake in C. Use `snprintf` with the array's size rather than `strcpy` and `strcat`, which do not know it. A string literal must not be changed, so point at one with `const char *`.

ROSLIN's text is UTF-8, in which a character outside ASCII takes two to four bytes, so `strlen` counts bytes, not characters.

## The heap

Memory that must outlive the function that allocates it, or whose size is known only as the program runs, comes from the *heap*:

| Call (`stdlib.h`) | Does |
|---|---|
| `void *malloc(size_t size)` | Allocates `size` bytes, not cleared; returns `NULL` if there is no room |
| `void *calloc(size_t n, size_t size)` | Allocates `n` elements of `size` bytes, cleared to zero |
| `void *realloc(void *p, size_t size)` | Changes a block's size, moving it if need be; returns the new address, or `NULL` with the old block unchanged |
| `void free(void *p)` | Releases a block; `free(NULL)` does nothing |
| `void *aligned_alloc(size_t align, size_t size)` | Allocates a block at an address that is a multiple of `align` |

```c
#include <stdio.h>
#include <stdlib.h>

/* A list of numbers that grows as it is added to */
struct list { int *items; size_t count, room; };

static int list_add(struct list *l, int value)
{
    if (l->count == l->room) {
        size_t room = l->room ? l->room * 2 : 8;
        int *items = realloc(l->items, room * sizeof *items);
        if (!items) return -1;          /* l is unchanged */
        l->items = items, l->room = room;
    }
    l->items[l->count++] = value;
    return 0;
}

int main(void)
{
    struct list l = {0};
    for (int i = 0; i < 100; i++)
        if (list_add(&l, i * i) != 0) return 1;
    printf("%zu items, the last %d\n", l.count, l.items[l.count - 1]);
    free(l.items);
    return 0;
}
```

Every block from `malloc` must be passed to `free` once, and never used afterwards. Forgetting to free it is a *leak*. This is harmless in a short program, which releases everything when it ends, but a long-running desktop program that leaks grows until it is stopped. Freeing a block twice, or using it after freeing it, corrupts the heap, and the program then fails later, somewhere else.

C++ manages heap memory with objects whose destructors free it, so that a program rarely calls `new` or `delete` itself. See [C++ classes](11-cpp-classes.md#destructors-and-raii) and [C++ utilities](../library/10-cpp-utilities.md#smart-pointers).

### Memory and RISC OS blocks

On ROSLIN, a RISC OS block that holds an address must lie below 4 GB, and memory from `malloc` does not, so keep such blocks in static storage. See [Calling SWIs](../riscos/02-calling-swis.md#32-bit-words-in-blocks). A program linked with `lowmem.o`, as RISC_OSLib's are, is the exception, because its `malloc` returns memory below 2 GB.

## Lifetimes

| An object | Lives |
|---|---|
| A variable at file scope, or `static` | The whole program |
| A function's variable | Until its block ends |
| A block from `malloc` | Until `free` |
| A string literal | The whole program |
| A compound literal in a function | Until its block ends |

A pointer to an object that has ended is *dangling*, and following it is undefined. The usual causes are returning a local variable's address, keeping a pointer into a block after `free` or `realloc`, and keeping a pointer to a string that a library owns and replaces, such as the result of `dk_get()`.

## Alignment

Each type is kept at an address that is a multiple of its *alignment*: 4 for `int`, 8 for `double` and pointers, 16 for `long double`. The compiler places variables accordingly, and pads structures (see [Structures](08-structures-unions-and-enumerations.md#layout-and-padding)). Reading an `int` from an address that is not a multiple of 4, by casting a byte pointer, is undefined, so copy the bytes into a variable with `memcpy` instead. `_Alignof(T)` gives a type's alignment, and `_Alignas(n)` asks for more.

## Undefined behaviour

C defines what a correct program does, and leaves undefined what an incorrect one does. Such a program may crash, give wrong answers, or appear to work until the optimiser or another machine changes it. The common causes are:

- reading or writing outside an array;
- following a null, dangling or uninitialised pointer;
- reading an uninitialised variable;
- signed integer overflow, and shifts by too much;
- changing a variable twice in one expression;
- reading an object as another type through a cast pointer (use `memcpy`, or a union);
- a function that returns a value reaching its end without a `return`.

clang finds many of these while the program runs, when it is built with the *undefined behaviour sanitizer* in its trapping form:

```
clang -g -O1 -fsanitize=undefined -fsanitize-trap=undefined prog.c -o prog
```

Each check that fails stops the program immediately, with SIGILL (or SIGTRAP), at the line concerned. Run the program under `!Code`'s debugger (F5) to see that line. Without `-fsanitize-trap`, each is reported with its file and line, and the program continues. `-fsanitize=address` finds uses of memory outside a block or after `free`. See [the sanitizers](../guide/06-debugging.md#the-sanitizers).

`-fsanitize=bounds` alone, with `-fsanitize-trap=bounds`, checks array indexes where the compiler knows the array's size, cheaply enough to leave in a finished program.

## See also

- [Structures, unions and enumerations](08-structures-unions-and-enumerations.md)
- [C strings, memory and utilities](../library/03-c-strings-memory-and-utilities.md)
- [Debugging](../guide/06-debugging.md)
