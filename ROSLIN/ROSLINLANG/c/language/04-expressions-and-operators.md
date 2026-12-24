# Expressions and operators

An expression computes a value, and may change something as it does so, as in `x = a + b * 2`. This chapter lists every operator of C, with C++'s additions, in order of precedence, and describes the rules that decide what an expression means: precedence, associativity, the order of evaluation, and the conversions of the operands.

## The operators

Operators higher in the table bind more tightly, so `a + b * c` is `a + (b * c)`. Operators in the same row are grouped left to right, except where the last column says right to left. For example, `a - b - c` is `(a - b) - c`, but `a = b = c` is `a = (b = c)`.

| Level | Operators | Meaning | Grouping |
|---|---|---|---|
| 1 | `::` | C++: a name in a namespace or class | Left |
| 2 | `x++` `x--` | Increase, decrease, after taking the value | Left |
| | `f(args)` | A call | |
| | `a[i]` | An element | |
| | `s.m` `p->m` | A member; a member through a pointer | |
| | `(type){...}` | A compound literal (C) | |
| 3 | `++x` `--x` | Increase, decrease, before taking the value | Right |
| | `+x` `-x` | Plus, minus | |
| | `!x` | Not: 1 if `x` is zero, else 0 | |
| | `~x` | The bits inverted | |
| | `*p` `&x` | What `p` points at; `x`'s address | |
| | `(type)x` | A cast | |
| | `sizeof` `_Alignof` | Size, alignment, in bytes | |
| | `new` `delete` | C++: create and destroy on the heap | |
| 4 | `.*` `->*` | C++: a member by a pointer to member | Left |
| 5 | `*` `/` `%` | Multiply, divide, remainder | Left |
| 6 | `+` `-` | Add, subtract | Left |
| 7 | `<<` `>>` | Shift left, right | Left |
| 8 | `<=>` | C++20: three-way comparison | Left |
| 9 | `<` `<=` `>` `>=` | Compare | Left |
| 10 | `==` `!=` | Equal, not equal | Left |
| 11 | `&` | Bitwise and | Left |
| 12 | `^` | Bitwise exclusive or | Left |
| 13 | `\|` | Bitwise or | Left |
| 14 | `&&` | Logical and | Left |
| 15 | `\|\|` | Logical or | Left |
| 16 | `c ? a : b` | `a` if `c` is non-zero, else `b` | Right |
| | `=` | Assign | |
| | `+=` `-=` `*=` `/=` `%=` `<<=` `>>=` `&=` `^=` `\|=` | Operate and assign: `x += 2` is `x = x + 2`, with `x` evaluated once | |
| | `throw` | C++: throw an exception | |
| 17 | `,` | Evaluate the left, then the right, which is the value | Left |

The table contains three traps:

- `&`, `^` and `|` are below `==`, so `if (flags & MASK == 0)` is `flags & (MASK == 0)`. Write `if ((flags & MASK) == 0)`.
- `<<` and `>>` are below `+`, so `1 << n + 1` is `1 << (n + 1)`.
- `*p++` is `*(p++)`, so the pointer is increased, not what it points at. `(*p)++` increases what it points at.

When in doubt, use brackets, which cost nothing.

## Arithmetic

