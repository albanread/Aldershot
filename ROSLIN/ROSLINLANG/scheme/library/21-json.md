# JSON

The `json` module reads and writes JSON, the text format for data. It is MacScheme's library, shipped in the Scheme tree, and the Declaritive library uses it to describe windows. Load it with `(load-module 'json)`.

The table shows how JSON values map to Scheme data.

| JSON | Scheme, when read | Scheme, when written |
|---|---|---|
| object `{"a": 1}` | an association list with string keys, `(("a" . 1))` | an association list whose keys are strings or symbols |
| array `[1, 2]` | a vector, `#(1 2)` | a vector, or a list that is not an association list |
| string | a string | a string |
| number | a number, read with `string->number` | a number, as `display` writes it |
| `true`, `false` | `#t`, `#f` | `#t`, `#f` |
| `null` | the symbol `json:null` | `json:null` |

The empty list is written as `{}`, because it is an empty association list.

## Reading

### `json-read-string`

```scheme
(json-read-string text)
```

`json-read-string` parses the JSON text `text` and returns it as Scheme data. A JSON object becomes an association list whose keys are strings, in the order they appear. An array becomes a vector. Strings, numbers, `true` and `false` become strings, numbers and booleans, and `null` becomes the symbol `json:null`, the value of `json-null`.

Returns Scheme data.

```scheme
(load-module 'json)
(json-read-string "{\"name\": \"Ada\", \"langs\": [\"Scheme\", 1.5], \"x\": null}")
; => (("name" . "Ada") ("langs" . #("Scheme" 1.5)) ("x" . json:null))
```

Errors: Invalid text raises an error whose `who` is `json-read-string`, with a message such as `unterminated JSON string`, `unexpected JSON token`, `expected ':' in JSON object`, `invalid JSON number` or `unexpected trailing JSON data`.

