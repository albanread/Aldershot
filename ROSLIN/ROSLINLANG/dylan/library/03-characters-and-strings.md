# Characters, strings and symbols

## Characters

A `<character>` is written `'a'`. It has a code, which `as(<integer>, c)` returns. `<` orders characters by their codes.

| Function | Is true for |
|---|---|
| `alphabetic?(c)` | a letter from A to Z or a to z |
| `digit?(c)` | 0 to 9 |
| `alphanumeric?(c)` | either |
| `uppercase?(c)`, `lowercase?(c)` | an upper case letter, a lower case letter |
| `whitespace?(c)` | a space, a tab or the end of a line |

`as-uppercase` and `as-lowercase` convert a character, or a whole string.

```dylan
digit?('5')                     // => #t
as-uppercase('a')               // => 'A'
'a' < 'b'                       // => #t
```

## Strings

A `<string>` is a sequence of characters, so every function in [Collections](04-collections.md) works on it. `s[0]` is its first character.

```dylan
"hello"[1]                      // => 'e'
"hello".size                    // => 5
reverse("hello")                // => "olleh"
choose(digit?, "a1b2")          // => "12"
concatenate("one", " ", "two")  // => "one two"
copy-sequence("hello", start: 1, end: 3)        // => "el"
make(<string>, size: 3, fill: '*')              // => "***"
```

A string contains bytes. A letter outside ASCII, such as é, is stored in UTF-8 and occupies two or more bytes. `size` therefore counts bytes, and `as-uppercase` leaves such letters unchanged. They are written to the screen and to files unchanged.

```dylan
"caf\<e9>".size                  // => 5
```

### Finding

| Function | Returns |
|---|---|
| `find-substring(s, part)` | where the part begins, or `#f` |
| `starts-with?(s, part)`, `ends-with?(s, part)` | whether it does |
| `count-substrings(s, part)` | how many times the part occurs |
| `member?(c, s)`, `position(s, c)` | whether a character is present, and where |

```dylan
find-substring("hello world", "wor")            // => 6
find-substring("hello", "z")                    // => #f
starts-with?("hello", "he")                     // => #t
position("hello", 'l')                          // => 2
```

### Taking apart and putting together

### split

`split(S, SEPARATOR)` returns the parts between the separators. The separator is a character, a string, or a function that is true for the characters at which to split.

### join

`join(STRINGS, SEPARATOR)` does the reverse.

```dylan
split("a,b,,c", ',')                            // => #("a", "b", "", "c")
split("one, two", ", ")                         // => #("one", "two")
join(#("a", "b", "c"), " and ")                 // => "a and b and c"
```

### Changing

| Function | Returns a new string |
|---|---|
| `as-uppercase(s)`, `as-lowercase(s)` | in upper case, in lower case |
| `trim(s)`, `trim-left(s)`, `trim-right(s)` | without the spaces at both ends, or at one end |
| `replace-substrings(s, old, new)` | with each `old` replaced by `new` |
| `repeat-string(s, n)` | repeated n times |

```dylan
trim("  tea  ")                                 // => "tea"
replace-substrings("a-b-c", "-", "+")           // => "a+b+c"
repeat-string("ab", 3)                          // => "ababab"
```

### Comparing

`=` and `<` compare strings, and upper case letters come before lower case ones. `string-equal?(a, b)` ignores case.

```dylan
"apple" < "pear"                                // => #t
"ABC" = "abc"                                   // => #f
string-equal?("ABC", "abc")                     // => #t
sort(#("pear", "fig", "apple"), test: \<)       // => #("apple", "fig", "pear")
```

### A string that grows

Adding to the end of a string repeatedly copies it each time. Write to a stream instead, with [`with-output-to-string`](07-streams-and-files.md#with-output-to-string).

### A literal is one object

A string written in the program is a single object, however often it is used, so changing it also changes it for the next use. Change a copy instead:

```dylan
let s = copy-sequence("cat");
s[0] := 'b';
s                                               // => "bat"
"cat"                                           // => "cat"
```

## Symbols

A `<symbol>` is a name used as a value, such as `#"red"`. Two symbols with the same letters are the same object, so they are quick to compare and to look up in a table. Upper and lower case letters are equivalent in a symbol.

```dylan
as(<symbol>, "Red") == #"red"                   // => #t
as(<string>, #"red")                            // => "red"
```
