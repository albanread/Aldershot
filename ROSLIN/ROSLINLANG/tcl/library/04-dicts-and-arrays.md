# Dictionaries and arrays

Tcl has two ways to store values by key. A dictionary is a value, which is a list of keys and values that can be passed, returned and stored like any string. An array is a kind of variable, which is a collection of element variables, each named by an index. The [dict](#dict) and [array](#array) commands work with them.

| | Dictionary | Array |
|---|---|---|
| Is a | Value | Variable |
| Order of keys | The order of insertion | No fixed order |
| Nesting | Values may be dictionaries | Elements are strings only |
| Passed to a procedure | By value | By name, with [upvar](../language/03-variables.md#upvar) |
| Traces on single keys | No | Yes, with [trace](11-introspection.md#trace) |

## Dictionaries

### dict

```tcl
dict subcommand ?arg ...?
```

An ensemble of dictionary operations. Subcommands that take a dictionary value return a new one. Subcommands that take a variable name (`dictVar`) change the dictionary in the variable and return the new value. Several keys in a row name a path into nested dictionaries.

#### dict append

```tcl
dict append dictVar key ?string ...?
```

Appends the strings to the value of `key`, creating the key if needed.

See also: [dict](#dict), [dict create](#dict-create).

#### dict create

```tcl
dict create ?key value ...?
```

Returns a new dictionary of the given keys and values. A repeated key keeps its last value.

```tcl
set d [dict create name Ada born 1815]
```

See also: [dict](#dict), [dict append](#dict-append), [dict exists](#dict-exists).

#### dict exists

```tcl
dict exists dictValue key ?key ...?
```

Returns 1 if the key path exists in the dictionary, otherwise 0. It never raises an error for a missing key.

```tcl
dict exists $d born          ;# 1
dict exists $d address city  ;# 0
```

See also: [dict](#dict), [dict create](#dict-create), [dict filter](#dict-filter).

#### dict filter

```tcl
dict filter dictValue key ?globPattern ...?
dict filter dictValue value ?globPattern ...?
dict filter dictValue script {keyVar valueVar} script
```

Returns the pairs whose key, or whose value, matches any of the glob patterns, or for which the script returns true.

```tcl
dict filter {a 1 b 2 ab 3} key a*                        ;# a 1 ab 3
dict filter {a 1 b 2 c 3} script {k v} { expr {$v > 1} } ;# b 2 c 3
```

See also: [dict](#dict), [dict exists](#dict-exists), [dict for](#dict-for).

#### dict for

```tcl
dict for {keyVar valueVar} dictValue body
```

Runs `body` once for each pair, in order, with the key and value in the two variables. [break](../language/05-control-flow.md#break) and [continue](../language/05-control-flow.md#continue) work as in a loop.

```tcl
dict for {k v} $d { puts "$k = $v" }
```

See also: [dict](#dict), [dict filter](#dict-filter), [dict get](#dict-get).

#### dict get

```tcl
dict get dictValue ?key ...?
```

Returns the value at the key path. With no keys, it returns the whole dictionary.

Errors: `key "x" not known in dictionary`.

See also: [dict](#dict), [dict for](#dict-for), [dict getdef](#dict-getdef).

#### dict getdef

```tcl
dict getdef dictValue ?key ...? key default
```

Returns the value at the key path, or `default` if the path does not exist.

```tcl
dict getdef $d colour none     ;# none
```

See also: [dict](#dict), [dict get](#dict-get), [dict getwithdefault](#dict-getwithdefault).

#### dict getwithdefault

```tcl
dict getwithdefault dictValue ?key ...? key default
```

The same as [dict getdef](#dict-getdef).

See also: [dict](#dict), [dict getdef](#dict-getdef), [dict incr](#dict-incr).

#### dict incr

```tcl
dict incr dictVar key ?increment?
```

Adds `increment`, by default 1, to the integer value of `key`, creating the key with the increment if it is missing.

```tcl
foreach w {a b a c a} { dict incr counts $w }
set counts      ;# a 3 b 1 c 1
```

See also: [dict](#dict), [dict getwithdefault](#dict-getwithdefault), [dict info](#dict-info).

#### dict info

```tcl
dict info dictValue
```

Returns a description of the dictionary's internal hash table, for debugging.

See also: [dict](#dict), [dict incr](#dict-incr), [dict keys](#dict-keys).

#### dict keys

```tcl
dict keys dictValue ?globPattern?
```

Returns the keys, in order, or those that match the pattern.

See also: [dict](#dict), [dict info](#dict-info), [dict lappend](#dict-lappend).

#### dict lappend

```tcl
dict lappend dictVar key ?value ...?
```

Appends each value as a list element to the value of `key`.

See also: [dict](#dict), [dict keys](#dict-keys), [dict map](#dict-map).

#### dict map

```tcl
dict map {keyVar valueVar} dictValue body
```

Runs `body` for each pair, as [dict for](#dict-for) does, and returns a new dictionary with the same keys, whose values are the body's results. If the body changes `keyVar`, the new key is used.

```tcl
dict map {k v} {a 1 b 2} { expr {$v * 10} }     ;# a 10 b 20
```

See also: [dict](#dict), [dict lappend](#dict-lappend), [dict merge](#dict-merge).

#### dict merge

```tcl
dict merge ?dictValue ...?
```

Returns a dictionary containing every pair of every argument. When a key is in several arguments, the last value is used.

See also: [dict](#dict), [dict map](#dict-map), [dict remove](#dict-remove).

#### dict remove

```tcl
dict remove dictValue ?key ...?
```

Returns the dictionary without the given keys. Missing keys are ignored.

See also: [dict](#dict), [dict merge](#dict-merge), [dict replace](#dict-replace).

#### dict replace

```tcl
dict replace dictValue ?key value ...?
```

Returns the dictionary with the given keys set to the given values.

See also: [dict](#dict), [dict remove](#dict-remove), [dict set](#dict-set).

#### dict set

```tcl
dict set dictVar key ?key ...? value
```

Sets the value at the key path in the dictionary in `dictVar`, creating keys and nested dictionaries as needed.

```tcl
dict set config window width 640
dict get $config window       ;# width 640
```

See also: [dict](#dict), [dict replace](#dict-replace), [dict size](#dict-size).

#### dict size

```tcl
dict size dictValue
```

Returns the number of pairs.

See also: [dict](#dict), [dict set](#dict-set), [dict unset](#dict-unset).

#### dict unset

```tcl
dict unset dictVar key ?key ...?
```

Removes the key at the end of the path. A missing last key is not an error, but a missing key earlier in the path is.

See also: [dict](#dict), [dict size](#dict-size), [dict update](#dict-update).

#### dict update

```tcl
dict update dictVar key varName ?key varName ...? body
```

Copies the value of each `key` into the variable `varName`, runs `body`, then copies the variables back into the dictionary. If the body unsets a variable, its key is removed.

```tcl
dict update person born b died d {
    set age [expr {$d - $b}]
}
```

See also: [dict](#dict), [dict unset](#dict-unset), [dict values](#dict-values).

#### dict values

```tcl
dict values dictValue ?globPattern?
```

Returns the values, in order, or those that match the pattern.

See also: [dict](#dict), [dict update](#dict-update), [dict with](#dict-with).

#### dict with

```tcl
dict with dictVar ?key ...? body
```

Creates a variable for every key of the dictionary at the key path, runs `body`, then writes the variables back. It is a concise way to work with the fields of a record.

```tcl
set p {name Ada born 1815}
dict with p { puts "$name was born in $born" }
```

See also: [dict](#dict), [dict values](#dict-values).

## Arrays

### array

```tcl
array subcommand arrayName ?arg ...?
```

An ensemble of operations on the array variable `arrayName`.

#### array anymore

```tcl
array anymore arrayName searchId
```

Returns 1 if an element-by-element search has more elements to return. It is part of the search interface that starts with [array startsearch](#array-startsearch), but [array for](#array-for) is simpler.

See also: [array](#array), [array default](#array-default).

#### array default

```tcl
array default exists arrayName
array default get arrayName
array default set arrayName value
array default unset arrayName
```

Manages a default value for the array. When one is set, reading an element that does not exist returns the default instead of raising an error. This changes how [append](01-strings.md#append), [incr](../language/03-variables.md#incr) and [lappend](03-lists.md#lappend) treat missing elements. `set` creates the array if it does not exist.

```tcl
array default set count 0
incr count(apples)       ;# 1
puts $count(pears)       ;# 0
```

See also: [array](#array), [array anymore](#array-anymore), [array donesearch](#array-donesearch).

#### array donesearch

```tcl
array donesearch arrayName searchId
```

Ends a search begun with [array startsearch](#array-startsearch).

See also: [array](#array), [array default](#array-default), [array exists](#array-exists).

#### array exists

```tcl
array exists arrayName
```

Returns 1 if `arrayName` is an array variable, otherwise 0.

See also: [array](#array), [array donesearch](#array-donesearch), [array for](#array-for).

#### array for

```tcl
array for {keyVar valueVar} arrayName body
```

Runs `body` for each element, with its index and value in the two variables. The order is not defined. Adding or removing an element during the loop ends it with an error.

See also: [array](#array), [array exists](#array-exists), [array get](#array-get).

#### array get

```tcl
array get arrayName ?pattern?
```

Returns a list of index and value pairs, which is a valid dictionary. With `pattern`, only the indices that match it are included.

See also: [array](#array), [array for](#array-for), [array names](#array-names).

#### array names

```tcl
array names arrayName ?mode? ?pattern?
```

Returns the indices of the array, or those that match `pattern`. `mode` is `-glob` (the default), `-exact` or `-regexp`.

See also: [array](#array), [array get](#array-get), [array nextelement](#array-nextelement).

#### array nextelement

```tcl
array nextelement arrayName searchId
```

Returns the next index of a search, or an empty string at the end.

See also: [array](#array), [array names](#array-names), [array set](#array-set).

#### array set

```tcl
array set arrayName list
```

Sets elements of the array from a list of index and value pairs, such as one from [array get](#array-get) or a dictionary. It creates the array if needed.

```tcl
array set colour {sky blue grass green}
```

See also: [array](#array), [array nextelement](#array-nextelement), [array size](#array-size).

#### array size

```tcl
array size arrayName
```

Returns the number of elements, or 0 if `arrayName` is not an array.

See also: [array](#array), [array set](#array-set), [array startsearch](#array-startsearch).

#### array startsearch

```tcl
array startsearch arrayName
```

Starts an element-by-element search and returns its identifier, for [array nextelement](#array-nextelement), [array anymore](#array-anymore) and [array donesearch](#array-donesearch).

See also: [array](#array), [array size](#array-size), [array statistics](#array-statistics).

#### array statistics

```tcl
array statistics arrayName
```

Returns a description of the array's hash table, for debugging.

See also: [array](#array), [array startsearch](#array-startsearch), [array unset](#array-unset).

#### array unset

```tcl
array unset arrayName ?pattern?
```

Removes the elements whose indices match `pattern`, or the whole array if there is no pattern. A missing array is not an error.

See also: [array](#array), [array statistics](#array-statistics).

### parray

```tcl
parray arrayName ?pattern?
```

Prints the elements of the array on standard output, one per line, in sorted order and aligned. It is a library procedure, loaded the first time it is used, and is meant for use at the prompt.

```tcl
array set colour {sky blue grass green}
parray colour
```

```text
colour(grass) = green
colour(sky)   = blue
```

Errors: `"x" isn't an array`.

See also: [array](#array).

## See also

- [Variables](../language/03-variables.md)
- [Lists](03-lists.md)
