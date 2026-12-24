# Modules and functions

Elixir code lives in functions, and functions live in modules. This chapter describes how modules and functions are defined, anonymous functions and the capture operator, default arguments, module attributes, and the directives `alias`, `import`, `require` and `use`.

## Modules

```elixir
defmodule Shapes.Circle do
  @moduledoc "Circles."

  @pi 3.14159

  @doc "The area of a circle of radius r."
  def area(r), do: @pi * r * r

  defp square(x), do: x * x
end
```

`defmodule` defines a module, named by an alias such as `Shapes.Circle`. Modules can be nested, so a `defmodule Circle` inside `defmodule Shapes` is `Shapes.Circle`. A module is compiled to `Elixir.Shapes.Circle.beam`.

## Functions

| Form | Defines |
|---|---|
| `def name(args) do ... end` | A public function |
| `def name(args), do: expression` | The same, on one line |
| `defp name(args) ...` | A private function, callable only in the module |
| `defmacro`, `defmacrop` | A macro. See [Macros and quoting](11-macros-and-quoting.md) |
| `defguard`, `defguardp` | A guard. See [Pattern matching](03-pattern-matching.md#what-a-guard-may-hold) |

A function is identified by its name and **arity**, so `area/1` and `area/2` are different functions.

A function can have several **clauses**, which are tried in order. The first clause whose patterns and guard match is run:

```elixir
def area({:circle, r}), do: :math.pi() * r * r
def area({:square, s}), do: s * s
def area({:rectangle, w, h}) when w > 0 and h > 0, do: w * h
```

If none matches, `FunctionClauseError` is raised. The last expression's value is the function's value, and there is no `return`.

### Default arguments

```elixir
def greet(name, greeting \\ "Hello"), do: "#{greeting}, #{name}!"

greet("Ada")             # "Hello, Ada!"
greet("Ada", "Hi")       # "Hi, Ada!"
```

A function with defaults and several clauses declares them in a head with no body:

```elixir
def join(list, sep \\ ", ")
def join([], _sep), do: ""
def join(list, sep), do: Enum.join(list, sep)
```

## Calling functions

```elixir
Shapes.Circle.area(2)          # a function of another module
area(2)                        # one of the same module, or imported
:math.sqrt(2)                  # a function of an Erlang module
apply(Shapes.Circle, :area, [2])
```

## Anonymous functions

```elixir
add = fn a, b -> a + b end
add.(1, 2)                     # 3: a dot calls an anonymous function

sign = fn
  n when n < 0 -> -1
  0 -> 0
  _ -> 1
end
```

An anonymous function can have several clauses, as a named one can, all of the same arity. It keeps the variables of the place where it was created, as a **closure**:

```elixir
adder = fn n -> fn x -> x + n end end
add5 = adder.(5)
add5.(10)                      # 15
```

## The capture operator

`&` creates a function from a named one, or from an expression with `&1`, `&2` for its arguments:

```elixir
upcase = &String.upcase/1
Enum.map(["a", "b"], upcase)              # ["A", "B"]
Enum.map([1, 2, 3], &(&1 * 10))           # [10, 20, 30]
Enum.reduce([1, 2, 3], &+/2)              # 6
Enum.map(list, &{&1, byte_size(&1)})
```

## Module attributes

| Attribute | Meaning |
|---|---|
| `@moduledoc` | The module's documentation; `false` hides it |
| `@doc` | The next function's documentation |
| `@spec`, `@type`, `@typep`, `@opaque`, `@callback` | Types. See [Typespecs and the type system](12-typespecs-and-types.md) |
| `@behaviour Mod` | The module implements a behaviour |
| `@impl true` | The next function is a behaviour's callback |
| `@derive` | Protocols to derive for a struct |
| `@deprecated "text"` | Callers are warned |
| `@compile` | Options for the compiler |
| `@on_load` | A function to run when the module is loaded |
| `@name value` | Any other name: a constant, read as `@name` in the module |

A custom attribute's value is fixed when the module is compiled:

```elixir
@timeout 5_000
def wait, do: Process.sleep(@timeout)
```

### Documentation

`@moduledoc` and `@doc` take Markdown, often as a heredoc:

```elixir
@doc """
Returns the area of `shape`.

## Examples

    iex> Shapes.area({:square, 2})
    4
"""
```

The documentation is kept in the BEAM file, which IEx's `h` reads, and `doctest Shapes` in a test runs the `iex>` examples.

## Directives

### alias

```elixir
alias Shapes.Circle            # Circle stands for Shapes.Circle
alias Shapes.{Circle, Square}
alias Shapes.Circle, as: C
```

### import

```elixir
import Enum, only: [map: 2, filter: 2]
import String, except: [length: 1]
```

`import` lets a module's functions be called without its name. `only:` and `except:` select which functions. `Kernel` is imported into every module.

### require

```elixir
require Logger
Logger.info("started")
```

A module's macros can be used only after it is required.

### use

```elixir
use GenServer
use ExUnit.Case, async: true
```

`use Mod, opts` requires `Mod` and calls its `__using__/1` macro, which inserts code into the module, such as defaults for a behaviour's callbacks, imports and attributes. See [Macros and quoting](11-macros-and-quoting.md#use).

All four directives apply from where they appear to the end of the enclosing module or function.

## Module functions

| Function | Returns |
|---|---|
| `__MODULE__` | The current module's name |
| `Mod.__info__(:functions)` | Its public functions and arities |
| `Mod.module_info()` | Erlang's description of it |
| `function_exported?(Mod, :f, 1)` | Whether a loaded module exports a function |
| `Code.ensure_loaded(Mod)` | Loads a module, returning `{:module, Mod}` or `{:error, why}` |

## See also

- [Pattern matching](03-pattern-matching.md)
- [Structs and protocols](07-structs-and-protocols.md)
