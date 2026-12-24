# Types and specifications

Erlang checks types as a program runs, so a function given an argument of the wrong type fails at that moment. A module can also declare the types that its functions accept and return. The compiler checks that the declarations are well formed but does not enforce them. Dialyzer reads them, and finds calls that cannot succeed. This chapter describes how types are written.

## Type declarations

```erlang
-type colour() :: red | green | blue.
-type point() :: {integer(), integer()}.
-type tree(T) :: leaf | {node, tree(T), T, tree(T)}.

-export_type([colour/0, tree/1]).
```

A type is named with `()`, and may take type variables, as `tree(T)` does. `-export_type` allows other modules to use it as `Module:colour()`.

## Function specifications

```erlang
-spec area(Shape) -> float() when
      Shape :: {circle, number()} | {square, number()}.
area({circle, R}) -> math:pi() * R * R;
area({square, S}) -> float(S * S).

-spec lookup(Key :: term(), [{term(), V}]) -> {ok, V} | error.
```

A `-spec` comes before the function it describes, and names it with its arity. Several alternatives are separated by `;`:

```erlang
-spec double(integer()) -> integer();
            (float()) -> float().
```

## Built-in types

| Type | Values |
|---|---|
| `term()`, `any()` | Every term |
| `none()`, `no_return()` | No value; a function that never returns |
| `integer()`, `non_neg_integer()`, `pos_integer()`, `neg_integer()` | Integers, and their ranges |
| `1..10` | The integers from 1 to 10 |
| `float()`, `number()` | Floats; integers and floats |
| `atom()`, `boolean()`, `ok`, `error` | Atoms; `true` or `false`; a single atom |
| `binary()`, `bitstring()`, `<<_:8>>`, `<<_:_*8>>` | Binaries and bit strings, of given sizes |
| `list(T)`, `[T]`, `nonempty_list(T)`, `[T, ...]` | Lists |
| `string()`, `nonempty_string()` | Lists of characters |
| `unicode:chardata()`, `iodata()`, `iolist()` | Text and output data in its several forms |
| `tuple()`, `{T1, T2}` | Any tuple; a tuple of given types |
| `map()`, `#{K => V}`, `#{key := T}` | Maps; with optional and required keys |
| `fun()`, `fun((A, B) -> R)`, `fun((...) -> R)` | Funs |
| `pid()`, `port()`, `reference()` | Pids, ports, references |
| `module()`, `mfa()`, `node()`, `timeout()` | Atoms used as such; `{M, F, A}`; `non_neg_integer() \| infinity` |
| `#rec{}` | A record |
| `T1 \| T2` | Either type |

## Opaque types

`-opaque` declares a type whose structure other modules should not rely on. Dialyzer warns when code outside the module looks inside a value of it:

```erlang
-opaque stack() :: list().
-export_type([stack/0]).

-spec new() -> stack().
new() -> [].
```

## Nominal types

`-nominal` declares a type that Dialyzer treats as distinct from another of the same structure, so that a value of one is not accepted where the other is expected. Nominal types are new in OTP 28:

```erlang
-nominal metres() :: float().
-nominal feet() :: float().
```

## Callbacks

A module that defines a behaviour declares the callbacks its users must provide:

```erlang
-callback init(Args :: term()) -> {ok, State :: term()} | {error, term()}.
-callback handle(Event :: term(), State :: term()) -> {ok, term()}.
-optional_callbacks([handle/2]).
```

A module with `-behaviour(Name).` is warned by the compiler about any required callback it does not define.

## Dialyzer and TypEr

Dialyzer, in `!Erlang`, checks BEAM files compiled with `debug_info` against the types it infers and the specifications it reads. It reports calls that can never succeed, patterns that can never match, specifications that disagree with the code, and opaque types used from outside. It does not report code that might fail only for some values.

TypEr prints the types that Dialyzer infers for each function, as `-spec` lines that can be pasted into the source. [Editing and projects](../guide/05-editing-and-projects.md#checking-types) shows how to run both.

## See also

- [Functions and modules](05-functions-and-modules.md#module-attributes)
