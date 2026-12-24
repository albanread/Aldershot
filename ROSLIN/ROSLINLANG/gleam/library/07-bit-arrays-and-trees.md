# Bit arrays and trees

`gleam/bit_array` contains functions for bit arrays. `gleam/bytes_tree` and `gleam/string_tree` build large bit arrays and strings from many pieces without copying them, in the way that Erlang builds output as iolists. The syntax for writing and matching bit arrays is described in [Bit arrays](../language/11-bit-arrays.md).

## gleam/bit_array

| Function | Returns |
|---|---|
| `from_string(x: String) -> BitArray` | The string's UTF-8 bytes |
| `to_string(bits: BitArray) -> Result(String, Nil)` | A string, if the bytes are valid UTF-8 |
| `is_utf8(bits: BitArray) -> Bool` | Whether they are |
| `byte_size(x: BitArray) -> Int` | The number of bytes, rounded up |
| `bit_size(x: BitArray) -> Int` | The number of bits |
| `append(to first: BitArray, suffix second: BitArray) -> BitArray` | The two joined |
| `concat(bit_arrays: List(BitArray)) -> BitArray` | All joined |
| `slice(from string: BitArray, at position: Int, take length: Int) -> Result(BitArray, Nil)` | `length` bytes from `position`; a negative length takes bytes before it |
| `starts_with(bits: BitArray, prefix: BitArray) -> Bool` | Whether it begins with `prefix` |
| `pad_to_bytes(data: BitArray) -> BitArray` | Padded with zero bits to a whole byte |
| `compare(a: BitArray, with b: BitArray) -> Order` | Their order |
| `base64_encode(input: BitArray, padding: Bool) -> String` | Base 64 text, with or without `=` padding |
| `base64_decode(encoded: String) -> Result(BitArray, Nil)` | The bytes |
| `base64_url_encode(input, padding)`, `base64_url_decode(encoded)` | The URL-safe form |
| `base16_encode(input: BitArray) -> String` | Hexadecimal, in capitals |
| `base16_decode(input: String) -> Result(BitArray, Nil)` | The bytes |
| `inspect(input: BitArray) -> String` | The bytes as Gleam source, `<<1, 2>>` |

```gleam
bit_array.from_string("hi")               // <<104, 105>>
bit_array.base64_encode(<<"hi":utf8>>, True)   // "aGk="
bit_array.slice(<<1, 2, 3, 4>>, 1, 2)     // Ok(<<2, 3>>)
```

## gleam/bytes_tree

A `BytesTree` is a bit array that is still in pieces. Adding a piece takes constant time, and the pieces are joined only when the tree is converted to a bit array, or written out by a function that takes iodata, such as a socket's send. Its type is opaque.

| Function | Returns |
|---|---|
| `new() -> BytesTree` | An empty tree |
| `from_bit_array(bits: BitArray) -> BytesTree`, `from_string(string: String) -> BytesTree`, `from_string_tree(tree) -> BytesTree` | A tree of one piece |
| `append(to first: BytesTree, suffix second: BitArray) -> BytesTree` | With a piece at the end |
| `prepend(to second: BytesTree, prefix first: BitArray) -> BytesTree` | With a piece at the start |
| `append_string(to first, suffix second: String)`, `prepend_string(to second, prefix first: String)` | The same, for strings |
| `append_tree(to first, suffix second: BytesTree)`, `prepend_tree(to second, prefix first: BytesTree)` | The same, for trees |
| `concat(trees: List(BytesTree)) -> BytesTree`, `concat_bit_arrays(bits: List(BitArray)) -> BytesTree` | Pieces joined |
| `to_bit_array(tree: BytesTree) -> BitArray` | The whole, as one bit array |
| `byte_size(tree: BytesTree) -> Int` | Its size |

```gleam
import gleam/bytes_tree

let response =
  bytes_tree.from_string("HTTP/1.0 200 OK\r\n")
  |> bytes_tree.append_string("Content-Type: text/plain\r\n\r\n")
  |> bytes_tree.append(body)
```

On the Erlang target a `BytesTree` is an iolist, so an external Erlang function that writes iodata, such as `gen_tcp:send/2` or `file:write/2`, can take one directly.

## gleam/string_tree

A `StringTree` does the same for text.

| Function | Returns |
|---|---|
| `new() -> StringTree`, `from_string(string) -> StringTree`, `from_strings(strings: List(String)) -> StringTree` | A tree |
| `append(to tree, suffix second: String)`, `prepend(to tree, prefix prefix: String)` | With text at the end or start |
| `append_tree`, `prepend_tree`, `concat(trees)`, `join(trees, with sep: String)` | Trees joined |
| `to_string(tree: StringTree) -> String` | The whole text |
| `byte_size(tree) -> Int`, `is_empty(tree) -> Bool` | Its size; whether it is empty |
| `lowercase(tree)`, `uppercase(tree)`, `reverse(tree)` | The text changed |
| `split(tree, on pattern: String) -> List(StringTree)` | The parts |
| `replace(in tree, each pattern, with substitute) -> StringTree` | With every pattern replaced |
| `is_equal(a, b) -> Bool` | Whether they contain the same text; `==` may not report this for trees built differently |

```gleam
import gleam/string_tree

let page =
  ["<ul>", ..list.map(items, fn(i) { "<li>" <> i <> "</li>" })]
  |> string_tree.from_strings
  |> string_tree.append("</ul>")
  |> string_tree.to_string
```