`+`, `-`, `*` and `/` work on integers and floating values, after the usual conversions (see [Types](02-types.md#integers)). `/` on two integers truncates towards zero, and `%` is the remainder, for integers only. Pointer arithmetic is in [Pointers, arrays and memory](07-pointers-arrays-and-memory.md#pointer-arithmetic).

## Comparison and logic

The comparisons produce the `int` 1 or 0 in C (`bool` in C++). `&&` and `||` evaluate their right operand only if they must, so in `p && p->next`, `p->next` is not read when `p` is null. `!` turns zero into 1 and anything else into 0, so `!!x` is 1 for any non-zero `x`.

Comparing two pointers with `<` is defined only within one array, but `==` works for any two.

## Bits

| Operator | Example | Result |
|---|---|---|
| `&` | `0xF0 & 0x3C` | `0x30` |
| `\|` | `0xF0 \| 0x0F` | `0xFF` |
| `^` | `0xFF ^ 0x0F` | `0xF0` |
| `~` | `~0x0Fu` | `0xFFFFFFF0` |
| `<<` | `1u << 4` | `0x10` |
| `>>` | `0x80u >> 3` | `0x10` |

A flag is set with `flags |= BIT`, cleared with `flags &= ~BIT`, flipped with `flags ^= BIT` and tested with `if (flags & BIT)`. RISC OS's window and icon flags are bits of this kind. For example, `(1u << 26)` is a window's title bar.

`>>` of a negative signed value fills from the left with copies of the sign bit on ROSLIN, but work on unsigned values to be sure. `stdbit.h` (C23) and `<bit>` (C++20) count and find bits: `std::popcount`, `std::countl_zero`, `std::rotl`.

## Assignment

`x = e` stores `e`'s value, converted to `x`'s type, in `x`, and its value is the value stored. Therefore `a = b = 0` sets both, and `while ((c = getchar()) != EOF)` reads and tests in one step. `if (x = 0)` is an assignment, not a comparison, so clang warns about it, and extra brackets, `if ((x = f()))`, show that it is intended.

`x++` yields `x`'s old value and then increases it, whereas `++x` increases it and yields the new value. Used alone, as in `i++;`, they are the same.

## The conditional operator

`c ? a : b` is `a` when `c` is non-zero, else `b`, and only the one chosen is evaluated:

```c
#include <stdio.h>

void say_count(int n)
{
    printf("%d note%s\n", n, n == 1 ? "" : "s");
}
```

## The comma operator

`a, b` evaluates `a`, discards its value, then evaluates `b`. It is used in `for` loops, `for (i = 0, j = n; i < j; i++, j--)`, and to put several short statements on one line, as ROSLIN's samples do: `gcol(1), rect(100, 100, 500, 400);`. The commas between a function's arguments are not this operator.

## sizeof

`sizeof(type)` and `sizeof expr` are a size in bytes, a `size_t`, worked out by the compiler. The number of elements of an array is `sizeof a / sizeof a[0]`, but only where `a` is the array itself, because a function's array parameter is a pointer, whose size is 8.

## The order of evaluation

The precedence of operators determines how an expression is grouped, not the order in which its parts are evaluated. In `f() + g()`, either may be called first, and in `printf("%d %d", i++, i)`, the order of the arguments is not fixed. Changing a variable twice, or changing it and reading it elsewhere, in one expression with no point of order between, is undefined:

```c
void wrong(int i, int *a)
{
    i = i++ + 1;        /* undefined */
    a[i] = i++;         /* undefined */
}
```

The points of order are the end of each full expression (a statement's, or a condition's), `&&`, `||`, `?` and the comma operator, each of which finishes its left operand first, and a function call, whose arguments are all finished before the function starts. C++17 also fixes the order of `<<` and `>>`, assignments and a member call's object, but not of a function's arguments.

## Constant expressions

An expression made only of constants, such as `8 * CELL` or `sizeof(struct point)`, is evaluated by the compiler, and may be used where a constant is needed: an array's size, a `case` label, a static variable's initialiser, a bit-field's width. `_Static_assert(sizeof(struct window_def) == 88, "the window block's size");` checks one at compile time.

## C++'s additions

| Operator | Meaning |
|---|---|
| `a <=> b` | Three-way comparison: less than, equal to or greater than 0 as `a` is less, equal or greater. A class that defines it (or `= default`s it) gets every comparison |
| `new T(args)`, `delete p` | Creates an object on the heap, and destroys it. `new T[n]` and `delete[] p` for arrays. Prefer `std::make_unique` |
| `static_cast`, `dynamic_cast`, `const_cast`, `reinterpret_cast` | The casts, each for one purpose: see [C++ for C programmers](10-cpp-for-c-programmers.md#casts) |
| `typeid(x)` | The type of `x`, as a `std::type_info` |
| `noexcept(expr)` | Whether `expr` can throw |
| `co_await`, `co_yield` | In a coroutine |
| `a.*pm`, `p->*pm` | The member that the pointer to member `pm` names |

C++ also lets a class define its own meanings for the operators, as `std::string` does for `+` and `==`. See [C++ classes](11-cpp-classes.md#operators).

## See also

- [Types](02-types.md)
- [Statements](05-statements.md)
