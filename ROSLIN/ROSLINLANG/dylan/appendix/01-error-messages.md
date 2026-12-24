# Error messages

## When a program is compiled

Each message is a line with the file, the line and the column, followed by one of these.

| Message | What it means |
|---|---|
| unexpected \`X\` | X cannot appear there. Often something is missing immediately before it, such as a `)`, an operand or an `end` |
| expected \`X\`, got \`Y\` | the same, where only one thing could follow |
| undefined ident \`X\` | there is no variable or function of this name. Check the spelling and the spaces, because `a-b` is a name |
| unknown callee \`X\` | a function is called that does not exist |
| unsupported: ... | the compiler does not support this form: see [Limits](02-limits.md) |

```dylan wrong
Module: wrong

define function main ()
  format-out("%d\n", (1 + 2);
end function;
```

```text
4:29: error: expected `)`, got `;`
```

```dylan wrong
Module: wrong

define function main ()
  let total = 3;
  format-out("%d\n", totl);
end function;
```

```text
5:22: error: undefined ident `totl`
```

`main` must be present. A program without it reports `entry function not found`, or that the library defines no main.

## While it runs

These are the messages of `condition-to-string`. If nothing handles the error, the program ends with `unhandled signalled condition:`, the class and the message.

| Mistake | Class | Message |
|---|---|---|
| a value of the wrong type, declared or needed | `<type-error>` | `"77" is not an instance of <integer>` |
| `head(5)`, `size(5)` and the like | `<type-error>` | `5 is not an instance of <list>` |
| an index outside of a sequence, or `pop` of an empty deque | `<out-of-range-error>` | `element index out of range` |
| a key that a table does not have | `<simple-error>` | `element: key not found in table` |
| no method for these arguments | `<no-applicable-methods-error>` | |
| two methods that fit equally well | `<ambiguous-methods-error>` | |
| too few or too many arguments | `<wrong-number-of-arguments-error>` | |
| a slot that has no value yet | `<simple-error>` | `slot finished-on is unbound` |
| a keyword that `make` does not take | `<simple-error>` | ``make: <point> does not take the keyword `z:` `` |
| a required keyword left out | `<simple-error>` | ``make: required init-keyword `title:` missing for `<book>` `` |
| an abstract class | `<simple-error>` | `make: <shape> is an abstract class` |
| an integer divided by 0 | `<simple-error>` | `division by zero` |
| going too deep | `<simple-error>` | `stack overflow (recursion too deep)` |
| memory used up | `<simple-error>` | begins with `out of memory` |
| `select` with nothing that fits | `<simple-error>` | `select: no clause matches` |
| no such file | `<file-does-not-exist-error>` | `File letter does not exist` |
| reading past the end | `<end-of-stream-error>` | |
| too few arguments for a control string | `<simple-error>` | `Too few arguments in format string "%d"` |

```dylan
define class <book> (<object>) slot title, required-init-keyword: title:; end class;

make(<book>)                        // error: make: required init-keyword `title:` missing for `<book>`
size(5)                             // error: 5 is not an instance of <collection>
select (3) 4 => 5 end               // error: select: no clause matches
first(#())                          // error: first: empty sequence
format-to-string("%d")              // error: Too few arguments in format string "%d"
format-to-string("%q", 1)           // error: Unknown directive in format string "%q"
```

The classes without a message are written with their names only, as in `{<no-applicable-methods-error> 1}`. If such an error ends the program, the message also gives the function and the classes of the arguments.

## Building

| Message | What it means |
|---|---|
| building a program needs ROSLIN's SDK | the SDK is not on this machine |
| the program could not be linked | the lines before it show which C function is missing |
