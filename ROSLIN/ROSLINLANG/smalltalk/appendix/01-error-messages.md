# Error messages

This appendix lists the messages that `!Smalltalk` produces, from the compiler, the library, the IDE and the front end. Smalltalk errors have no numbers. An error is an exception object with a class and a text.

## Compile errors

A compile error is reported as `parse error: ` or `compile error: `, then `<input>:LINE:COL: error: ` and the message. In a program's error box, `<input>` is the file's name. LINE and COL count from 1, and COL counts bytes.

### Lexical errors

| Message | Cause |
|---|---|
| `unterminated comment` | A `"` with no closing `"` |
| `unterminated string` | A `'` with no closing `'` |
| `'$' at end of input` | A `$` as the last character |
| `unexpected character 'c'` | A character that starts no token |
| `invalid '#' sequence` | A `#` followed by something that is not a symbol, `(` or `[` |
| `radix N out of range 2..=36` | `1r5` or `37r5` |
| `radix literal has no digits after 'r'` | `16r` with nothing after it |
| `digit 'C' is not valid in radix N` | `8r9`, `16rG` |
| `malformed float literal 'text'` | A decimal that cannot be read |
| `integer exponent too large (limit 10000 digits)` | `1e10001` |
| `scaled-decimal scale too large` | A scale above 65535 |

### Syntax errors

| Message | Cause |
|---|---|
| `expected an expression` | Something that cannot start an expression |
| `expected '.' after top-level statement` | Two statements in a file without a period between them |
| `expected '.' after statement` | The same, in a Do it |
| `expected ')'` | An unclosed parenthesis |
| `expected ']' to close block` | An unclosed block |
| `expected '\|' after block parameters` | `[ :x x + 1 ]` |
| `expected a parameter name after ':'` | `[ : \| ... ]` |
| `expected closing '\|' after temporaries` | `\| a b` with no closing bar |
| `cascade requires a message send` | `x; foo` |
| `cascade segment has no message` | `x foo; ; bar` |
| `'super' must be the receiver of a message send` | `^super` alone |
| `'name' is a reserved word` | Assigning to, or declaring, `self`, `super`, `nil`, `true` or `false` |
| `invalid literal array element` | Something in `#( )` that is not a literal |
| `expected ')' to close array literal` | An unclosed `#(` |
| `scaled-decimal literals are not supported inside literal arrays ...` | `#(1.5s2)` |
| `byte array element out of range 0..255` | `#[256]` or `#[-1]` |
| `byte array elements must be integers` | `#[a]` |
| `expected ']' to close byte array` | An unclosed `#[` |
| `expected '}' to close brace array` | An unclosed `{` |

### Class definition errors

| Message | Cause |
|---|---|
| `expected superclass name`, `expected new class name` | A malformed `subclass:` line |
| `expected '[' to start class body` | `Object subclass: Foo` with no body |
| `unexpected end of input in class body` | An unclosed class body |
| `expected a class item` | Something in a class body that is not a method, a variable declaration or a pragma |
| `expected closing '\|' after instance variables` | An unclosed instance variable list |
| `'Other class' does not match the class being defined ('Name')` | A class method written for another class's name |
| `expected '>>' after 'class'` | `Name class foo [ ]` |
| `invalid method pattern` | A method that starts with something that is not a selector |
| `expected a parameter name after keyword`, `... after binary selector` | A keyword or operator without a parameter |
| `expected '[' to start method body`, `expected ']' to close method body` | A method without its brackets |
| `malformed <indexable:> pragma` | `<indexable:>` without `oops` or `bytes` |
| `<indexable:> argument must be 'oops' or 'bytes', got 'x'` | Any other word |
| `malformed <classVars:> pragma` | `<classVars:` not closed by `>` |
| `unterminated pragma` | A `<` with no closing `>` |
| `superclass 'Name' not found` | The superclass is not defined |
| `'Name' is not a class` | The superclass names something that is not a class |
| `'Name' is already bound to a non-class value` | The class name is a global that is not a class |
| `cannot change shape of existing class Name` | A reopening that changes the instance variables or asks for indexing |
| `cannot change shape of existing class Name: superclass differs` | A reopening with another superclass |

