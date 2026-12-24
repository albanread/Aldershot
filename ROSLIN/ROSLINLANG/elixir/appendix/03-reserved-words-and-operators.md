# Reserved words and operators

This appendix lists Elixir's reserved words and its operators.

## Reserved words

These words cannot be used as names of variables or functions:

| Word | Use |
|---|---|
| `true`, `false`, `nil` | The atoms of booleans and nothing |
| `when` | Starts a guard |
| `and`, `or`, `not`, `in` | Operators |
| `fn` | An anonymous function |
| `do`, `end` | A block |
| `catch`, `rescue`, `after`, `else` | Parts of `try`, `receive`, `with` and `if` |

Words such as `def`, `if`, `case`, `for` and `defmodule` are macros of `Kernel`, not reserved words, although it is unwise to define others with those names.

## Operators

| Operator | Meaning |
|---|---|
| `+`, `-`, `*`, `/`, `**` | Arithmetic; `/` always returns a float |
| `==`, `!=`, `===`, `!==` | Equality: by value, or exactly |
| `<`, `>`, `<=`, `>=` | Order |
| `and`, `or`, `not` | Boolean, strict |
| `&&`, `\|\|`, `!` | Boolean, on truthiness |
| `++`, `--` | List join and subtract |
| `<>` | Binary join |
| `in`, `not in` | Membership |
| `..`, `..//` | Ranges |
| `=` | Match |
| `^` | Pin |
| `\|>` | Pipe |
| `&` | Capture |
| `=~` | Matches a string or regular expression |
| `@` | Module attribute |
| `::` | Type, in specs and binary segments |
| `\|` | Cons, and map update |
| `=>` | Map key |
| `<-` | Generator, and `with` clause |
| `\\` | Default argument |
| `->` | Clause |
| `.` | Call, and field |
| `&&&`, `\|\|\|`, `~~~`, `<<<`, `>>>` | Bitwise, with `import Bitwise` |
| `<~`, `~>`, `<~>`, `<<~`, `~>>`, `+++`, `---` | No built-in meaning; free for libraries |

[Operators](../language/04-operators.md#precedence) gives their precedence.

## Punctuation

| Token | Meaning |
|---|---|
| `( )` | Calls, grouping |
| `[ ]` | Lists, keyword lists, access |
| `{ }` | Tuples |
| `%{ }` | Maps |
| `%Name{ }` | Structs |
| `<< >>` | Binaries |
| `,` | Separates items |
| `;` | Separates expressions on one line |
| `:` | Starts an atom; a keyword's key |
| `?` | A character's code: `?a` |
| `~` | A sigil |
| `#` | A comment; `#{}` interpolates in strings |
| `"""` | A heredoc |
