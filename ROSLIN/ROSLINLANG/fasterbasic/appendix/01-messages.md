# Messages and error numbers

This appendix lists the messages that FasterBASIC on ROSLIN produces: the compiler's errors and warnings, the run-time errors and their numbers, the messages of `SYS` and the memory functions, and those of the command and the IDE. [Errors and error handling](../language/11-errors.md) explains how they are reported.

## How compiler messages look

```
Error at line L, column C (phase): message
Warning at line L, column C: message
Error: the box's runtime has no NAME
FasterBASIC: the program did not compile
```

The phase is `lex`, `parse`, `semantic` or `codegen`. The last line follows any errors. The IDE moves the caret to the line of the first error.

## Lexical errors

| Message | Cause |
|---|---|
| `Unexpected character` | A character that is not part of the language, outside a string or comment. |
| `Unterminated string literal` | A string reaches the end of its line without a closing `"`. |
| `Unterminated multi-line string literal (expected closing """)` | A triple-quoted string is not closed. |
| `Invalid number: expected digits after exponent` | An `e` or `E` in a number is not followed by digits. |
| `Invalid hex number: expected hex digits after &H` | `&H` without digits. |
| `Invalid hex number: expected hex digits after 0x` | `0x` without digits. |
| `The number is too large: the largest is about 1.79E308` | A decimal number that no `DOUBLE` holds. |
| `The hexadecimal number is too large: it has more than 64 bits` | A hexadecimal number has more than 16 digits, not counting zeros at its start. |

## Parse errors

A parse error means a statement is not written in the form the language expects. Each message names what the parser expected at that point. After a parse error the parser skips to the end of the line and continues, so one mistake can produce several messages. Correct the first one first. The errors are given in the order of the lines they stand at.