See also: [`json-parse-string`](#json-parse-string), [`json-write`](#json-write), [`json-object-ref`](#json-object-ref).

### `json-parse-string`

```scheme
(json-parse-string text)
```

`json-parse-string` is another name for `json-read-string`.

Returns Scheme data.

```scheme
(json-parse-string "[1, 2, 3]")      ; => #(1 2 3)
```

See also: [`json-read-string`](#json-read-string).

### `json-read-file`

```scheme
(json-read-file path)
```

`json-read-file` reads the whole file at `path` and parses it as JSON.

Returns Scheme data.

```scheme
(json-read-file "/tmp/settings.json")
```

See also: [`json-read-string`](#json-read-string), [`json-write-file`](#json-write-file).

## Writing

### `json-write`

```scheme
(json-write value)
(json-write value port)
```

`json-write` writes `value` as JSON to `port`, or to the current output port. `json:null` is written as `null`, booleans as `true` and `false`, numbers as `display` writes them, strings with JSON escapes, vectors as arrays, association lists whose keys are strings or symbols as objects, and any other list as an array.

Returns an unspecified value.

```scheme
(json-write '((ok . #t) (items . #(1 2))))   ; prints {"ok":true,"items":[1,2]}
```

Errors: A value of another type, such as a procedure, raises `Exception in json-write: unsupported Scheme value for JSON output`. An empty list is an empty object, `{}`.

See also: [`json->string`](#json-string), [`json-write-file`](#json-write-file).

### `json->string`

```scheme
(json->string value)
```

`json->string` returns the JSON text that `json-write` would write for `value`. The Declaritive library writes window specifications with it.

Returns a string.

```scheme
(json->string (vector 1 "two" #f))   ; => "[1,\"two\",false]"
```

See also: [`json-write`](#json-write), [`node`](../riscos/04-declaritive-windows.md#node).

### `json-write-file`

```scheme
(json-write-file path value)
```

`json-write-file` writes `value` as JSON to the file at `path`, replacing the file if it exists.

Returns an unspecified value.

```scheme
(json-write-file "/tmp/out.json" '((version . 2)))
```

See also: [`json-read-file`](#json-read-file).

## Working with JSON data

### `json-null`

```scheme
json-null
```

`json-null` is a variable whose value, the symbol `json:null`, stands for JSON's `null`.

```scheme
(json->string (vector json-null))    ; => "[null]"
```

See also: [`json-null?`](#json-null-1).

### `json-null?`

```scheme
(json-null? value)
```

`json-null?` returns `#t` when `value` is `json:null`.

Returns `#t` or `#f`.

```scheme
(json-null? (json-read-string "null"))   ; => #t
```

See also: [`json-null`](#json-null).

### `json-object?`

```scheme
(json-object? value)
```

`json-object?` returns `#t` when `value` is a list of pairs whose cars are strings or symbols, which is the Scheme form of a JSON object. The empty list counts as an object.

Returns `#t` or `#f`.

```scheme
(json-object? '(("a" . 1)))          ; => #t
```

See also: [`json-array?`](#json-array), [`json-object-ref`](#json-object-ref).

### `json-array?`

```scheme
(json-array? value)
```

`json-array?` returns `#t` when `value` is a vector, the Scheme form of a JSON array.

Returns `#t` or `#f`.

```scheme
(json-array? '#(1 2))                 ; => #t
```

See also: [`json-object?`](#json-object).

### `json-object-ref`

```scheme
(json-object-ref object key)
(json-object-ref object key default)
```

`json-object-ref` returns the value under `key`, a string or symbol, in a JSON object. Keys are compared by name, so `'name` finds `"name"`.

Returns the value, or the default.

```scheme
(json-object-ref (json-read-string "{\"n\": 3}") 'n)   ; => 3
(json-object-ref '() "missing" 0)    ; => 0
```

Errors: A missing key without a default raises `Exception in json-object-ref: missing JSON key`, with the key.

See also: [`json-read-string`](#json-read-string).

### `json-key-name`

```scheme
(json-key-name key)
```

`json-key-name` returns a key's name as a string, which is the key itself for a string or the name of a symbol.

Returns a string.

```scheme
(json-key-name 'id)                  ; => "id"
```

Errors: Any other key raises `Exception in json-object-ref: object keys must be strings or symbols`.

See also: [`json-object-ref`](#json-object-ref).

### `json-object-entry?`

```scheme
(json-object-entry? entry)
```

`json-object-entry?` returns `#t` when `entry` is a pair whose car is a string or symbol, that is, one entry of a JSON object.

Returns `#t` or `#f`.

```scheme
(json-object-entry? '(a . 1))        ; => #t
```

See also: [`json-object?`](#json-object).

## Internal procedures

These procedures are internal parts of the library. They are defined at the top level, so they can be called, but most programs need only the ones above.

#### `json-whitespace?`

```scheme
(json-whitespace? char)
```

`json-whitespace?` returns `#t` for the characters JSON treats as white space: space, tab, newline and carriage return.

Returns `#t` or `#f`.

```scheme
(json-whitespace? #\tab)             ; => #t
```

See also: [`json-skip-whitespace`](#json-skip-whitespace).

#### `json-skip-whitespace`

```scheme
(json-skip-whitespace text index)
```

`json-skip-whitespace` returns the index of the first character of `text` at or after `index` that is not JSON white space.

Returns an index.

```scheme
(json-skip-whitespace "  x" 0)       ; => 2
```

See also: [`json-whitespace?`](#json-whitespace).

#### `json-hex-digit-value`

```scheme
(json-hex-digit-value char)
```

`json-hex-digit-value` returns the value of a hexadecimal digit character, 0 to 15.

Returns an exact integer.

```scheme
(json-hex-digit-value #\F)           ; => 15
```

Errors: Another character raises `invalid hex digit in unicode escape`.

See also: [`json-read-hex4`](#json-read-hex4).

#### `json-read-hex4`

```scheme
(json-read-hex4 text index)
```

`json-read-hex4` reads the four hexadecimal digits at `index` and returns a pair of their value and the index after them.

Returns a pair.

```scheme
(json-read-hex4 "00e9" 0)            ; => (233 . 4)
```

See also: [`json-read-unicode-escape`](#json-read-unicode-escape).

#### `json-read-unicode-escape`

```scheme
(json-read-unicode-escape text index)
```

`json-read-unicode-escape` reads the digits of a `\u` escape at `index`, joining a surrogate pair into one code point when a second escape follows, and returns a pair of the code point and the next index.

Returns a pair.

```scheme
(json-read-unicode-escape "d83d\\ude00" 0)   ; => (128512 . 10)
```

See also: [`json-read-hex4`](#json-read-hex4).

#### `json-write-unicode-char`

```scheme
(json-write-unicode-char codepoint port)
```

`json-write-unicode-char` writes the character with the given code point to `port`.

Returns an unspecified value.

```scheme
(json-write-unicode-char 233 (current-output-port))   ; prints é
```

See also: [`json-read-unicode-escape`](#json-read-unicode-escape).

#### `json-read-string-value`

```scheme
(json-read-string-value text index)
```

`json-read-string-value` reads the JSON string that starts at `index` and returns a pair of the Scheme string and the index after it.

Returns a pair.

```scheme
(json-read-string-value "\"hi\"" 0)  ; => ("hi" . 4)
```

See also: [`json-read-value`](#json-read-value).

#### `json-delimiter?`

```scheme
(json-delimiter? text index)
```

`json-delimiter?` returns `#t` when `index` is at the end of `text`, or at white space, a comma, `]` or `}`, which are the places where a JSON number or literal ends.

Returns `#t` or `#f`.

```scheme
(json-delimiter? "1,2" 1)            ; => #t
```

See also: [`json-read-number-value`](#json-read-number-value).

#### `json-read-number-value`

```scheme
(json-read-number-value text index)
```

`json-read-number-value` reads the JSON number at `index`, up to the next delimiter, with `string->number`, and returns a pair of the number and the next index.

Returns a pair.

```scheme
(json-read-number-value "12.5," 0)   ; => (12.5 . 4)
```

See also: [`json-read-value`](#json-read-value).

#### `json-read-literal`

```scheme
(json-read-literal text index literal value)
```

`json-read-literal` checks that `literal`, such as `"true"`, appears at `index`, and returns a pair of `value` and the index after it.

Returns a pair.

```scheme
(json-read-literal "true" 0 "true" #t)   ; => (#t . 4)
```

See also: [`json-read-value`](#json-read-value).

#### `json-read-array-value`

```scheme
(json-read-array-value text index)
```

`json-read-array-value` reads the JSON array that starts at `index` and returns a pair of the vector and the next index.

Returns a pair.

```scheme
(json-read-array-value "[1]" 0)      ; => (#(1) . 3)
```

See also: [`json-read-value`](#json-read-value).

#### `json-read-object-value`

```scheme
(json-read-object-value text index)
```

`json-read-object-value` reads the JSON object that starts at `index` and returns a pair of the association list and the next index.

Returns a pair.

```scheme
(json-read-object-value "{\"a\":1}" 0)   ; => ((("a" . 1)) . 7)
```

See also: [`json-read-value`](#json-read-value).

#### `json-read-value`

```scheme
(json-read-value text index)
```

`json-read-value` reads any JSON value at `index`, after white space, and returns a pair of the value and the next index.

Returns a pair.

```scheme
(json-read-value " 7" 0)             ; => (7 . 2)
```

See also: [`json-read-string`](#json-read-string).

#### `json-escape-string`

```scheme
(json-escape-string text port)
```

`json-escape-string` writes the characters of `text` to `port` with JSON's escapes: `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t`, and `\u` with four hexadecimal digits for other control characters.

Returns an unspecified value.

```scheme
(json-escape-string "a\"b" (current-output-port))   ; prints a\"b
```

See also: [`json-write`](#json-write).

#### `json-write-array`

```scheme
(json-write-array vector port)
```

`json-write-array` writes a vector as a JSON array to `port`.

Returns an unspecified value.

```scheme
(json-write-array '#(1 2) (current-output-port))   ; prints [1,2]
```

See also: [`json-write`](#json-write).

#### `json-write-object`

```scheme
(json-write-object alist port)
```

`json-write-object` writes an association list as a JSON object to `port`.

Returns an unspecified value.

```scheme
(json-write-object '((a . 1)) (current-output-port))   ; prints {"a":1}
```

See also: [`json-write`](#json-write).

#### `json-write-list-as-array`

```scheme
(json-write-list-as-array list port)
```

`json-write-list-as-array` writes a list that is not an object as a JSON array to `port`.

Returns an unspecified value.

```scheme
(json-write-list-as-array '(1 2) (current-output-port))   ; prints [1,2]
```

See also: [`json-write`](#json-write).
