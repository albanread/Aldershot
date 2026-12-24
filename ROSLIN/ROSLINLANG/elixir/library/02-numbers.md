# Numbers

The modules `Integer` and `Float` contain functions for numbers, and `Kernel` has the operators and `div/2`, `rem/2`, `abs/1` and `round/1`. Erlang's `:math` module has the mathematical functions. This chapter lists them.

## Integer

| Function | Returns |
|---|---|
| `Integer.parse(text, base \\ 10)` | `{n, rest}` or `:error` |
| `Integer.to_string(n, base \\ 10)` | The digits, in capitals for bases above 10 |
| `Integer.digits(n, base \\ 10)`, `Integer.undigits(digits, base \\ 10)` | An integer's digits, and the integer from its digits |
| `Integer.mod(a, b)` | The remainder with the divisor's sign |
| `Integer.floor_div(a, b)` | Division rounded down |
| `Integer.ceil_div(a, b)` | Division rounded up; new in 1.20 |
| `Integer.pow(base, exp)` | An integer power |
| `Integer.gcd(a, b)`, `Integer.extended_gcd(a, b)` | Greatest common divisor |
| `Integer.popcount(n)` | The number of 1 bits; new in 1.20 |
| `Integer.is_even(n)`, `Integer.is_odd(n)` | Macros, for guards; `require Integer` first |

```elixir
Integer.parse("42 apples")          # {42, " apples"}
Integer.to_string(255, 16)          # "FF"
Integer.digits(1815)                # [1, 8, 1, 5]
Integer.mod(-7, 3)                  # 2
Integer.ceil_div(7, 2)              # 4
String.to_integer("42")             # 42, or ArgumentError
```

## Float

| Function | Returns |
|---|---|
| `Float.parse(text)` | `{f, rest}` or `:error`; an integer's text is accepted too |
| `Float.to_string(f)` | The shortest text that reads back the same |
| `Float.round(f, places \\ 0)` | Rounded to a number of decimal places, as a float |
| `Float.floor(f, places \\ 0)`, `Float.ceil(f, places \\ 0)` | Rounded down or up |
| `Float.ratio(f)` | `{numerator, denominator}`, exactly |
| `Float.pow(base, exp)` | A float power |
| `Float.max_finite()`, `Float.min_finite()` | The largest and smallest floats |

```elixir
Float.round(3.14159, 2)             # 3.14
Float.parse("2.5e3")                # {2500.0, ""}
:erlang.float_to_binary(3.14159, decimals: 2)   # "3.14"
```

## The math module

Erlang's `:math` provides `:math.pi/0`, `sqrt/1`, `pow/2`, `exp/1`, `log/1`, `log2/1`, `log10/1`, `sin/1`, `cos/1`, `tan/1`, their inverses and hyperbolic forms, `atan2/2`, `fmod/2`, `floor/1` and `ceil/1`. All return floats.

```elixir
:math.sqrt(2)                       # 1.4142135623730951
:math.atan2(1, 1) * 4               # 3.141592653589793
```

## Random numbers

| Function | Returns |
|---|---|
| `:rand.uniform()` | A float from 0.0 to 1.0 |
| `:rand.uniform(n)` | An integer from 1 to n |
| `Enum.random(enumerable)` | A random element |
| `Enum.shuffle(enumerable)` | The elements in a random order |
| `:crypto.strong_rand_bytes(n)` | n bytes for keys and tokens |

## Arithmetic errors

Division by zero, and arithmetic on a non-number, raise `ArithmeticError`. Floats have no infinities, so an overflow raises it too.

```elixir
1 / 0       ** (ArithmeticError) bad argument in arithmetic expression
```
