# Data types

Every value in Erlang is a **term**. Terms are immutable, so an operation that seems to change a term creates a new one. This chapter describes each kind of term, how it is written, the functions that test for it, and the order in which terms of different kinds compare.

## The kinds of term

| Kind | Example | Test |
|---|---|---|
| Integer | `42`, `-3`, `16#FF` | `is_integer/1` |
| Float | `3.14`, `1.0e-9` | `is_float/1` |
| Atom | `ok`, `'Hello'` | `is_atom/1` |
| Boolean | `true`, `false` | `is_boolean/1` |
| Bit string and binary | `<<1,2,3>>`, `<<"text">>` | `is_bitstring/1`, `is_binary/1` |
| Reference | created by `make_ref()` | `is_reference/1` |
| Fun | `fun(X) -> X + 1 end` | `is_function/1`, `is_function/2` |
| Port | created by `open_port/2` | `is_port/1` |
| Pid | `<0.95.0>`, created by `spawn/1` | `is_pid/1` |
| Tuple | `{point, 3, 4}` | `is_tuple/1` |
| Map | `#{name => "Ada", age => 36}` | `is_map/1` |
| List | `[1, 2, 3]`, `"text"` | `is_list/1` |
| Record | `#point{x = 3}`, a tuple | `is_record/2` |
| Native record | `#point{x = 3}` of a native record | see [Records and the preprocessor](09-records-and-macros.md#native-records) |

`is_number/1` is true for integers and floats.

## Numbers

Integers can be of any size. The emulator keeps a small integer in one machine word and a large one, a **bignum**, in as many as it needs. Floats are 64-bit IEEE 754 values.

Arithmetic on two integers produces an integer, except `/`, which always produces a float. Arithmetic that mixes an integer and a float produces a float.

```erlang
7 / 2      % 3.5
7 div 2    % 3
-7 div 2   % -3, rounded towards zero
-7 rem 2   % -1, with the sign of the dividend
1 bsl 64   % 18446744073709551616
```

`float(I)` converts an integer to a float. `round/1`, `trunc/1`, `floor/1` and `ceil/1` convert a float to an integer.

## Atoms

An atom is a constant whose value is its own name. Atoms are kept in a table for the whole emulator, and are never removed. The table holds 1,048,576 atoms by default. A program should therefore not create atoms from outside text without limit. Instead, use `list_to_existing_atom/1` or `binary_to_existing_atom/1`, which fail if the atom is not already known.

`true` and `false` are atoms, and are Erlang's booleans. Other atoms used by convention are `ok`, `error`, `undefined` and `infinity`.

## Bit strings and binaries

A **bit string** is a sequence of bits. A bit string whose length is a whole number of bytes is a **binary**. Binaries are the usual way to hold bytes, and text read from files and sockets:

```erlang
<<1, 2, 255>>               % three bytes
<<"hello">>                 % five bytes of the string
<<"Grüße"/utf8>>            % six bytes in UTF-8
<<1:4, 2:4>>                % one byte, 16#12
<<1:1, 0:2>>                % a bit string of three bits
```

Each **segment** is `Value`, `Value:Size` or `Value:Size/Type`, or `Value/Type`:

| Part | Values |
|---|---|
| Size | A number of units. For `integer` a unit is a bit, and for `binary` a byte |
| Type | `integer` (the default), `float`, `binary` or `bytes`, `bitstring` or `bits`, `utf8`, `utf16`, `utf32` |
| Signedness | `signed`, `unsigned` (the default) |
| Endianness | `big` (the default), `little`, `native` |
| Unit | `unit:N`, from 1 to 256 |

Parts after the type are joined with `-`, as in `<<X:32/little-signed-integer>>`.

A binary of more than 64 bytes is kept once, outside every process's heap, and passed between processes by reference. A part taken from one, a **sub-binary**, refers to the same bytes. `binary:copy/1` makes a separate copy, which allows the large one to be freed.

Binaries are matched with the same syntax. See [Pattern matching](03-pattern-matching.md#binaries).

### Binary comprehensions

```erlang
<< <<(B + 1)>> || <<B>> <= <<1, 2, 3>> >>   % <<2,3,4>>
[X || <<X:4>> <= <<16#AB>>]                % [10,11]
```

## Tuples

A tuple holds a fixed number of terms, its **elements**, in order:

```erlang
P = {point, 3, 4},
element(2, P),          % 3
setelement(2, P, 10),   % {point,10,4}
tuple_size(P).          % 3
```

By custom, a tuple's first element is an atom that names what the tuple is, as `point` does here. Functions that can succeed or fail return `{ok, Value}` and `{error, Reason}`.

## Lists

A list is either empty, `[]`, or a **cons cell** `[Head | Tail]`, whose tail is another list. `[1, 2, 3]` is `[1 | [2 | [3 | []]]]`.

```erlang
L = [1, 2, 3],
[0 | L],          % [0,1,2,3], at once
L ++ [4],         % [1,2,3,4], which copies L
length(L),        % 3
hd(L), tl(L).     % 1 and [2,3]
```

Adding to the front of a list takes constant time, but `++` copies its left argument. A function that builds a list usually adds each element to the front and reverses the list at the end with `lists:reverse/1`.

A list whose last tail is not `[]`, such as `[1 | 2]`, is an **improper list**. Most list functions reject it.

### Strings

A string is a list of integers, each a character code. `"abc"` is `[97, 98, 99]`, and the shell prints a list of printable codes as a string. Text that is large, or kept for a long time, is better held as a UTF-8 binary, which uses one to four bytes for each character where a list uses a cons cell for each. Most functions in the `string` module accept either form. [Strings and binaries](../library/03-strings-and-binaries.md) describes them.

An **iolist** is a list, possibly nested, of binaries and byte values, which output functions write as if it were joined. Building text as an iolist and writing it in one call avoids copying.

## Maps

A map is a set of keys, each with a value. The keys can be any terms:

```erlang
M = #{name => "Ada", born => 1815},
maps:get(name, M),            % "Ada"
M#{born := 1816},             % updates a key that is there
M#{died => 1852},             % adds a key, or updates one
#{name := N} = M,             % matching; binds N to "Ada"
map_size(M).                  % 2
```

`=>` sets a key whether or not it exists, and `:=` updates a key that must exist. In a pattern only `:=` is used. [Maps and other collections](../library/04-maps-and-collections.md) describes the `maps` module.

### Map comprehensions

```erlang
#{K => V * 2 || K := V <- #{a => 1, b => 2}}   % #{a => 2,b => 4}
```

## Funs

A fun is a function as a value. It is written with `fun ... end`, or names a function:

```erlang
Double = fun(X) -> X * 2 end,
Double(21),                      % 42
lists:map(fun erlang:abs/1, [-1, 2, -3]),
Add = fun(A, B) -> A + B end,
is_function(Add, 2).             % true
```

A fun keeps the values of the variables it uses from where it was created. See [Functions and modules](05-functions-and-modules.md#funs).

## Pids, ports and references

A **pid** is the identifier of a process, returned by `spawn/1` and `self()`. The shell prints one as `<0.95.0>`. A **port** is the identifier of a link to another program or a driver, returned by `open_port/2`. A **reference** is a term unique in the running system, created by `make_ref()`, and used to tag a request so that its answer can be distinguished from others.

## Records

A record is a tuple with named fields, defined at compile time. `#point{x = 3, y = 4}` is the tuple `{point, 3, 4}`. See [Records and the preprocessor](09-records-and-macros.md).

## Comparing terms

`==` and `/=` compare values, with an integer equal to a float of the same value. `=:=` and `=/=` compare exactly:

```erlang
1 == 1.0     % true
1 =:= 1.0    % false
```

Terms of different kinds are ordered by kind:

```
number < atom < reference < fun < port < pid < tuple < map < [] < list < bit string
```

Within a kind, terms are ordered as follows: numbers by value; atoms alphabetically by their text; tuples by size, then element by element; lists element by element; bit strings byte by byte; maps by size, then by keys, then by values. This order lets `lists:sort/1` sort any list of terms.

## Converting between types

| From | To | Function |
|---|---|---|
| Atom | List, binary | `atom_to_list/1`, `atom_to_binary/1` |
| List, binary | Atom | `list_to_atom/1`, `binary_to_atom/1`, and their `_existing_` forms |
| Integer | List, binary | `integer_to_list/1,2`, `integer_to_binary/1,2` |
| List, binary | Integer | `list_to_integer/1,2`, `binary_to_integer/1,2` |
| Float | List, binary | `float_to_list/1,2`, `float_to_binary/1,2` |
| List, binary | Float | `list_to_float/1`, `binary_to_float/1` |
| List | Binary | `list_to_binary/1`, `iolist_to_binary/1` |
| Binary | List | `binary_to_list/1` |
| Tuple | List | `tuple_to_list/1` |
| List | Tuple | `list_to_tuple/1` |
| Any term | Binary | `term_to_binary/1` |
| Binary | Any term | `binary_to_term/1` |

`term_to_binary/1` writes any term, except a fun's code or a pid's meaning outside its node, as bytes in Erlang's external format, which `binary_to_term/1` reads back. It is the simplest way to save a term to a file. Use `binary_to_term(Bin, [safe])` for bytes from outside, so that they cannot create new atoms.