| Message | Cause |
|---|---|
| `CANCELLED() requires PARENT as argument` | |
| `1E20 cannot be a line number: a line number is a whole number from 0 to 2147483647` | The number at the start of a line, or after `GOTO`, `GOSUB`, `THEN`, `ELSE` or `RESTORE`, is too large or is not whole. The message names it. [Line numbers](../language/01-lexical-structure.md#line-numbers) |
| `A DESTRUCTOR has no parameters: expected ')'` | [DESTRUCTOR](../language/09-classes.md#destructor) |
| `A field is declared without DIM: name AS type` | A line of a `TYPE` or a `CLASS` begins with `DIM`. |
| `An error code is a whole number from 0 to 2147483647` | A number after `CATCH` is too large or is not whole. |
| `DO without LOOP` | A `DO` has no `LOOP`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Control flow](../language/04-control-flow.md) |
| `ELSE without IF`, `ELSEIF without IF`, `CASE without SELECT CASE`, `OTHERWISE without SELECT CASE`, `CATCH without TRY`, `FINALLY without TRY` | A part of a block where no such block is open. |
| `ELSEIF needs the block form of IF: THEN at the end of its line` | `ELSEIF` on the line of its `IF`. [IF](../language/04-control-flow.md#if) |
| `END IF without IF`, and the same for `SELECT`, `MATCH`, `TRY`, `WITH`, `TYPE`, `SUB`, `FUNCTION`, `WORKER`, `CLASS`, `METHOD`, `CONSTRUCTOR` and `DESTRUCTOR` | The end of a block where no such block is open. |
| `END cannot be used in a DESTRUCTOR` | A destructor runs when its object is freed, which can be in the middle of any statement or while the program is ending. [DESTRUCTOR](../language/09-classes.md#destructor) |
| `END cannot be used in a WORKER: use RETURN` | A worker is another thread, so an `END` in its body would not end the program. [WORKER](../language/12-workers.md#worker) |
| `Expected '(' after CANCELLED` | |
| `Expected '(' after COMMAND` | |
| `Expected '(' after CREATE type name` | |
| `Expected '(' after FN function name` | |
| `Expected '(' after HASMESSAGE` | |
| `Expected '(' after IIF` | |
| `Expected '(' after MARSHALL` | |
| `Expected '(' after MATCH RECEIVE` | |
| `Expected '(' after READY` | |
| `Expected '(' after RECEIVE` | |
| `Expected '(' after SLURP` | |
| `Expected '(' after array name in REDIM` | |
| `Expected '(' after SPRITEGETFRAME` | |
| `Expected '(' after SPRITEGETROT` | |
| `Expected '(' after SPRITEHIT` | |
| `Expected '(' after SPRITEOVERLAP` | |
| `Expected '(' after SPRITEVISIBLE` | |
| `Expected '(' after SPRITEX` | |
| `Expected '(' after SPRITEY` | |
| `Expected ')' after ERL(` | |
| `Expected ')' after ERR(` | |
| `Expected ')' after the arguments of MID$` | |
| `Expected ')' after the arguments of SUPER` | |
| `Expected ')' after the parameters` | The brackets of a `SUB`, a `FUNCTION`, a `WORKER`, a `METHOD` or a `CONSTRUCTOR` are not closed, or a comma is missing between two parameters. |
| `Expected ')'` | |
| `Expected ')' after CALL arguments` | |
| `Expected ')' after CANCELLED(PARENT)` | |
| `Expected ')' after COMMAND index` | |
| `Expected ')' after CREATE arguments` | |
| `Expected ')' after DEF parameters` | |
| `Expected ')' after FN arguments` | |
| `Expected ')' after HASMESSAGE argument` | |
| `Expected ')' after IIF` | |
| `Expected ')' after LIST elements` | |
| `Expected ')' after MARSHALL variable` | |
| `Expected ')' after NEW arguments` | |
| `Expected ')' after READY argument` | |
| `Expected ')' after RECEIVE argument` | |
| `Expected ')' after REDIM dimensions` | |
| `Expected ')' after SLURP filename` | |
| `Expected ')' after SPAWN arguments` | |
| `Expected ')' after SPRITECOUNT()` | |
| `Expected ')' after SPRITEGETFRAME arguments` | |
| `Expected ')' after SPRITEGETROT arguments` | |
| `Expected ')' after SPRITEHIT arguments` | |
| `Expected ')' after SPRITEOVERLAP arguments` | |
| `Expected ')' after SPRITEVISIBLE arguments` | |
| `Expected ')' after SPRITEX arguments` | |
| `Expected ')' after SPRITEY arguments` | |
| `Expected ')' after WITH index` | |
| `Expected ')' after arguments` | |
| `Expected ')' after array indices` | |
| `Expected ')' after built-in function arguments` | |
| `Expected ')' after constructor arguments` | |
| `Expected ')' after dimensions` | |
| `Expected ')' after expression` | |
| `Expected ')' after handle expression` | |
| `Expected ')' after member array index` | |
| `Expected ')' after method arguments` | |
| `Expected ')' after slice range` | |
| `Expected ',' after the variable of MID$` | |
| `Expected ','` | |
| `Expected ',' after definition id in SPRITE LOAD` | |
| `Expected ',' after IIF condition` | |
| `Expected ',' after IIF true value` | |
| `Expected ',' after row index in SPRITE ROW` | |
| `Expected ',' after SPIT filename` | |
| `Expected ',' after X` | |
| `Expected ',' after Y` | |
| `Expected ',' after dh` | |
| `Expected ',' after dst` | |
| `Expected ',' after dw` | |
| `Expected ',' after dx` | |
| `Expected ',' after dy` | |
| `Expected ',' after h` | |
| `Expected ',' after radius` | |
| `Expected ',' after rx` | |
| `Expected ',' after ry` | |
| `Expected ',' after src` | |
| `Expected ',' after sx` | |
| `Expected ',' after sy` | |
| `Expected ',' after sw` | |
| `Expected ',' after text block for DRAWTEXT colour` | |
| `Expected ',' after the POKE address` | |
| `Expected ',' after w` | |
| `Expected ',' after width` | |
| `Expected ',' after x` | |
| `Expected ',' after x1` | |
| `Expected ',' after x2` | |
| `Expected ',' after x3` | |
| `Expected ',' after y` | |
| `Expected ',' after y1` | |
| `Expected ',' after y2` | |
| `Expected ',' after y3` | |
| `Expected ',' between SWAP variables` | |
| `Expected ',' between handle and message in AFTER ... SEND` | |
| `Expected ',' between handle and message in EVERY ... SEND` | |
| `Expected ',' between handle and message in SEND` | |
| `Expected ',' between target and source in UNMARSHALL` | |
| `Expected ',' in SPRITE statement` | |
| `Expected ',' in SPRITEHIT arguments` | |
| `Expected ',' in SPRITEOVERLAP arguments` | |
| `Expected '.' after ME` | `ME` is an object, and only its fields can be stored into. |
| `Expected '=' after DEF parameter list` | |
| `Expected '=' after FOR variable` | |
| `Expected '=' after constant name` | |
| `Expected '=' in MAT statement` | |
| `Expected '=' in assignment` | |
| `Expected '=' in slice assignment` | |
| `Expected '=' or '(' after member name in WITH block` | |
| `Expected AS after field name in CLASS declaration` | A field of a class needs a type: `Count AS INTEGER`. |
| `Expected CASE after SELECT` | |
| `Expected CASE before the first statement of the block` | A statement stands between `SELECT CASE`, or `MATCH`, and the first `CASE`, where nothing would run it. |
| `Expected DESTRUCTOR after END in a DESTRUCTOR` | |
| `Expected FUNCTION after END in a FUNCTION, or END alone` | |
| `Expected FUNCTION or SUB after EXTERN` | |
| `Expected GOTO or GOSUB after ON expression` | |
| `Expected IN after FOR EACH variable` | |
| `Expected IN after FOR variable` | |
| `Expected SEND after AFTER <duration> [MS\|SECS\|MINUTES]` | |
| `Expected SEND after EVERY <duration> [MS\|SECS\|MINUTES]` | |
| `Expected STOP after TIMER` | |
| `Expected SUPER.Method(...)` | `SUPER` stands alone. [SUPER](../language/09-classes.md#super) |
| `Expected THEN after ELSEIF condition` | |
| `Expected THEN after IF condition` | |
| `Expected TO in FOR statement` | |
| `Expected TO in slice` | |
| `Expected a field or END TYPE in a TYPE` | A line in a `TYPE` is not `name AS type`. |
| `Expected a field, METHOD, CONSTRUCTOR, DESTRUCTOR or END CLASS in a CLASS` | A line in a `CLASS` is not a declaration. Statements belong in its methods. |
| `Expected an expression before THEN` | A word of the language stands where a value is wanted: here there is no condition between `IF` and `THEN`. The message names the word. |
| `Expected array name after ERASE` | |
| `Expected array name after REDIM` | |
| `Expected class name after CLASS` | |
| `Expected class name after EXTENDS` | |
| `Expected class name after NEW` | |
| `Expected comma after file number in INPUT` | |
| `Expected comma after file number in PRINT` | |
| `Expected comma after file number in SEEK` | |
| `Expected constant name after CONSTANT` | |
| `Expected function name after DEF` | |
| `Expected function name after EXTERN FUNCTION` | |
| `Expected function name after FN` | |
| `Expected function name after FUNCTION` | |
| `Expected label or line number after GOSUB` | |
| `Expected label or line number after GOTO` | |
| `Expected MATCH after END in a MATCH block, or END alone` | |
| `Expected member name after '.'` | |
| `Expected member name after '.' in WITH target` | |
| `Expected method name after METHOD` | |
| `Expected parameter name` | A comma with no parameter after it, or something that is not a name. |
| `Expected second variable name in SWAP` | |
| `Expected SELECT after END in a SELECT CASE block, or END alone` | |
| `Expected SUB after END in a SUB, or END alone` | |
| `Expected sub name after CALL` | |
| `Expected sub name after EXTERN SUB` | |
| `Expected sub name after SUB` | |
| `Expected symbol name after EXTERN declaration` | |
| `Expected target variable name after UNMARSHALL` | |
| `Expected the end of the statement` | Something follows a statement on its line without a colon between them. [Lines and statements](../language/01-lexical-structure.md#lines-and-statements) |
| `Expected type name after AS` | |
| `Expected type name after CASE in MATCH RECEIVE` | |
| `Expected type name after CASE in MATCH TYPE` | |
| `Expected type name after CREATE` | |
| `Expected type name after OF` | `LIST OF` has no type after it, or a word that cannot be one. |
| `Expected type name after TYPE` | |
| `Expected type name or NOTHING after IS` | |
| `Expected variable name after DEC` | |
| `Expected variable name after DELETE` | |
| `Expected variable name after DIM` | |
| `Expected variable name after FOR` | |
| `Expected variable name after FOR EACH` | |
| `Expected variable name after GLOBAL` | |
| `Expected variable name after INC` | |
| `Expected variable name after LOCAL` | |
| `Expected variable name after READ` | |
| `Expected variable name after SHARED` | |
| `Expected variable name after SWAP` | |
| `Expected variable name after WITH` | |
| `Expected variable name after the comma of FOR` | |
| `Expected variable name in INPUT` | |
| `Expected variable name in MARSHALL(variable)` | |
| `Expected variable name in MID$` | |
| `Expected variable name in assignment` | |
| `Expected WORKER after END in a WORKER` | |
| `Expected worker name after SPAWN` | |
| `Expected worker name after WORKER` | |
| `FOR without NEXT` | A `FOR` has no `NEXT`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Control flow](../language/04-control-flow.md) |
| `IF without END IF` | An `IF` block has no `END IF`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. `ELSE IF` as two words begins another block. [IF](../language/04-control-flow.md#if) |
| `LOOP is a word of the language and cannot be a name` | [Keywords as names](../language/01-lexical-structure.md#keywords-as-names). The message names the word. |
| `MAT target must be a whole array (no indices)` | |
| `MATCH without END MATCH` | A `MATCH` has no `END MATCH`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [MATCH TYPE](../language/10-lists-and-hashmaps.md#match-type) |
| `NEXT I ends the FOR of J` | A `NEXT` ends the innermost loop, and the name after it is that of another. [FOR](../language/04-control-flow.md#for) |
| `NEXT without FOR`, `WEND without WHILE`, `UNTIL without REPEAT`, `LOOP without DO` | The end of a loop where no such loop is open. A `NEXT` after `THEN` on one line belongs to the `IF`, and does not end the loop. |
| `OPTION directives are no longer supported` | |
| `REPEAT without UNTIL` | A `REPEAT` has no `UNTIL`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Control flow](../language/04-control-flow.md) |
| `SELECT CASE without END SELECT` | A `SELECT CASE` has no `END SELECT`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Control flow](../language/04-control-flow.md) |
| `SUB without END SUB`, `FUNCTION without END FUNCTION`, `WORKER without END WORKER`, `CLASS without END CLASS`, `METHOD without END METHOD`, `CONSTRUCTOR without END CONSTRUCTOR`, `DESTRUCTOR without END DESTRUCTOR` | The definition has no end. The error is at its first line. |
| `SUPER(...) may only be the first statement of a CONSTRUCTOR` | The parent's constructor runs before anything else of the object. [SUPER](../language/09-classes.md#super) |
| `TRY without END TRY` | A `TRY` has no `END TRY`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Errors](../language/11-errors.md) |
| `TYPE without END TYPE` | A `TYPE` has no `END TYPE`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Types](../language/08-user-defined-types.md) |
| `The length of a record is a whole number from 0 to 2147483647` | The number after `RANDOM` in `OPEN` is too large or is not whole. |
| `Unexpected identifier at start of statement` | |
| `Unexpected token at start of statement` | |
| `Unexpected token in expression` | |
| `WHILE without WEND` | A `WHILE` has no `WEND`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [Control flow](../language/04-control-flow.md) |
| `WITH without END WITH` | A `WITH` has no `END WITH`: the end of the program, or of a block outside it, comes first. The error is at the line where the block begins. [WITH](../language/08-user-defined-types.md#with) |
| `WORKER parameters cannot be BYREF (workers are isolated)` | |

## Semantic errors

| Message | Cause |
|---|---|
| `Accessing global variable without SHARED inside SUB/FUNCTION` | A procedure or a method reads or changes a global variable that it has not named with `SHARED`. It is given once for each name in each procedure. [SHARED](../language/02-types-and-variables.md#shared) |
| `Using a global array without SHARED inside SUB/FUNCTION` | The same, for an array. |
| `Array already declared` | An array is declared twice with `DIM` in the same procedure, or twice at the top level. |
| `'NAME' is declared twice: first as TYPE, then as TYPE` | A variable is declared again with another type. |
| `Parameter 'NAME' is named twice` | Two parameters of one procedure have the same name. |
| `Array 'NAME' has 3 dimensions: an array has one or two` | A `DIM` or `REDIM` gives more than two sizes. |
| `Array 'NAME' has 1 dimension, not 2` | An element is named with more subscripts, or fewer, than the array has dimensions. |
| `A subscript of 'NAME' must be a number, not a string` | The subscript of an array or a list is a string. |
| `Array 'NAME' is not dimensioned` | An element of an array that no `DIM` in the program dimensioned is read, or stored into. [Arrays](../language/06-arrays.md) |
| `KEYS needs a HASHMAP: 'NAME' is not one`, `HASKEY needs a HASHMAP: 'NAME' is not one` | `KEYS` or `HASKEY` is given a variable that is not a `HASHMAP`. Dimension it with `DIM ... AS HASHMAP` first. [KEYS](../library/07-collection-methods.md#keys) |
| `Duplicate CLASS declaration`, `Duplicate CONSTANT declaration`, `Duplicate FUNCTION declaration`, `Duplicate SUB declaration`, `Duplicate TYPE declaration`, `Duplicate WORKER/FUNCTION declaration` | A name is defined twice. |
| `Duplicate label` | Two labels in the same procedure, or two at the top level, have the same name. |
| `Line N is written more than once: the first is at line F` | Two lines are written with the line number `N`. The error is reported at each line after the first, and `F` is the position of the first in the program. |
| `Undefined label in GOTO`, `Undefined label in GOSUB` | The target of a jump does not exist in the procedure or the part of the program that the jump is in. |
| `Undefined label in RESTORE` | The place a `RESTORE` names does not exist, because no line has its number or no label of that name is defined. [RESTORE](../language/13-data.md#restore) |
| `Line N is inside a block and cannot be a target of GOTO`, `Line N closes a block and cannot be a target of GOTO` | A jump by number names a line that exists but cannot be a target, because it is inside a block or closes a block. `N` is the line's number, and the end of the message names the statement: `GOTO`, `GOSUB`, `IF ... THEN`, `ON ... GOTO` or `ON ... GOSUB`. |
| `Parent CLASS not defined` | `EXTENDS` names a class that does not exist, or one that is declared later in the program. |
| `This CLASS has a field of that name already`, `This TYPE has a field of that name already`, `This CLASS has a METHOD of that name already` | A name is declared twice in one `CLASS` or `TYPE`. Case does not matter: `Count` and `COUNT` are one name. |
| `A CLASS has one CONSTRUCTOR: this is a second`, `A CLASS has one DESTRUCTOR: this is a second` | A class has two of them. |
| `CLASS C has a field 'NAME' from CLASS P, which is TYPE: it cannot be TYPE` | A child class declares its parent's field again with another type. See [EXTENDS](../language/09-classes.md#extends). |
| `CLASS C is ABSTRACT: it has no objects of its own, only those of the classes that EXTEND it` | `NEW`, or `DIM x AS C()`, names an [abstract class](../language/09-classes.md#abstract). |
| `CLASS C has no METHOD NAME, which is ABSTRACT in CLASS P: write it, or make this an ABSTRACT CLASS` | A class that extends an abstract one leaves out a method that it must have. |
| `CLASS C has an ABSTRACT METHOD, NAME: it must be an ABSTRACT CLASS` | Write `ABSTRACT` before `CLASS`. |
| `SUPER.NAME is ABSTRACT in CLASS P: it has no body to call` | The parent only names the method. |
| `An ABSTRACT METHOD is one line: it has no body and no END METHOD`, `ABSTRACT is for a CLASS or a METHOD, not a field`, `ABSTRACT is written twice here` | See [ABSTRACT](../language/09-classes.md#abstract). |
| `'NAME' is PRIVATE in CLASS C: only its METHODs, and those of a class that EXTENDS it, use it`, `'NAME' is a PRIVATE METHOD of CLASS C: only its METHODs, and those of a class that EXTENDS it, call it` | A [private](../language/09-classes.md#private) part is used outside its class. |
| `'NAME' is READONLY in CLASS C: only its METHODs, and those of a class that EXTENDS it, change it` | A [read-only](../language/09-classes.md#readonly) field is changed outside its class, or given to a `BYREF` parameter there. |
| `A part of a CLASS is PRIVATE or READONLY, and is marked once`, `READONLY is for a field: a METHOD cannot be given a value`, `PRIVATE, READONLY and ABSTRACT are not for a CONSTRUCTOR or a DESTRUCTOR`, `PRIVATE and READONLY are written before each part: PRIVATE name AS type` | See [PRIVATE](../language/09-classes.md#private). |
| `CLASS C has a field 'NAME' from CLASS P, which is open to all: it cannot be PRIVATE here`, `METHOD C.NAME overrides P.NAME, which is not PRIVATE: it cannot be PRIVATE here` | A child class cannot change who may use what its parent has. |
| `IS works on an object, not on a LIST` | What stands before [IS](../language/03-expressions.md#is) is not an object. |
| `IS needs the name of a CLASS or NOTHING: 'NAME' is not one` | `IS` is followed by the name of a `TYPE`, or by a word such as `INTEGER`. |
| `Undefined TYPE in CREATE expression` | `CREATE` names a type that does not exist. |
| `METHOD must RETURN a value`, `METHOD cannot RETURN a value` | A method's `RETURN` does not match its declaration. |
| `'NAME' is a number: it cannot be given a string`, `'NAME' is a string: it cannot be given a number` | An assignment, a `DIM` with a value or a field is given a value of the wrong type. The same words tell of an object, a list or a value of a `TYPE`. A variable with neither a suffix nor a `DIM` is what [its first value](../language/02-types-and-variables.md#creating-variables) is. Where the message ends `('NAME' has no AS of its own in the DIM at line N)`, the declaration gives the variable no type: in `DIM c, d AS Dog` the `AS` is for `d` only, and `c` is a `DOUBLE`. |
| `Argument N of NAME must be a number, not a string` | A procedure, a method, a constructor or a built-in function is given an argument of the wrong type. |
| `NAME takes N arguments, not M` | A procedure, a method, a constructor, a worker or a built-in function is given too many arguments, or too few. |
| `+ joins two strings or adds two numbers, not a string and a number` | Turn the number into a string with `STR$`, or join them with `&`. |
| `NAME works on numbers, not on a string`, `* works on two numbers, or on two values of one TYPE, not on ...` | An operator is given something it does not work on. |
| `= compares a string with a number` | The two sides of a comparison have different types. |
| `The condition of IF must be a number, not a string` | The condition of `IF`, `WHILE`, `UNTIL`, `DO`, `LOOP` or `ASSERT` is not a number. |
| `NAME needs a number here, not a string`, `NAME needs a string here, not a number` | A statement, such as `FOR` or `OPEN`, is given a value of the wrong type. |
| `SELECT CASE is on a number, and this CASE is a string` | A value of a `CASE` has another type than the value chosen on. |
| `IIF gives a string or a number: both must be of one type` | The two values of an `IIF` have different types. |
| `SWAP needs two variables of one type: ...`, `INC needs a number: ...`, `DEC needs a number: ...`, `READ needs a number or string variable: ...` | A statement is given a variable of the wrong type. |
| `FOR EACH needs an array, a LIST or a HASHMAP, not a number` | [FOR EACH](../language/04-control-flow.md#for-each) is given something else. A name that has no `DIM` and is given no list or array is a number. |
| `'NAME' is not a TYPE or a CLASS`, `CLASS 'NAME' is not defined`, `SUB 'NAME' is not defined`, `FUNCTION 'NAME' is not defined`, `WORKER 'NAME' is not defined` | The program uses a name that it does not define. |
| `TYPE T has no field 'NAME'`, `CLASS C has no field 'NAME'`, `CLASS C has no METHOD 'NAME'`, `A LIST has no METHOD 'NAME'`, `A HASHMAP has no METHOD 'NAME'` | A dot is followed by a name that the value does not have. |
| `'.NAME' needs an object or a TYPE, not a number`, `'.NAME' needs an object, not a number` | A dot follows a value that has no fields or methods. |
| `'NAME' is a METHOD of CLASS C: write its brackets to call it`, `'NAME' is a FUNCTION: write its brackets to call it` | The name is used without brackets. |
| `'NAME' is a SUB, and gives no value`, `'NAME' gives no value` | A `SUB`, or a method without a type, is used in an expression. |
| `METHOD C.NAME overrides P.NAME, which has N parameters, not M`, `METHOD C.NAME overrides P.NAME, whose parameter N is TYPE, not TYPE`, `METHOD C.NAME overrides P.NAME, which gives TYPE, not TYPE` | A method that [overrides](../language/09-classes.md#extends) its parent's must have the same parameters and the same result. |
| `WORKER 'NAME' has N parameters: a worker has at most 8` | See [Limits](02-limits.md#workers). |
| `'NAME' is a WORKER: start it with SPAWN` | A worker is called as if it were a function. |
| `'NAME' is a FUNCTION: only its own body gives it a value`, `'NAME' is a SUB: it cannot be given a value`, `'NAME' is a METHOD: it cannot be given a value` | An assignment to the name of a procedure, outside a function's own body, or to what a method gives. |
| `'NAME' is a CONSTANT: it cannot be given a value` | An assignment, `INC`, `DEC` or `FOR` on a constant. |
| `The value of CONSTANT 'NAME' is not known before the program runs` | A constant's value uses something other than literals, other constants, operators and simple numeric functions. |
| `CREATE T takes N values, one for each field, not M` | `CREATE` with positional values must give one for each field. |
| `An element of this LIST must be TYPE, not TYPE` | `LIST(...)` gives a typed list an element of another type. |
| `ME is only inside a CLASS` | `ME` is used outside a class. |
| `RETURN value type is incompatible with function return type`, `RETURN value type is incompatible with method return type` | A string returned from a numeric function, or the other way round. |
| `Untyped FUNCTION has inconsistent RETURN value types` | A function without a type returns values of different types. |
| `SUB/void WORKER cannot RETURN a value` | A worker without a type returns a value. |
| `IDN requires a square destination array` | `MAT m = IDN` on an array that is not square. |
| `INV argument must be an array`, `INV expects one matrix`, `INV requires a square matrix`, `INV result must be RxC` | An incorrect use of `INV`. |
| `TRN argument must be an array`, `TRN expects one matrix`, `TRN result must be RxC` | An incorrect use of `TRN`. |
| `MATMUL arguments must be arrays`, `MATMUL expects two matrices`, `MATMUL requires columns of A to equal rows of B`, `MATMUL result shape must be RxC` | An incorrect matrix product. |
| `MAT shape mismatch: destination is RxC, source 'A' is RxC` | The arrays of a `MAT` statement differ in shape. |
| `MAT array 'A' must be DOUBLE, INTEGER, or COMPLEX` | `MAT` on an array of another type. |
| `NAME: array 'A' must be N-dimensional` | A function was given an array with the wrong number of dimensions. |
| `PARENT can only be used inside a WORKER block`, `CANCELLED(PARENT) can only be used inside a WORKER block` | A worker keyword used outside a worker. |
| `Workers cannot access global variables (isolation violation)`, `SHARED not allowed inside a WORKER (workers are isolated)`, `GLOBAL not allowed inside a WORKER (workers are isolated)`, `INPUT not allowed inside a WORKER (no I/O in isolated threads)`, `File I/O not allowed inside a WORKER`, `Graphics/sprites/audio commands not allowed inside a WORKER`, `SPAWN not allowed inside a WORKER (no nested workers)`, `CANCEL not allowed inside a WORKER (no nested worker control)`, `WORKER cannot be nested inside another WORKER` | A [worker](../language/12-workers.md) does something it is not allowed to do. |
| `Variable X not defined` | A variable is used where it must already exist. |

## Warnings

| Message | Cause |
|---|---|
| `Variable declared but never used` | A variable is declared and not used. The program still runs. |
| `'NAME' is never given a value; 'Name' is, and a variable's name is matched as it is written` | A variable is read under a spelling that differs only in capitals from one that has a value. It is 0, or the empty string. |
| `CLASS C declares no field 'NAME': this makes one, a DOUBLE` | `ME.NAME = ...` in a class that has no such field. Add the field to the class. |

## Code generation and linking errors

| Message | Cause |
|---|---|
| `Error: the box's runtime has no NAME` | The program uses a statement or function whose runtime routine `NAME` this build does not include. [What this build provides](03-roslin-build.md) lists them. |
| `LLVM verification failed (function(s): ...): ...` | LLVM rejected the code generated for the program. |
| `EXIT FOR is not inside a FOR loop`, and the same for `DO`, `WHILE` and `REPEAT` | An `EXIT` names a kind of loop that it is not inside. |
| `GOTO into a TRY from outside it`, `GOTO into a FINALLY`, `GOSUB out of a TRY`, `ON ... GOTO out of a TRY` | A jump crosses the edge of a `TRY` in a way that is not possible. The message names the statement. |
| `MATCH TYPE is for an object, or for the element of a FOR EACH over a list` | `MATCH TYPE` is given a number or a string. |
| `PRINT shows numbers and strings, not a whole object, TYPE, array or list` | Print the fields or elements instead. |
| `There is no FUNCTION NAME that takes this` | A built-in function does not accept this kind of argument. |
| `An element of a LIST is changed by its methods, not by an assignment` | An assignment to `list(n)`. [Lists](../language/10-lists-and-hashmaps.md) |
| `The value of whole arrays goes to a whole array` | An expression on whole arrays, such as `a() + b()`, is used where a number is needed. |
| `DOT needs two arrays of the same type`, `INDEX puts its numbers in an array of INTEGER` | An array function is given an array of the wrong type. |
| `SEND sends numbers, strings and values of a TYPE`, `An object cannot be sent: MATCH RECEIVE takes numbers, strings and values of a TYPE`, `A WORKER is given and gives numbers, strings and values of a TYPE` | Objects, lists, hashmaps and arrays cannot be passed between threads. [Workers](../language/12-workers.md) |
| `This statement is not supported by the compiler: NAME`, `The compiler cannot make this statement (NAME)` | The compiler reads the statement but cannot translate it. The program is not run. |
| `LLVM code generation failure`, `CFG construction failure` | The compiler could not translate the program. |

## Run-time errors

These stop the program with exit status 1 when nothing handles them.

| Number | Message |
|---|---|
| 0 | `Unknown error`, from `THROW` without a number |
| 3 | `RETURN without GOSUB` |
| 5 | `Illegal function call` |
| 6 | `Overflow` |
| 7 | `Too many GOSUBs without a RETURN` |
| 9 | `Subscript out of range` |
| 11 | `Division by zero` |
| 13 | `Type mismatch` |
| 52 | `Bad file number` |
| 53 | `File not found` |
| 61 | `Disk full` |
| 62 | `Input past end` |
| 71 | `Disk not ready` |
| 97 | `Assertion failed` |

The report has the form `Unhandled exception at line 0: MESSAGE (error code N)`, or for an `ASSERT` with a message, `Assertion failed at line 0: MESSAGE`. Any other number raised with `THROW` produces `Unknown error`.

Other run-time messages stop the program directly:

| Message | Cause |
|---|---|
| `Runtime error: OUT OF DATA` | `READ` after the last `DATA` value. |
| `Runtime error: Multi-dimensional arrays (>2D) not yet supported` | An array of three or more dimensions. |
| `Runtime error: GPOKE's base is 0: no buffer is there` | `GPOKE` with a base of 0, because no screen is open or the buffer's number is outside 0 to 7. [GPOKE](../riscos/03-graphics.md#gpoke) |
| `Runtime error: GPEEK's base is 0: no buffer is there` | The same, for `GPEEK`. [GPEEK](../riscos/03-graphics.md#gpeek) |
| `Runtime error: no room for a timer` | A 65th timer is started while 64 are running. [Timers](../language/12-workers.md#timers) |
| `Runtime error: A Cat is not a Dog at line N` | An object goes to a variable, a parameter or another place of a class that it is not of. The names are those of the program's classes. Test it first with [IS](../language/09-classes.md#testing-an-objects-class). |
| `Runtime error: Field access on a deleted object at line N (field: NAME)`, `Runtime error: Method call on a deleted object at line N (method: NAME)` | A variable refers to an object that [DELETE](../language/09-classes.md#delete) destroyed. |
| `Runtime error: Field access on NOTHING reference at line N (field: NAME)`, `Runtime error: Method call on NOTHING reference at line N (method: NAME)` | The variable is [NOTHING](../language/09-classes.md#nothing). |
| `Runtime error: END cannot be used in a worker` | An [END](../language/04-control-flow.md#end) is reached in a procedure that a worker called. It is an error of that worker, reported where the program waits for it. [Errors in a worker](../language/12-workers.md#errors-in-a-worker) |
| `Runtime error: END cannot be used in a DESTRUCTOR` | An [END](../language/04-control-flow.md#end) is reached in a procedure that a destructor called. [DESTRUCTOR](../language/09-classes.md#destructor) |

A run-time error in a worker is reported by the program, with the same message, where the program waits for that worker or at its end. See [errors in a worker](../language/12-workers.md#errors-in-a-worker).

## SYS and memory messages

These stop the program with exit status 1.

| Message | Cause |
|---|---|
| `MESSAGE (error &N)` | A SWI called in its plain form returned an error. The SWI's own message and number are given. |
| `SWI name not known: NAME (error &1E6)` | `SYS` named a SWI that libriscos does not know. |
| `No room for a SYS string` | A string argument could not be copied. |
| `BLOCK size out of range` | `BLOCK` of less than 1 or more than 16777216 bytes. |
| `Too many BLOCKs` | More than 256 calls of `BLOCK` in one run. |
| `No room for a BLOCK` | The memory could not be allocated. |
| `PEEK of memory a program cannot read` | `PEEK`, `PEEKW`, `PEEK$` or a string result of `SYS` read memory that is not mapped. |
| `POKE of memory a program cannot write` | `POKE` or `POKEW` to memory that is not mapped. |

## Messages of the command

| Message | Exit status |
|---|---|
| `Syntax: FasterBASIC [-c] [-t] [-O0..3] <file> [<arguments>]` | 2 |
| `FasterBASIC: <file> not found` | 1 |
| `FasterBASIC: the program did not compile` | 1 |
| `FasterBASIC: not enough memory` | 1 |
| `FasterBASIC: the program could not be run` | 1 |
| `FasterBASIC: the program stopped with signal N at &ADDR (pc &PC)` | 1 |
| `GamePane: this program is not in a game pane: drag it onto !GamePane` | The program continues, without graphics. |
| `The game pane has gone` | 1 |

## Messages of the IDE

See [the IDE's messages](../guide/02-the-ide.md#messages).

## See also

- [Errors and error handling](../language/11-errors.md)
- [What this build provides](03-roslin-build.md)
