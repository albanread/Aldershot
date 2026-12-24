# Functions and modules

Erlang code is organised in modules, and each module contains functions. This chapter describes how functions are declared, how their clauses are chosen, funs, recursion, and the attributes that a module declares.

## A module

```erlang
-module(shapes).
-moduledoc "Areas of plane shapes.".
-export([area/1, total_area/1]).

-doc "The area of one shape.".
area({square, S}) -> S * S;
area({circle, R}) -> math:pi() * R * R.

-doc "The areas of a list of shapes, added up.".
total_area(Shapes) -> lists:sum([area(S) || S <- Shapes]).
```

A module is a source file, `NAME.erl`, whose first form is `-module(NAME).` It is compiled to `NAME.beam`. Only the functions its `-export` attribute names can be called from outside it.

## Functions and clauses

A function is identified by its name and its **arity**, the number of its arguments. `area/1` and `area/2` are different functions.

A function is one or more **clauses** separated by `;`, ended by `.`. Each clause has a head, with patterns for the arguments and an optional guard, and a body of expressions separated by `,`:

```erlang
describe(0) -> zero;
describe(N) when N < 0 -> negative;
describe(N) when is_integer(N) -> positive;
describe(_) -> not_an_integer.
```

When the function is called, its clauses are tried in order, and the first whose patterns match the arguments and whose guard is true is run. If none matches, the call raises the error `function_clause`.

A function's value is the value of the last expression of the clause that ran. There is no `return`.

## Variables and scope

A variable is bound once within a clause, and is in scope from the place it is bound to the end of the clause. A variable bound in only some branches of a `case`, `if` or `receive` is unsafe to use after it, and the compiler reports it.

Variables in a fun's head are new. They **shadow** any variable of the same name outside, and the compiler warns about it.

## Recursion

Erlang has no loop statements. A loop is a function that calls itself:

```erlang
sum([]) -> 0;
sum([H | T]) -> H + sum(T).
```

A call that is the last thing a clause does is a **tail call**, and does not grow the stack. A function that loops for ever, as a server does, must call itself in tail position:

```erlang
sum(List) -> sum(List, 0).

sum([], Acc) -> Acc;
sum([H | T], Acc) -> sum(T, Acc + H).
```

Here `sum/2` keeps a running total, its **accumulator**, and runs in constant stack space. For most list work the `lists` module's `map/2`, `filter/2` and `foldl/3`, or a comprehension, express the same thing more briefly.

## Funs

A fun is a function as a value:

```erlang
Square = fun(X) -> X * X end,
lists:map(Square, [1, 2, 3]).        % [1,4,9]
```

A fun can have several clauses, like a function:

```erlang
Sign = fun(N) when N < 0 -> -1;
          (0) -> 0;
          (_) -> 1
       end.
```

A fun created inside a function keeps the variables it uses, and is called a **closure**:

```erlang
adder(N) -> fun(X) -> X + N end.

Add5 = adder(5),
Add5(10).                            % 15
```

A fun can name a function, as `fun area/1` does in the same module and `fun lists:sum/1` in another. The external form, `fun M:F/A`, always calls the latest loaded version of the module.

A fun can call itself by giving itself a name:

```erlang
Fact = fun F(0) -> 1; F(N) -> N * F(N - 1) end.
```

## Module attributes

An attribute is a form `-Name(Value).` before or between the functions. The compiler recognises these:

| Attribute | Meaning |
|---|---|
| `-module(Name).` | The module's name. It must be first, and must match the file's name. |
| `-export([f/1, g/2]).` | The functions that other modules may call. |
| `-import(Mod, [f/1]).` | Allows `f(X)` to stand for `Mod:f(X)` in this module. |
| `-export_type([t/0]).` | The types that other modules may use. |
| `-compile(Options).` | Options for the compiler, such as `export_all` or `{inline, [f/1]}`. |
| `-behaviour(Behaviour).` | Declares that the module implements a behaviour, such as `gen_server`, so that the compiler checks its callbacks. `-behavior` is the same. |
| `-callback ...` | Declares a callback that modules of this behaviour must define. |
| `-on_load(F/0).` | A function to call when the module is loaded, such as one that loads a NIF. |
| `-nifs([f/1]).` | The functions that a NIF replaces. |
| `-vsn(V).` | The module's version. |
| `-feature(F, enable).` | Turns a language feature on for this module. |
| `-record(...)`, `-define(...)`, `-include(...)` | Records and the preprocessor. See [Records and the preprocessor](09-records-and-macros.md). |
| `-type`, `-opaque`, `-nominal`, `-spec` | Types. See [Types and specifications](10-types-and-specs.md). |
| `-doc`, `-moduledoc` | Documentation. |
| `-deprecated([f/1]).` | Declares that a function is deprecated, so that callers are warned. |

Any other attribute, such as `-author("...").`, is kept in the BEAM file, where `Mod:module_info(attributes)` returns it.

### Documentation

`-moduledoc` contains the module's documentation and `-doc` the next function's, as a string, often triple-quoted, in Markdown:

```erlang
-doc """
Returns the area of `Shape`.

Squares and circles are known.
""".
```

`-doc false.` hides a function from the documentation. The documentation is kept in the BEAM file's `Docs` chunk, which the shell's `h/2` reads.

## Calling functions from other modules

A call `Mod:f(X)` looks up `Mod` when it is made. The first call to a module that is not loaded makes the code server look for `Mod.beam` on the code path and load it.

`Mod:module_info()` returns what the module exports, its attributes, and how it was compiled. `Mod:module_info(exports)` lists the exported functions.

## Built-in functions

Built-in functions, the **BIFs**, are part of the emulator and mostly belong to the module `erlang`. The most common, such as `length/1`, `element/2`, `self/0` and `spawn/1`, are imported into every module and are called without `erlang:`. [The erlang module](../library/01-erlang-module.md) lists them.

One of your own functions with the same name and arity as an imported BIF needs the attribute `-compile({no_auto_import, [Name/Arity]}).`

## Code loading and upgrade

A module can be loaded while it is in use. The emulator keeps up to two versions of each module: the **current** and the **old**. A call `Mod:f()` always enters the current version, but a process already running old code continues in it until it makes such a call. Loading a third version kills any process still in the oldest.

A server's loop that calls itself as `?MODULE:loop(State)` therefore moves to new code at its next message, without stopping:

```erlang
loop(State) ->
    receive
        Msg -> ?MODULE:loop(handle(Msg, State))
    end.
```

In the shell, `c(Mod)` and `l(Mod)` load new code this way. OTP's release handler does it for whole applications.

## See also

- [Pattern matching](03-pattern-matching.md)
- [Control flow](06-control-flow.md)
- [Processes](07-processes.md)
