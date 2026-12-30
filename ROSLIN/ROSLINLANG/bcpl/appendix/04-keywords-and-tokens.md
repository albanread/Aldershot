# Keywords and tokens

This appendix lists every keyword and every symbol of the language, with its meaning and the place in this manual that describes it. Keywords are written in capitals, and the same word in lower case is an ordinary name.

## Keywords

| Keyword | Meaning | See |
|---|---|---|
| `AND` | Logical AND; continues a chain of procedure declarations | [AND](../language/04-expressions.md#and), [the AND chain](../language/06-procedures-and-programs.md#the-and-chain) |
| `AS` | A type annotation | [AS annotations](../language/02-values-and-types.md#as-annotations) |
| `ASM` | An assembly-language body; not built on ROSLIN | [ASM](../language/13-reserved-features.md#asm) |
| `BAND` | Bitwise AND | [BAND](../language/04-expressions.md#band) |
| `BE` | Introduces a routine's body | [BE](../language/06-procedures-and-programs.md#be) |
| `BNOT` | Bitwise NOT | [BNOT](../language/04-expressions.md#bnot) |
| `BOR` | Bitwise OR | [BOR](../language/04-expressions.md#bor) |
| `BREAK` | Leaves a loop or `SWITCHON` | [BREAK](../language/05-statements.md#break) |
| `BRK` | Writes a debugging report | [BRK](../language/05-statements.md#brk) |
| `BXOR` | Bitwise exclusive OR | [BXOR](../language/04-expressions.md#bxor) |
| `BY` | The step of a `FOR` loop | [FOR](../language/05-statements.md#for) |
| `CASE` | A label in a `SWITCHON` | [CASE](../language/05-statements.md#case) |
| `CLASS` | A class declaration | [CLASS](../language/14-classes-and-objects.md#class) |
| `DECL` | Fields of a class | [DECL](../language/14-classes-and-objects.md#decl) |
| `DEFAULT` | The label for no match in a `SWITCHON` | [DEFAULT](../language/05-statements.md#default) |
| `DEFER` | Reserved, with no meaning | [DEFER](../language/13-reserved-features.md#defer) |
| `DO` | Introduces a loop's or condition's statement | [Statements](../language/05-statements.md) |
| `ELSE` | The other branch of `IF` or `TEST` | [IF](../language/05-statements.md#if), [TEST](../language/05-statements.md#test) |
| `ENDCASE` | Leaves a `SWITCHON` | [ENDCASE](../language/05-statements.md#endcase) |
| `ENTIER` | Reserved; no routine on ROSLIN | [ENTIER](../language/13-reserved-features.md#entier) |
| `EQV` | Equality, at the precedence of `OR` | [EQV](../language/04-expressions.md#eqv) |
| `EXTENDS` | A class's base class | [EXTENDS](../language/14-classes-and-objects.md#extends) |
| `FALSE` | The constant 0 | [FALSE](../language/04-expressions.md#false) |
| `FINAL` | A method that cannot be overridden | [FINAL](../language/14-classes-and-objects.md#final) |
| `FINISH` | Returns from the current procedure | [FINISH](../language/05-statements.md#finish) |
| `FIX` | Float to integer | [FIX](../library/03-arithmetic.md#fix) |
| `FLET` | Declares float variables | [FLET](../language/03-declarations.md#flet) |
| `FLOAT` | Integer to float | [FLOAT](../library/03-arithmetic.md#float) |
| `FOCT` | A pack of eight floats | [FOCT](../language/10-packs.md#foct) |
| `FOR` | A counting loop | [FOR](../language/05-statements.md#for) |
| `FOREACH` | A loop over a list or vector | [FOREACH](../language/09-lists.md#foreach) |
| `FPAIR` | A pack of two floats | [FPAIR](../language/10-packs.md#fpair) |
| `FQUAD` | A pack of four floats | [FQUAD](../language/10-packs.md#fquad) |
| `FREELIST` | Frees a list | [FREELIST](../language/09-lists.md#freelist) |
| `FREEVEC` | Frees a heap vector | [FREEVEC](../language/07-vectors-and-memory.md#freevec) |
| `FSQRT` | Square root | [FSQRT](../library/03-arithmetic.md#fsqrt) |
| `FSTATIC` | Reserved, with no declaration form | [FSTATIC](../language/03-declarations.md#fstatic) |
| `FTABLE` | A vector of given floats | [FTABLE](../language/07-vectors-and-memory.md#ftable) |
| `FUNCTION` | A class method | [FUNCTION](../language/06-procedures-and-programs.md#function) |
| `FVALOF` | Another spelling of `VALOF` | [FVALOF](../language/04-expressions.md#fvalof) |
| `FVEC` | A vector of floats | [FVEC](../language/07-vectors-and-memory.md#fvec) |
| `GET` | Includes a file | [GET](../language/11-modules-and-get.md#get) |
| `GLOBAL` | Declares global variables | [GLOBAL](../language/03-declarations.md#global) |
| `GLOBALS` | Refused: the classic global vector | [GLOBALS](../language/03-declarations.md#globals) |
| `GOTO` | Jumps to a label | [GOTO](../language/05-statements.md#goto) |
| `HD` | The first value of a list | [HD](../language/09-lists.md#hd) |
| `IF` | A conditional statement | [IF](../language/05-statements.md#if) |
| `IN` | Part of `FOREACH` | [FOREACH](../language/05-statements.md#foreach) |
| `INTO` | Part of `SWITCHON` | [INTO](../language/05-statements.md#into) |
| `LEN` | The length of a vector, string or list | [LEN](../language/07-vectors-and-memory.md#len) |
| `LET` | Declares variables and procedures | [LET](../language/03-declarations.md#let) |
| `LIST` | Creates a list | [LIST](../language/09-lists.md#list) |
| `LOOP` | Starts the next pass of a loop | [LOOP](../language/05-statements.md#loop) |
| `MANAGED` | A class whose objects are disposed of by scope | [MANAGED](../language/14-classes-and-objects.md#managed) |
| `MANIFEST` | Declares constants | [MANIFEST](../language/03-declarations.md#manifest) |
| `MANIFESTLIST` | Creates a list | [MANIFESTLIST](../language/09-lists.md#manifestlist) |
| `NEQV` | Bitwise exclusive OR | [NEQV](../language/04-expressions.md#neqv) |
| `NEW` | Creates an object | [NEW](../language/14-classes-and-objects.md#new) |
| `NOT` | Logical NOT | [NOT](../language/04-expressions.md#not) |
| `OCT` | A pack of eight small integers | [OCT](../language/10-packs.md#oct) |
| `OF` | Member access; part of `AS` types | [Members](../language/14-classes-and-objects.md#members) |
| `OR` | Logical OR | [OR](../language/04-expressions.md#or) |
| `PAIR` | A pack of two integers | [PAIR](../language/10-packs.md#pair) |
| `POINTER` | `POINTER TO` in an `AS` type | [POINTER](../language/13-reserved-features.md#pointer) |
| `POOL` | A block marked for autorelease pools | [POOL](../language/05-statements.md#pool) |
| `PRIVATE` | Class visibility | [PRIVATE](../language/14-classes-and-objects.md#private) |
| `PROTECTED` | Class visibility | [PROTECTED](../language/14-classes-and-objects.md#protected) |
| `PUBLIC` | Class visibility | [PUBLIC](../language/14-classes-and-objects.md#public) |
| `QUAD` | A pack of four integers | [QUAD](../language/10-packs.md#quad) |
| `REM` | Integer remainder | [REM](../language/04-expressions.md#rem) |
| `REPEAT` | Repeats a statement for ever | [REPEAT](../language/05-statements.md#repeat) |
| `REPEATUNTIL` | Repeats a statement until a condition holds | [REPEATUNTIL](../language/05-statements.md#repeatuntil) |
| `REPEATWHILE` | Repeats a statement while a condition holds | [REPEATWHILE](../language/05-statements.md#repeatwhile) |
| `REST` | The rest of a list | [REST](../language/09-lists.md#rest) |
| `RESULTIS` | Sets the value of a `VALOF` | [RESULTIS](../language/05-statements.md#resultis) |
| `RETAIN` | Keeps an object after its block | [RETAIN](../language/05-statements.md#retain) |
| `RETURN` | Leaves the current procedure | [RETURN](../language/05-statements.md#return) |
| `ROUTINE` | A class method | [ROUTINE](../language/06-procedures-and-programs.md#routine) |
| `SELF` | The object of a method | [SELF](../language/14-classes-and-objects.md#self) |
| `STATIC` | Parsed, but given no storage | [STATIC](../language/03-declarations.md#static) |
| `SUPER` | The base class's method | [SUPER](../language/14-classes-and-objects.md#super) |
| `SWITCHON` | A choice among cases | [SWITCHON](../language/05-statements.md#switchon) |
| `TABLE` | A vector of given values | [TABLE](../language/07-vectors-and-memory.md#table) |
| `TEST` | A two-way conditional statement | [TEST](../language/05-statements.md#test) |
| `THEN` | Introduces the statement of `IF`, `UNLESS` or `TEST` | [IF](../language/05-statements.md#if) |
| `TL` | The rest of a list | [TL](../language/09-lists.md#tl) |
| `TO` | The limit of a `FOR` loop | [FOR](../language/05-statements.md#for) |
| `TRUE` | The constant 1 | [TRUE](../language/04-expressions.md#true) |
| `TRUNC` | Reserved; no routine on ROSLIN | [TRUNC](../language/13-reserved-features.md#trunc) |
| `TYPE` | Reserved; no routine on ROSLIN | [TYPE](../language/13-reserved-features.md#type) |
| `TYPEOF` | Reserved; no routine on ROSLIN | [TYPEOF](../language/13-reserved-features.md#typeof) |
| `UNLESS` | A negative conditional statement | [UNLESS](../language/05-statements.md#unless) |
| `UNTIL` | A loop while a condition is false | [UNTIL](../language/05-statements.md#until) |
| `USING` | A variable for one statement, and an object freed at its end | [USING](../language/05-statements.md#using) |
| `VALOF` | A block as an expression | [VALOF](../language/04-expressions.md#valof) |
| `VEC` | A vector | [VEC](../language/07-vectors-and-memory.md#vec) |
| `VIRTUAL` | A method that classes are expected to override | [VIRTUAL](../language/14-classes-and-objects.md#virtual) |
| `WHILE` | A loop while a condition is true | [WHILE](../language/05-statements.md#while) |
| `XOR` | Logical exclusive OR | [XOR](../language/04-expressions.md#xor) |

`ABSTRACT` has a meaning only before `CLASS`, `ROUTINE` and `FUNCTION`, and is an ordinary name elsewhere. See [ABSTRACT](../language/14-classes-and-objects.md#abstract).

These names are not keywords but have a fixed meaning: `START`, the program's entry point, and the names of the built-in routines, such as `WRITES`, which the [library reference](../library/01-output.md) describes.

## Symbols

| Symbol | Meaning | See |
|---|---|---|
| `$(` `$)` | Section brackets | [Blocks](../language/05-statements.md#blocks) |
| `{` `}` | Brackets for a block that frees its scope memory at the end | [Brace blocks](../language/07-vectors-and-memory.md#brace-blocks) |
| `(` `)` | Grouping, parameters and arguments | [Expressions](../language/04-expressions.md#precedence) |
| `[` `]` | A `VEC` list; an Objective-C message | [VEC](../language/07-vectors-and-memory.md#vec) |
| `,` | Separates items in lists | |
| `;` | Separates statements and declarations | [Separating statements](../language/05-statements.md#separating-statements) |
| `:` | Ends a label or a `CASE` | [Labels](../language/05-statements.md#labels) |
| `:=` | Assignment | [Assignment](../language/05-statements.md#assignment) |
| `->` | The conditional expression | [Conditional](../language/04-expressions.md#conditional) |
| `+` `-` `*` `/` | Arithmetic | [Addition](../language/04-expressions.md#addition), [multiplication](../language/04-expressions.md#multiplication) |
| `+.` `-.` `*.` `/.` | Floating-point arithmetic; also `+#` `-#` `*#` `/#` | [Floating-point arithmetic](../language/04-expressions.md#floating-point-arithmetic) |
| `=` `~=` `<` `<=` `>` `>=` | Comparison | [Comparison](../language/04-expressions.md#comparison) |
| `=.` `~=.` `<.` `<=.` `>.` `>=.` | Floating-point comparison; also with `#` | [Floating-point comparison](../language/04-expressions.md#floating-point-comparison) |
| `&` | Bitwise AND | [BAND](../language/04-expressions.md#band) |
| `\|` | Bitwise OR; also the bracket of lane access | [BOR](../language/04-expressions.md#bor) |
| `~` | Bitwise NOT | [BNOT](../language/04-expressions.md#bnot) |
| `<<` `>>` | Shifts | [Shifts](../language/04-expressions.md#shifts) |
| `!` | Word indirection and subscript | [Indirection](../language/07-vectors-and-memory.md#indirection) |
| `%` | Byte indirection and subscript | [Byte subscript](../language/07-vectors-and-memory.md#byte-subscript) |
| `.%` | Float subscript | [Float subscript](../language/07-vectors-and-memory.md#float-subscript) |
| `%%` | Bit field | [Bit field](../language/07-vectors-and-memory.md#bit-field) |
| `@` | The address of a local variable | [Address](../language/07-vectors-and-memory.md#address) |
| `.` | Member access; with `\|` lane access | [Lane access](../language/10-packs.md#lane-access) |
| `?` | The null word, 0 | [The null word](../language/02-values-and-types.md#the-null-word) |
| `^` | A pointer marker in an `AS` type | [AS annotations](../language/02-values-and-types.md#as-annotations) |
| `#` | Starts an octal or hexadecimal number; on its own it is a token with no use | [Numbers](../language/01-lexical-elements.md#numbers) |
| `\` | A token with no use in the language | [Symbols](../language/01-lexical-elements.md#symbols) |
| `'` | Encloses a character constant | [Character constants](../language/01-lexical-elements.md#character-constants) |
| `"` | Encloses a string | [Strings](../language/01-lexical-elements.md#strings) |
| `*` in a string | Starts an escape | [Character constants](../language/01-lexical-elements.md#character-constants) |
| `//` | A comment to the end of the line | [Comments](../language/01-lexical-elements.md#comments) |
| `/*` `*/` | A comment over lines | [Comments](../language/01-lexical-elements.md#comments) |

## See also

- [Lexical elements](../language/01-lexical-elements.md)
- [Expressions and operators](../language/04-expressions.md)
