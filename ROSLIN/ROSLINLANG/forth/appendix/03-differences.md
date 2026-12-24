# Differences

ROSLIN's Forth is a Forth 2012 system. This appendix lists where it extends the standard, where it omits something or behaves differently, and what has changed for programs written for ROSLIN's earlier Forths.

## From the Forth 2012 standard

It provides the words of these word sets: the core words and their extensions, double numbers, exceptions, the file words, floating point, locals, memory allocation, the search order, strings, and most of the programming tools and facility words.

### Extensions

- Control structures work outside a definition, over several lines; see [Interpreting and compiling](../language/03-interpreting-and-compiling.md#control-structures-outside-a-definition). So do `>r`, `r>`, `r@` and similar words.
- A number with digits after a point, such as `1.5`, is a float. The standard requires an `e`, as in `1.5e`. A number that ends with its point, such as `1.`, is a double number, as in the standard.
- The prefixes `0x`, `0b` and `0o` are accepted, as well as the standard's `#`, `$` and `%`.
- `F:` or `float` in a locals declaration declares a float local, the locals after `|` start as 0, and a definition can have more than one declaration.
- The [SWI words](../riscos/01-swi-calls.md) call RISC OS.
- [Objects](../language/08-objects.md) have classes, instance variables and methods, and [managed strings and vectors](../library/12-managed-data.md) are freed automatically.
- There are many words beyond the standard, including `unless`, `?:`, `third`, `under+`, `on`, `off`, `cells+`, `+to`, `+place`, `str=`, `istr=`, `scan`, `skip`, `starts-with?`, `ends-with?`, `contains?`, `upper`, `lower`, `count-bits`, `msbit`, `lsbit`, `hex.` and `bin.`.

### Choices that the standard leaves open

- `/`, `mod`, `/mod`, `*/` and `*/mod` round towards zero. `fm/mod` rounds towards minus infinity.
- Names are not case-sensitive.
- A string made with `s"` at the prompt is kept permanently.
- The float stack is separate from the data stack, and a float occupies 64 bits.
- `fround` rounds a number halfway between two whole numbers to the even one. `f>s` and `f>d` return the nearest end of the range for a float that does not fit, and 0 for a NaN.
- `find` and `search-wordlist` return the same execution token while compiling and while interpreting.

### Omissions and changes

- **No blocks.** The block word set, `block`, `buffer`, `load` and the rest, is not present.
- **No extended characters.** The words of the standard for characters of more than one byte, such as `xemit` and `xc@+`, are not present. Use managed strings.
- **No assembler.** There is no `code`, `;code` or `assembler`, and no `editor`.
- **Some other words are not present**: `ekey`, `ekey?` and the names of the function keys, `emit?`, `file-status`, `resize-file`, `sffield:` and `dffield:`, `cs-pick` and `cs-roll`, and the old `locals|`.
- **`environment?` knows nothing.** It always returns false.
- **`refill` gives false at the prompt**, and so a `(` comment, `[if]` and `{:` must be on one line there.
- **A stack that is too full ends with a fault**, which cannot be caught, rather than with a throw. A stack that is too empty is checked only by the interpreter.

## From the Forths before it

Before ROSLIN rr6, Forth was one of two other Forths: MF66 on Arm machines and WF66 on Intel ones. Their programs run on Forth with few changes. These are the points to check.

| Point | What Forth does |
|---|---|
| The words that only one of them had | All are on both processors: `immediate`, `postpone`, `evaluate`, `again`, `u.`, `.r`, `abort"`, `dump`, the word lists, the managed strings and the rest |
| `1.` | A double number. It was a float; write `1e` or `1.0` |
| `f.` | Prints the shortest text, always with a point, as in `3.` and `0.25`. It printed `3` on Arm and `3.000000` on Intel |
| `fround` | Rounds `2.5` to 2. It was 3 on Arm |
| `.s` | `<3> 1 2 3` |
| `find-name` | `( c-addr u -- nt \| 0 )`. It left two or three items |
| `assert` | Prints its text as the error message, and throws -2 |
| `bin` | `( fam -- fam )`. On Intel it set the base to 2; use `binary` |
| `open-file` with `w/o` | Opens an existing file and keeps its contents. It used to empty the file, and create a missing one; use `create-file` for that |
| `write-line` | Ends the line with a line feed alone. It wrote a carriage return as well |
| `at-xy`, `page` | Write VDU 31 and VDU 12. They did nothing |
| `defer` with no action | Throws -21 |
| `skip` | Skips only the character it is given. With a space it used to skip every control character too |
| `-scan` | Returns the text after the last match |
| `hex.`, `bin.`, `oct.` | Print a negative number as an unsigned one |
| `*/`, `*/mod`, `fm/mod`, `sm/rem` | Use the whole of a two-cell number, and throw -11 when the quotient does not fit |
| The stacks | Taking too many items ends the line with `stack underflow` |
| After an error | The classes and objects are kept, and the base is not reset to 10 |
| `'` in a definition | Reads its name when the definition runs. Use `[']` for a name in the definition itself |
| Addresses | All below 2 GB, including those from `allocate` |
| `hotvariable`, `hotfvariable`, `inline` | Still present, but they have no effect, because the compiler decides for itself |

These words have been removed: `code`, `end-code`, `CODE:`, `LET`, `BRK`, `INT3`, `trace`, `notrace`, `cpuid`, `rdtsc`, `sp@`, `sp!`, `rp@`, `rp!`, `lp@`, `lp0@`, `lp-limit`, `lp-smoke`, `.byte`, `(parse-float)`, `(var-limit)`, `legacy-ivar:`, `fractal-iter`, the `gpane-` and `canvas-` words, and the `tools` and `private` word lists with their words. Write in Forth what was written in assembly language.

## From BOX

The `!Forth` application and most of its examples come from BOX, ROSLIN's sister project, which provides the older Forths as its `*F66` module. On ROSLIN:

- `*F66 -console` and `*F66 -r` are not provided. Double-click `!Forth` for the Forth shell instead.
- The Forth runs as an ordinary Linux program. Registers passed to SWIs are 64 bits wide.
- `swi-flags` reports the V flag only.
- Escape in a task window ends the `f66` program, whereas in BOX it stopped only the running word.
- The graphics examples run under `!GraphTask`, not at the command line.
