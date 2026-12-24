# Keyword table

This appendix lists Mojo's reserved words, its contextual words, its decorators, its operators and the file types a Mojo programmer meets on ROSLIN, each with the chapter that describes it. [Lexical structure](../language/01-lexical-structure.md#reserved-words) explains which words can be used as names.

## Reserved words

| Word | Meaning | Chapter |
|---|---|---|
| `and` | Logical and | [Expressions](../language/04-expressions-and-operators.md#and) |
| `as` | Renames in `import`; binds in `with` | [Modules](../language/10-modules-and-packages.md#import), [with](../language/05-statements.md#with) |
| `assert` | Checks a condition | [Statements](../language/05-statements.md#assert) |
| `break` | Leaves a loop | [Statements](../language/05-statements.md#break) |
| `comptime` | Compile-time constant, `if`, `for`, `assert` | [Constants](../language/03-variables-and-constants.md#comptime), [compile time](../language/11-compile-time-programming.md#comptime) |
| `continue` | Continues with the loop's next iteration | [Statements](../language/05-statements.md#continue) |
| `def` | Declares a function or method | [Functions](../language/06-functions.md#def) |
| `elif` | A further condition of `if` | [Statements](../language/05-statements.md#if) |
| `else` | The last part of `if`, `for`, `while`, `try`; the conditional expression | [Statements](../language/05-statements.md#if) |
| `except` | Handles an error | [Errors](../language/09-errors.md#try) |
| `False` | The false `Bool` | [Types](../language/02-types-and-values.md#bool) |
| `finally` | Runs after a `try`, whatever happened | [Errors](../language/09-errors.md#try) |
| `for` | Loops over an iterable | [Statements](../language/05-statements.md#for) |
| `from` | Imports names from a module | [Modules](../language/10-modules-and-packages.md#import) |
| `if` | Runs a block on a condition | [Statements](../language/05-statements.md#if) |
| `import` | Imports a module | [Modules](../language/10-modules-and-packages.md#import) |
| `in` | Membership test; the iterable of `for` | [Expressions](../language/04-expressions-and-operators.md#in) |
| `is` | Identity test | [Expressions](../language/04-expressions-and-operators.md#is) |
| `lambda` | An anonymous function | [Expressions](../language/04-expressions-and-operators.md#lambda) |
| `let` | A name bound to a value without a copy | [References](../language/03-variables-and-constants.md#let) |
| `None` | The value of `NoneType` | [Types](../language/02-types-and-values.md#none-and-optional) |
| `not` | Logical not; `not in`, `is not` | [Expressions](../language/04-expressions-and-operators.md#not) |
| `or` | Logical or | [Expressions](../language/04-expressions-and-operators.md#or) |
| `pass` | Does nothing | [Statements](../language/05-statements.md#pass) |
| `raise` | Raises an error | [Errors](../language/09-errors.md#raise) |
| `ref` | A reference: a local name for a place, an argument, or a result | [References](../language/03-variables-and-constants.md#ref), [functions](../language/06-functions.md#ref) |
| `return` | Ends a function with its result | [Statements](../language/05-statements.md#return) |
| `struct` | Declares a struct | [Structs](../language/07-structs-and-traits.md#struct) |
| `trait` | Declares a trait | [Traits](../language/07-structs-and-traits.md#trait) |
| `True` | The true `Bool` | [Types](../language/02-types-and-values.md#bool) |
| `try` | Runs a block and handles its errors | [Errors](../language/09-errors.md#try) |
| `var` | Declares a variable; an owned argument | [Variables](../language/03-variables-and-constants.md#var) |
| `while` | Loops while a condition holds | [Statements](../language/05-statements.md#while) |
| `with` | Runs a block with a context | [Statements](../language/05-statements.md#with) |

These words are reserved but have no use in a ROSLIN program: `alias` (deprecated: use `comptime`), `async`, `await`, `case`, `class` (COM classes on Windows), `del`, `fn` (removed: use `def`), `global`, `match`, `nonlocal`, `yield`.

## Contextual words

These words have a meaning in one place only, and are ordinary names elsewhere.

| Word | Where | Meaning | Chapter |
|---|---|---|---|
| `mut` | Before an argument | A mutable reference | [Functions](../language/06-functions.md#mut) |
| `out` | Before an argument | The result, built in place | [Functions](../language/06-functions.md#out) |
| `deinit` | Before an argument | Consumed without its destructor | [Functions](../language/06-functions.md#deinit) |
| `imm` | Before an argument | An immutable reference, the default | [Functions](../language/06-functions.md#imm) |
| `read` | Before an argument | The same as `imm`, deprecated | [Functions](../language/06-functions.md#imm) |
| `raises` | After an argument list | The function can raise | [Errors](../language/09-errors.md#raises) |
| `capturing` | After an argument list | The function captures outer variables | [Functions](../language/06-functions.md#capturing) |
| `thin` | In a function type | A plain function with no state | [Functions](../language/06-functions.md#functions-as-values) |
| `abi` | After an argument list | The calling convention, as `abi("C")` | [Functions](../language/06-functions.md#function-effects) |
| `where` | After a signature | A condition on the parameters | [Compile time](../language/11-compile-time-programming.md#conditional-conformance) |
| `self` | First argument of a method | The value the method is called on | [Structs](../language/07-structs-and-traits.md#self) |
| `Self` | Inside a struct or trait | The struct's own type | [Structs](../language/07-structs-and-traits.md#self-1) |

## Decorators

| Decorator | Meaning | Chapter |
|---|---|---|
| `@always_inline` | Inline the function into each caller | [Functions](../language/06-functions.md#always_inline) |
| `@no_inline` | Never inline it | [Functions](../language/06-functions.md#no_inline) |
| `@export("name")` | Make the function visible to C | [Functions](../language/06-functions.md#export) |
| `@staticmethod` | A method with no `self` | [Structs](../language/07-structs-and-traits.md#static-methods) |
| `@fieldwise_init` | A constructor with one argument for each field | [Structs](../language/07-structs-and-traits.md#fieldwise_init) |
| `@implicit` | A constructor used for implicit conversion | [Structs](../language/07-structs-and-traits.md#implicit-conversion) |

## Operators

| Operators | Meaning | Chapter |
|---|---|---|
| `+ - * / // % **` | Arithmetic | [Expressions](../language/04-expressions-and-operators.md#arithmetic-operators) |
| `@` | Matrix multiplication, for types that define it | [Expressions](../language/04-expressions-and-operators.md#arithmetic-operators) |
| `& \| ^ ~ << >>` | Bitwise | [Expressions](../language/04-expressions-and-operators.md#bitwise-operators) |
| `== != < <= > >=` | Comparison | [Expressions](../language/04-expressions-and-operators.md#comparison-operators) |
| `x^` | Transfer | [Ownership](../language/08-ownership-and-lifetimes.md#transfer) |
| `:=` | Assignment expression | [Expressions](../language/04-expressions-and-operators.md#assignment-expression) |
| `= += -= *= /= //= %= **= &= \|= ^= <<= >>=` | Assignment | [Statements](../language/05-statements.md#assignment-1) |
| `a if c else b` | Conditional expression | [Expressions](../language/04-expressions-and-operators.md#conditional-expression) |

## File types

| Type | Name | Used for |
|---|---|---|
| &A6E | Mojo | Mojo source files (`.mojo`) |
| &FFF | Text | Text |
| &FEB | Obey | `!Run` and `!Boot` files, and other `*` command files |
| &FF9 | Sprite | `!Sprites` files and other sprite files |
| &FE1 | Makefile | Makefiles for `make` |
| &1000 | Directory | What `riscos.files` returns for a directory |
| &2000 | Application | What `riscos.files` returns for an application directory |

## See also

- [Lexical structure](../language/01-lexical-structure.md)
- [Expressions and operators](../language/04-expressions-and-operators.md)
