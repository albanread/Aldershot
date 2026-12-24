# Keywords and operators

This appendix lists Gleam's keywords, its operators and its punctuation.

## Keywords

| Keyword | Use |
|---|---|
| `as` | An alias in an import; a name for a whole pattern; a message for `panic`, `todo`, `let assert`, `assert` and `echo` |
| `assert` | Checks a condition, and with `let`, a pattern |
| `case` | Chooses between patterns |
| `const` | A module constant |
| `echo` | Prints a value for debugging |
| `fn` | A function |
| `if` | A guard in a `case` clause |
| `import` | Imports a module |
| `let` | Binds a name |
| `opaque` | A public type whose constructors are private |
| `panic` | Stops the process |
| `pub` | Makes a definition public |
| `todo` | Marks code not written yet |
| `type` | A custom type or an alias |
| `use` | Passes the rest of a block as a callback |

Reserved but not used: `auto`, `delegate`, `derive`, `else`, `implement`, `macro`, `test`.

## Operators

| Operator | Types | Meaning |
|---|---|---|
| `+` `-` `*` `/` `%` | Int | Arithmetic; `/` and `%` by zero give 0 |
| `+.` `-.` `*.` `/.` | Float | Arithmetic; `/.` by zero gives 0.0 |
| `<` `>` `<=` `>=` | Int | Order |
| `<.` `>.` `<=.` `>=.` | Float | Order |
| `==` `!=` | Any, both the same | Equality by structure |
| `&&` `\|\|` | Bool | And, or; the right side is evaluated only when needed |
| `!` | Bool | Not |
| `-` (unary) | Int | Negation |
| `<>` | String | Concatenation |
| `\|>` | Any | Passes the left value as the first argument of the call on the right |

[Expressions and operators](../language/03-expressions-and-operators.md#precedence) gives their precedence.

## Punctuation

| Token | Meaning |
|---|---|
| `( )` | Calls and parameters |
| `{ }` | Blocks, bodies, type definitions, `case` |
| `[ ]` | Lists |
| `#( )` | Tuples |
| `<< >>` | Bit arrays |
| `,` | Separates items |
| `.` | Fields, tuple elements, module members |
| `..` | The rest of a list; a record update; ignored fields |
| `:` | Annotations, labels, segment options |
| `->` | Return types; `case` clauses |
| `<-` | `use` |
| `=` | Binding |
| `\|` | Alternative patterns |
| `_` | A discard; a capture's hole |
| `@` | An attribute |
| `//`, `///`, `////` | Comments, and documentation |
