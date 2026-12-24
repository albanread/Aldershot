# Pattern matching

Pattern matching is how Erlang binds variables, chooses between function clauses and `case` clauses, takes messages from a mailbox and pulls terms apart. This chapter describes patterns, the match operator, and guards.

## Patterns

A pattern has the same form as a term, and may contain unbound variables. Matching a pattern against a term succeeds when the two have the same shape, and binds each unbound variable to the part of the term in its place:

```erlang
{point, X, Y} = {point, 3, 4}        % X = 3, Y = 4
[First | Rest] = [a, b, c]           % First = a, Rest = [b,c]
[A, B | _] = [1, 2, 3, 4]            % A = 1, B = 2
#{name := Name} = #{name => "Ada"}   % Name = "Ada"
```

A pattern may contain:

- literals: numbers, atoms, strings, binaries without variables in their sizes;
- variables, bound or unbound;
- `_`, which matches anything;
- tuples, lists, maps, binaries and records of patterns;
- `P1 = P2`, which matches a term against both patterns;
- arithmetic on literals, such as `2 * 1024`, worked out at compile time;
- the string prefix `"text" ++ Rest`.

A bound variable in a pattern stands for its value, so the match succeeds only if the term has that value in the same place.

```erlang
X = 3,
{X, Y} = {3, 4}     % matches, Y = 4
{X, Z} = {5, 6}     % fails with {badmatch,{5,6}}
```

The same unbound variable can appear twice, in which case both places must hold equal terms:

```erlang
{A, A} = {1, 1}     % matches
{B, B} = {1, 2}     % fails
```

## The match operator

`Pattern = Expression` evaluates the expression and matches its value against the pattern. The value of the whole is the value of the expression. If the match fails, the expression raises the error `{badmatch, Value}`.

```erlang
{ok, Data} = file:read_file("/home/Documents/notes.txt")
```

This is the usual way to say "this must succeed". A file that cannot be read stops the process with `{badmatch, {error, enoent}}`, which its supervisor can handle.

## Where patterns appear

| Place | Example |
|---|---|
| A match | `{ok, X} = f()` |
| A function clause's arguments | `area({square, S}) -> S * S;` |
| A `case` clause | `case f() of {ok, X} -> X; error -> 0 end` |
| A `receive` clause | `receive {From, ping} -> From ! pong end` |
| A `try ... of` and `catch` clause | `catch error:{badmatch, V} -> V` |
| A `maybe` match | `{ok, X} ?= f()` |
| A generator in a comprehension | `[X \|\| {X, true} <- Pairs]` |
| A fun's arguments | `fun({K, V}) -> ... end` |

In a function clause, `case`, `receive` or `try`, the clauses are tried in order, and the first whose pattern matches, and whose guard is true, is chosen.

## Lists and strings

```erlang
[]                % the empty list
[H | T]           % a list of at least one element
[A, B]            % exactly two
[A, B | T]        % at least two
"GET " ++ Path    % a string that starts "GET "
```

`"GET " ++ Path` is the pattern `[$G, $E, $T, $\s | Path]`.

## Maps

A map pattern names some keys with `:=` and matches a map that has at least those keys, with matching values. Other keys are ignored. The keys must be literals or bound variables:

```erlang
#{type := circle, r := R} = Shape
#{} = M                                % any map
```

## Binaries

A binary pattern takes segments from the front of a binary, in order. A segment's size can be a literal, a variable bound earlier in the same pattern, or an expression of those:

```erlang
<<Len:16, Payload:Len/binary, Rest/binary>> = Packet
<<"PNG", _/binary>> = Header
<<R:8, G:8, B:8>> = <<255, 128, 0>>
<<Char/utf8, More/binary>> = <<"Grüße"/utf8>>   % Char = $G
```

The last segment of a binary pattern can be `Rest/binary` or `Rest/bits`, which takes the remainder. A `binary` segment elsewhere must have a size.

### Pinned sizes in binary patterns

A variable used as a size must already be bound. Inside a comprehension or a function head, a size may refer to a variable bound earlier in the same head.

## Guards

A guard adds a test to a clause, after `when`. The clause is chosen only if its pattern matches and its guard is true:

```erlang
abs_value(N) when N < 0 -> -N;
abs_value(N) -> N.

classify(X) when is_integer(X), X > 0 -> positive;
classify(X) when is_integer(X); is_float(X) -> number;
classify(_) -> other.
```

`,` between guard tests means *and*, and `;` between guards means *or*. A guard that raises an exception counts as false.

### What a guard may hold

A guard is limited to expressions with no side effects, so that it can be evaluated safely while choosing a clause:

- variables, literals and the term constructors;
- comparisons and arithmetic, and the operators `and`, `or`, `not`, `xor`, `andalso`, `orelse`, `band`, `bor`, `bxor`, `bnot`, `bsl`, `bsr`;
- the type tests: `is_atom/1`, `is_binary/1`, `is_bitstring/1`, `is_boolean/1`, `is_float/1`, `is_function/1`, `is_function/2`, `is_integer/1`, `is_list/1`, `is_map/1`, `is_map_key/2`, `is_number/1`, `is_pid/1`, `is_port/1`, `is_record/2`, `is_record/3`, `is_reference/1`, `is_tuple/1`;
- these built-in functions: `abs/1`, `binary_part/2,3`, `bit_size/1`, `byte_size/1`, `ceil/1`, `element/2`, `float/1`, `floor/1`, `hd/1`, `length/1`, `map_get/2`, `map_size/1`, `max/2`, `min/2`, `node/0,1`, `round/1`, `self/0`, `size/1`, `tl/1`, `trunc/1`, `tuple_size/1`.

A call to one of your own functions is not allowed in a guard.

## Comprehensions and patterns

A generator `Pattern <- List` takes each element that matches the pattern and skips the others:

```erlang
[Name || {person, Name, Age} <- People, Age >= 18]
```

A **strict generator**, `Pattern <:- List`, fails with an error instead of skipping an element that does not match. The binary and map generators also have strict forms: `<:=` and `K := V <:- Map`.

A match `P = E` among a comprehension's qualifiers is rejected by the compiler in OTP 29, unless the experimental feature `compr_assign` is enabled.

## See also

- [Control flow](06-control-flow.md)
- [Functions and modules](05-functions-and-modules.md#functions-and-clauses)
- [Errors and exceptions](08-errors-and-exceptions.md)
