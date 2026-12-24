# CSV

The `csv` module writes comma-separated values (CSV), which are rows of fields, one row to a line, as spreadsheets read them. It is MacScheme's library, shipped in the Scheme tree. It writes CSV but does not read it. Load it with `(load-module 'csv)`.

A row is a list of field values. `#f` is written as an empty field, and other values as `display` writes them. A field is quoted when it contains a comma, a double quote or a line break, or starts or ends with a space or tab. Lines end with `"\r\n"` unless another ending is given.

```scheme
(load-module 'csv)
(csv-write-rows-to-file "/tmp/squares.csv"
  (cons '("n" "square") (map (lambda (n) (list n (* n n))) (iota 5))))
```

## Rows as lists

### `csv-row->string`

```scheme
(csv-row->string row)
```

`csv-row->string` returns one line of comma-separated values (CSV) for the list `row`, without a line ending. A field that contains a comma, a double quote, a line break, or white space at either end is enclosed in double quotes, with its quotes doubled. `#f` becomes an empty field, and other values are written as `display` writes them.

Returns a string.

```scheme
(load-module 'csv)
(csv-row->string '("Ada" 36 "London, UK" #f))   ; => "Ada,36,\"London, UK\","
```

See also: [`csv-write-row`](#csv-write-row), [`csv-rows->string`](#csv-rows-string).

### `csv-write-row`

```scheme
(csv-write-row row)
(csv-write-row row port)
```

`csv-write-row` writes one CSV line for `row` to `port`, or the current output port, without a line ending.

Returns an unspecified value.

```scheme
(csv-write-row '(1 2 3))             ; prints 1,2,3
```

See also: [`csv-row->string`](#csv-row-string), [`csv-write-rows`](#csv-write-rows).

### `csv-write-rows`

```scheme
(csv-write-rows rows)
(csv-write-rows rows port)
(csv-write-rows rows port newline)
```

`csv-write-rows` writes each list of `rows` as a CSV line, each followed by `newline`, which is `"\r\n"` by default, to `port` or the current output port.

Returns an unspecified value.

```scheme
(csv-write-rows '((a b) (1 2)) (current-output-port) "\n")
```

See also: [`csv-rows->string`](#csv-rows-string), [`csv-write-rows-to-file`](#csv-write-rows-to-file).

### `csv-rows->string`

```scheme
(csv-rows->string rows)
(csv-rows->string rows newline)
```

`csv-rows->string` returns the CSV text for `rows`, each line ended by `newline`, `"\r\n"` by default.

Returns a string.

```scheme
(csv-rows->string '(("x" "y") (1 2)) "\n")   ; => "x,y\n1,2\n"
```

See also: [`csv-write-rows`](#csv-write-rows).

### `csv-write-rows-to-file`

```scheme
(csv-write-rows-to-file path rows)
(csv-write-rows-to-file path rows newline)
```

`csv-write-rows-to-file` writes the CSV text for `rows` to the file at `path`, replacing it if it exists.

Returns an unspecified value.

```scheme
(csv-write-rows-to-file "/tmp/table.csv" '(("n" "square") (1 1) (2 4)))
```

See also: [`csv-write-rows`](#csv-write-rows).

## Rows as association lists

### `csv-write-alists`

```scheme
(csv-write-alists rows)
(csv-write-alists rows headers)
(csv-write-alists rows headers port)
(csv-write-alists rows headers port newline)
(csv-write-alists rows headers port newline header?)
```

`csv-write-alists` writes a list of association lists as CSV. `headers` names the columns, in order. By default they are every key found in the rows, in the order first seen. A header line is written first unless `header?` is `#f`. A row without a key has an empty field.

Returns an unspecified value.

```scheme
(csv-write-alists '(((name . "Ada") (age . 36)) ((name . "Alan"))))
; prints name,age then Ada,36 then Alan,
```

See also: [`csv-alists->string`](#csv-alists-string), [`csv-infer-headers`](#csv-infer-headers).

### `csv-alists->string`

```scheme
(csv-alists->string rows)
(csv-alists->string rows headers)
(csv-alists->string rows headers newline)
(csv-alists->string rows headers newline header?)
```

`csv-alists->string` returns the text `csv-write-alists` would write.

Returns a string.

```scheme
(csv-alists->string '(((a . 1))) '(a) "\n")   ; => "a\n1\n"
```

See also: [`csv-write-alists`](#csv-write-alists).

### `csv-write-alists-to-file`

```scheme
(csv-write-alists-to-file path rows)
(csv-write-alists-to-file path rows headers)
(csv-write-alists-to-file path rows headers newline)
(csv-write-alists-to-file path rows headers newline header?)
```

`csv-write-alists-to-file` writes the text `csv-write-alists` would write to the file at `path`, replacing it.

Returns an unspecified value.

```scheme
(csv-write-alists-to-file "/tmp/people.csv" people)
```

See also: [`csv-write-alists`](#csv-write-alists).

### `csv-infer-headers`

```scheme
(csv-infer-headers rows)
```

`csv-infer-headers` returns the names of every key found in a list of association lists, as strings, in the order first seen.

Returns a list of strings.

```scheme
(csv-infer-headers '(((a . 1)) ((b . 2) (a . 3))))   ; => ("a" "b")
```

See also: [`csv-write-alists`](#csv-write-alists).

### `csv-alists->rows`

```scheme
(csv-alists->rows rows headers)
```

`csv-alists->rows` converts a list of association lists into a list of value lists, with one value for each header and `#f` where a row lacks the key.

Returns a list of lists.

```scheme
(csv-alists->rows '(((a . 1))) '("a" "b"))   ; => ((1 #f))
```

See also: [`csv-write-alists`](#csv-write-alists).

## Query results

### `csv-write-query-result`

```scheme
(csv-write-query-result result)
(csv-write-query-result result headers port newline header?)
```

`csv-write-query-result` writes a database query result as CSV. A result is an association list with `columns`, a list of association lists each with a `name`, and `rows`, a list of lists. This is the form MacScheme's database libraries return. Those libraries are not part of `!Scheme`, but results of the same shape can be written.

Returns an unspecified value.

```scheme
(csv-write-query-result '((columns ((name . "id")) ((name . "v"))) (rows (1 "a") (2 "b"))))
```

See also: [`csv-query-result->string`](#csv-query-result-string).

### `csv-query-result->string`

```scheme
(csv-query-result->string result)
(csv-query-result->string result headers newline header?)
```

`csv-query-result->string` returns the text `csv-write-query-result` would write.

Returns a string.

```scheme
(csv-query-result->string '((columns ((name . "id"))) (rows (1))))   ; => "id\r\n1\r\n"
```

See also: [`csv-write-query-result`](#csv-write-query-result).

### `csv-write-query-result-to-file`

```scheme
(csv-write-query-result-to-file path result)
(csv-write-query-result-to-file path result headers newline header?)
```

`csv-write-query-result-to-file` writes the text `csv-write-query-result` would write to the file at `path`, replacing it.

Returns an unspecified value.

```scheme
(csv-write-query-result-to-file "/tmp/q.csv" result)
```

See also: [`csv-write-query-result`](#csv-write-query-result).

### `csv-query-result-columns`

```scheme
(csv-query-result-columns result)
```

`csv-query-result-columns` returns the `columns` of a query result, or `()`.

Returns a list.

```scheme
(csv-query-result-columns '((columns ((name . "id")))))   ; => (((name . "id")))
```

See also: [`csv-query-result-headers`](#csv-query-result-headers).

### `csv-query-result-rows`

```scheme
(csv-query-result-rows result)
```

`csv-query-result-rows` returns the `rows` of a query result, or `()`.

Returns a list.

```scheme
(csv-query-result-rows '((rows (1) (2))))   ; => ((1) (2))
```

See also: [`csv-query-result-columns`](#csv-query-result-columns).

### `csv-query-result-headers`

```scheme
(csv-query-result-headers result)
```

`csv-query-result-headers` returns the names of a query result's columns.

Returns a list of strings.

```scheme
(csv-query-result-headers '((columns ((name . "id")) ((name . "v")))))   ; => ("id" "v")
```

See also: [`csv-query-result-columns`](#csv-query-result-columns).

## Internal procedures

#### `csv-alist-ref`

```scheme
(csv-alist-ref row header default)
```

`csv-alist-ref` returns the value under `header` in an association-list row, comparing keys by name, or `default`.

Returns the value, or the default.

```scheme
(csv-alist-ref '((a . 1)) "a" #f)    ; => 1
```

See also: [`csv-alists->rows`](#csv-alists-rows).

#### `csv-header-name`

```scheme
(csv-header-name header)
```

`csv-header-name` returns a header's name as a string, which is the header itself for a string, the name of a symbol, or the text of any other value.

Returns a string.

```scheme
(csv-header-name 'age)               ; => "age"
```

See also: [`csv-infer-headers`](#csv-infer-headers).

#### `csv-key-matches?`

```scheme
(csv-key-matches? key name)
```

`csv-key-matches?` returns `#t` when a row's key, a string, symbol or other value, has the name `name`.

Returns `#t` or `#f`.

```scheme
(csv-key-matches? 'a "a")            ; => #t
```

See also: [`csv-alist-ref`](#csv-alist-ref).

#### `csv-value->string`

```scheme
(csv-value->string value)
```

`csv-value->string` returns the text of a CSV field, which is `""` for `#f`, the value itself for a string, or what `display` writes for anything else.

Returns a string.

```scheme
(csv-value->string 3/4)              ; => "3/4"
```

See also: [`csv-escape-field`](#csv-escape-field).

#### `csv-escape-field`

```scheme
(csv-escape-field value)
```

`csv-escape-field` returns the text of one CSV field, quoted when it needs quoting.

Returns a string.

```scheme
(csv-escape-field "say \"hi\"")      ; => "\"say \"\"hi\"\"\""
```

See also: [`csv-needs-quoting?`](#csv-needs-quoting).

#### `csv-needs-quoting?`

```scheme
(csv-needs-quoting? text)
```

`csv-needs-quoting?` returns `#t` when a field's text contains a comma, a double quote, a line break, or starts or ends with a space or tab.

Returns `#t` or `#f`.

```scheme
(csv-needs-quoting? " padded")       ; => #t
```

See also: [`csv-escape-field`](#csv-escape-field).

#### `csv-double-quotes`

```scheme
(csv-double-quotes text)
```

`csv-double-quotes` returns `text` with each double quote doubled.

Returns a string.

```scheme
(csv-double-quotes "a\"b")           ; => "a\"\"b"
```

See also: [`csv-escape-field`](#csv-escape-field).

#### `csv-string-join`

```scheme
(csv-string-join parts separator)
```

`csv-string-join` joins a list of parts, each written as `display` writes it, with `separator` between them.

Returns a string.

```scheme
(csv-string-join '("a" 1 "b") ";")   ; => "a;1;b"
```

See also: [`csv-row->string`](#csv-row-string).
