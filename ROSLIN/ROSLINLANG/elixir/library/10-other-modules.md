# Other modules

This chapter describes other modules of Elixir's standard library that many programs use: `Regex`, `JSON`, `Base`, `URI`, `OptionParser`, `Logger`, `Version`, `Code`, `StringIO` and `Bitwise`, and how Erlang's modules are called.

## Regex

`~r/pattern/flags` creates a regular expression in Perl's syntax, compiled by Erlang's `re`.

| Function | Returns |
|---|---|
| `Regex.match?(re, s)`, `s =~ re` | Whether it matches |
| `Regex.run(re, s, opts)` | The first match and its groups, or `nil` |
| `Regex.scan(re, s, opts)` | Every match |
| `Regex.named_captures(re, s)` | A map of named groups, `(?<name>...)` |
| `Regex.replace(re, s, replacement)` | The matches replaced; `\\1` names a group |
| `Regex.split(re, s, opts)` | The parts between matches |
| `Regex.escape(s)` | `s` with its special characters escaped |

| Flag | Meaning |
|---|---|
| `i` | Ignores case |
| `u` | Unicode: `\w` and the like match letters beyond ASCII |
| `m` | `^` and `$` match at line ends |
| `s` | `.` matches line ends too |
| `x` | White space and `#` comments in the pattern are ignored |

```elixir
Regex.named_captures(~r/(?<y>\d{4})-(?<m>\d{2})/, "2026-11")   # %{"m" => "11", "y" => "2026"}
Regex.replace(~r/\s+/, "a   b  c", " ")                         # "a b c"
```

## JSON

Elixir has had its own JSON module since 1.18:

| Function | Returns |
|---|---|
| `JSON.encode!(term)`, `JSON.encode_to_iodata!(term)` | JSON text |
| `JSON.decode(text)`, `JSON.decode!(text)` | `{:ok, term}` or `{:error, reason}`; or the term or `JSON.DecodeError` |

Objects decode to maps with string keys, arrays to lists and `null` to `nil`. Structs are encoded when they derive or implement `JSON.Encoder`.

```elixir
JSON.encode!(%{name: "Ada", langs: ["Elixir"]})   # "{\"langs\":[\"Elixir\"],\"name\":\"Ada\"}"
JSON.decode!(~s({"port": 8086}))                   # %{"port" => 8086}
```

## Base

| Function | Returns |
|---|---|
| `Base.encode16(data, case: :lower)`, `Base.decode16(text)` | Hexadecimal |
| `Base.encode64(data)`, `Base.decode64(text)` | Base 64 |
| `Base.url_encode64(data, padding: false)`, `Base.url_decode64(text)` | URL-safe Base 64 |
| `Base.encode32/2`, `Base.decode32/2` | Base 32 |

## URI

| Function | Returns |
|---|---|
| `URI.parse(text)`, `URI.new(text)` | A `%URI{}`: `scheme`, `host`, `port`, `path`, `query`, `fragment`, `userinfo` |
| `URI.to_string(uri)` | The text |
| `URI.decode_query(q)`, `URI.encode_query(map)` | A query string, and back |
| `URI.encode(s)`, `URI.decode(s)`, `URI.encode_www_form(s)` | Percent escapes |
| `URI.merge(base, rel)` | A relative URI resolved |

## OptionParser

`OptionParser.parse/2` reads command-line arguments, for scripts and escripts:

```elixir
{opts, args, invalid} =
  OptionParser.parse(System.argv(), strict: [verbose: :boolean, count: :integer], aliases: [v: :verbose])

# report -v --count 3 a.txt  gives  {[verbose: true, count: 3], ["a.txt"], []}
```

## Logger

```elixir
require Logger
Logger.info("started on port #{port}")
Logger.warning("disc nearly full", free: free)
Logger.error("cannot write #{path}: #{inspect(reason)}")
Logger.debug(fn -> "expensive #{inspect(big)}" end)
```

The levels, from most to least serious, are `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info` and `debug`. `Logger.configure(level: :info)` sets the level. Logger writes through Erlang's `logger`, to standard output by default, which under ROSLIN's service manager is the service's log. Elixir 1.20 deprecates `Logger.enable/1` and `Logger.disable/1` in favour of `Logger.put_process_level/2` and `Logger.delete_process_level/1`, and the `*_backend` functions in favour of handlers.

## Version

`Version.parse/1` and `Version.match?/2` read and compare semantic versions. For example, `Version.match?("1.20.5", "~> 1.20")` is `true`.

## Code

| Function | Does |
|---|---|
| `Code.eval_string(text)` | Evaluates Elixir text |
| `Code.require_file(path)`, `Code.compile_file(path)` | Loads a file |
| `Code.ensure_loaded(mod)`, `Code.ensure_compiled(mod)` | Makes sure a module is available |
| `Code.format_string!(text)` | Formats source, as `mix format` does |
| `Code.fetch_docs(mod)` | A module's documentation |

## StringIO

This is a process that acts as an I/O device over a string, for testing code that writes:

```elixir
{:ok, dev} = StringIO.open("")
IO.write(dev, "hello")
StringIO.contents(dev)        # {"", "hello"}
```

## Bitwise

`import Bitwise` provides `band/2`, `bor/2`, `bxor/2`, `bnot/1`, `bsl/2`, `bsr/2` and their operators.

## Erlang's modules

Every module of OTP in `!Erlang` is called from Elixir by its atom: `:lists.seq(1, 5)`, `:crypto.hash(:sha256, "abc")`, `:gen_tcp.listen(0, opts)`, `:ets.new(:t, [:set])`. Erlang strings are charlists, so pass `~c"text"` where an Erlang function expects one. The Erlang manual describes OTP.

```elixir
:crypto.hash(:sha256, "abc") |> Base.encode16()
:timer.tc(fn -> :lists.sum(:lists.seq(1, 1_000_000)) end)
```
