# Limits

## Not there

- Libraries and modules are read, but their names are not kept separate: see [Libraries and modules](../language/10-libraries-and-modules.md).
- Threads. `make(<thread>)`, locks and the like are accepted, but everything runs in one thread. A function given to a thread is not run.
- The network library, and URLs as locators.
- Integers of more than 63 bits, and fractions. A sum of integers that is too large wraps round, and nothing reports it: see [Numbers](../library/02-numbers.md#integers).
- Random numbers. [Numbers](../library/02-numbers.md#numbers-and-strings) contains a function that you can copy.
- `%`-directives for the digits of a float.
- Letters outside of ASCII as single elements of a string. Strings are UTF-8, and counted in bytes: see [Strings](../library/03-characters-and-strings.md#strings).
- `make` and `apply` together: `apply(make, ...)` is rejected. Call `make` in a method.
- `table-protocol`, with which other Dylans let a table compare its keys in its own way.
- `with-restart`, `restart-query` and the interactive side of restarts.
- Calls that use no stack when they are the last thing a function does.

## Numbers

| What | How much |
|---|---|
| integers | from -4611686018427387904 to 4611686018427387903 |
| floats | 64 bits: about 16 digits, to 1.8e308 |
| keywords in one call of `make` | 8 |
| memory a program can keep | a little less than half of the machine's, and at most about 8 GB |
| C functions made of Dylan ones at a time | 32 with an integer result, 32 with a float |
| arguments of a C function that takes floats | 8 integers and 8 floats |

## To be careful with

- A string, list or vector that is written in the program is one object. Change a copy of it: see [A literal is one object](../library/03-characters-and-strings.md#a-literal-is-one-object).
- Two expressions with nothing between them, such as `2 3`, are treated as two, and the first is discarded. A missing `;` or operator is therefore not always detected.
- `a[i, j]` uses the first number only. Use `aref(a, i, j)`.
- A type name that nothing defines is not reported, and what is declared with it is not checked: see [What is checked](../language/07-types.md#what-is-checked).
- The names `<size>`, `<point>`, `<rect>` and a few others belong to structures in the library. A class of the program may use them. However, a constant that names a type may not, and `define constant <size> = one-of(...)` is not seen.
- `limited(<vector>, of: T)` does not check the elements.
- `==` is true for two strings with the same characters.
- `signal` with a string does nothing. Give it a condition.

```dylan
define function keep-first (s) s[0] := 'X'; s end function;

keep-first(copy-sequence("abc"))            // => "Xbc"
"abc"                                       // => "abc"
```
