# Characters, strings and symbols

Text in this Smalltalk consists of bytes. A `String` holds one byte for each element, and `at:` answers the `Character` with that byte as its code. UTF-8 text is a string whose bytes are UTF-8. Its `size` counts bytes, and the `utf8` messages count and step through its code points. A `Symbol` is a string that exists once for each spelling, used for selectors and names. This chapter also describes `Base64`.

## Character

### Character

- Superclass: `Magnitude`.
- Class variables: `Table`.
- Defined in: `09_character.mst`, `19_printing.mst`, `54_object_ext.mst`, `59_reflection.mst`, `80_numeric_completion.mst`, `84_object_stream_completion.mst`.

A `Character` is a character code. A literal is `$` and the character: `$a`, `$ `, `$$`. `Character value: n` answers the character with code n, and it answers one shared object for each code from 0 to 255. A literal such as `$a` is created when its method is compiled, so compare characters with `=`, not `==`. The tests `isLetter`, `isDigit`, `isUppercase` and the case conversions recognise only the ASCII letters.

```smalltalk
$a asInteger.          "97"
$a asUppercase.        "$A"
(Character value: 65)  "$A"
$7 digitValue.         "7"
$a < $b                "true"
```

#### value:

```smalltalk
Character value: anInteger
Character cr
Character nl
Character tab
Character space
```

`value:` answers the character with the code. The four named characters are the carriage return (13), the line feed (10), the tab (9) and the space (32). A line in ROSLIN's text files ends with a line feed, `Character nl`.

#### isSeparator

```smalltalk
aCharacter isSeparator
```

Answers true for the space, tab, line feed, form feed and carriage return. The string methods that trim and split on blanks use it.

Class side of `Character`:

| Message | What it does |
|---|---|
| `cr` | Answers the carriage return, code 13. |
| `digitValue: n` | Answers the digit character for a value: 0 to 9 give `$0` to `$9`, and 10 to 35 give `$A` to `$Z`. |
| `nl` | Answers the line feed, code 10. |
| `space` | Answers the space, code 32. |
| `tab` | Answers the tab, code 9. |
| `value: v` | Answers the character with the given code. Codes 0 to 255 answer one shared instance each. |

Internal methods, used by the class itself: `initTable`.

Instance side of `Character`:

| Message | What it does |
|---|---|
| `< other` | Compares character codes. |
| `= other` | Answers true for a character with the same code. |
| `asCharacter` | Answers the receiver. |
| `asInteger` | Answers the character code. |
| `asLowercase` | Answers the lower-case letter for `A` to `Z`, otherwise the receiver. |
| `asString` | Answers a one-character `String`. |
| `asUppercase` | Answers the upper-case letter for `a` to `z`, otherwise the receiver. |
| `digitValue` | Answers the value of a digit: `$0` to `$9` give 0 to 9, and letters give 10 to 35 in either case. |
| `hash` | Answers the character code. |
| `isCharacter` | Answers true. |
| `isDigit` | Answers true for `0` to `9`. |
| `isLetter` | Answers true for `A` to `Z` and `a` to `z`. |
| `isLetterOrDigit` | Answers true for a letter or a digit. |
| `isLowercase` | Answers true for `a` to `z`. |
| `isPunctuation` | Answers true for an ASCII punctuation or symbol character. |
| `isSeparator` | Answers true for space, tab, line feed, form feed and carriage return. |
| `isSpace` | Answers true for the space. |
| `isUppercase` | Answers true for `A` to `Z`. |
| `isVowel` | Answers true for a, e, i, o and u in either case. |
| `printOn: s` | Writes `$` and the character. |
| `shallowCopy` | Answers the receiver itself. |
| `storeOn: aStream` | Writes `printString`. |
| `to: aCharacter` | Answers an `Array` of the characters from the receiver to the argument. |
| `value` | Answers the character code. |

Internal methods, used by the class itself: `setValue:`.

## String

### String

- Superclass: `ArrayedCollection`.
- Defined in: `12_string.mst`, `19_printing.mst`, `41_string_text.mst`, `50_cocoastring.mst`, `53_string_stream_ext.mst`, `54_object_ext.mst`, `58_final_ext.mst`, `80_numeric_completion.mst`, `82_vm_errors.mst`, `83_string_completion.mst`, `84_object_stream_completion.mst`.

