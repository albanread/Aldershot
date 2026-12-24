# Functions

A function is a named piece of a program that takes arguments and may return a value. This chapter describes how functions are defined and declared, how arguments are passed, functions with a varying number of arguments, `inline` and `static` functions, recursion, and pointers to functions, which are used for callbacks such as Declaritive's event handlers.

## Definitions and prototypes

```c
/* a definition: the function's type and its body */
static double area(double width, double height)
{
    return width * height;
}
```

A function is declared before it is called, either by its definition or by a *prototype*, which is the first line of the definition followed by a `;`:

```c
double area(double width, double height);
int read_line(char *buf, int size);
void quit(void);
```

The prototype lets the compiler check the number of arguments in each call and their types, which it converts as for an assignment. Prototypes of functions shared between files go in a header. `void` in the brackets states that the function takes no arguments. In C17, empty brackets `()` mean "arguments not stated", which turns the checking off, so write `(void)`. (In C23 and C++, `()` means no arguments.)

Parameter names in a prototype are optional, but they document it.

## Arguments are passed by value

A function receives a copy of each argument. Changing a parameter changes the copy only. To let a function change a caller's variable, pass its address:

```c
#include <stdio.h>

static void divide(int a, int b, int *quotient, int *remainder)
{
    *quotient = a / b;
    *remainder = a % b;
}

int main(void)
{
    int q, r;
    divide(17, 5, &q, &r);
    printf("17 = 5 x %d + %d\n", q, r);
    return 0;
}
```

A structure is copied whole when passed or returned. For a large structure, pass a pointer instead, declared `const` if the function only reads it.

An array is never copied. An array argument is converted to a pointer to its first element, so `void f(int a[10])`, `void f(int a[])` and `void f(int *a)` are the same, and the function does not know the length. Pass the length as well:

```c
#include <stddef.h>

static double mean(const double *values, size_t n)
{
    double sum = 0;
    for (size_t i = 0; i < n; i++) sum += values[i];
    return n ? sum / n : 0;
}
```

## Returning

`return` returns one value. A function can return several values in a structure, or through pointers passed to it, as `divide` above does. It must never return the address of one of its automatic variables, because the variable ends when the function does.

A common convention in C, and in ROSLIN's libraries, is to return 0 for success and an error code otherwise, with the results returned through pointers: `int wimp_get_window_state(int32_t handle, wimp_state *state)`.

## Variadic functions

A function such as `printf` takes a varying number of arguments, written `...` after the fixed ones. `stdarg.h` reads them:

```c
#include <stdarg.h>
#include <stdio.h>

/* Prints a message with "Tea: " before it, as printf formats it. */
static void say(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    fputs("Tea: ", stdout);
    vprintf(fmt, ap);
    va_end(ap);
}

int main(void)
{
    say("%d minutes for %s\n", 4, "black tea");
    return 0;
}
```

The function cannot tell how many arguments it was given, or their types, so a format, a count or a final null pointer must tell it. In the `...` part, `char`, `short` and `float` arguments arrive as `int` and `double`. `__attribute__((format(printf, 1, 2)))` on the prototype makes the compiler check calls as it checks `printf`'s.

## static and inline

A function declared `static` is visible only in its own file. Make every function `static` that other files do not call.

`inline` asks that calls be replaced by the function's body. The compiler makes its own decision when optimising, so the real use of `inline` is for a small function defined in a header, which several files include. In C, define such a function `static inline`:

```c
static inline int clamp(int v, int lo, int hi)
{
    return v < lo ? lo : v > hi ? hi : v;
}
```

## Recursion

A function may call itself. Each call has its own automatic variables, on the stack. The main thread's stack is limited, to 8 MB on most Linux systems (16 MB in a program linked with `lowmem.o`), and other threads' stacks are smaller, so a recursion thousands of calls deep with large local arrays can overflow it, which ends the program with SIGSEGV.

```c
static unsigned long factorial(unsigned n)
{
    return n <= 1 ? 1 : n * factorial(n - 1);
}
```

## Pointers to functions

A function's name, used as a value, is a pointer to the function. A pointer to a function may be stored, passed and called:

```c
#include <stdio.h>
#include <stdlib.h>

static int by_value(const void *a, const void *b)
{
    int x = *(const int *)a, y = *(const int *)b;
    return (x > y) - (x < y);
}

int main(void)
{
    int v[] = {5, 2, 9, 1, 7};
    qsort(v, sizeof v / sizeof v[0], sizeof v[0], by_value);
    for (size_t i = 0; i < sizeof v / sizeof v[0]; i++) printf("%d ", v[i]);
    printf("\n");
    return 0;
}
```

A *callback* is a function passed to a library to be called later, such as `qsort`'s comparison, a Declaritive event handler or a painting function for `wimp_redraw()`. A `void *` argument passed with it, such as Declaritive's `ctx`, lets the callback reach the program's data without a global variable:

```c
#include "declaritive.h"

struct timer { dk_window win; int left; };

static void on_tick(dk_event *ev, void *ctx)
{
    (void)ev;
    struct timer *t = ctx;
    if (t->left > 0) dk_setf(t->win, "left", "text", "%d left", --t->left);
}
```

A `typedef` makes such types readable: `typedef void dk_handler(dk_event *ev, void *ctx);` names the function type, and `dk_handler *` the pointer.

## Functions that do not return

`_Noreturn` (C11; `[[noreturn]]` in C23 and C++) marks a function that never returns, as `exit` and `abort` do, so that the compiler knows the code after its call is never reached.

## main

`main` is described in [Program text](01-program-text.md#the-programs-start). A program's functions registered with `atexit()` run when `main` returns or `exit` is called, in the reverse of the order in which they were registered.

## C++'s additions

C++ functions may be overloaded (several with one name, distinguished by their parameters' types), may have default arguments (`void open(int x, int y = 0)`), may take references (`void swap(int &a, int &b)`), may be templates, and may be lambdas, which are functions written where they are used. See [C++ for C programmers](10-cpp-for-c-programmers.md).

## See also

- [Declarations and storage](03-declarations-and-storage.md#linkage)
- [Pointers, arrays and memory](07-pointers-arrays-and-memory.md)
