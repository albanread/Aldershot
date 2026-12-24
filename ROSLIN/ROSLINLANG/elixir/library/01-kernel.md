# Kernel

`Kernel` contains the functions and macros that every module can use without an import: the operators, the type tests, the definitions such as `def` and `defmodule`, and the most used functions. This chapter lists them by subject.

## Type tests

`is_atom/1`, `is_binary/1`, `is_bitstring/1`, `is_boolean/1`, `is_exception/1,2`, `is_float/1`, `is_function/1,2`, `is_integer/1`, `is_list/1`, `is_map/1`, `is_map_key/2`, `is_nil/1`, `is_non_struct_map/1`, `is_number/1`, `is_pid/1`, `is_port/1`, `is_reference/1`, `is_struct/1,2`, `is_tuple/1`. All may be used in guards.

## Numbers

| Function | Returns |
|---|---|
| `abs(n)` | The number without its sign |
| `div(a, b)`, `rem(a, b)` | Integer division towards zero, and its remainder |
| `round(n)`, `trunc(n)`, `floor(n)`, `ceil(n)` | An integer from a number |
| `max(a, b)`, `min(a, b)` | The larger or smaller of two terms |

## Data structures

| Function | Returns |
|---|---|
| `hd(list)`, `tl(list)`, `length(list)` | A list's head, tail and length |
| `elem(tuple, i)`, `put_elem(tuple, i, v)`, `tuple_size(t)` | Tuple access, from 0 |
| `map_size(m)` | A map's size |
| `byte_size(b)`, `bit_size(b)`, `binary_part(b, start, len)` | Binary sizes and parts |
| `get_in(data, keys)`, `put_in(data, keys, v)`, `update_in(data, keys, fun)`, `pop_in(data, keys)` | Nested access through maps and keyword lists |
| `struct(Mod, fields)`, `struct!(Mod, fields)` | A struct from a map or list |

```elixir
data = %{user: %{name: "Ada", langs: ["Erlang"]}}
get_in(data, [:user, :name])                 # "Ada"
put_in(data, [:user, :name], "Grace")
update_in(data.user.langs, &["Elixir" | &1])
```

## Conversion

| Function | Returns |
|---|---|
| `to_string(v)` | Text, by `String.Chars` |
| `to_charlist(v)` | A charlist, by `List.Chars` |
| `inspect(v, opts)` | A debugging representation, by `Inspect` |
| `binary_to_term(b)`, `term_to_binary(t)` | A term in Erlang's external format, and back |

## Processes

| Function | Does |
|---|---|
| `self()` | The caller's pid |
| `spawn/1,3`, `spawn_link/1,3`, `spawn_monitor/1,3` | Starts a process |
| `send(dest, msg)` | Sends a message |
| `exit(reason)` | Ends the caller |
| `node()`, `node(pid)` | The node's name |
| `make_ref()` | A new reference |

## Errors

| Function or macro | Does |
|---|---|
| `raise(message)`, `raise(Exception, opts)` | Raises an exception |
| `reraise(exception, stacktrace)` | Raises again with a stack trace |
| `throw(value)` | Throws |
| `exit(reason)` | Exits |

## Control

| Macro | Does |
|---|---|
| `if`, `unless`, `case`, `cond`, `with`, `for`, `receive`, `try` | See [Control flow](../language/05-control-flow.md) |
| `then(value, fun)` | Calls `fun` with `value`, for use in a pipe |
| `tap(value, fun)` | Calls `fun` with `value` and returns `value` |
| `dbg(expr)` | Prints an expression and its value, and each step of a pipe |
| `binding()` | The variables bound here |

## Definitions

`defmodule`, `def`, `defp`, `defmacro`, `defmacrop`, `defguard`, `defguardp`, `defstruct`, `defexception`, `defprotocol`, `defimpl`, `defdelegate`, `defoverridable`, and the directives `alias`, `import`, `require` and `use`. See [Modules and functions](../language/06-modules-and-functions.md).

```elixir
defdelegate size(map), to: Map             # size/1 calls Map.size/1
```

## Sigils

`~s`, `~S`, `~c`, `~C`, `~w`, `~W`, `~r`, `~D`, `~T`, `~N`, `~U` are `Kernel` functions. See [Comprehensions and sigils](../language/10-comprehensions-and-sigils.md#sigils).

## Other

| Function | Returns |
|---|---|
| `apply(fun, args)`, `apply(mod, fun, args)` | The result of a call with a list of arguments |
| `function_exported?(mod, fun, arity)`, `macro_exported?/3` | Whether a loaded module exports one |
| `match?(pattern, value)` | Whether a value matches a pattern |
| `to_timeout(duration)` | Milliseconds from a `Duration` or keyword list, such as `to_timeout(minute: 2)` |
| `__MODULE__`, `__ENV__`, `__DIR__`, `__CALLER__`, `__STACKTRACE__` | The current module, environment, file's directory, caller and stack trace |