### Method errors

| Message | Cause |
|---|---|
| `undeclared variable 'name'` | A name that is not a variable, an instance variable, a class variable or a global |
| `too many parameters (N > 15)` | More than 15 parameters |
| `too many temporaries/locals (N > 255)` | More than 255 temporaries |
| `too many captured variables (N > 255)` | More than 255 variables captured by blocks |
| `primitive method 'sel' takes N arguments but a primitive supports at most 7 ...` | A numbered primitive with more than 7 arguments |
| `duplicate primitive pragma` | Two `<primitive:>` pragmas |
| `expected an integer after <primitive:` | `<primitive: x>` |
| `expected '>' to close <primitive: N>` | An unclosed primitive pragma |
| `primitive id must not be negative`, `primitive id out of range 1..=65535` | A bad primitive number |
| `FFI pragma missing 'ret:'` | An FFI pragma without a result shape |
| `FFI pragma needs 'function:' (Tier 1, POSIX) or 'selector:' (Tier 2, Cocoa)` | Neither was given |
| `FFI pragma must not specify both 'function:' (Tier 1) and 'selector:' (Tier 2)` | Both were given |
| `FFI 'selector:' pragma missing 'class:'` | An Objective-C send without its class |
| `unknown keyword 'k' in <primitive: FFI …>`, `duplicate 'k' in FFI pragma` | A bad FFI keyword |
| `expected a symbol literal (#foo) after 'k'`, `expected '#(' after 'args:'`, `'args:' array elements must be bare shape symbols (g, f, h4, …)`, `expected 'true' or 'false' after 'classSide:'` | A bad FFI value |

## Errors the library signals

| Text | Signalled by |
|---|---|
| `does not understand SELECTOR` | `MessageNotUnderstood`, for a message with no method |
| `division by zero` | `ZeroDivide`, from `/` and the exact number classes |
| `large division unimplemented` | `SmallInteger` `//` and `\\` by zero or by a `LargeInteger` |
| `not implemented` | `SmallInteger \\` a `Double` |
| `index out of range: N` | `IndexOutOfBounds`, from `Array` and `String` |
| `index out of range` | `OrderedCollection at:`, `at:put:`, `removeAtIndex:` |
| `key not found: KEY` | `KeyNotFound`, from `signalKeyNotFound:` |
| `key not found` | `Dictionary at:`, `removeKey:`, `associationAt:` |
| `nil is not a valid key`, `nil is not a valid element` | `Dictionary at:put:`, `Set add:` |
| `element not found` | `detect:` with no match |
| `object not found` | `remove:` of an absent element |
| `collection is empty` | `removeFirst`, `removeLast` |
| `sum of an empty collection`, `max of an empty collection`, `min of an empty collection`, `fold: an empty collection` | A reduction of an empty collection |
| `end of stream` | `next` at the end of a stream |
| `symbols are immutable` | `Symbol at:put:` |
| `subclass responsibility` | An abstract method |
| `assertion failed`, `assertion failed: TEXT` | `assert:`, `assert:description:` |
| `sqrt of a negative number` | `sqrt` |
| `raisedTo: only supports integer exponents` | `raisedTo:` with a fraction or a `Double` |
| `factorial of a negative integer` | `factorial` |
| `floorLog: out of domain` | `floorLog:` |
| `bitAt: index must be >= 1`, `highBit: negative` | The bit methods |
| `with:do: collections must be the same size` | `with:do:` |
| `with:collect: collections must be the same size` | `with:collect:` |
| `compare: expects a String, got ...` | Comparing a string with something that is not one |
| `index out of bounds` | `at:ifAbsent:` and similar methods of some collections |
| `invalid month name`, `invalid day name` | `Date newDay:month:year:` and `Date dayOfWeek:` with an unknown name |
| `cannot spawn a worker (no boot registered, or at the cap)` | `Worker spawn` in `!Smalltalk`, which has no workers |
| `Interrupted (Escape)` | Escape pressed in a Smalltalk window |
| `NAME is not resumable` | `resume:` of an `Error` |
| `return: outside a handler`, `retry outside a handler`, `pass outside a handler`, `resume: outside a handler` | A handler verb used outside a handler |
| `Warning: TEXT` | An unhandled `Warning`, shown in the Transcript |
| `The pane has gone.` | A frame loop whose pane was closed |

