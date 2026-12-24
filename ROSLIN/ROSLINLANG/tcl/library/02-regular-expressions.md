# Regular expressions

A regular expression, or regexp, is a pattern that describes a set of strings. Tcl's regular expressions are Henry Spencer's advanced regular expressions (AREs), a superset of the POSIX extended syntax with Perl-like escapes. [regexp](#regexp) matches them and [regsub](#regsub) substitutes with them. [switch -regexp](../language/05-control-flow.md#switch) and [lsearch -regexp](03-lists.md#lsearch) also use them.

Enclose a regular expression in braces, so that Tcl does not substitute its `$`, `[` and `\`.

## The commands

### regexp

```tcl
regexp ?options? exp string ?matchVar? ?subMatchVar ...?
```

Matches the regular expression `exp` against `string`. It returns 1 if it matches and 0 if not. With variables, it stores the matched text in `matchVar` and the text matched by each parenthesised subexpression in the following variables. The variable for a subexpression that matched nothing is set to an empty string.

| Option | Meaning |
|---|---|
| `-nocase` | Ignore case |
| `-all` | Match as many times as possible. The result is the number of matches, and the variables hold the last match. |
| `-inline` | Return the match and submatches as a list instead of storing them. With `-all`, return every match's list joined together. No variables may be given. |
| `-indices` | Store pairs of start and end indices in the variables instead of text |
| `-start index` | Start matching at `index`. `^` still matches only at the true start, unless `-line` is given. |
| `-expanded` | Use the expanded syntax: white space and `#` comments in the pattern are ignored |
| `-line` | Newline-sensitive matching: the same as `-linestop` and `-lineanchor` |
| `-linestop` | `[^...]` and `.` do not match a newline |
| `-lineanchor` | `^` and `$` match at the start and end of each line |
| `-about` | Return information about the pattern instead of matching: the number of subexpressions and its properties |
| `--` | The end of the options |

```tcl
regexp {(\d+)-(\d+)} "pages 12-34" all from to    ;# 1; from is 12, to is 34
regexp -all -inline {\w+} "one two three"         ;# one two three
regexp -nocase {^hello} "Hello world"             ;# 1
```

Errors: `couldn't compile regular expression pattern: ...` with the reason, such as `parentheses () not balanced`.

See also: [regsub](#regsub), [string match](01-strings.md#string-match).

### regsub

```tcl
regsub ?options? exp string subSpec ?varName?
```

Replaces the first match of `exp` in `string` with `subSpec`, or every match with `-all`. Without `varName`, it returns the new string. With `varName`, it stores the new string there and returns the number of replacements.

In `subSpec`, `&` or `\0` stands for the matched text, and `\1` to `\9` for the text of the subexpressions. `\&` and `\\` produce a literal `&` and `\`.

| Option | Meaning |
|---|---|
| `-all` | Replace every match. An empty match is replaced once at each position. |
| `-command` | Treat `subSpec` as a command prefix. For each match, call it with the matched text and the submatches appended, and use its result as the replacement. `&` and `\N` are then not special. |
| `-nocase`, `-expanded`, `-line`, `-linestop`, `-lineanchor`, `-start index` | As for [regexp](#regexp) |
| `--` | The end of the options |

```tcl
regsub -all {\s+} "a   b    c" " "                  ;# a b c
regsub {(\w+) (\w+)} "hello world" {\2 \1}          ;# world hello
regsub -all -command {\d+} "3 apples, 12 pears" {apply {n {expr {$n * 2}}}}
                                                     ;# 6 apples, 24 pears
```

See also: [regexp](#regexp), [string map](01-strings.md#string-map).

## Regular expression syntax

### Atoms

| Atom | Matches |
|---|---|
| `.` | Any character |
| `x` | The ordinary character `x` |
| `\x` | The escape `\x` (below), or `x` itself when `x` is punctuation |
| `[...]` | A bracket expression: one character from a set |
| `(re)` | A capturing group, which matches `re` and remembers it |
| `(?:re)` | A group that is not captured |
| `()` | The empty string, captured |
| `^`, `$` | The start or end of the string, or of a line with `-lineanchor` |
| `{` | A literal brace when it does not start a bound |

See also: [Quantifiers](#quantifiers), [Escapes](#escapes).

### Quantifiers

| Quantifier | Matches the atom |
|---|---|
| `*` | 0 or more times |
| `+` | 1 or more times |
| `?` | 0 or 1 times |
| `{m}` | Exactly `m` times |
| `{m,}` | `m` or more times |
| `{m,n}` | From `m` to `n` times |
| `*?` `+?` `??` `{m}?` `{m,}?` `{m,n}?` | As above, but as few times as possible |

See also: [Atoms](#atoms), [Escapes](#escapes).

### Alternation and lookahead

| Form | Meaning |
|---|---|
| `a\|b` | Either `a` or `b` |
| `(?=re)` | Positive lookahead: `re` matches here, but is not consumed |
| `(?!re)` | Negative lookahead: `re` does not match here |

There is no lookbehind.

### Bracket expressions

| Form | Matches |
|---|---|
| `[abc]` | One of `a`, `b`, `c` |
| `[^abc]` | Any character but those |
| `[a-z]` | A character in the range |
| `[[:alpha:]]` | A character of the class. The classes are `alpha`, `upper`, `lower`, `digit`, `xdigit`, `alnum`, `print`, `blank`, `space`, `punct`, `graph` and `cntrl`. |
| `[[.name.]]` | A collating element, such as `[[.hyphen.]]` |
| `[[=x=]]` | An equivalence class |

To include `]` in a set, make it the first character, as in `[]a]`. To include `-` in a set, make it the first or last character.

### Escapes

| Escape | Meaning |
|---|---|
| `\d` `\D` | A digit, or a character that is not one |
| `\s` `\S` | White space, or not |
| `\w` `\W` | A word character (letter, digit, `_`), or not |
| `\m` `\M` | The start or the end of a word |
| `\y` `\Y` | A word boundary, or a place that is not one |
| `\A` `\Z` | The start or end of the string only |
| `\N` | A back reference to group `N` |
| `\a` `\b` `\e` `\f` `\n` `\r` `\t` `\v` | Bell, backspace, escape, form feed, newline, return, tab, vertical tab |
| `\uhhhh` `\Uhhhhhhhh` `\xhh` | A character by its code |
| `\cX` | The control character for `X` |

In a bracket expression, `\b` is a backspace. Outside one, it is a back-reference error, so use `\y` for a word boundary.

See also: [Quantifiers](#quantifiers), [Atoms](#atoms).

### Embedded options

A pattern may start with `(?flags)`, where the flags are letters: `i` (ignore case), `c` (case-sensitive), `x` (expanded syntax), `n` (newline-sensitive, as `-line`), `p` and `w` (partial newline sensitivity), `q` (the rest is a literal string), `e` or `b` (the older extended or basic syntax). A pattern that starts with `***=` is a literal string.

```tcl
regexp {(?i)HELLO} "hello"            ;# 1
regexp {***=a.b} "a.b"                ;# 1, and does not match "axb"
```

### Matching rules

When a pattern can match in several ways, the match that starts earliest wins. Of those, the whole pattern takes the longest or the shortest match according to its first quantifier, which means the longest when it is greedy and the shortest when it is not.

## See also

- [Strings](01-strings.md)
- [switch](../language/05-control-flow.md#switch)
