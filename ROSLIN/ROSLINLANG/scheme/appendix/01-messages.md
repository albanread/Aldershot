# Messages

This appendix lists the messages that `!Scheme` and Scheme programs show, grouped by where they come from. Chez Scheme's conditions have no numbers, and are identified by their condition types and messages. RISC OS errors, which the `riscos` library reports, do have numbers.

## The front end's error boxes

These appear in RISC OS error boxes, titled `Scheme`.

| Message | Cause |
|---|---|
| `The Scheme engine could not be started (PATH, error N).` | The engine program is missing or could not run. The window stays open without an engine. |
| `The window could not be made: TEXT` | Declaritive refused the main window. `!Scheme` ends. |
| `Save the buffer first: it is the file that is run.` | Run in > a task window, GraphTask or GamePane, on a buffer with no file. |
| `The task window could not be started: TEXT` | Run in > A task window failed. |
| `!GraphTask could not be started: TEXT`, `!GamePane could not be started: TEXT` | The application beside `!Scheme` is missing or failed. |
| `The file could not be saved: the REPL says why.` | A save failed. The REPL shows the reason. |
| `The file could not be saved: TEXT` | A save asked for when closing a buffer or quitting failed. The close or quit is abandoned. |
| `The sample could not be copied into Home.Documents.Scheme` | A program of the Samples menu could not be copied to your home directory. |
| `!Help could not be opened: TEXT` | Help... on the icon's menu failed. |