## Messages of the IDE

| Message | Meaning |
|---|---|
| `Error: TEXT` | An error in a Do it or a window's handler, in the Transcript |
| `Filed in.` | File it in kept the text in your layer |
| `Filed in from NAME, saved: what you accept in its classes is written there.` | File it in of a Workspace with a file |
| `Saved to NAME: a class in it has a new shape, which *Smalltalk uses at once; here, Restart and File it in again.` | A filed-in class changed its variables |
| `Save the workspace first (Save as): a program is run from its file.` | A Run item in a Workspace with no file |
| `Save it first: an application is run from its file.` | Run in an App editor whose text has no file |
| `A class in it has a new shape: Run uses it at once; here, Restart and File in again.` | File in of an App editor changed a class's variables |
| `PATH was not saved: REASON` | A file could not be written |
| `The Browser wrote into NAME; a Workspace showing it has changes of its own, not saved, and keeps them.` | A Workspace kept its own text |
| `NAME is left out: REASON` | One of your changes did not compile at the start |
| `N of your changes did not compile over this world; the rest are in use.` | The number of changes that did not compile |
| `NAME has been changed in this release of Smalltalk since you changed it: your version is the one in use.` | A shipped method changed under yours |
| `Smalltalk started with the world as shipped (Shift was held): ...` | Shift was held at the start |
| `Your changes cannot be kept: REASON` | The layer could not be opened |
| `Your changes were not put over the world: REASON` | Loading the layer failed |
| `The IDE did not start: REASON` | The first Workspace could not be opened |
| `The world is as shipped. Your changes were put by, ...` | World as shipped renamed the layer |
| `The world is as shipped: there are no changes of yours to put by.` | World as shipped with no layer |
| `Your changes could not be put by, so the world still has them.` | The rename failed |
| `Smalltalk's engine stopped (perhaps a stack that ran out) and was started again: what you accepted or filed in is there.` | The engine restarted |
| `GamePane: this program is not in a pane, so nothing is drawn. Run it in GamePane or GraphTask.` | `GamePane` used outside a pane |

## Messages of the front end and the pane runner

| Message | Meaning |
|---|---|
| `Smalltalk's engine could not be started.` | The engine program could not be opened |
| `Smalltalk's engine keeps stopping: Restart from the icon bar menu to try again.` | More than three restarts within a minute |
| `The program stopped: Smalltalk's engine ended (perhaps a stack that ran out).` | A program's engine ended without finishing |
| `Smalltalk cannot read PATH` | A program's file could not be read |
| `This program runs in !NAME, and there is no !NAME beside !Smalltalk.` | No pane application was found |
| `!NAME could not be started: REASON` | The pane application did not start |
| `The program could not be started: REASON` | A Run item's task did not start |
| `The window could not be made: REASON` | The front end's own window failed |
| `error a program in a pane has no windows` | A program in a pane asked for a window |
| `Smalltalk's engine stopped (perhaps a stack that ran out).` | In a pane, the engine ended without finishing, and `stpane` exits with 1 |
| `stpane [-base] [-class NAME] FILE [ARGUMENT...]` | `stpane` was run without a file, and exits with 2 |
| `stpane: it cannot find !Smalltalk` | `stpane` could not find its application |
