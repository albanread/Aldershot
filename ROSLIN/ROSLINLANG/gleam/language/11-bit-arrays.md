# Bit arrays

A bit array is a sequence of bits, usually a whole number of bytes. Gleam builds and takes apart bit arrays with the same syntax, `<<...>>`, which is how a program reads and writes binary file formats and network protocols. On the Erlang target a bit array is an Erlang bit string.

## Building

```gleam
<<1, 2, 3>>                         // three bytes
<<"GIF89a":utf8, 0>>                // six bytes of text, then a zero byte
<<640:size(16)-little>>             // two bytes, 128, 2
<<1:size(1), 0:size(7)>>            // one byte, 128
<<header:bits, body:bits>>          // two bit arrays joined
<<3.14:float>>                      // a 64-bit float
```

A bit array is a list of **segments**, each a value with options after `:`, joined by `-`.

## Segment options

| Option | Meaning |
|---|---|
| `int` | The value is an Int (the default for an Int value) |
| `float` | A Float, 64 bits unless sized 32 or 16 |
| `bits` | A bit array of any length |
| `bytes` | A bit array of whole bytes |
| `utf8`, `utf16`, `utf32` | A String, encoded |
| `utf8_codepoint`, `utf16_codepoint`, `utf32_codepoint` | A `UtfCodepoint`, encoded |
| `size(N)` | The size, in units; for an Int, in bits; for `bytes`, in bytes |
| `unit(N)` | The size of a unit in bits, 1 to 256 |
| `big`, `little`, `native` | The byte order; big by default |
| `signed`, `unsigned` | For Ints; unsigned by default |

An Int segment without a size is 8 bits. `N:size(S)` is also written `N:S`.

```gleam
<<0x1234:16>>                   // <<0x12, 0x34>>
<<-1:16-signed-little>>         // <<255, 255>>
<<"Grüße":utf8>>                // seven bytes
```

## Matching

The same syntax in a pattern takes a bit array apart, from the front:

```gleam
case packet {
  <<1, length:16, payload:bytes-size(length), rest:bits>> -> Data(payload, rest)
  <<2, _:bits>> -> Ping
  _ -> Unknown
}
```

A size in a pattern can use a variable bound earlier in the same pattern, as `length` is here, and arithmetic on such variables. The last segment can be `rest:bits` or `rest:bytes`, which matches the remainder. A `bytes` or `bits` segment elsewhere must have a size.

```gleam
pub fn png_size(data: BitArray) -> Result(#(Int, Int), Nil) {
  case data {
    <<0x89, "PNG":utf8, _:bytes-size(12), width:32, height:32, _:bits>> ->
      Ok(#(width, height))
    _ -> Error(Nil)
  }
}
```

A string prefix can be matched too: `<<"GET ":utf8, path:bytes>>`.

## Functions

The `gleam/bit_array` module provides functions for their sizes, slices, conversion to and from strings, Base 64 and Base 16. `gleam/bytes_tree` builds a large bit array from many pieces without copying. See [Bit arrays and trees](../library/07-bit-arrays-and-trees.md).

```gleam
bit_array.byte_size(<<1, 2, 3>>)                // 3
bit_array.to_string(<<"hi":utf8>>)              // Ok("hi")
bit_array.base16_encode(<<255, 1>>)             // "FF01"
```

## See also

- [Values and types](02-values-and-types.md#bitarray)
- [Case and patterns](05-case-and-patterns.md)
