# Syntax summary

This appendix gathers the syntax on one page: the grammar of a source file, the reserved words, the characters of binary selectors, and the forms of each literal. The chapters on [lexical structure](../language/01-lexical-structure.md), [expressions](../language/02-expressions.md), [blocks](../language/03-blocks-and-control.md) and [classes](../language/04-classes-and-methods.md) explain each part.

## Grammar

The grammar is written with `::=` for a rule, `|` between choices, `[ ]` around an optional part, `{ }` around a part that repeats, and quotes around literal text.

```
file            ::= { classDefinition | statement "." }
classDefinition ::= identifier "subclass:" identifier "[" { classItem } "]"
classItem       ::= "|" { identifier [ annotation ] } "|"
                  | "<classVars:" { identifier } ">"
                  | "<indexable:" ( "oops" | "bytes" ) ">"
                  | "<" keyword ... ">"
                  | identifier "class" ">>" method
                  | method
method          ::= pattern [ "^" annotation ] "[" { pragma } [ temporaries ] statements "]"
pattern         ::= unarySelector
                  | binarySelector identifier [ annotation ]
                  | { keyword identifier [ annotation ] }
pragma          ::= "<primitive:" integer ">"
                  | "<primitive:" "FFI" { keyword value } ">"
                  | "<" anything ">"
temporaries     ::= "|" { identifier [ annotation ] } "|"
statements      ::= [ statement { "." statement } [ "." ] ]
statement       ::= [ "^" ] expression
expression      ::= { identifier ":=" } cascade
cascade         ::= keywordSend { ";" message }
keywordSend     ::= binarySend { keyword binarySend }
binarySend      ::= unarySend { binarySelector unarySend }
unarySend       ::= primary { unarySelector }
message         ::= unarySelector | binarySelector unarySend | { keyword binarySend }
primary         ::= identifier | literal | block | braceArray | "(" expression ")"
block           ::= "[" [ { ":" identifier } "|" ] [ temporaries ] statements "]"
braceArray      ::= "{" [ expression { "." expression } [ "." ] ] "}"
literal         ::= number | character | string | symbol | literalArray | byteArray
annotation      ::= "<" anything ">"
```

A Do it, and a program's text, may start with `temporaries`, which makes the whole text one unit.

## Reserved words

| Word | Meaning |
|---|---|
| `self` | The receiver |
| `super` | The receiver, with the lookup starting in the superclass |
| `nil` | The undefined object |
| `true` | The true Boolean |
| `false` | The false Boolean |

## Binary selector characters

`+ - * / \ ~ < > = & | @ % , ?` and `!`. A binary selector is one or two of them, but `|` is always alone.

The world's binary selectors are:

| Selector | Meaning |
|---|---|
| `+ - * /` | Arithmetic |
| `//` | Quotient, rounded towards negative infinity |
| `\\` | Remainder of `//` |
| `**` | Power |
| `= ~=` | Equal, not equal |
| `== ~~` | Identical, not identical |
| `< <= > >=` | Order |
| `,` | Concatenation |
| `@` | Make a `Point` |
| `->` | Make an `Association` |
| `&` `\|` | Logical and, or; set intersection and union |
| `<<` | Write to a stream or the Transcript |
| `+@` | Add two `FloatArray`s |

## Literals

| Literal | Examples | Value |
|---|---|---|
| Integer | `42`, `-7`, `16rFF`, `2r1010`, `1e6` | `SmallInteger` or `LargeInteger` |
| Decimal | `3.14`, `1.5e-3`, `2d0` | `Double` |
| Scaled decimal | `3.14s2`, `100s2`, `2.5s` | `ScaledDecimal` |
| Character | `$a`, `$ `, `$'` | `Character` |
| String | `'text'`, `'it''s'` | `String` |
| Symbol | `#name`, `#at:put:`, `#+`, `#'any text'` | `Symbol` |
| Literal array | `#(1 $a 'b' #c d (e f) nil)` | `Array` |
| Byte array | `#[1 2 255]` | `ByteArray` |
| Brace array | `{ 1 + 1. x }` | a new `Array` each time |
| Comment | `"text"`, `"a ""quoted"" word"` | none |

## Inlined selectors

`ifTrue:`, `ifFalse:`, `ifTrue:ifFalse:`, `ifFalse:ifTrue:`, `and:`, `or:`, `whileTrue:`, `whileFalse:`, `whileTrue`, `whileFalse`, `repeat`, `timesRepeat:`, `to:do:`, `ifNil:`, `ifNotNil:`, `ifNil:ifNotNil:` and `ifNotNil:ifNil:` are compiled as jumps when their arguments are literal blocks of the right shape (see [inlined messages](../language/03-blocks-and-control.md#inlined-messages)).

## Program file conventions

| Convention | Meaning |
|---|---|
| A comment with `Run in: Wimp`, `Run in: GraphTask` or `Run in: GamePane` in the first 2000 characters | Where `*Smalltalk` runs the program |
| `Name class >> start [` or `Name class >> start: args [` on one line | Marks the main class. The last one in the file is used |
| File type &A71, or a name ending `.mst` or `.st` | A Smalltalk program |
