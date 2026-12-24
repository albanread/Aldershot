# Other modules

This chapter describes modules of `stdlib`, `kernel` and `crypto` that many programs use: `json`, `re`, `rand`, `crypto`, `base64`, `zlib`, `zip` and `logger`.

## json

`json` encodes terms as JSON text and decodes JSON into terms.

| Function | Returns |
|---|---|
| `json:encode(Term)` | The JSON text, as an iolist |
| `json:decode(Binary)` | The term |
| `json:format(Term)` | Indented JSON text |
| `json:decode(Binary, Acc, Decoders)` | A term built by the program's own decoders |

| JSON | Erlang, when decoding |
|---|---|
| object | map with binary keys |
| array | list |
| string | binary |
| number | integer or float |
| `true`, `false` | `true`, `false` |
| `null` | `null` |

When encoding, atoms other than `true`, `false` and `null` become strings, and map keys may be binaries, atoms or integers.

```erlang
Bin = iolist_to_binary(json:encode(#{name => <<"Ada">>, langs => [<<"Erlang">>]})),
% <<"{\"langs\":[\"Erlang\"],\"name\":\"Ada\"}">>
#{<<"name">> := Name} = json:decode(Bin).
```

## re

`re` matches Perl-style regular expressions, using PCRE2.

| Function | Returns |
|---|---|
| `re:run(Subject, Regex)`, `re:run(Subject, Regex, Options)` | `{match, Captured}` or `nomatch` |
| `re:replace(Subject, Regex, Replacement, Options)` | The subject with matches replaced |
| `re:split(Subject, Regex, Options)` | The parts between matches |
| `re:compile(Regex, Options)` | `{ok, MP}`, a compiled expression to reuse |

Useful options are `{capture, all_but_first, binary}` to get the groups as binaries, `global` for every match, `caseless`, `unicode`, and `{return, binary}` for `replace` and `split`.

```erlang
re:run("2026-11-22", "(\\d+)-(\\d+)-(\\d+)", [{capture, all_but_first, list}])
% {match,["2026","11","22"]}
re:replace("a  b   c", "\\s+", " ", [global, {return, list}])
% "a b c"
```

## rand

| Function | Returns |
|---|---|
| `rand:uniform()` | A float from 0.0 to 1.0 |
| `rand:uniform(N)` | An integer from 1 to N |
| `rand:normal()` | A float from the normal distribution |
| `rand:bytes(N)` | N random bytes |
| `rand:shuffle(List)` | The list in a random order, new in OTP 29 |
| `rand:seed(Alg, Seed)` | Seeds the process's generator, to repeat a sequence |

The generator's state is kept in the process dictionary, so each process has its own. `rand` is not suitable for keys or tokens. Use `crypto:strong_rand_bytes/1` for those.

## crypto

`crypto` provides hashes, message authentication codes, ciphers and secure random bytes, from OpenSSL linked into the emulator.

| Function | Returns |
|---|---|
| `crypto:hash(Type, Data)` | A digest: `sha256`, `sha512`, `sha3_256`, `blake2b`, `md5` |
| `crypto:mac(hmac, Hash, Key, Data)` | An HMAC |
| `crypto:strong_rand_bytes(N)` | N bytes from the system's secure generator |
| `crypto:crypto_one_time(Cipher, Key, IV, Data, Encrypt)` | Data enciphered or deciphered in one step |
| `crypto:crypto_one_time_aead(Cipher, Key, IV, Data, AAD, Encrypt)` | The same with an authenticated cipher, such as `aes_256_gcm` |
| `crypto:info_lib()` | The OpenSSL version |

```erlang
binary:encode_hex(crypto:hash(sha256, <<"abc">>))
% <<"BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD">>
```

`public_key` reads and writes keys and certificates, and signs and verifies.

## base64

| Function | Returns |
|---|---|
| `base64:encode(Data)`, `base64:encode(Data, #{mode => urlsafe, padding => false})` | Base 64 text |
| `base64:decode(Text)`, `base64:decode(Text, Options)` | The bytes |

## Compression

| Module | Provides |
|---|---|
| `zlib` | `zlib:gzip/1`, `zlib:gunzip/1`, `zlib:compress/1`, `zlib:uncompress/1`, and streaming |
| `zstd` | Zstandard compression, in `stdlib` |
| `zip` | `zip:zip/2,3`, `zip:unzip/1,2`, `zip:list_dir/1`: Zip archives |
| `erl_tar` | `erl_tar:create/2,3`, `erl_tar:extract/1,2`: tar archives, optionally compressed |

## logger

`logger` is OTP's logging facility. A program logs events at a level, and handlers write them out.

```erlang
logger:info("started with ~p files", [N]),
logger:warning("disc nearly full: ~p%", [Pct]),
logger:error(#{what => copy_failed, file => Path, reason => Why}).
```

The levels, from most to least serious, are `emergency`, `alert`, `critical`, `error`, `warning`, `notice`, `info` and `debug`. Events below the primary level, `notice` by default, are discarded.

| Function | Does |
|---|---|
| `logger:set_primary_config(level, Level)` | Changes the level |
| `logger:set_module_level(Mod, Level)` | Changes it for one module |
| `logger:add_handler(Id, Module, Config)` | Adds a handler, such as `logger_std_h` writing to a file |
| `logger:get_config()` | The configuration |

The default handler writes to standard output. Under ROSLIN's service manager, a service's standard output is its log, so `logger` and `io:format` both write to it; see [Writing a service](../riscos/04-writing-a-service.md#its-log).

The emulator flag `-kernel logger_level debug` sets the level from the command line.

## Other modules worth knowing

| Module | Provides |
|---|---|
| `uri_string` | Parses and builds URIs, and their queries |
| `filelib`, `filename` | See [Files](06-files.md) |
| `erl_scan`, `erl_parse`, `erl_eval` | Reads and evaluates Erlang code at run time |
| `beam_lib` | Reads BEAM files |
| `dbg` | Traces calls and messages in a running system |
| `observer_backend` | Process and memory figures for tools; the graphical observer, and `etop` with it, are not in `!Erlang` |
| `edoc` | Documentation from comments |
| `eunit`, `common_test` | Tests |
