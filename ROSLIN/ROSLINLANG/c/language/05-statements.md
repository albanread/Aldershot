# Statements

A function's body is a list of statements, carried out in order. This chapter describes each kind: expressions as statements, blocks, the choices `if` and `switch`, the loops `while`, `do` and `for`, and the jumps `break`, `continue`, `goto` and `return`, with C++'s range `for` and its additions to `if` and `switch`.

## Expression statements

An expression followed by `;` is a statement. It is evaluated, and its value is discarded. Assignments and calls are the usual kinds:

```c
#include <stdio.h>

void example(int *count)
{
    *count = 0;
    printf("starting\n");
    (*count)++;
    ;                                   /* an empty statement */
}
```

## Blocks

`{ ... }` makes one statement from many, with its own scope, so variables declared in it live until its end. A declaration may come anywhere in a block, and is best placed where the variable is first needed.

## if

```c
#include <stdio.h>

void grade(int score)
{
    if (score >= 70)
        printf("distinction\n");
    else if (score >= 40)
        printf("pass\n");
    else
        printf("fail\n");
}
```

The condition is any scalar, and non-zero is true. An `else` belongs to the nearest `if` without one, and braces make this plain.

In C++17, an `if` may declare its own variable: `if (auto it = m.find(k); it != m.end()) use(it->second);`. `if constexpr (...)` chooses at compile time, in a template. C++23's `if consteval` asks whether the function is being evaluated by the compiler.

## switch

`switch` chooses among constant values of an integer expression:

```c
#include <stdio.h>

void reason(int code)
{
    switch (code) {
    case 0:
        printf("null\n");
        break;
    case 1:
    case 2:
        printf("redraw or open\n");
        break;
    case 17:
    case 18:
        printf("a message\n");
        break;
    default:
        printf("something else\n");
        break;
    }
}
```

Control passes to the `case` whose value matches, or to `default`, and continues through the following cases until a `break`. This allows two cases to share their code, but forgetting a `break` is a common mistake, which `-Wimplicit-fallthrough` reports. A deliberate fall-through is marked with `[[fallthrough]];` (C23 and C++17) or `__attribute__((fallthrough));`.

A variable declared after a `case` label needs braces round its case. The compiler warns about a `switch` on an enumeration with no `default` when a value is missing (`-Wswitch`), which helps to keep it complete.

## while and do

```c
#include <stdio.h>

void count_down(int n)
{
    while (n > 0) {
        printf("%d\n", n);
        n--;
    }

    int c;
    do {
        c = getchar();
    } while (c != EOF && c != '\n');
}
```

`while` tests before each pass, so its body may not run at all, whereas `do ... while` tests afterwards, so its body runs at least once.

## for

```c
#include <stdio.h>

void table(void)
{
    for (int i = 1; i <= 10; i++)
        printf("%2d squared is %3d\n", i, i * i);

    for (;;) {                          /* for ever, until a break or return */
        int c = getchar();
        if (c == EOF || c == 'q') break;
    }
}
```

`for (init; test; step) body` performs `init` once and then, while `test` is true, performs `body` followed by `step`. A variable declared in `init` belongs to the loop. Any of the three may be omitted, and a missing test is true.

### C++'s range for

```cpp
#include <cstdio>
#include <map>
#include <string>
#include <vector>

void show(const std::vector<int> &v, const std::map<std::string, int> &ages)
{
    for (int x : v)
        std::printf("%d\n", x);
    for (const auto &[name, age] : ages)        // C++17: the pair's two parts, by name
        std::printf("%s is %d\n", name.c_str(), age);
}
```

`for (decl : range)` runs once for each element of an array or a container (anything with `begin()` and `end()`). Take elements by `const auto &` to read them without copying, and by `auto &` to change them.

## break and continue

`break` leaves the innermost loop or `switch` immediately. `continue` moves on to the innermost loop's next pass, which in a `for` begins with its step. To leave two loops together, put them in a function and `return`, or use `goto`.

## goto

`goto label;` jumps to `label:` in the same function. Its proper use in C is to clean up in one place when something fails part way:

```c
#include <stdio.h>
#include <stdlib.h>

int copy_file(const char *from, const char *to)
{
    int result = -1;
    char *buf = NULL;
    FILE *in = fopen(from, "rb"), *out = NULL;
    if (!in) goto done;
    out = fopen(to, "wb");
    if (!out) goto done;
    buf = malloc(65536);
    if (!buf) goto done;
    size_t n;
    while ((n = fread(buf, 1, 65536, in)) > 0)
        if (fwrite(buf, 1, n, out) != n) goto done;
    result = ferror(in) ? -1 : 0;
done:
    free(buf);
    if (out && fclose(out) != 0) result = -1;
    if (in) fclose(in);
    return result;
}
```

A jump into the scope of a variable-length array, or in C++ past a variable's initialisation, is not allowed. C++ cleans up with destructors instead (see [C++ classes](11-cpp-classes.md#destructors-and-raii)).

## return

`return expr;` ends the function and returns `expr`, converted to the function's return type, to its caller. A `void` function ends with `return;` or by reaching its end. A function that returns a value and reaches its end without a `return` returns no defined value to its caller, except `main`, which returns 0.

## Labels and attributes

`[[nodiscard]]` on a function (C23 and C++17) warns when its result is ignored, `[[maybe_unused]]` silences the warning about an unused name, `[[noreturn]]` states that a function never returns, and `[[deprecated]]` warns at each use. clang also understands GNU's `__attribute__((...))` forms of these.

## See also

- [Expressions and operators](04-expressions-and-operators.md)
- [Functions](06-functions.md)
