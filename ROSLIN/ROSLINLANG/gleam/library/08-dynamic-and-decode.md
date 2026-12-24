# Dynamic data and decoding

Some values reach a Gleam program without a type the compiler knows: a term from Erlang code that may be anything, a message whose kind is not fixed, or JSON from the network. Such a value has the type `Dynamic`. The module `gleam/dynamic/decode` turns a `Dynamic` into a typed value by checking its shape, and reports exactly where it does not fit. This chapter describes both modules.

## gleam/dynamic

`Dynamic` is a value of unknown type. `gleam/dynamic` creates one from a known value, mainly for tests, and reports what kind of value one is:

| Function | Returns |
|---|---|
| `classify(data: Dynamic) -> String` | The kind of value, such as `"Int"`, `"String"`, `"List"`, `"Dict"` |
| `bool(a)`, `string(a)`, `float(a)`, `int(a)`, `bit_array(a)`, `nil()` | A `Dynamic` holding the value |
| `list(a: List(Dynamic)) -> Dynamic` | A list |
| `array(a: List(Dynamic)) -> Dynamic` | An Erlang tuple of the elements |
| `properties(entries: List(#(Dynamic, Dynamic))) -> Dynamic` | An Erlang map |

An external function that returns any Erlang term is declared as returning `Dynamic`.

## gleam/dynamic/decode

A `Decoder(t)` describes how to read a `t` from a `Dynamic`. `decode.run` applies it:

```gleam
pub fn run(data: Dynamic, decoder: Decoder(t)) -> Result(t, List(DecodeError))
```

A `DecodeError` is `DecodeError(expected: String, found: String, path: List(String))`, which records what was expected, what was found, and where.

### Decoders for simple values

| Decoder | Reads |
|---|---|
| `decode.int` | An Int |
| `decode.float` | A Float |
| `decode.string` | A String (a UTF-8 binary) |
| `decode.bool` | `true` or `false` |
| `decode.bit_array` | A bit array |
| `decode.dynamic` | Anything, unchanged |
| `decode.list(of inner)` | A list, each element by `inner` |
| `decode.dict(key, value)` | A map |
| `decode.optional(inner)` | `None` for Erlang's `nil`, `null` or `undefined`, else `Some` by `inner` |

### Records

`decode.field` reads a field of a map by its key and passes it to the rest of the decoder. With `use`, this reads as a sequence:

```gleam
import gleam/dynamic/decode

pub type Person {
  Person(name: String, born: Int, tags: List(String))
}

fn person_decoder() -> decode.Decoder(Person) {
  use name <- decode.field("name", decode.string)
  use born <- decode.field("born", decode.int)
  use tags <- decode.optional_field("tags", [], decode.list(decode.string))
  decode.success(Person(name:, born:, tags:))
}

decode.run(data, person_decoder())
// Ok(Person("Ada", 1815, [])), or Error([DecodeError("Int", "String", ["born"])])
```

| Function | Does |
|---|---|
| `field(field_name, field_decoder, next)` | Reads a key that must be present |
| `optional_field(key, default, field_decoder, next)` | Reads a key that may be absent, using `default` instead |
| `subfield(field_path: List(name), field_decoder, next)` | Reads a key inside nested maps |
| `at(path: List(segment), inner)` | A decoder for the value at a path |
| `optionally_at(path, default, inner)` | The same, with a default |
| `success(data: t)` | A decoder that returns `data`, which ends a sequence |
| `failure(placeholder: a, expected name: String)` | A decoder that fails |

The key can be of any type: a string for decoded JSON, an atom for an Erlang map with atom keys, or an Int for a tuple's position.

### Combining decoders

| Function | Does |
|---|---|
| `map(decoder, transformer)` | Transforms the value |
| `map_errors(decoder, transformer)` | Transforms the errors |
| `then(decoder, next: fn(a) -> Decoder(b))` | Chooses the next decoder from what was read |
| `one_of(first, or alternatives)` | The first decoder that succeeds |
| `collapse_errors(decoder, name)` | Replaces all errors with one, naming what was expected |
| `recursive(inner: fn() -> Decoder(a))` | A decoder that refers to itself, for trees |
| `new_primitive_decoder(name, decoding_function)` | A decoder for your own kind of value |

```gleam
/// A shape from {"kind": "circle", "r": 1.0} or {"kind": "square", "side": 2.0}.
fn shape_decoder() -> decode.Decoder(Shape) {
  use kind <- decode.field("kind", decode.string)
  case kind {
    "circle" -> {
      use r <- decode.field("r", decode.float)
      decode.success(Circle(r))
    }
    "square" -> {
      use side <- decode.field("side", decode.float)
      decode.success(Square(side))
    }
    _ -> decode.failure(Circle(0.0), "Shape")
  }
}
```

## Where dynamic values come from

| Source | How |
|---|---|
| An Erlang function of unknown result | An external declared as returning `Dynamic` |
| A message that is not from a typed subject | `process.select_other`, in `gleam_erlang` |
| JSON | The package `gleam_json` parses text to `Dynamic`, or Erlang's `json:decode/1` through an external |
| A term read from disc | Erlang's `binary_to_term/1` through an external |

Decode at the edge of the program, once, and pass typed values inward.
