# The bit library

The `bit` library provides bitwise operations on 32-bit integers as functions. It is a global table, `bit`, and `require "bit"` returns the same table. The [bitwise operators](../language/05-operators.md#bitwise-operators) `&`, `|`, `~`, `<<`, `>>` and `~>>` do the same work in expressions. The library adds rotation, byte swapping and conversion to hexadecimal, and accepts numeric strings.

## How numbers are treated

Each argument is converted to a 32-bit integer in the same way as `bit.tobit` does: it is rounded to the nearest whole number, with halves rounded to even, and reduced modulo 2^32. A string that contains a number is converted first. Every result is a signed 32-bit number, from -2147483648 to 2147483647, so `bit.bnot(0)` is -1, not 4294967295. Print a result with `bit.tohex` to see its bits.

When an argument is a 64-bit integer [cdata](../language/02-types-and-values.md#cdata), the operation is performed on 64 bits and the result is a cdata of that type.

Shift counts use only their low 5 bits, or 6 bits for a 64-bit operand.

| Function | Purpose |
|---|---|
| [bit.tobit](#bittobit) | Normalise a number to 32 bits |
| [bit.tohex](#bittohex) | Hexadecimal text |
| [bit.bnot](#bitbnot) | Bitwise not |
| [bit.band](#bitband), [bit.bor](#bitbor), [bit.bxor](#bitbxor) | And, or, exclusive or |
| [bit.lshift](#bitlshift), [bit.rshift](#bitrshift), [bit.arshift](#bitarshift) | Shifts |
| [bit.rol](#bitrol), [bit.ror](#bitror) | Rotations |
| [bit.bswap](#bitbswap) | Swap the bytes |

### bit.tobit

```lua
bit.tobit(x)
```

Returns `x` normalised to a signed 32-bit number. Use it to bring a sum or product back into the 32-bit range.

```lua
print(bit.tobit(0xffffffff), bit.tobit(2^32 + 5))   --> -1  5
```

### bit.tohex

```lua
bit.tohex(x [, n])
```

Returns `x` as hexadecimal text of `n` digits, 8 by default. The lowest `n` digits are kept. A negative `n` produces `-n` digits in upper case. For a 64-bit cdata the default is 16 digits.

```lua
print(bit.tohex(255), bit.tohex(255, -4), bit.tohex(-1, 2))   --> 000000ff  00FF  ff
```

### bit.bnot

```lua
bit.bnot(x)
```

Returns `x` with every bit inverted.

```lua
print(bit.bnot(0), bit.tohex(bit.bnot(0x0f)))   --> -1  fffffff0
```

### bit.band

```lua
bit.band(x1 [, x2 ...])
```

Returns the bitwise and of all its arguments.

```lua
print(bit.band(0xff, 0x0f, 0x03))   --> 3
```

### bit.bor

```lua
bit.bor(x1 [, x2 ...])
```

Returns the bitwise or of all its arguments.

```lua
print(bit.bor(1, 2, 4))   --> 7
```

### bit.bxor

```lua
bit.bxor(x1 [, x2 ...])
```

Returns the bitwise exclusive or of all its arguments.

```lua
print(bit.bxor(5, 3))   --> 6
```

### bit.lshift

```lua
bit.lshift(x, n)
```

Returns `x` shifted left by `n` bits.

```lua
print(bit.lshift(1, 8), bit.lshift(1, 31))   --> 256  -2147483648
```

### bit.rshift

```lua
bit.rshift(x, n)
```

Returns `x` shifted right by `n` bits, with zeros shifted in at the top.

```lua
print(bit.rshift(-1, 28))   --> 15
```

### bit.arshift

```lua
bit.arshift(x, n)
```

Returns `x` shifted right by `n` bits, with copies of the sign bit shifted in.

```lua
print(bit.arshift(-256, 4))   --> -16
```

### bit.rol

```lua
bit.rol(x, n)
```

Returns `x` rotated left by `n` bits, so that the bits shifted out at the top return at the bottom.

```lua
print(bit.tohex(bit.rol(0x12345678, 8)))   --> 34567812
```

### bit.ror

```lua
bit.ror(x, n)
```

Returns `x` rotated right by `n` bits.

```lua
print(bit.tohex(bit.ror(0x12345678, 8)))   --> 78123456
```

### bit.bswap

```lua
bit.bswap(x)
```

Returns `x` with the order of its four bytes reversed. It converts between little-endian and big-endian words.

```lua
print(bit.tohex(bit.bswap(0x12345678)))   --> 78563412
```

## Working with RISC OS values

RISC OS packs many values into 32-bit words: flags, colours and file information. The bit functions separate them. A colour for `ColourTrans` is `&BBGGRR00`:

```lua
local function rgb_word(r, g, b)
  return bit.bor(bit.lshift(b, 24), bit.lshift(g, 16), bit.lshift(r, 8))
end
local function channels(word)
  return bit.band(bit.rshift(word, 8), 255),
         bit.band(bit.rshift(word, 16), 255),
         bit.band(bit.rshift(word, 24), 255)
end
print(channels(rgb_word(255, 128, 0)))   --> 255  128  0
```

`rgb_word(255, 128, 0)` is a negative number when the blue byte has its top bit set, which is how a register holds it.

See also: [bitwise operators](../language/05-operators.md#bitwise-operators), [the riscos library](../riscos/01-the-riscos-library.md).
