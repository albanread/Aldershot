# Command-line options

The `cli` module reads options in the GNU style, `--name value` and `--name=value`, from a list of argument strings. It is WinScheme's library, shipped in the Scheme tree, and every procedure has a second name starting `macscheme-`. Load it with `(load-module 'cli)`.

The engine reads its own options and does not pass them to Scheme, so the program's own arguments are always empty in `!Scheme`. The procedures are useful with an explicit list, such as one read from a file or split from a string.

```scheme
(load-module 'cli)
(define args '("data.csv" "--out" "report.txt" "--verbose"))
(winscheme-cli-option 'out args)               ; => "report.txt"
(winscheme-cli-flag? 'verbose args)            ; => #t
(winscheme-cli-positional-arguments args)      ; => ("data.csv")
```

The procedures do not know which options take values. [`winscheme-cli-positional-arguments`](#winscheme-cli-positional-arguments) takes the word after an option as that option's value, unless the word starts with `--` or the option was written `--name=value`. A flag that takes no value should therefore come last, or before another option, so that a positional argument after it is not taken for its value.

## Reading options

### `winscheme-cli-arguments`

```scheme
(winscheme-cli-arguments)
```

`winscheme-cli-arguments` returns the program's command-line arguments, `(command-line-arguments)`, or `()` when that is not a list. The engine does not pass its own arguments to Scheme, so in `!Scheme` and in `*Scheme` runs this is the empty list. The other `cli` procedures take an explicit argument list, which is how to use them here.

Returns a list of strings.

```scheme
(load-module 'cli)
(winscheme-cli-arguments)            ; => ()
```

See also: [`command-line-arguments`](11-files-and-the-system.md#command-line-arguments), [`winscheme-cli-option`](#winscheme-cli-option).

### `winscheme-cli-flag?`

```scheme
(winscheme-cli-flag? flag)
(winscheme-cli-flag? flag args)
```

`winscheme-cli-flag?` returns `#t` when `flag` appears in the argument list `args`, alone or as `flag=value`. A symbol flag such as `'verbose` stands for `"--verbose"`.

Returns `#t` or `#f`.

```scheme
(winscheme-cli-flag? 'verbose '("--verbose" "in.txt"))   ; => #t
```

See also: [`winscheme-cli-option`](#winscheme-cli-option).

### `winscheme-cli-option`

```scheme
(winscheme-cli-option flag)
(winscheme-cli-option flag default)
(winscheme-cli-option flag args)
(winscheme-cli-option flag args default)
```

`winscheme-cli-option` returns the value of an option in `args`, which is the argument after `flag`, or the text after `flag=`. When the flag is absent it returns `default`, or `#f`.

Returns a string, or the default.

```scheme
(winscheme-cli-option 'out '("--out" "a.txt"))   ; => "a.txt"
(winscheme-cli-option "--n" '("--n=5"))          ; => "5"
```

Errors: A flag at the end with no value after it raises `Exception in winscheme-cli-option: missing value for command line flag`.

See also: [`winscheme-cli-required-option`](#winscheme-cli-required-option).

### `winscheme-cli-required-option`

```scheme
(winscheme-cli-required-option flag)
(winscheme-cli-required-option flag args)
```

`winscheme-cli-required-option` returns the value of an option that must be given.

Returns a string.

```scheme
(winscheme-cli-required-option 'in '("--in" "data.csv"))   ; => "data.csv"
```

Errors: When the option is missing it raises `Exception in winscheme-cli-required-option: missing required command line flag`, with the flag.

See also: [`winscheme-cli-option`](#winscheme-cli-option).

### `winscheme-cli-positional-arguments`

```scheme
(winscheme-cli-positional-arguments)
(winscheme-cli-positional-arguments args)
```

`winscheme-cli-positional-arguments` returns the arguments that are not options. An option is a word that starts with `--`. The word after it is taken as its value unless the option has `=` or the next word is another option. Everything after a lone `--` is positional.

Returns a list of strings.

```scheme
(winscheme-cli-positional-arguments '("--out" "o.txt" "a" "b" "--" "--c"))   ; => ("a" "b" "--c")
```

See also: [`winscheme-cli-option`](#winscheme-cli-option).

## The MacScheme names

### `macscheme-cli-arguments`

```scheme
(macscheme-cli-arguments)
```

`macscheme-cli-arguments` is the same procedure as `winscheme-cli-arguments`.

Returns a list of strings.

```scheme
(macscheme-cli-arguments)
```

See also: [`winscheme-cli-arguments`](#winscheme-cli-arguments).

### `macscheme-cli-flag?`

```scheme
(macscheme-cli-flag? flag)
(macscheme-cli-flag? flag args)
```

`macscheme-cli-flag?` is the same procedure as `winscheme-cli-flag?`.

Returns `#t` or `#f`.

```scheme
(macscheme-cli-flag? 'v '("--v"))    ; => #t
```

See also: [`winscheme-cli-flag?`](#winscheme-cli-flag).

### `macscheme-cli-option`

```scheme
(macscheme-cli-option flag ...)
```

`macscheme-cli-option` is the same procedure as `winscheme-cli-option`.

Returns a string, or the default.

```scheme
(macscheme-cli-option 'n '("--n" "4"))   ; => "4"
```

See also: [`winscheme-cli-option`](#winscheme-cli-option).

### `macscheme-cli-required-option`

```scheme
(macscheme-cli-required-option flag ...)
```

`macscheme-cli-required-option` is the same procedure as `winscheme-cli-required-option`.

Returns a string.

```scheme
(macscheme-cli-required-option 'n '("--n" "4"))   ; => "4"
```

See also: [`winscheme-cli-required-option`](#winscheme-cli-required-option).

### `macscheme-cli-positional-arguments`

```scheme
(macscheme-cli-positional-arguments ...)
```

`macscheme-cli-positional-arguments` is the same procedure as `winscheme-cli-positional-arguments`.

Returns a list of strings.

```scheme
(macscheme-cli-positional-arguments '("a" "--x" "1"))   ; => ("a")
```

See also: [`winscheme-cli-positional-arguments`](#winscheme-cli-positional-arguments).

## Internal procedures

#### `winscheme-cli-normalize-flag`

```scheme
(winscheme-cli-normalize-flag flag)
```

`winscheme-cli-normalize-flag` returns a flag as a string, which is the flag itself for a string, or `--` followed by the name of a symbol.

Returns a string.

```scheme
(winscheme-cli-normalize-flag 'quiet)   ; => "--quiet"
```

Errors: Another type raises `expected command line flag as string or symbol`.

See also: [`winscheme-cli-flag?`](#winscheme-cli-flag).

#### `winscheme-cli-string-prefix?`

```scheme
(winscheme-cli-string-prefix? text prefix)
```

`winscheme-cli-string-prefix?` returns `#t` when `text` begins with `prefix`.

Returns `#t` or `#f`.

```scheme
(winscheme-cli-string-prefix? "--out=x" "--out=")   ; => #t
```

See also: [`winscheme-cli-option`](#winscheme-cli-option).

#### `winscheme-cli-option-token?`

```scheme
(winscheme-cli-option-token? text)
```

`winscheme-cli-option-token?` returns `#t` when `text` is a string that starts with `--`.

Returns `#t` or `#f`.

```scheme
(winscheme-cli-option-token? "--x")  ; => #t
```

See also: [`winscheme-cli-value-token?`](#winscheme-cli-value-token).

#### `winscheme-cli-inline-option-value?`

```scheme
(winscheme-cli-inline-option-value? text)
```

`winscheme-cli-inline-option-value?` returns `#t` when an option word carries its value after `=`.

Returns `#t` or `#f`.

```scheme
(winscheme-cli-inline-option-value? "--n=3")   ; => #t
```

See also: [`winscheme-cli-option`](#winscheme-cli-option).

#### `winscheme-cli-value-token?`

```scheme
(winscheme-cli-value-token? text)
```

`winscheme-cli-value-token?` returns `#t` when `text` is a string that is not an option word.

Returns `#t` or `#f`.

```scheme
(winscheme-cli-value-token? "file.txt")   ; => #t
```

See also: [`winscheme-cli-option-token?`](#winscheme-cli-option-token).