A box titled `Message from Scheme` shows `NAME was changed by another program, and here too. Keep both puts yours in a file beside it.` when you save a buffer whose file another program has changed. [Saving](../guide/02-the-ide.md#saving) describes its buttons.

The toolbar's status shows `The engine has ended` when the engine has stopped. If there were buffers not saved, `!Scheme` offers them, and Open starts the engine again. Otherwise quit `!Scheme` and start it again.

## The IDE's REPL

| Message | Meaning |
|---|---|
| `Starting Chez Scheme…` | The engine is starting Chez Scheme. |
| `; Scheme's library is loaded` | The Scheme tree was found and `init.ss` loaded. |
| `; the Scheme tree (lib/, init.ss) was not found` | The engine found no Scheme tree, so `load-module` and the modules are missing. |
| `Chez Scheme Version 10.4.1 on ROSLIN — ready.` | The engine is ready. |
| `Ctrl-R run buffer · Ctrl-Return eval form · Escape stop · Ctrl-E/L focus` | A reminder of the main keys. |
| `; run buffer` | Run has started evaluating the buffer. |
| `; FORM` | Eval form has started evaluating `FORM`. |
| `; saved PATH` | The buffer was saved. |
| `save failed: TEXT`, `save as PATH: TEXT` | A save failed, with the system's reason. |
| `; loaded PATH` | A file was opened in a buffer. |
| `open PATH: TEXT` | A file could not be opened, with the system's reason. |
| `; NAME was changed by another program, and has been read again` | The buffer had no changes of its own, and now shows the file as it is. |
| `; NAME was changed by another program too. You are asked when you save` | Both the buffer and its file have changed. |
| `; NAME: the file's is taken` | You chose Take the file's. |
| `; yours is in PATH, beside it` | You chose Keep both. |
| `; nothing was written` | You chose Cancel. |
| `; there is no place for yours beside PATH: nothing was written` | Keep both could not save your version beside the file. |
| `Interrupted (Escape or Stop)` | Escape or Stop ended the evaluation. |
| `exit: the engine stays; quit !Scheme to end it` | The program called `exit`. |
| `reset` | The program called `reset`. |
| `break` | The program called `break`. |
| `non-condition raised: OBJ` | The program raised an object that is not a condition. |
| `; the IDE failed drawing: TEXT`, `; the IDE failed handling EVENT: TEXT` | A fault in the IDE itself, which it survived. |

## The engine as a command

| Message | Meaning |
|---|---|
| `Chez Scheme Version 10.4.1 on the BOX` | The banner of the terminal REPL. |
| `error: TEXT` | A form raised a condition, and the exit status is 1. |
| `init.ss: TEXT` | `init.ss` raised a condition while loading. |
| `scheme-engine: OPTION? (--eval EXPR, --load FILE)` | An option the engine does not recognise. The exit status is 2. |

## Common Chez Scheme conditions

Chez Scheme reports a condition as `Exception in WHO: MESSAGE`, or `Exception: MESSAGE` when no procedure is named. These are the most common messages.

| Message | Cause |
|---|---|
| `variable X is not bound` | A reference to, or assignment of, a variable that has no binding. |
| `attempt to reference unbound identifier X` | A name in a library, or in an environment made by `environment`, that has no binding there. |
| `attempt to reference undefined variable X` | A `letrec` or internal-definition variable used before its value is ready. |
| `attempt to apply non-procedure X` | A call whose operator is not a procedure, such as `(5 1)`. |
| `incorrect number of arguments N to #<procedure F>` | A procedure called with too few or too many arguments. |
| `X is not a pair` | `car`, `cdr` or similar applied to something that is not a pair. |
| `X is not a proper list` | A list procedure given an improper or cyclic list. |
| `X is not a number`, `X is not a string`, and so on | An argument of the wrong type. |
| `X is not a valid index for Y` | An index out of range for a vector, string or bytevector. |
| `undefined for 0` | Exact division by zero. |
| `fixnum overflow with arguments X and Y` | A fixnum operation whose result does not fit. |
| `incorrect number of values from rhs EXPR` | `let-values` or a similar form received the wrong number of values from `EXPR`. |
| `incorrect argument count in call CALL` | The compiler found a call of a known procedure with the wrong number of arguments. |
| `invalid syntax FORM` | A use of a keyword that matches none of its patterns. |
| `invalid context for definition FORM` | A definition where only an expression is allowed. |
| `failed for PATH: no such file or directory` | A file that could not be opened. The procedure named is the one that opened it, such as `open-input-file` or `load`. |
| `failed assertion EXPR` | An `assert` whose expression was false. |

## The modules' messages

| Module | Message | Cause |
|---|---|---|
| `riscos` | `SWIs from the engine are not on ROSLIN yet` | Every SWI from the IDE. Its RISC OS error number is 0. |
| `riscos` | `SWIs are called by the !Scheme window's front end, and there is none` | A SWI with no front end. |
| `riscos` | `more than ten registers with irritant (R ...)` | A SWI call with more than ten register arguments. |
| `riscos` | `not a register: an integer, string, bytevector, character or boolean` | A register argument of another type. |
| `riscos` | `not a SWI name or number` | A SWI named by something other than a string, symbol or integer. |
| `declaritive` | `no front end: Scheme windows need !Scheme` | `decl-window` with no front end. |
| `declaritive` | `a property without a value` | `node` with an odd number of property arguments. |
| `declaritive` | `the front end said TEXT` | An answer that is not a window handle. |
| `gamepane` | `this program is not in a game pane: Run in GamePane or GraphTask, or drop it on !GamePane's or !GraphTask's icon` | `gp-open` outside a pane. |
| `json` | `unexpected end of JSON input`, `unexpected JSON token`, `unterminated JSON string`, `unterminated JSON array`, `unterminated JSON object`, `expected ':' in JSON object`, `expected ',' or ']' in JSON array`, `expected ',' or '}' in JSON object`, `invalid JSON number`, `invalid JSON literal`, `truncated JSON literal`, `dangling JSON escape`, `unsupported JSON escape`, `truncated unicode escape`, `invalid hex digit in unicode escape`, `expected JSON string`, `unexpected trailing JSON data` | Text that is not valid JSON. |
| `json` | `missing JSON key`, `object keys must be strings or symbols` | Errors from `json-object-ref`. |
| `json` | `unsupported Scheme value for JSON output` | `json-write` given a value with no JSON form. |
| `cli` | `missing value for command line flag`, `missing required command line flag`, `expected command line flag as string or symbol` | Problems with command-line options. |
