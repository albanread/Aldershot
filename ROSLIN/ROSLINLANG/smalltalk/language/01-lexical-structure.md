# Lexical structure

This chapter describes the tokens that Smalltalk source is made of: the characters, comments, names, literals and punctuation that the compiler reads. The rules are the compiler's own, in the virtual machine's lexer.

## Source text

A source file is UTF-8 text. Lines end with a line feed, and a carriage return is treated as white space. Names, numbers and punctuation are ASCII. Comments, strings and character literals may contain any Unicode character. A string keeps the bytes of its UTF-8 text unchanged (see [strings](../library/03-characters-and-strings.md#string)).

White space (spaces, tabs, line ends) separates tokens and is otherwise ignored. A comment counts as white space.

## Comments

### Comment

```smalltalk
"This is a comment."
"A comment may hold ""quotes"" written twice."
```

A comment is text in double quotes. A double quote inside it is written twice. Comments do not nest. A comment that is not closed before the end of the text produces the error `unterminated comment`.

By convention, a comment before a class or a method describes its purpose, and the IDE's Browser shows a method's source with its comments.

## Names

### Identifier

An identifier is a letter or an underscore, followed by letters, digits and underscores, for example `count`, `aString`, `Point` and `max_value`. Case is significant. By convention:

- a name that starts with a capital letter is a global: a class, `Smalltalk`, `Transcript`, or a class variable;
- a name that starts with a lower-case letter is a variable of a method or block, an instance variable, or part of a selector.

Five identifiers are reserved, because they are pseudo-variables (see [expressions](02-expressions.md#pseudo-variables)): `self`, `super`, `nil`, `true` and `false`. Assigning to one, or using one as a variable or parameter name, is an error.

### Keyword

A keyword is an identifier followed immediately by a colon: `at:`, `put:`, `ifTrue:`. Keywords make up the selectors of messages with arguments. `x:=` is the identifier `x` and the assignment, not a keyword.

## Selectors

A selector is a message's name. There are three kinds:

| Kind | Form | Examples |
|---|---|---|
| Unary | an identifier | `size`, `printString`, `negated` |
| Binary | one or two binary characters | `+`, `-`, `<=`, `==`, `->`, `,`, `@`, `\\` |
| Keyword | one or more keywords | `at:`, `at:put:`, `inject:into:` |

The binary characters are `+ - * / \ ~ < > = & | @ % , ? !`. A binary selector is one of them, or two of them together. A `|` is never joined to another character, because it also opens and closes declarations. A `-` that is followed by a digit is not joined to the character before it, so that `x>-1` reads as `x > -1`.

## Literals

A literal is a value written in the source. The compiler creates it once, when it compiles the method.

### Numbers

| Form | Meaning | Class |
|---|---|---|
| `42`, `-7` | A decimal integer | `SmallInteger` or `LargeInteger` |
| `16rFF`, `2r1010`, `36rZZ` | An integer in a radix from 2 to 36; digits above 9 are capital letters | `SmallInteger` or `LargeInteger` |
| `1e6` | An integer with a positive `e` exponent: `1000000` | an integer |
| `3.14`, `-0.5`, `1.5e10`, `2.5e-3` | A decimal with a point | `Double` |
| `1d3`, `2e-2` | A `d` exponent, or a negative exponent | `Double` |
| `3.14s2`, `100s2`, `2.5s` | A scaled decimal. The digits after `s` are the scale. With none, the scale is the number of digits after the point | `ScaledDecimal` |

A minus sign directly before the digits makes a negative literal when the token before it cannot end an expression, so `3 - -2` is 5 and `a-1` is `a - 1`. A decimal point must have digits on both sides, so `3.` is the integer 3 followed by a period. An integer exponent may add at most 10000 digits.

Errors: `radix N out of range 2..=36`, `radix literal has no digits after 'r'`, `digit 'C' is not valid in radix N`, `malformed float literal`, `scaled-decimal scale too large`, `integer exponent too large (limit 10000 digits)`.

### Characters

```smalltalk
$a    $Z    $7    $     $$    $'
```

A character literal is `$` followed by exactly one character, which may be a space or `$` itself. Its value is a `Character`. A `$` at the end of the text produces the error `'$' at end of input`.

### Strings

```smalltalk
'Hello, world'
'It''s here'
''
```

A string literal is text in single quotes. A single quote inside it is written twice. It may span lines, and the line ends are part of it. Its value is a `String`. A string that is not closed produces the error `unterminated string`.

### Symbols

```smalltalk
#red    #at:put:    #+    #'hello world'    #|
```

A symbol literal is `#` followed by an identifier, a keyword selector, a binary selector, `|`, or a quoted string. Its value is the unique `Symbol` of that spelling.

### Arrays

```smalltalk
#(1 2.5 $a 'text' #sym sym at:put: nil true (3 4) #(5) #[6 7])
#[0 127 255]
{ 1 + 2. 'three'. x }
```

A literal array is `#(` and `)` around literals separated by white space. Inside it, the `#` may be omitted from symbols and nested arrays. A bare identifier is a symbol, except `nil`, `true` and `false`, which are those values. A bare keyword selector is a symbol, and `( ... )` is a nested array. A scaled decimal cannot appear in a literal array.

A byte array literal is `#[` and `]` around integers from 0 to 255. Its value is a `ByteArray`.

A brace array is `{` and `}` around expressions separated by periods. It is not a literal, because the expressions are evaluated each time, and the result is a new `Array`. A period after the last expression is allowed.

Errors: `invalid literal array element`, `byte array element out of range 0..255`, `byte array elements must be integers`, `expected ')' to close array literal`, `expected ']' to close byte array`, `expected '}' to close brace array`.

## Punctuation

| Token | Use |
|---|---|
| `:=` | Assignment |
| `^` | Return |
| `.` | Separates statements |
| `;` | Cascade: another message to the same receiver |
| `( )` | Grouping |
| `[ ]` | A block; a class body; a method body |
| `{ }` | A brace array |
| `\| \|` | Declares temporary or instance variables; separates a block's parameters from its body |
| `:` | Before a block parameter: `[ :x \| ... ]` |
| `#` | Starts a symbol, a literal array or a byte array |
| `< >` | A pragma, such as `<primitive: 60>`, or a type annotation |
| `>>` | In a class body, between `Name class` and a class-side method |

Any other character outside a comment, string or character literal produces the error `unexpected character`.
