# Lists

A list is an ordered sequence of values, written as a string with its elements separated by white space and quoted where needed. See [Lists](../language/02-values.md#lists) for the string form. This chapter describes every list command. Commands that take a list value return a new list, whereas commands that take a variable name change the list in the variable.

| Takes a value | Takes a variable |
|---|---|
| [list](#list), [llength](#llength), [lindex](#lindex), [lrange](#lrange), [linsert](#linsert), [lreplace](#lreplace), [lremove](#lremove), [lrepeat](#lrepeat), [lreverse](#lreverse), [lsearch](#lsearch), [lseq](#lseq), [lsort](#lsort), [concat](#concat), [join](#join), [split](#split) | [lappend](#lappend), [lassign](#lassign), [ledit](#ledit), [lpop](#lpop), [lset](#lset) |

The loops over lists, [foreach](../language/05-control-flow.md#foreach), [lmap](../language/05-control-flow.md#lmap) and [lfilter](../language/05-control-flow.md#lfilter), are in [Control flow](../language/05-control-flow.md).

## Making lists

### list

```tcl
list ?arg ...?
```

Returns a list whose elements are the arguments, quoted so that each stays one element.

```tcl
list a "b c" {d e}      ;# a {b c} {d e}
list                    ;# (an empty list)
```

See also: [concat](#concat), [lrepeat](#lrepeat).

### lrepeat

```tcl
lrepeat count ?element ...?
```

Returns a list of the elements repeated `count` times.

```tcl
lrepeat 3 a b      ;# a b a b a b
```

Errors: `bad count "-1": must be integer >= 0`.

See also: [list](#list), [lseq](#lseq).

### lseq

```tcl
lseq start ?..|to? end ??by? step?
lseq start count count ??by? step?
lseq count ?by step?
```

Returns an arithmetic sequence. The values may be integers or floating-point numbers. Tcl stores the sequence compactly, so a long one costs little memory until it is changed.

| Form | Result |
|---|---|
| `lseq 5` | `0 1 2 3 4`: `count` values from 0 |
| `lseq 1 5` or `lseq 1 to 5` or `lseq 1 .. 5` | `1 2 3 4 5`: from `start` to `end` inclusive |
| `lseq 0 10 by 5` or `lseq 0 10 5` | `0 5 10` |
| `lseq 10 1 by -3` | `10 7 4 1` |
| `lseq 5 count 3` | `5 6 7`: `count` values from `start` |
| `lseq 0 1 by 0.25` | `0.0 0.25 0.5 0.75 1.0` |

If `end` is before `start` and no step is given, the step is -1. A step whose sign points away from `end` produces an empty list. The arguments may be expressions, such as `[lseq 1 $n-1]`.

```tcl
foreach i [lseq 1 3] { puts $i }
```

See also: [for](../language/05-control-flow.md#for).

### concat

```tcl
concat ?arg ...?
```

Joins the arguments into one list. Each argument is trimmed of leading and trailing white space, and the results are joined with single spaces. When every argument is a well-formed list, the result is the list of all their elements.

```tcl
concat {a b} {c d} e      ;# a b c d e
concat " a " {}  b        ;# a b
```

See also: [list](#list), [string cat](01-strings.md#string-cat).

### split

```tcl
split string ?splitChars?
```

Splits `string` into a list at each character that is in `splitChars`, which defaults to white space. Adjacent separators produce empty elements. With an empty `splitChars`, every character becomes an element.

```tcl
split "a,b,,c" ,           ;# a b {} c
split "Home.Work.Notes" .  ;# Home Work Notes
split "abc" {}             ;# a b c
```

See also: [join](#join), [riscos::path](../riscos/02-the-riscos-package.md#riscospath).

### join

```tcl
join list ?joinString?
```

Returns the elements of `list` joined with `joinString` between them. `joinString` defaults to a space.

```tcl
join {a b c} ", "      ;# a, b, c
join {Home Work} .     ;# Home.Work
```

See also: [split](#split), [concat](#concat).

## Reading lists

### llength

```tcl
llength list
```

Returns the number of elements in `list`.

Errors: `unmatched open brace in list` and similar messages when `list` is not a well-formed list.

See also: [lindex](#lindex), [lrange](#lrange).

### lindex

```tcl
lindex list ?index ...?
```

Returns the element at `index`. Several indices, or one argument that is a list of indices, select from nested lists: `lindex $m 1 2` is element 2 of element 1. An index outside the list returns an empty string. With no index, the list itself is returned.

```tcl
lindex {a b c} 1            ;# b
lindex {a b c} end          ;# c
lindex {{1 2} {3 4}} 1 0    ;# 3
```

See also: [llength](#llength), [lrange](#lrange).

### lrange

```tcl
lrange list first last
```

Returns the elements from `first` to `last` inclusive, as a list. The indices are clamped to the list.

```tcl
lrange {a b c d e} 1 end-1    ;# b c d
```

See also: [lindex](#lindex), [lsearch](#lsearch).

### lsearch

```tcl
lsearch ?options? list pattern
```

Searches `list` for elements that match `pattern`. By default it returns the index of the first match, or -1.

| Option | Meaning |
|---|---|
| `-exact` | Match exactly |
| `-glob` | Match as [string match](01-strings.md#string-match) does. This is the default. |
| `-regexp` | Match as a regular expression |
| `-sorted` | The list is sorted, so a binary search is used. Implies `-exact` unless another match type is given. |
| `-all` | Return all matching indices, or with `-inline` all matching elements |
| `-inline` | Return the matching element instead of its index |
| `-not` | Select the elements that do not match |
| `-start index` | Start at `index` |
| `-ascii`, `-dictionary`, `-integer`, `-real` | How to compare, with `-exact` or `-sorted` |
| `-nocase` | Ignore case |
| `-increasing`, `-decreasing` | The order of a sorted list |
| `-bisect` | With `-sorted`: return the last index whose element is less than or equal to `pattern` |
| `-index indexList` | Compare the element's sub-element at `indexList`, as `lindex` would select it |
| `-subindices` | With `-index`: return the full index path of the sub-element |
| `-stride n` | Treat the list as groups of `n` elements, and return the index of the group's first element |
| `--` | The end of the options |

```tcl
lsearch {apple pear plum} p*                ;# 1
lsearch -all -inline {apple pear plum} p*   ;# pear plum
lsearch -exact -integer {3 10 7} 7          ;# 2
lsearch -index 1 {{Ada 36} {Alan 41}} 41    ;# 1
lsearch -stride 2 -index 1 {a 1 b 2} 2      ;# 2
```

See also: [lfilter](../language/05-control-flow.md#lfilter), [dict exists](04-dicts-and-arrays.md#dict-exists).

## Changing list values

### linsert

```tcl
linsert list index ?element ...?
```

Returns `list` with the elements inserted before position `index`. `end` inserts after the last element.

```tcl
linsert {a d} 1 b c     ;# a b c d
```

See also: [lreplace](#lreplace), [lremove](#lremove).

### lreplace

```tcl
lreplace list first last ?element ...?
```

Returns `list` with the elements from `first` to `last` replaced by the new elements. With no new elements, they are removed. If `last` is before `first`, nothing is removed and the new elements are inserted at `first`.

```tcl
lreplace {a b c d} 1 2 X      ;# a X d
lreplace {a b c d} end end    ;# a b c
```

See also: [linsert](#linsert), [lremove](#lremove).

### lremove

```tcl
lremove list ?index ...?
```

Returns `list` with the elements at each `index` removed. The indices refer to the original list and may come in any order.

```tcl
lremove {a b c d e} 0 2 end    ;# b d
```

See also: [lreplace](#lreplace), [lreverse](#lreverse).

### lreverse

```tcl
lreverse list
```

Returns the elements of `list` in reverse order.

See also: [lremove](#lremove), [lsort](#lsort).

### lsort

```tcl
lsort ?options? list
```

Returns the elements of `list` sorted. The sort is stable, so elements that compare equal keep their order.

| Option | Meaning |
|---|---|
| `-ascii` | Compare as strings, by Unicode code point. This is the default. |
| `-dictionary` | Compare as strings, ignoring case except as a tie-breaker, and comparing runs of digits as numbers: `a2` before `a10` |
| `-integer` | Compare as integers |
| `-real` | Compare as floating-point numbers |
| `-command cmd` | Compare with the command prefix `cmd`, which is called with two elements and must return a negative, zero or positive integer |
| `-increasing`, `-decreasing` | The order. Increasing is the default. |
| `-nocase` | With `-ascii`, ignore case |
| `-index indexList` | Sort by each element's sub-element at `indexList` |
| `-stride n` | Treat the list as groups of `n` elements, sorted by the first, or by the element that `-index` names |
| `-indices` | Return the indices of the sorted elements, not the elements |
| `-unique` | Keep only the last of each set of equal elements |

```tcl
lsort {pear Apple plum}                ;# Apple pear plum
lsort -dictionary {a10 a2 A1}          ;# A1 a2 a10
lsort -integer -decreasing {3 10 7}    ;# 10 7 3
lsort -index 1 -integer {{Ada 36} {Grace 85} {Alan 41}}
                                       ;# {Ada 36} {Alan 41} {Grace 85}
lsort -stride 2 -index 1 {x 3 y 1 z 2} ;# y 1 z 2 x 3
lsort -command {apply {{a b} {expr {[string length $a] - [string length $b]}}}} {ccc a bb}
                                       ;# a bb ccc
```

Errors: `expected integer but got "x"` for a non-integer with `-integer`.

See also: [lreverse](#lreverse), [lremove](#lremove).

## Changing list variables

### lappend

```tcl
lappend varName ?value ...?
```

Appends each value to the list in `varName` as a new element, creating the variable if needed, and returns the new list.

```tcl
set l {}
lappend l a "b c"     ;# a {b c}
```

See also: [append](01-strings.md#append), [dict lappend](04-dicts-and-arrays.md#dict-lappend).

### lassign

```tcl
lassign list ?varName ...?
```

Sets each variable to the next element of `list`. Variables left over are set to an empty string. It returns the elements not assigned.

```tcl
lassign {1 2 3 4} a b      ;# 3 4; a is 1, b is 2
set rest [lassign $argv first]
```

See also: [lappend](#lappend), [ledit](#ledit).

### ledit

```tcl
ledit listVar first last ?value ...?
```

Replaces the elements from `first` to `last` of the list in the variable `listVar` with the values, as [lreplace](#lreplace) does, stores the result back in the variable, and returns it.

```tcl
set l {a b c d}
ledit l 1 2 X Y Z     ;# a X Y Z d
```

See also: [lassign](#lassign), [lpop](#lpop).

### lpop

```tcl
lpop listVar ?index ...?
```

Removes the element at `index`, by default the last, from the list in `listVar`, and returns it. Several indices select an element of a nested list.

```tcl
set stack {a b c}
lpop stack       ;# c; stack is a b
lpop stack 0     ;# a; stack is b
```

Errors: `index "5" out of range`.

See also: [ledit](#ledit), [lset](#lset).

### lset

```tcl
lset varName ?index ...? value
```

Replaces the element at `index` of the list in `varName` with `value`, and returns the new list. Several indices reach into nested lists. The index `end+1` appends an element. With no index, the whole variable is set to `value`.

```tcl
set m {{1 2} {3 4}}
lset m 1 0 X       ;# {1 2} {X 4}
lset m end+1 {5 6} ;# {1 2} {X 4} {5 6}
```

Errors: `index "5" out of range` for an index past the end, other than `end+1`.

See also: [lpop](#lpop), [ledit](#ledit).

## See also

- [Values and types](../language/02-values.md)
- [Dictionaries and arrays](04-dicts-and-arrays.md)
- [Control flow](../language/05-control-flow.md)
