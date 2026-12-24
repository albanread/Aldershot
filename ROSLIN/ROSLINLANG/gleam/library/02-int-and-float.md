# Int and Float

The modules `gleam/int` and `gleam/float` contain the functions for numbers. The arithmetic and comparison operators themselves are described in [Expressions and operators](../language/03-expressions-and-operators.md).

## gleam/int

### Parsing and printing

| Function | Returns |
|---|---|
| `parse(string: String) -> Result(Int, Nil)` | The integer a string contains, with an optional sign |
| `base_parse(string: String, base: Int) -> Result(Int, Nil)` | The integer in a base from 2 to 36 |
| `to_string(x: Int) -> String` | Its decimal digits |
| `to_base_string(x: Int, base: Int) -> Result(String, Nil)` | Its digits in a base from 2 to 36 |
| `to_base2(x: Int) -> String`, `to_base8`, `to_base16`, `to_base36` | Its digits in those bases; `to_base16` in capitals |
| `to_float(x: Int) -> Float` | The same number as a Float |

```gleam
int.parse("42")              // Ok(42)
int.parse("4x")              // Error(Nil)
int.base_parse("ff", 16)     // Ok(255)
int.to_base16(255)           // "FF"
```

### Arithmetic

| Function | Returns |
|---|---|
| `absolute_value(x: Int) -> Int` | `x` without its sign |
| `negate(x: Int) -> Int` | `-x` |
| `add(a, b)`, `subtract(a, b)`, `multiply(a, b)` | As the operators, for passing as functions |
| `divide(dividend: Int, by divisor: Int) -> Result(Int, Nil)` | The quotient, rounded towards zero; `Error(Nil)` for zero |
| `floor_divide(dividend: Int, by divisor: Int) -> Result(Int, Nil)` | The quotient, rounded down |
| `remainder(dividend: Int, by divisor: Int) -> Result(Int, Nil)` | The remainder with the dividend's sign |
| `modulo(dividend: Int, by divisor: Int) -> Result(Int, Nil)` | The remainder with the divisor's sign |
| `power(base: Int, of exponent: Float) -> Result(Float, Nil)` | `base` raised to `exponent`, as a Float |
| `square_root(x: Int) -> Result(Float, Nil)` | The square root, as a Float; `Error(Nil)` for a negative |
| `sum(numbers: List(Int)) -> Int`, `product(numbers: List(Int)) -> Int` | The sum and product of a list |

```gleam
int.divide(7, by: 2)          // Ok(3)
int.floor_divide(-7, by: 2)   // Ok(-4)
int.modulo(-7, by: 3)         // Ok(2)
int.remainder(-7, by: 3)      // Ok(-1)
```

### Comparing

| Function | Returns |
|---|---|
| `compare(a: Int, with b: Int) -> Order` | `Lt`, `Eq` or `Gt` |
| `min(a, b)`, `max(a, b)` | The smaller or larger |
| `clamp(x: Int, min min_bound: Int, max max_bound: Int) -> Int` | `x` limited to the bounds |
| `is_even(x: Int) -> Bool`, `is_odd(x: Int) -> Bool` | Whether it is even or odd |

`list.sort(numbers, int.compare)` sorts a list of Ints.

### Bits

| Function | Returns |
|---|---|
| `bitwise_and(x, y)`, `bitwise_or(x, y)`, `bitwise_exclusive_or(x, y)` | Bitwise operations |
| `bitwise_not(x)` | Every bit inverted |
| `bitwise_shift_left(x, y)`, `bitwise_shift_right(x, y)` | Arithmetic shifts |

### Other

| Function | Returns |
|---|---|
| `random(max: Int) -> Int` | A random Int from 0 up to, but not including, `max` |
| `range(from start: Int, to stop: Int, with acc: acc, run reducer: fn(acc, Int) -> acc) -> acc` | A fold over the Ints from `start` up to, not including, `stop` |

```gleam
int.range(from: 1, to: 6, with: 0, run: fn(total, i) { total + i })   // 15
```

## gleam/float

### Parsing and printing

| Function | Returns |
|---|---|
| `parse(string: String) -> Result(Float, Nil)` | The float a string contains, which must have a decimal point |
| `to_string(x: Float) -> String` | The shortest text that represents the same value |

```gleam
float.parse("2.5")       // Ok(2.5)
float.parse("2")         // Error(Nil)
float.to_string(0.1)     // "0.1"
```

### Rounding and conversion

| Function | Returns |
|---|---|
| `round(x: Float) -> Int` | The nearest Int, halves away from zero |
| `truncate(x: Float) -> Int` | The Int part |
| `floor(x: Float) -> Float`, `ceiling(x: Float) -> Float` | The whole number below or above, as a Float |
| `to_precision(x: Float, precision: Int) -> Float` | `x` rounded to that many decimal places |

### Arithmetic

| Function | Returns |
|---|---|
| `absolute_value(x)`, `negate(x)` | Without its sign; with its sign reversed |
| `add`, `subtract`, `multiply` | As the operators |
| `divide(a: Float, by b: Float) -> Result(Float, Nil)` | The quotient; `Error(Nil)` for zero |
| `modulo(dividend: Float, by divisor: Float) -> Result(Float, Nil)` | The remainder with the divisor's sign |
| `power(base: Float, of exponent: Float) -> Result(Float, Nil)` | `base` raised to `exponent`; an error where the result is not real |
| `square_root(x: Float) -> Result(Float, Nil)` | The square root |
| `logarithm(x: Float) -> Result(Float, Nil)` | The natural logarithm; an error for zero or a negative |
| `exponential(x: Float) -> Float` | e raised to `x` |
| `sum(numbers)`, `product(numbers)` | The sum and product of a list |

### Comparing

| Function | Returns |
|---|---|
| `compare(a: Float, with b: Float) -> Order` | `Lt`, `Eq` or `Gt` |
| `loosely_compare(a, with: b, tolerating: t) -> Order` | `Eq` when they differ by no more than `t` |
| `loosely_equals(a, with: b, tolerating: t) -> Bool` | Whether they differ by no more than `t` |
| `min(a, b)`, `max(a, b)` | The smaller or larger |
| `clamp(x, min: lo, max: hi) -> Float` | `x` limited to the bounds |

### Other

| Function | Returns |
|---|---|
| `random() -> Float` | A random Float from 0.0 up to, not including, 1.0 |

Trigonometry is not in `gleam/float`. On the Erlang target it is reached through Erlang's `math` module:

```gleam
@external(erlang, "math", "sin")
pub fn sin(x: Float) -> Float

@external(erlang, "math", "pi")
pub fn pi() -> Float
```
