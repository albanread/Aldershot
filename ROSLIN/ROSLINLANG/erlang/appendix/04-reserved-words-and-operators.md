# Reserved words and operators

This appendix lists Erlang's reserved words, which cannot be used as unquoted atoms, and its operators and punctuation.

## Reserved words

| Word | Use |
|---|---|
| `after` | The timeout of `receive`; the clean-up part of `try` |
| `and`, `andalso` | Boolean and, eager and short-circuit |
| `band`, `bnot`, `bor`, `bsl`, `bsr`, `bxor` | Bitwise operators |
| `begin` | Starts a block |
| `case`, `of` | The `case` expression |
| `catch` | The `catch` expression; the handlers of `try` |
| `cond`, `let` | Reserved, not used |
| `div`, `rem` | Integer division and remainder |
| `else` | The handlers of `maybe` |
| `end` | Ends `begin`, `case`, `fun`, `if`, `maybe`, `receive` and `try` |
| `fun` | A fun |
| `if` | The `if` expression |
| `maybe` | The `maybe` expression |
| `not` | Boolean not |
| `or`, `orelse`, `xor` | Boolean or, eager and short-circuit, and exclusive or |
| `receive` | Receives a message |
| `try` | The `try` expression |
| `when` | Starts a guard |

An atom with one of these names is written in quotes, as in `'end'` and `'maybe'`.

## Operators

| Operator | Meaning |
|---|---|
| `+`, `-`, `*`, `/` | Arithmetic; `/` always returns a float |
| `div`, `rem` | Integer division and remainder |
| `band`, `bor`, `bxor`, `bnot`, `bsl`, `bsr` | Bitwise operations on integers |
| `==`, `/=` | Equal, not equal, numbers compared by value |
| `=:=`, `=/=` | Exactly equal, exactly not equal |
| `<`, `>`, `=<`, `>=` | Order |
| `not`, `and`, `or`, `xor` | Boolean |
| `andalso`, `orelse` | Short-circuit boolean |
| `++`, `--` | List join and subtract |
| `=` | Match |
| `?=` | Conditional match, in `maybe` |
| `!` | Send |
| `catch` | Catch, as a prefix operator |

[Expressions](../language/04-expressions.md#operator-precedence) gives their precedence.

## Punctuation

| Token | Meaning |
|---|---|
| `.` | Ends a form or a shell entry |
| `,` | Separates expressions, arguments, elements, and guard tests meaning *and* |
| `;` | Separates clauses, and guards meaning *or* |
| `->` | Separates a clause's head from its body |
| `:` | Module and function in a call; class and reason in a `catch` pattern |
| `( )` | Grouping, and arguments |
| `[ ]`, `\|` | Lists, and a list's tail |
| `{ }` | Tuples |
| `<< >>` | Binaries |
| `#{ }` | Maps |
| `#Name{ }`, `#Name.field` | Records |
| `=>`, `:=` | Map fields: set, and update or match |
| `\|\|` | Comprehension |
| `<-`, `<=`, `<:-`, `<:=`, `&&` | Generators |
| `?` | A macro |
| `??` | A macro argument's text |
| `$` | A character literal |
| `%` | A comment |
| `-` | Starts an attribute |
| `~` | Starts a sigil; starts a format directive inside a format string |
| `"""` | Starts and ends a triple-quoted string |
