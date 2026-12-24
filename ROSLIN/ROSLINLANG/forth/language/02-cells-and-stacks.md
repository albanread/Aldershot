# Cells and stacks

Forth words pass their arguments and results on stacks, not in named parameters. This chapter describes the cell, the kinds of value a cell can hold, the stacks Forth keeps, and the notation this manual uses to show what a word takes and leaves.

## The cell

A cell is the unit of the stacks and of memory. A cell is 64 bits, or 8 bytes. A cell holds whatever a program stores in it, and Forth does not record or check what kind of value it is. The same 64 bits can be read as:

| Kind | Meaning | Range |
|---|---|---|
| A signed number, `n` | A two's-complement integer | -9223372036854775808 to 9223372036854775807 |
| An unsigned number, `u` | A natural number | 0 to 18446744073709551615 |
| A flag | 0 for false, -1 for true | Any non-zero value counts as true when tested |
| An address, `addr` | A byte address in the process's memory | The Forth's own are all below 2 GB |
| A character, `c` | A character code in the low 8 bits | 0 to 255 |
| An execution token, `xt` | The address of a word's code | Below 2 GB |

Whether a cell is signed or unsigned depends on the word that uses it. For example, `<` compares signed numbers, `u<` compares unsigned ones, and `.` prints a signed number.

A **double number** takes two cells, with the low 64 bits in the cell below and the high 64 bits in the cell on top. It is written `d`, or `ud` when unsigned. In source text a point at the end of a number makes a double, as in `1.`.

A **floating-point number** is an IEEE 754 double of 64 bits. It is kept on the float stack, not the data stack, and takes one cell in memory. It is written `r`.

Arithmetic wraps around at 64 bits without an error, except that dividing by zero throws -10, and a quotient that does not fit in a cell throws -11.

```forth
max-n 1+ .   \ prints -9223372036854775808
```

## Stack notation

Each word's entry shows its stack effect in a comment of this form:

```text
word ( before -- after )
```

The items before `--` are those the word takes, with the top of the stack on the right. The items after it are those it leaves. For example, `-` is `( n1 n2 -- n3 )`, which means that it takes `n1` and, above it, `n2`, and leaves `n3`, which is `n1 - n2`.

| Notation | Meaning |
|---|---|
| `x`, `x1` | Any cell |
| `n`, `u` | A signed or an unsigned number |
| `d`, `ud` | A signed or an unsigned double number |
| `flag` | A flag |
| `c` | A character |
| `addr`, `a-addr` | An address; an address that is a multiple of 8 |
| `c-addr u` | A string given by its address and length |
| `z-addr` | A zero-terminated string |
| `xt`, `nt` | An execution token; a name token |
| `fid`, `ior` | A file identifier; an input/output result |
| `i*x`, `j*x` | Any number of cells |
| `a \| b` | Either `a` or `b` |
| `( R: ... )` | The effect on the return stack |
| `( F: ... )` | The effect on the float stack |
| `"name"` | A word that the word reads from the source after it |

Writing the same kind of comment after the name of your own definitions is good practice. The [Forth shell](../guide/03-the-forth-shell.md) reads it and shows it as the word's help.

## The data stack

The data stack holds the arguments and results of words. Numbers typed at the prompt are pushed on it, and most words take their operands from it.

```forth
2 3 4   \ the stack is 2 3 4, with 4 on top
*       \ the stack is 2 12
+ .     \ prints 14
```

The interpreter checks the data stack and the float stack after each word that it runs. When a word has taken more items than there were, the line or file ends with `stack underflow`, throw code -4, or `floating-point stack underflow`, -45. The check is not made inside a definition. There, a word that takes too many items receives a meaningless value and continues, and the error is reported when the word that the interpreter ran returns. Use `.s` or the Forth shell's status line to watch the stack while you work.

```text
1 +
 ? stack underflow
```

The data stack has room for 49,152 cells. A program that pushes more ends with a fault, as [Where things are kept](#where-things-are-kept) describes.

After an error, the interpreter empties the stacks, as [Errors and exceptions](07-exceptions-and-errors.md#what-happens-after-an-error) describes.

## The return stack

The return stack holds the return address of each word that is running. A `do` loop keeps its index and limit there, and `catch` keeps its frame there.

A definition can keep its own temporary values on the return stack, with `>r`, `r@` and `r>`. It must follow these rules:

- it must remove everything it pushes before it ends;
- inside a `do` loop it must remove what it pushed inside the loop before the loop's `loop`, `+loop` or `leave`, because `i` and `j` read the loop's values from the return stack;
- what it pushes outside a loop cannot be reached with `r@` inside the loop.

```forth
: sum-of-squares ( a b -- a*a+b*b ) dup * >r dup * r> + ;
3 4 sum-of-squares .   \ prints 25
```

A definition that leaves something on the return stack returns to a wrong address, and the run ends with a fault.

These words also work at the prompt, where their values are kept separate from the interpreter's own. See [Stack words](../library/01-stack-words.md#the-return-stack).

## The float stack

Floating-point numbers have their own stack. Float literals are pushed on it, and words such as `f+` and `f.` take their operands from it. A comparison of floats leaves its flag on the data stack. The float stack has room for 16,384 numbers. See [Floating point](../library/07-floating-point.md).

## The locals stack

Local variables, declared with `{: ... :}`, are kept in frames on a separate stack, the locals stack, which has room for 57,344 cells. See [Local variables](06-locals.md).

## Where things are kept

Each Forth session has one block of memory, of 32 MB, for its code, its data and its stacks:

| Part | Size | Holds |
|---|---|---|
| The kernel | 1 MB | The few words written in machine code |
| The code | 7 MB | Compiled definitions, Forth's own and the program's |
| The data stack | 512 KB | The data stack |
| The return stack | 512 KB | Return addresses, loop values, `catch` frames |
| The user area | 512 KB | The base, the place in the input, `pad`, the float stack |
| The locals stack | 512 KB | Frames of local variables |
| Data space | 22 MB | Variables, `create`d data, objects, string literals |

Memory that is not used costs nothing. `allocate`, and the managed strings and vectors, use a separate heap of 256 MB. [Limits](../appendix/02-limits.md) lists every limit.

The whole block and the heap are below 2 GB. Every address and execution token that the Forth returns therefore fits in 32 bits, and can be stored in a 32-bit field of a RISC OS block or passed to a SWI. See [SWI calls](../riscos/01-swi-calls.md).

The last 64 KB of each stack's part, and of the float stack's, is a guard that no program can touch. A program that pushes endlessly, or calls itself endlessly, reaches the guard and stops with a [fault](07-exceptions-and-errors.md#faults), `Forth: Forth code stopped with signal 11`. The Forth empties the stacks and continues, with its words and data intact.
