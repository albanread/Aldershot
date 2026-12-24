# Keywords and tokens

This appendix is a quick reference to Python's reserved words, its soft keywords, its operators and delimiters, and the names that are built in. Each entry links to the place in this manual that describes it.

## Keywords

The 35 keywords of Python 3.14 cannot be used as names. `keyword.kwlist` lists them, and `keyword.iskeyword(s)` tests a string.

| Keyword | Use | Described in |
|---|---|---|
| `False` | The false value | [False](../library/02-built-in-constants.md#false) |
| `None` | The absence of a value | [None](../library/02-built-in-constants.md#none) |
| `True` | The true value | [True](../library/02-built-in-constants.md#true) |
| `and` | Boolean and | [and](../language/03-expressions.md#and) |
| `as` | Names in `import`, `with`, `except` and `case` | [import](../language/04-simple-statements.md#import), [with](../language/05-compound-statements.md#with) |
| `assert` | Checks a condition | [assert](../language/04-simple-statements.md#assert) |
| `async` | Coroutine functions, loops and contexts | [async def](../language/08-iterators-generators-async.md#async-def) |
| `await` | Waits for an awaitable | [await](../language/08-iterators-generators-async.md#await) |
| `break` | Leaves a loop | [break](../language/04-simple-statements.md#break) |
| `class` | Defines a class | [class](../language/07-classes.md#class) |
| `continue` | Continues with the next pass of a loop | [continue](../language/04-simple-statements.md#continue) |
| `def` | Defines a function | [def](../language/06-functions.md#def) |
| `del` | Deletes names, items and attributes | [del](../language/04-simple-statements.md#del) |
| `elif` | Another test in an `if` | [elif](../language/05-compound-statements.md#elif) |
| `else` | The last clause of `if`, `for`, `while` and `try` | [else](../language/05-compound-statements.md#else) |
| `except` | Handles exceptions | [except](../language/05-compound-statements.md#except) |
| `finally` | Runs on leaving a `try` | [finally](../language/05-compound-statements.md#finally) |
| `for` | Loops over an iterable; also in comprehensions | [for](../language/05-compound-statements.md#for) |
| `from` | Imports names; also `raise ... from` and `yield from` | [from](../language/04-simple-statements.md#from) |
| `global` | Declares module-level names | [global](../language/04-simple-statements.md#global) |
| `if` | Runs code on a condition; also in comprehensions and conditional expressions | [if](../language/05-compound-statements.md#if) |
| `import` | Imports a module | [import](../language/04-simple-statements.md#import) |
| `in` | Membership, and the iterable of `for` | [Membership tests](../language/03-expressions.md#membership-tests) |
| `is` | Identity | [Identity tests](../language/03-expressions.md#identity-tests) |
| `lambda` | An anonymous function | [lambda](../language/03-expressions.md#lambda) |
| `nonlocal` | Declares names of an enclosing function | [nonlocal](../language/04-simple-statements.md#nonlocal) |
| `not` | Boolean not; also `not in` and `is not` | [not](../language/03-expressions.md#not) |
| `or` | Boolean or | [or](../language/03-expressions.md#or) |
| `pass` | Does nothing | [pass](../language/04-simple-statements.md#pass) |
| `raise` | Raises an exception | [raise](../language/04-simple-statements.md#raise) |
| `return` | Leaves a function with a value | [return](../language/04-simple-statements.md#return) |
| `try` | Handles exceptions in a block | [try](../language/05-compound-statements.md#try) |
| `while` | Loops while a condition is true | [while](../language/05-compound-statements.md#while) |
| `with` | Runs a block in a context manager | [with](../language/05-compound-statements.md#with) |
| `yield` | Produces a value from a generator | [yield](../language/08-iterators-generators-async.md#yield) |

## Soft keywords

These four names are keywords only in particular places, and ordinary names elsewhere. `keyword.softkwlist` lists them.

| Soft keyword | Special in | Described in |
|---|---|---|
| `match` | The first word of a match statement | [match](../language/11-pattern-matching.md#match) |
| `case` | Each clause of a match statement | [case](../language/11-pattern-matching.md#case) |
| `_` | The wildcard pattern in a `case` | [Wildcard pattern](../language/11-pattern-matching.md#wildcard-pattern) |
| `type` | The first word of a type alias statement | [type](../language/12-annotations-and-types.md#type) |

## Operators

| Token | Name | Described in |
|---|---|---|
| `+` | Addition, unary plus, concatenation | [Addition and subtraction](../language/03-expressions.md#addition-and-subtraction) |
| `-` | Subtraction, negation, set difference | [Addition and subtraction](../language/03-expressions.md#addition-and-subtraction) |
| `*` | Multiplication, repetition; unpacking in calls and displays | [Multiplication and division](../language/03-expressions.md#multiplication-and-division) |
| `**` | Power; dictionary unpacking | [Power](../language/03-expressions.md#power) |
| `/` | True division | [Multiplication and division](../language/03-expressions.md#multiplication-and-division) |
| `//` | Floor division | [Multiplication and division](../language/03-expressions.md#multiplication-and-division) |
| `%` | Remainder; string formatting | [Multiplication and division](../language/03-expressions.md#multiplication-and-division) |
| `@` | Matrix multiplication; decorators | [Decorators](../language/06-functions.md#decorators) |
| `<<`, `>>` | Shifts | [Shifts](../language/03-expressions.md#shifts) |
| `&`, `\|`, `^` | Bitwise and, or, exclusive or; set operations | [Bitwise operators](../language/03-expressions.md#bitwise-operators) |
| `~` | Bitwise not | [Unary operators](../language/03-expressions.md#unary-operators) |
| `<`, `>`, `<=`, `>=`, `==`, `!=` | Comparisons | [Comparisons](../language/03-expressions.md#comparisons) |
| `:=` | Assignment expression | [Assignment expressions](../language/03-expressions.md#assignment-expressions) |

[Operator precedence](../language/03-expressions.md#operator-precedence) shows how the operators combine.

## Delimiters

| Token | Use |
|---|---|
| `(` `)` | Grouping, calls, tuples, generator expressions |
| `[` `]` | Lists, subscriptions, slicings, comprehensions |
| `{` `}` | Dictionaries, sets, comprehensions, f-string fields |
| `,` | Separates items and arguments; makes tuples |
| `:` | Ends a header line; slices; dictionary items; annotations; format specifications |
| `.` | Attribute references; relative imports |
| `;` | Separates simple statements on one line |
| `=` | Assignment; keyword arguments; defaults |
| `->` | Return annotation |
| `+=`, `-=`, `*=`, `/=`, `//=`, `%=`, `@=`, `&=`, `\|=`, `^=`, `>>=`, `<<=`, `**=` | Augmented assignment |
| `...` | The `Ellipsis` literal |
| `#` | Starts a comment |
| `\` | Joins lines; starts escape sequences in strings |
| `!` | Conversions in f-strings, such as `!r` |

## String prefixes

| Prefix | Meaning |
|---|---|
| `r` | Raw string |
| `b` | Bytes |
| `f` | Formatted string |
| `t` | Template string |
| `u` | Ordinary string, kept for compatibility |
| `rb`, `br`, `rf`, `fr`, `rt`, `tr` | The combinations |

[String prefixes](../language/01-lexical-structure.md#string-prefixes) describes them.

## Built-in names

| Kind | Names |
|---|---|
| Functions | `abs`, `aiter`, `all`, `anext`, `any`, `ascii`, `bin`, `breakpoint`, `callable`, `chr`, `compile`, `delattr`, `dir`, `divmod`, `eval`, `exec`, `format`, `getattr`, `globals`, `hasattr`, `hash`, `hex`, `id`, `input`, `isinstance`, `issubclass`, `iter`, `len`, `locals`, `max`, `min`, `next`, `oct`, `open`, `ord`, `pow`, `print`, `repr`, `round`, `setattr`, `sorted`, `sum`, `vars`, `__import__` |
| Classes | `bool`, `bytearray`, `bytes`, `classmethod`, `complex`, `dict`, `enumerate`, `filter`, `float`, `frozenset`, `int`, `list`, `map`, `memoryview`, `object`, `property`, `range`, `reversed`, `set`, `slice`, `staticmethod`, `str`, `super`, `tuple`, `type`, `zip` |
| Constants | `False`, `True`, `None`, `NotImplemented`, `Ellipsis`, `__debug__` |
| Added by `site` | `help`, `exit`, `quit`, `copyright`, `credits`, `license` |
| Exceptions | Every class in [Built-in exceptions](../library/09-exceptions.md) |

[Built-in functions](../library/01-built-in-functions.md) describes each function.

## See also

- [Lexical structure](../language/01-lexical-structure.md)
- [Character set](05-character-set.md)
