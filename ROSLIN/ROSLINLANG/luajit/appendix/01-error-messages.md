# Error messages

This appendix lists the error messages of LuaJIT on ROSLIN: those of the `luajit` program, the compiler, the virtual machine, the libraries, the `riscos` library and the modules that come with `!LuaJIT`. The texts are LuaJIT's, which NewLua keeps, but the messages about limits of LuaJIT's bytecode and compiler do not occur. The errors have no numbers and are identified by their text. A `%s` or `'name'` in a message stands for the name or value that the message is about.

The [errors chapter](../language/09-errors.md) explains the form of a message and how to catch errors.

## The luajit program

| Message | Cause |
|---|---|
| `LuaJIT: <message>` | A script failed to load, or raised an error that nothing caught. The program exits with status 1. |
| `LuaJIT: cannot open <name>: No such file or directory` | No file has the script's name, with or without the suffixes `,18c`, `,fff` and `,feb`. |
| `LuaJIT: (error object is not a string)` | The uncaught error value was not a string. |

## Syntax errors

A syntax error has the form `chunk:line: message near 'token'`.

| Message | Cause |
|---|---|
| `unexpected symbol` | A token that cannot start or continue the construct |
| `'X' expected` | A required token is missing, such as `'end'`, `'then'`, `'='` or `')'` |
| `'X' expected (to close 'Y' at line N)` | A block or bracket opened at line N is not closed |
| `'=' or 'in' expected` | A `for` statement without either |
| `<name> or '...' expected` | A bad parameter list |
| `function arguments expected` | A method call without arguments after `obj:name` |
| `ambiguous syntax (function call x new statement)` | A line starts with `(` straight after an expression |
| `syntax error` | Another error in the structure of the code, such as safe navigation in a multiple assignment |
| `malformed number` | A number literal that cannot be read |
| `unfinished string` | A quoted string with no closing quote on its line |
| `unfinished long string` | A long string with no closing bracket |
| `unfinished long comment` | A long comment with no closing bracket |
| `invalid escape sequence` | An unknown escape, or a value out of range |
| `invalid long string delimiter` | A long bracket such as `[=x` |
| `cannot use '...' outside a vararg function` | `...` in a function not declared with it |
| `no loop to break` | `break` outside a loop |
| `no loop to continue` | `continue` outside a loop |
| `undefined label 'name'` | `goto` to a label that is not visible |
| `duplicate label 'name'` | Two labels with the same name in one block |
| `<goto name> jumps into the scope of local 'x'` | A `goto` past a local declaration |
| `<continue> jumps into the scope of local 'x'` | The same for `continue` |
| `attempt to assign to const variable 'x'` | An assignment to a `const` |
| `attempt to re-declare const variable 'x'` | One name twice in a `const` statement |
| `chunk has too many syntax levels` | A C declaration given to the FFI is nested too deeply |

## Runtime errors

| Message | Cause |
|---|---|
| `attempt to call a nil value` | Calling something that is not a function. With a name, the message is `attempt to call global 'f' (a nil value)` |
| `attempt to index a nil value` | Reading a field of something that is not a table |
| `attempt to perform arithmetic on a nil value` | Arithmetic on a value that is not a number |
| `attempt to concatenate a nil value` | `..` with a value that is not a string or number |
| `attempt to get length of a nil value` | `#` on a value that has no length |
| `attempt to compare number with string` | `<` and the like on values of different types |
| `attempt to compare two table values` | `<` and the like on tables without a shared `__lt` |
| `table index is nil` | Storing a value with the key `nil` |
| `table index is NaN` | Storing a value with the key `0/0` |
| `loop in gettable` | A chain of `__index` more than 100 long |
| `loop in settable` | A chain of `__newindex` more than 100 long |
| `stack overflow` | Recursion too deep |
| `not enough memory` | Memory could not be allocated |
| `'for' initial value must be a number` | A numeric `for` with a bad start |
| `'for' limit must be a number` | A numeric `for` with a bad limit |
| `'for' step must be a number` | A numeric `for` with a bad step |
| `attempt to yield across C-call boundary` | `coroutine.yield` where it cannot yield |
| `cannot resume dead coroutine` | Resuming a coroutine that has ended |
| `cannot resume non-suspended coroutine` | Resuming a coroutine that is running |
| `calling 'f' on bad self` | A method called on a value of the wrong type |
| `assertion failed!` | `assert` with no message |

## Library errors

A library function that is given a bad argument raises `bad argument #n to 'name' (reason)`. When the function's name is not known, as in a call through `pcall`, the name is `'?'`. The reasons are:

| Reason | Meaning |
|---|---|
| `X expected, got Y` | The argument has the wrong type, such as `number expected, got nil` |
| `value expected` | The argument is missing |
| `invalid value` | The value is out of range, such as a byte above 255 |
| `invalid option 'x'` | An option string that the function does not know |
| `invalid option` | An unknown letter in an option string |
| `index out of range` | A position outside what is allowed |
| `base out of range` | A base for `tonumber` outside 2 to 36 |
| `level out of range`, `invalid level` | A stack level that does not exist |
| `number out of range` | A number too large for the argument |
| `nil or table expected` | For `setmetatable` |
| `boolean or proxy expected` | For `newproxy` |
| `function or level expected` | For `getfenv` and `setfenv` |

Other messages from the libraries:

