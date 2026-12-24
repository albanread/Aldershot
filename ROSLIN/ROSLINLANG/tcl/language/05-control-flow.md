# Control flow

Tcl's control structures are commands. Each takes expressions and scripts as arguments, usually in braces, and evaluates them in the caller's scope. A loop body may use [break](#break) and [continue](#continue).

## Conditions

### if

```tcl
if expr1 ?then? body1 ?elseif expr2 ?then? body2 ...? ?else? ?bodyN?
```

Evaluates `expr1` as an expression. If it is true, `if` runs `body1` and returns its result. Otherwise it tries each `elseif` expression in turn. If none is true, it runs `bodyN`, if there is one. The words `then` and `else` may be omitted, but they make a long `if` easier to read.

The result is the result of the body that ran, or an empty string if none ran.

```tcl
if {$n < 0} {
    puts negative
} elseif {$n == 0} {
    puts zero
} else {
    puts positive
}
```

Errors: `expected boolean value but got "abc"` when an expression's value is not a boolean or a number.

On ROSLIN, `If` with a capital letter is RISC OS's `*If` command. See [The shell](../riscos/01-the-shell.md#the-rule-for-names-that-clash).

See also: [switch](#switch), [expr](04-expressions.md#expr).

### switch

```tcl
switch ?options? string pattern body ?pattern body ...?
switch ?options? string {pattern body ?pattern body ...?}
```

Compares `string` with each `pattern` in turn, and runs the body of the first that matches. The last pattern may be `default`, which matches anything. A body of `-` means "use the next pattern's body", so several patterns can share one body. The result is the result of the body, or an empty string if nothing matched.

| Option | Meaning |
|---|---|
| `-exact` | Compare as exact strings. This is the default. |
| `-glob` | Match patterns as [string match](../library/01-strings.md#string-match) does |
| `-regexp` | Match patterns as regular expressions |
| `-integer` | Compare as integers. A non-integer value or pattern, other than a final `default`, is an error. |
| `-nocase` | Ignore case. Not allowed with `-integer`. |
| `-matchvar varName` | With `-regexp`, store the list of the match and its subexpression matches in `varName` |
| `-indexvar varName` | With `-regexp`, store the list of index pairs of the match and its subexpressions in `varName` |
| `--` | The end of the options |

The second form, with all the patterns and bodies in one braced argument, is the usual one. In that form no substitution happens in the patterns.

```tcl
switch -glob -- $file {
    *.tcl   { puts "a script" }
    *.txt - 
    *.md    { puts "text" }
    default { puts "something else" }
}
```

Errors: `extra switch pattern with no body`. `no body specified for pattern "x"`.

See also: [if](#if), [regexp](../library/02-regular-expressions.md#regexp).

## Loops

### while

```tcl
while test body
```

Evaluates the expression `test`. While it is true, runs `body` and evaluates `test` again. It returns an empty string.

```tcl
set i 1
while {$i <= 3} {
    puts $i
    incr i
}
```

Put `test` in braces. Without them the condition is substituted once and never changes.

See also: [for](#for), [break](#break), [continue](#continue).

### for

```tcl
for start test next body
```

Runs the script `start` once. Then, while the expression `test` is true, runs `body` and then `next`. It returns an empty string. A [continue](#continue) in `body` proceeds to `next`.

```tcl
for {set i 0} {$i < 10} {incr i 2} {
    puts $i
}
```

See also: [while](#while), [foreach](#foreach), [lseq](../library/03-lists.md#lseq).

### foreach

```tcl
foreach varName list body
foreach varList1 list1 ?varList2 list2 ...? body
```

Sets `varName` to each element of `list` in turn and runs `body`. With a list of variable names, it takes that many elements at each pass. With several lists, it steps through all of them together, and runs until every list is exhausted. A variable with no element left is set to an empty string. It returns an empty string.

```tcl
foreach fruit {apple pear plum} { puts $fruit }
foreach {key value} {a 1 b 2} { puts "$key=$value" }
foreach x {1 2 3} y {a b c} { puts "$x$y" }
```

See also: [lmap](#lmap), [dict for](../library/04-dicts-and-arrays.md#dict-for).

### lmap

```tcl
lmap varName list body
lmap varList1 list1 ?varList2 list2 ...? body
```

Loops as [foreach](#foreach) does, and returns a list of the results of each pass of `body`. A pass that ends with [continue](#continue) adds nothing. A [break](#break) ends the loop and returns the list so far.

```tcl
lmap x {1 2 3 4} { expr {$x * $x} }               ;# 1 4 9 16
lmap x {1 2 3 4} { if {$x % 2} continue; set x }  ;# 2 4
```

See also: [lfilter](#lfilter), [foreach](#foreach).

### lfilter

```tcl
lfilter varName list body
lfilter varList1 list1 ?varList2 list2 ...? body
```

Loops as [foreach](#foreach) does, running the script `body` at each pass, and returns a list of the values for which the body's result is true. The result must be a boolean or a number. With several variables or lists, the value collected is the one assigned to the first variable of the first list. A pass that ends with [continue](#continue) collects nothing, and [break](#break) ends the loop.

```tcl
lfilter n {3 8 1 9 4} { expr {$n > 3} }                      ;# 8 9 4
lfilter {name age} {Ada 36 Alan 41 Grace 85} { expr {$age > 40} }   ;# Alan Grace
```

Errors: `expected boolean value but got "x"` when the body's result is not a boolean.

See also: [lmap](#lmap), [lsearch](../library/03-lists.md#lsearch).

### break

```tcl
break
```

Ends the innermost loop immediately. It returns the code `break`, which the loop catches. Outside a loop it is an error: `invoked "break" outside of a loop`.

```tcl
foreach n {4 7 9 12} {
    if {$n > 8} break
    puts $n
}
```

See also: [continue](#continue), [return](06-procedures.md#return).

### continue

```tcl
continue
```

Ends the current pass of the innermost loop and starts the next one. In [for](#for) it proceeds to the `next` script. Outside a loop it is an error: `invoked "continue" outside of a loop`.

```tcl
foreach n {1 2 3 4} {
    if {$n == 2} continue
    puts $n
}
```

See also: [break](#break).

## Choosing a loop

| You want to | Use |
|---|---|
| Repeat while a condition holds | [while](#while) |
| Count with an index | [for](#for), or `foreach i [lseq N]` |
| Visit each element of a list | [foreach](#foreach) |
| Make a new list from an old one | [lmap](#lmap) |
| Keep the elements that pass a test | [lfilter](#lfilter) |
| Visit each key and value of a dictionary | [dict for](../library/04-dicts-and-arrays.md#dict-for) |
| Visit each line of a file | [foreachLine](../library/06-files.md#foreachline) |

## See also

- [Expressions](04-expressions.md)
- [Procedures](06-procedures.md)
- [Errors](09-errors.md)
