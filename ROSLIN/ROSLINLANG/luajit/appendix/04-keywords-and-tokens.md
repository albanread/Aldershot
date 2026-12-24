# Keywords and tokens

This appendix lists every keyword and token of LuaJIT's language, with a link to where each is described. The list contains the 21 reserved words, the 3 soft keywords, and the operators and punctuation.

## Reserved words

These words cannot be used as names.

| Word | Use | Described in |
|---|---|---|
| `and` | Logical and | [and](../language/05-operators.md#and) |
| `break` | Leave a loop | [break](../language/06-statements.md#break) |
| `do` | Start a block; the body of `while` and `for` | [do](../language/06-statements.md#do) |
| `else` | The last part of `if` | [if](../language/06-statements.md#if) |
| `elseif` | A further test in `if` | [if](../language/06-statements.md#if) |
| `end` | End a block, a function or a control structure | [statements](../language/06-statements.md) |
| `false` | The boolean false | [boolean](../language/02-types-and-values.md#boolean) |
| `for` | A numeric or generic loop | [numeric for](../language/06-statements.md#numeric-for), [generic for](../language/06-statements.md#generic-for) |
| `function` | Define a function | [function](../language/07-functions.md#function) |
| `if` | A conditional statement | [if](../language/06-statements.md#if) |
| `in` | Part of a generic `for` | [generic for](../language/06-statements.md#generic-for) |
| `local` | Declare local variables | [local](../language/06-statements.md#local) |
| `nil` | The value `nil` | [nil](../language/02-types-and-values.md#nil) |
| `not` | Logical not | [not](../language/05-operators.md#not) |
| `or` | Logical or | [or](../language/05-operators.md#or) |
| `repeat` | A loop tested at the end | [repeat](../language/06-statements.md#repeat) |
| `return` | Return from a function | [return](../language/06-statements.md#return) |
| `then` | Part of `if` | [if](../language/06-statements.md#if) |
| `true` | The boolean true | [boolean](../language/02-types-and-values.md#boolean) |
| `until` | The end of `repeat` | [repeat](../language/06-statements.md#repeat) |
| `while` | A loop tested at the start | [while](../language/06-statements.md#while) |

## Soft keywords

These words are keywords only where their statement can begin, and names everywhere else.

| Word | A keyword when | Described in |
|---|---|---|
| `goto` | It starts a statement and a name follows | [goto](../language/06-statements.md#goto) |
| `continue` | It starts a statement and its block ends straight after it | [continue](../language/06-statements.md#continue) |
| `const` | It starts a statement and a name or `function` follows | [const](../language/06-statements.md#const) |

## Operators

| Token | Meaning | Described in |
|---|---|---|
| `+` | Addition | [addition](../language/05-operators.md#addition) |
| `-` | Subtraction; negation | [subtraction](../language/05-operators.md#subtraction), [negation](../language/05-operators.md#negation) |
| `*` | Multiplication | [multiplication](../language/05-operators.md#multiplication) |
| `/` | Division | [division](../language/05-operators.md#division) |
| `%` | Modulo | [modulo](../language/05-operators.md#modulo) |
| `^` | Exponentiation | [exponentiation](../language/05-operators.md#exponentiation) |
| `#` | Length | [length](../language/05-operators.md#length-operator) |
| `&` | Bitwise and | [bitwise and](../language/05-operators.md#bitwise-and) |
| `\|` | Bitwise or; around the parameters of a short function | [bitwise or](../language/05-operators.md#bitwise-or), [short functions](../language/07-functions.md#short-function-expressions) |
| `~` | Bitwise exclusive or; bitwise not | [exclusive or](../language/05-operators.md#bitwise-exclusive-or), [not](../language/05-operators.md#bitwise-not) |
| `<<` | Shift left | [shift left](../language/05-operators.md#shift-left) |
| `>>` | Logical shift right | [logical shift right](../language/05-operators.md#logical-shift-right) |
| `~>>` | Arithmetic shift right | [arithmetic shift right](../language/05-operators.md#arithmetic-shift-right) |
| `..` | Concatenation | [concatenation](../language/05-operators.md#concatenation-operator) |
| `==` | Equal | [equal](../language/05-operators.md#equal) |
| `~=`, `!=` | Not equal | [not equal](../language/05-operators.md#not-equal) |
| `<`, `>`, `<=`, `>=` | Order | [relational operators](../language/05-operators.md#relational-operators) |
| `!` | Logical not | [not](../language/05-operators.md#not) |
| `&&` | Logical and | [and](../language/05-operators.md#and) |
| `\|\|` | Logical or; a short function with no parameters | [or](../language/05-operators.md#or) |
| `??` | Nil-coalescing | [nil-coalescing](../language/05-operators.md#nil-coalescing-operator) |
| `?` and `:` | The conditional operator | [conditional](../language/05-operators.md#conditional-operator) |
| `?.` | Safe navigation | [safe navigation](../language/05-operators.md#safe-navigation-operator) |
| `->` | The body of a short function | [short functions](../language/07-functions.md#short-function-expressions) |

## Assignment tokens

| Token | Meaning |
|---|---|
| `=` | Assignment; a field in a table constructor |
| `+=`, `-=`, `*=`, `/=`, `%=` | Arithmetic compound assignment |
| `&=`, `\|=`, `~=` | Bitwise compound assignment |
| `<<=`, `>>=`, `~>>=` | Shift compound assignment |
| `..=` | Concatenation compound assignment |

See [compound assignment](../language/06-statements.md#compound-assignment).

## Punctuation

| Token | Use |
|---|---|
| `(` `)` | Grouping; calls; parameter lists |
| `{` `}` | Table constructors |
| `[` `]` | Indexing; computed keys in constructors |
| `[[` `]]`, `[==[` `]==]` | Long strings and long comments |
| `::` | Around a label |
| `;` | Optional statement separator; field separator in constructors |
| `:` | Method calls and definitions; part of `?:` |
| `,` | Separates list items |
| `.` | Field access |
| `...` | Varargs |
| `--` | Starts a comment |
| `"`, `'` | Quote strings |

## Tokens in error messages

A syntax error names the token where the parser stopped. Besides the text of the token, it may show `<eof>` for the end of the chunk, `<name>` for a name, `<number>` for a number and `<string>` for a string.

See also: [lexical structure](../language/01-lexical-structure.md), [operators](../language/05-operators.md).