| Message | From |
|---|---|
| `cannot change a protected metatable` | `setmetatable` on a table whose metatable has `__metatable` |
| `invalid key to 'next'` | `next` with a key that is not in the table |
| `too many results to unpack` | `unpack` of a range too long |
| `'setfenv' cannot change environment of given object` | `setfenv` on a C function |
| `'tostring' must return a string to 'print'` | A `__tostring` that returns another type |
| `reader function must return a string` | `load` with a function that returns something else |
| `attempt to load chunk with wrong mode` | `load` with a mode that does not allow the chunk |
| `cannot load incompatible bytecode` | Bytecode from LuaJIT itself, or a dump from another program |
| `cannot load malformed bytecode` | A damaged dump |
| `unable to dump given function` | `string.dump` of a C function |
| `wrong number of arguments to 'insert'` | `table.insert` with four or more arguments |
| `invalid value (table) at index N in table for 'concat'` | `table.concat` of a list that contains a non-string |
| `invalid order function for sorting` | `table.sort` with an inconsistent comparison |
| `invalid option '%y' to 'format'` | `string.format` with a bad conversion |
| `invalid replacement value (a table)` | `string.gsub` given a bad replacement |
| `invalid capture index` | `%n` for a capture that does not exist |
| `malformed pattern (ends with '%')` | A pattern that ends in `%` |
| `malformed pattern (missing ']')` | A set without `]` |
| `missing '[' after '%f' in pattern` | `%f` without a set |
| `invalid pattern capture` | A bad capture in a pattern |
| `unfinished capture` | A capture used before it is closed |
| `too many captures` | More than 32 captures |
| `pattern too complex` | A match that recurses too deeply |
| `attempt to use a closed file` | A method on a closed file |
| `cannot close standard file` | `io.close()` with the default output on `io.stdout` |
| `unable to generate a unique filename` | `os.tmpname` failed |
| `field 'day' missing in date table` | `os.time` without a needed field |
| `name conflict for module 'name'` | `module` meets a field that is not a table |
| `loop or previous error loading module 'name'` | `require` of a module that is still loading or failed before |
| `module 'name' not found:` | `require` found no loader |
| `unknown or malformed optimization flag 'x'` | `jit.opt.start` with a bad argument |

## FFI and string buffer errors

| Message | Cause |
|---|---|
| `declaration specifier expected` | C declaration syntax not understood |
| `invalid C type` | A type that cannot be used there |
| `size of C type is unknown or too large` | `ffi.new` of an incomplete type |
| `undeclared or implicit tag 'x'` | A `struct x` that was never declared |
| `attempt to redefine 'x'` | A second declaration of a type |
| `too many initializers for 'x'` | More initial values than fields |
| `cannot convert 'x' to 'y'` | A value that cannot become the C type |
| `'x' has no member named 'y'` | A field that the structure lacks |
| `'x' cannot be indexed` | Indexing a C value that has no elements |
| `attempt to get length of 'x'` | `#` on cdata without `__len` |
| `attempt to perform arithmetic on 'x' and 'y'` | Arithmetic on unsuitable C types |
| `attempt to compare 'x' with 'y'` | Comparison of unsuitable C types |
| `'x' is not callable` | Calling a C value that is not a function |
| `wrong number of arguments for function call` | A C function called with the wrong count |
| `attempt to write to constant location` | Writing through a `const` pointer |
| `missing declaration for symbol 'x'` | `ffi.C.x` without a declaration |
| `bad callback`, `too many callbacks` | FFI callback problems |
| `cannot put buffer into itself` | `buf:put(buf)` |
| `bad options table` | `buffer.new` with bad options |
| `cannot serialize 'function'` | Encoding a value that cannot be encoded |
| `cannot deserialize tag 0xNN` | Decoding data that is not an encoding |
| `too deep to serialize` | Tables nested too deeply |
| `duplicate table key` | Damaged encoded data |
| `unexpected end of buffer` | Decoding from an empty or short buffer |
| `left-over data in buffer` | `buffer.decode` of a string with more after the value |

## The riscos library

`riscos.sys` returns these messages after `nil` and does not raise them. The other functions raise their errors.

| Message | Cause |
|---|---|
| `sys: SWI name not known` | No SWI has the name given |
| `sys: bad swi type` | The SWI is neither a name nor a number |
| `sys: bad arg type` | A register value that is not a number, string or `nil` |
| `sys: string argument too long` | A string of more than 255 bytes |
| `SWI &XXXXX not known` | A SWI number that ROSLIN does not provide |
| The SWI's own message | The SWI failed |
| `dim: negative argument` | `riscos.dim` with a negative size |
| `dim: bad argument type` | `riscos.dim` with neither a number nor a string |
| `$: string required` | Assigning a value that is neither a string nor a number to `riscos["$"]` |

## The gamepane module

The module raises each SWI's error with the SWI's name in front, such as `GamePane_Text: ...`.

| Message | Cause |
|---|---|
| `this program is not in a game pane: drag it onto !GamePane or !GraphTask` | A drawing call in a program that no pane runs |
| `GamePane's sprites and tiles are !GamePane's: drag the program onto it` | A sprite or tile call in GraphTask |
| `that tune is not ABC the player knows` | `gp.tune` with text the player cannot read |
| `the game pane has room for 64 tunes` | A 65th tune |
| `there is no tune of that number` | `gp.music` with an unknown number |
| `there is no sound effect of that number` | `gp.effect` with a number above 4 |
| `that GamePane call is not on ROSLIN` | A GamePane SWI that ROSLIN does not provide |

## The declaritive module

The module raises each SWI's error with the SWI's name in front, such as `Declaritive_Create: ...`. It also raises `declaritive: cannot write a function as JSON`, and similar messages for other types, when a spec contains a value that JSON cannot represent. An error in a handler is shown in an error box by `app:report`, and the program continues.

See also: [errors](../language/09-errors.md), [limits](02-limits.md).
