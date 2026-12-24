# Expressions

Everything in an Erlang function body is an expression, and every expression has a value. This chapter describes the operators, calls, sequences and comprehensions, and the order in which operators bind.

## Terms and variables

A literal term, such as `42`, `ok` or `"text"`, is an expression whose value is itself. A variable is an expression whose value is what it was bound to. Using an unbound variable is a compile-time error.

## Arithmetic

| Operator | Meaning | Operands |
|---|---|---|
| `+`, `-` (unary) | Plus, minus | Numbers |
| `+`, `-`, `*` | Add, subtract, multiply | Numbers |
| `/` | Divide, always giving a float | Numbers |
| `div` | Integer division, rounded towards zero | Integers |
| `rem` | The remainder of `div`, with the sign of the dividend | Integers |
| `bnot` | Bitwise not | Integer |
| `band`, `bor`, `bxor` | Bitwise and, or, exclusive or | Integers |
| `bsl`, `bsr` | Arithmetic shift left and right | Integers |

An operand of the wrong type, or a division by zero, raises the error `badarith`.

```erlang
10 / 4         % 2.5
10 div 4       % 2
10 rem 4       % 2
-10 rem 4      % -2
16#F0 band 16#3C   % 48
1 bsl 10       % 1024
```

For a remainder that is never negative, use `math:fmod/2` for floats, or `((A rem B) + B) rem B` for integers.

## Comparison

| Operator | Meaning |
|---|---|
| `==`, `/=` | Equal, not equal, with `1 == 1.0` |
| `=:=`, `=/=` | Exactly equal, exactly not equal |
| `<`, `>`, `=<`, `>=` | Less, greater, less or equal, greater or equal |

`=<` is written with the `=` first. Any two terms can be compared, in the order described in [Data types](02-data-types.md#comparing-terms).

## Boolean operators

| Operator | Meaning |
|---|---|
| `not` | Negation |
| `and`, `or`, `xor` | And, or, exclusive or, with both operands always evaluated |
| `andalso`, `orelse` | And, or, with the right operand evaluated only when needed |

`and`, `or` and `xor` accept only booleans. `andalso` and `orelse` need a boolean on the left, but the right can be anything, which makes them useful for a last test in a chain:

```erlang
is_list(X) andalso length(X) > 3
Found orelse throw(not_found)
```

## List operators

`++` joins two lists, copying the left one. `--` removes from the left list the first occurrence of each element of the right:

```erlang
[1, 2] ++ [3]           % [1,2,3]
[1, 2, 3, 2] -- [2]     % [1,3,2]
```

Both are right-associative, so `A ++ B ++ C` is `A ++ (B ++ C)`.

## Function calls

| Form | Calls |
|---|---|
| `f(Args)` | A function of the same module, or one imported |
| `Mod:f(Args)` | An exported function of the module `Mod` |
| `M:F(Args)` | A function chosen at run time, with `M` and `F` atoms in variables |
| `Fun(Args)` | A fun |
| `apply(M, F, Args)` | A function, with its arguments as a list |

Arguments are evaluated before the call, but the order in which they are evaluated is not defined. A call to a function that does not exist raises `undef`, and a call to a fun with the wrong number of arguments raises `{badarity, ...}`.

## Sequences and blocks

Expressions separated by commas are evaluated in turn, and the value of the sequence is the value of the last. `begin ... end` turns a sequence into one expression, for use where only one is allowed:

```erlang
X = begin
        A = 1,
        B = 2,
        A + B
    end
```

## Sending

`Pid ! Message` sends `Message` to the process `Pid`, and its value is `Message`. `Pid` can also be a registered name, or `{Name, Node}`. See [Processes](07-processes.md#sending-messages).

## Comprehensions

A comprehension builds a list, a binary or a map from **generators**, which take elements from lists, binaries or maps, and **filters**, which keep only those that pass:

```erlang
[X * X || X <- lists:seq(1, 10), X rem 2 =:= 0]   % [4,16,36,64,100]
[{X, Y} || X <- [1, 2], Y <- [a, b]]             % [{1,a},{1,b},{2,a},{2,b}]
<< <<C>> || <<C>> <= <<"abc">>, C =/= $b >>      % <<"ac">>
#{N => N * N || N <- [1, 2, 3]}                  % #{1 => 1,2 => 4,3 => 9}
```

| Generator | Takes |
|---|---|
| `Pattern <- List` | Each element of a list that matches |
| `Pattern <= Binary` | Each part of a binary that matches the binary pattern |
| `K := V <- Map` | Each key and value of a map |
| `Pattern <:- List`, `Pattern <:= Binary`, `K := V <:- Map` | The same, but an element that does not match is an error |

A filter is any expression that returns a boolean, or a guard test. Generators separated by commas nest, the later ones varying fastest. Generators joined by `&&` are taken side by side, one element from each at a time:

```erlang
[{P, Q} || P <- [a, b, c] && Q <- [1, 2, 3]]   % [{a,1},{b,2},{c,3}]
```

## Funs

`fun (Args) -> Body end` is an expression whose value is a function. See [Functions and modules](05-functions-and-modules.md#funs).

## catch

`catch Expr` evaluates `Expr`. If it raises an exception, the value of `catch` is a description of it instead. See [Errors and exceptions](08-errors-and-exceptions.md#catch).

## Operator precedence

The operators are listed from the tightest binding to the loosest:

| Operators | Associativity |
|---|---|
| `#` (records and maps) | |
| unary `+`, `-`, `bnot`, `not` | |
| `/`, `*`, `div`, `rem`, `band`, `and` | Left |
| `+`, `-`, `bor`, `bxor`, `bsl`, `bsr`, `or`, `xor` | Left |
| `++`, `--` | Right |
| `==`, `/=`, `=<`, `<`, `>=`, `>`, `=:=`, `=/=` | None |
| `andalso` | Left |
| `orelse` | Left |
| `catch` | |
| `=`, `!` | Right |
| `?=` | None |

Because `and` binds as tightly as `*`, `A > 0 and B > 0` is read as `A > (0 and B) > 0`, two comparisons in a row, which the compiler rejects. Write `A > 0 andalso B > 0`, or put the comparisons in parentheses. Comparisons do not chain, so `1 < X < 3` is a syntax error.

## See also

- [Control flow](06-control-flow.md), for `case`, `if`, `maybe` and `receive`
- [Pattern matching](03-pattern-matching.md)
