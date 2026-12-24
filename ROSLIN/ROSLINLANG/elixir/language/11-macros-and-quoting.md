# Macros and quoting

Elixir code is data, because every expression has a form as plain Elixir terms, called its **quoted** form. A **macro** is a function that runs when code is compiled, takes quoted code and returns quoted code. Much of Elixir itself, including `if`, `def`, `defmodule` and `|>`, consists of macros. This chapter describes quoting, writing macros, and `use`.

## Quoted expressions

`quote` returns an expression's quoted form:

```elixir
quote do: 1 + 2
# {:+, [context: Elixir, imports: [{1, Kernel}, {2, Kernel}]], [1, 2]}

quote do: String.upcase("a")
# {{:., [], [{:__aliases__, [alias: false], [:String]}, :upcase]}, [], ["a"]}
```

A call is a three-element tuple of the function, metadata and the arguments. Atoms, numbers, strings, lists and two-element tuples quote to themselves. A variable is `{name, meta, context}`.

`Macro.to_string/1` turns quoted code back into text, and `Code.eval_quoted/1` evaluates it.

## unquote

`unquote` inserts a value, or other quoted code, into a `quote`:

```elixir
n = 5
quote do: unquote(n) * 2             # {:*, [...], [5, 2]}

expr = quote do: a + b
quote do: unquote(expr) * c
```

`unquote_splicing` inserts a list's elements as separate arguments.

## Macros

```elixir
defmodule Unless2 do
  defmacro unless2(condition, do: block) do
    quote do
      if unquote(condition), do: nil, else: unquote(block)
    end
  end
end

require Unless2
Unless2.unless2 1 > 2, do: "ran"     # "ran"
```

`defmacro` defines a macro. Its arguments are the quoted forms of what the caller wrote, before any of it is evaluated, and it returns the quoted code that replaces the call. A caller must `require` the module first.

### Hygiene

Variables created inside a macro's `quote` do not clash with the caller's, because each `quote` has its own context. `var!(name)` reaches the caller's variable deliberately, and `Macro.var/2` creates a variable for a given context.

### When to use a macro

Prefer a function. A macro is appropriate when the code must run at compile time, must see its arguments before they are evaluated, or must define functions in the caller's module. It is harder to read, and errors in it are reported in the caller's code.

## use

`use Mod, opts` is a macro call. It requires `Mod` and calls `Mod.__using__(opts)`, which returns code to insert into the module:

```elixir
defmodule Greeter do
  defmacro __using__(opts) do
    greeting = Keyword.get(opts, :greeting, "Hello")
    quote do
      def greet(name), do: "#{unquote(greeting)}, #{name}!"
    end
  end
end

defmodule Polite do
  use Greeter, greeting: "Good morning"
end

Polite.greet("Ada")                  # "Good morning, Ada!"
```

`use GenServer` and `use ExUnit.Case` work this way.

## Compile-time hooks

| Attribute or function | Runs |
|---|---|
| `@before_compile Mod` | `Mod.__before_compile__/1`, just before the module is compiled |
| `@after_compile Mod` | `Mod.__after_compile__/2`, just after |
| `Module.register_attribute/3` | Creates an attribute that collects values |

## Inspecting expansion

`Macro.expand/2` and `Macro.expand_once/2` show what a macro call becomes, as in `Macro.expand(quote(do: unless(x, do: y)), __ENV__) |> Macro.to_string()` in IEx.

## See also

- [Modules and functions](06-modules-and-functions.md#directives)