A `String` is a fixed-size sequence of bytes, shown as characters. A literal is text in single quotes, with a quote inside written twice: `'it''s'`. A literal string is created once, when its method is compiled, and equal literals in one method are the same object. It can be changed with `at:put:`, but the change is then seen by every later evaluation of the literal, so change a `copy` instead. Strings compare by their bytes, so `'B' < 'a'` is true.

`String` inherits from [`ArrayedCollection`](04-collections.md#arrayedcollection), so every collection message works on it: `do:`, `select:`, `collect:`, `includes:`, `reverse`, `indexOf:`, `copyFrom:to:` and the rest.

```smalltalk
| s |
s := 'Hello, world'.
s size.                       "12"
s asUppercase.                "'HELLO, WORLD'"
s , '!'.                      "'Hello, world!'"
(s copyFrom: 1 to: 5).        "'Hello'"
(s indexOf: $,).              "6"
s substrings.                 "OrderedCollection ('Hello,' 'world' )"
s reverse.                    "'dlrow ,olleH'"
(s includesSubstring: 'wor')  "true"
```

#### ,

```smalltalk
aString , anotherString
```

Answers a new string consisting of the receiver followed by the argument. It is the usual way to build text, but a `WriteStream` is better for text built from many pieces.

```smalltalk
'Total: ' , 42 printString     "'Total: 42'"
```

Errors: the argument must be a sequence, so a number signals an error.

#### at:

```smalltalk
aString at: index
aString at: index put: aCharacter
```

Answers, or stores, the character at a 1-based index. `at:put:` accepts a `Character` or a byte value from 0 to 255.

Errors: an index outside 1 to `size` signals [`IndexOutOfBounds`](07-exceptions.md#indexoutofbounds) with the text `index out of range: ` and the index.

#### copyFrom:to:

```smalltalk
aString copyFrom: start to: stop
```

Answers the part of the string from `start` to `stop`, both included.

#### substrings

```smalltalk
aString substrings
aString substrings: separatorCharacters
aString subStrings: separatorCharacters
```

Answers an `OrderedCollection` of the words of the string. The first form splits at runs of blanks. The second splits at runs of any of the characters in its argument, so empty fields are omitted. Use `splitOn:` to keep empty fields.

```smalltalk
'a b  c' substrings.            "the words a, b and c"
'a,b,,c' substrings: ','.       "the fields a, b and c"
'a,b,,c' splitOn: ','           "the fields a, b, an empty one, and c"
```

#### lines

```smalltalk
aString lines
```

Answers the lines of the string, without their line feeds. A line feed at the very end does not produce an empty last line.

#### format:

```smalltalk
aString format: aCollection
```

Answers the string with each `{n}` replaced by the printed form of the n-th element of the collection. An element that is a string is inserted unchanged. `{{` and `}}` stand for a brace. A `{n}` with no such element is left unchanged.

```smalltalk
'{1} of {2}' format: #(3 7)          "'3 of 7'"
'{2}, {1}' format: #('John' 'Smith')  "'Smith, John'"
```

#### join:

```smalltalk
separator join: aCollection
```

Answers the elements of the collection with the receiver between each pair. Elements that are not strings are printed.

```smalltalk
', ' join: #('red' 'green' 'blue')    "'red, green, blue'"
'-' join: #(1 2 3)                   "'1-2-3'"
```

#### asNumber

```smalltalk
aString asNumber
aString asInteger
```

`asNumber` reads an optional minus sign, digits and an optional decimal point and digits, ignoring blanks at either end. It answers an integer, or a `Double` when there is a decimal point. An empty string answers 0. `asInteger` answers the integer of a string of digits with an optional minus sign, and `nil` for anything else.

```smalltalk
' 42 ' asNumber.    "42"
'-2.5' asNumber.    "-2.5"
'12x' asInteger     "nil"
```

#### asSymbol

```smalltalk
aString asSymbol
```

Answers the `Symbol` with the same characters, created if it does not exist.

#### trimSeparators

```smalltalk
aString trimSeparators
aString withBlanksTrimmed
```

Answers a copy without blanks at the start and the end.

#### utf8Size

```smalltalk
aString utf8Size
aString codePoints
aString utf8Do: [ :codePoint | ... ]
```

These messages treat the bytes as UTF-8. `utf8Size` answers the number of code points, or `nil` when the bytes are not valid UTF-8. `codePoints` answers the code points, and `utf8Do:` evaluates a block with each one.

```smalltalk
'café' size.        "5: the é is two bytes"
'café' utf8Size     "4"
```

Class side of `String`:

| Message | What it does |
|---|---|
| `cr` | Answers a string holding a carriage return. |
| `lf` | Answers a string holding a line feed. |
| `space` | Answers a string holding a space. |
| `streamContents: aBlock` | Evaluates the block with a new `WriteStream` on a string and answers what the block wrote. |
| `tab` | Answers a string holding a tab. |
| `with: aChar` | Answers a one-character string. |
| `with: a with: b` | Answers a two-character string. |
| `with: a with: b with: c` | Answers a three-character string. |
| `with: a with: b with: c with: d` | Answers a four-character string. |

Instance side of `String`:

| Message | What it does |
|---|---|
| `, other` | Answers a new string consisting of the receiver followed by the argument. Primitive 46 joins two byte strings. |
| `< other` | Compares by byte values, as `compare:` does. |
| `<= other` | Compares by byte values. |
| `= other` | Answers true for a string with the same bytes. Primitive 48. |
| `> other` | Compares by byte values. |
| `>= other` | Compares by byte values. |
| `asByteArray` | Answers a `ByteArray` of the bytes. |
| `asCocoaString` | Answers a `CocoaString`. It needs the Mac's Cocoa bridge and fails on ROSLIN. |
| `asInteger` | Answers the signed decimal integer the string holds, or `nil` when it holds anything else. |
| `asLowercase` | Answers a copy with `A` to `Z` in lower case. |
| `asNumber` | Answers the number the string holds, which is an integer, or a `Double` for digits with a decimal point. Separators around it are ignored. An empty string answers 0. |
| `asString` | Answers the receiver. |
| `asSymbol` | Answers the `Symbol` with the same characters. Primitive 110. |
| `asUppercase` | Answers a copy with `a` to `z` in upper case. |
| `asUppercaseFirst` | Answers `capitalized`. |
| `at: i` | Answers the `Character` at the index. An index outside the string signals `IndexOutOfBounds`. |
| `at: i ifAbsent: absentBlock` | Answers the character at the index, or the block's value when the index is outside the string. |
| `at: i put: v` | Stores a `Character` or a byte value at the index and answers it. |
| `basicByteAt: i` | Answers the byte at the index as an integer. Primitive 40. |
| `basicByteAt: i put: v` | Stores a byte at the index. Primitive 41. |
| `beginsWith: aString` | Answers `startsWith:`. |
| `capitalized` | Answers a copy whose first character is in upper case. |
| `codePointAt: i` | Answers the Unicode code point whose UTF-8 sequence starts at the byte index, or `nil`. |
| `codePoints` | Answers an `OrderedCollection` of the Unicode code points of UTF-8 text. |
| `compare: other` | Answers a negative number, zero or a positive number as the receiver sorts before, with or after the argument. Primitive 45. A non-string argument signals an `Error`. |
| `copyFrom: from to: to` | Answers the part of the string from the first index to the second. |
| `displayString` | Answers the receiver, without quotes. |
| `endsWith: aString` | Answers true when the receiver ends with the argument. |
| `format: aCollection` | Answers the receiver with each `{n}` replaced by the n-th element of the collection, as in `'{1} of {2}' format: #(3 7)`. |
| `hash` | Answers a hash of the bytes. Primitive 44. |
| `includesChar: aChar` | Answers true when the character occurs in the receiver. |
| `includesSubstring: aString` | Answers true when the argument occurs in the receiver. |
| `indexOf: aChar` | Answers the index of the first occurrence of the character, or 0. |
| `indexOf: aCharacter startingAt: start` | Answers the index of the character at or after the start, or 0. |
| `indexOfSubstring: aString startingAt: start` | Answers the index of the substring at or after the start, or 0. |
| `isEmptyOrNil` | Answers true when the string is empty. |
| `isString` | Answers true. |
| `isValidUtf8` | Answers true when the bytes are valid UTF-8. |
| `join: aCollection` | Answers the elements of the collection joined with the receiver between them. Elements that are not strings are printed. |
| `lines` | Answers the lines of the receiver without their line feeds. A last line feed adds no empty line. |
| `linesDo: aBlock` | Evaluates the block with each line. |
| `occurrencesOfString: aString` | Answers how many times the argument occurs, counting occurrences that do not overlap. |
| `padLeftTo: aWidth` | Answers the receiver padded with spaces on the left to the width. |
| `padLeftTo: aWidth with: aChar` | Answers the receiver padded with the character on the left to the width. A longer string is answered whole. |
| `padRightTo: aWidth` | Answers the receiver padded with spaces on the right to the width. |
| `padRightTo: aWidth with: aChar` | Answers the receiver padded with the character on the right to the width. |
| `printOn: s` | Writes the string in quotes, with each quote doubled. |
| `replaceFrom: from to: to with: src` | Copies the argument's elements into the receiver from the first index to the second. Primitive 43. |
| `reverse` | Answers the string reversed. |
| `sameAs: aString` | Answers true when the strings are equal, ignoring case. |
| `size` | Answers the number of bytes. Primitive 28. |
| `splitOn: aSeparator` | Answers the fields between occurrences of a character or a string. Empty fields are kept. |
| `startsWith: aString` | Answers true when the receiver starts with the argument. |
| `storeOn: aStream` | Writes the string as a literal, with each quote doubled. |
| `substrings` | Answers an `OrderedCollection` of the words between runs of separators. |
| `substrings: aSeparatorString` | Answers an `OrderedCollection` of the parts between runs of any of the characters in the argument. |
| `subStrings: separators` | Answers `substrings:`. |
| `tokenize: aSeparatorString` | Answers `substrings:`. |
| `trimBlanks` | Answers `withBlanksTrimmed`. |
| `trimSeparators` | Answers a copy without separators at either end. |
| `utf8Do: aBlock` | Evaluates the block with each Unicode code point of UTF-8 text. |
| `utf8SequenceLengthAt: i` | Answers the length, 1 to 4, of the UTF-8 sequence that starts at the index, or `nil`. |
| `utf8Size` | Answers the number of Unicode code points, or `nil` when the bytes are not valid UTF-8. |
| `withBlanksTrimmed` | Answers a copy without separators at either end. |
| `writeStream` | Answers a `WriteStream` on a new empty string. |

Internal methods, used by the class itself: `deepCopyStructureWith:`, `speciesFromReplace:`, `writeStreamSpecies`.

## Symbol

### Symbol

- Superclass: `String`.
- Defined in: `13_symbol.mst`, `19_printing.mst`, `54_object_ext.mst`, `59_reflection.mst`, `80_numeric_completion.mst`, `84_object_stream_completion.mst`.

A `Symbol` is a string that the virtual machine keeps only once for each spelling, so two symbols are equal only when they are the same object. A literal is `#` and a name, a keyword selector, or a binary selector: `#red`, `#at:put:`, `#+`; or `#'` and any text in quotes: `#'hello world'`. Selectors are symbols, so `perform:` and `respondsTo:` take one. A symbol cannot be changed.

```smalltalk
#at:put: numArgs.      "2"
#at:put: keywords.     "#('at:' 'put:')"
'red' asSymbol == #red "true"
```

Instance side of `Symbol`:

| Message | What it does |
|---|---|
| `= other` | Answers true only for the same symbol, by identity. |
| `asString` | Answers a `String` with the same characters. |
| `asSymbol` | Answers the receiver. |
| `at: i put: v` | Signals an `Error` with the text `symbols are immutable`. |
| `hash` | Answers `identityHash`. |
| `isBinary` | Answers true when every character is one of the binary selector characters. |
| `isKeyword` | Answers true when the symbol ends with a colon. |
| `isSymbol` | Answers true. |
| `isUnary` | Answers true when the symbol is neither a keyword nor a binary selector. |
| `keywords` | Answers the parts of a keyword selector, each with its colon. For example, `#at:put:` gives `#('at:' 'put:')`. |
| `numArgs` | Answers the number of arguments a message with this selector takes. |
| `printOn: s` | Writes `#` and the characters. |
| `shallowCopy` | Answers the receiver itself. |
| `species` | Answers `String`, so that an operation that builds a new sequence answers a `String`. |
| `storeOn: aStream` | Writes `printString`. |

## Base64

### Base64

- Superclass: `Object`.
- Defined in: `58a_base64.mst`.

`Base64` encodes bytes as text in the standard alphabet with `=` padding. It has no decoder.

```smalltalk
Base64 encode: 'hello'     "'aGVsbG8='"
```

Class side of `Base64`:

| Message | What it does |
|---|---|
| `alphabet` | Answers the 64 characters of the standard alphabet. |
| `encode: bytes` | Answers the Base64 text, with `=` padding, of a `ByteArray` or of a string's bytes. |
