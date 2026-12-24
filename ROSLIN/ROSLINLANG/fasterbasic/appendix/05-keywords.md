# Keyword table

This appendix lists every keyword that the FasterBASIC compiler recognises, every compound keyword of two or three words, and every built-in function name. For each it gives its use and where this manual describes it. A keyword that is "reserved" is recognised by the compiler but has no meaning as a statement or function. Avoid using it as a name.

Keywords are recognised in any mixture of upper and lower case, except `LINE` and `LINE INPUT`, which must be written in capitals. A keyword followed immediately by a type suffix is a name, not a keyword. See [keywords as names](../language/01-lexical-structure.md#keywords-as-names).

## Words of a class

Three words are part of the language only in the places given here. Everywhere else they are ordinary names, so a program may have a variable `private` or a field `Abstract`.

| Word | Use |
|---|---|
| `ABSTRACT` | [Before `CLASS`, and before `METHOD` in a class](../language/09-classes.md#abstract) |
| `PRIVATE` | [Before a field or a `METHOD` in a class](../language/09-classes.md#private) |
| `READONLY` | [Before a field in a class](../language/09-classes.md#readonly) |

## Keywords

| Keyword | Use |
|---|---|
| `ADD` | [Method; also a canvas word that does not compile](../library/07-collection-methods.md#append) |
| `AFTER` | [Statement](../language/12-workers.md#timers) |
| `AND` | [Operator](../language/03-expressions.md#precedence) |
| `ANDALSO` | [Operator](../language/03-expressions.md#precedence) |
| `APPEND` | [Method or function](../library/07-collection-methods.md#append) |
| `APPNAME` | [Does not compile in this build](03-roslin-build.md#console-and-keyboard) |
| `ARC` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `AS` | [Part of a statement](../language/02-types-and-variables.md#dim) |
| `ASCENDING` | [Part of a statement](../library/05-array-functions.md#ascending) |
| `ASCII` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `ASSERT` | [Statement](../language/11-errors.md#assert) |
| `AT` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `AWAIT` | [Operator](../language/12-workers.md#await) |
| `BAND` | [Operator](../language/03-expressions.md#precedence) |
| `BASE` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `BEGINPAINT` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `BEZIER` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `BITWISE` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `BLEND` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `BLINK` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `BLIT` | [Statement](../riscos/03-graphics.md#blit) |
| `BLITFLIP` | [Statement](../riscos/03-graphics.md#blitflip) |
| `BLITSCALE` | [Statement](../riscos/03-graphics.md#blitscale) |
| `BLITSOLID` | [Statement](../riscos/03-graphics.md#blitsolid) |
| `BNOT` | [Operator](../language/03-expressions.md#precedence) |
| `BOLD` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `BOR` | [Operator](../language/03-expressions.md#precedence) |
| `BOUNDS_CHECK` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `BXOR` | [Operator](../language/03-expressions.md#precedence) |
| `BYREF` | [Part of a statement](../language/05-procedures.md#parameters) |
| `BYTE` | [Type name](../language/02-types-and-variables.md#the-types) |
| `BYVAL` | [Part of a statement](../language/05-procedures.md#parameters) |
| `CALL` | [Statement](../language/05-procedures.md#call) |
| `CANCEL` | [Statement](../language/12-workers.md#cancel) |
| `CANCELLABLE` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `CANCELLED` | [Function](../language/12-workers.md#cancelled) |
| `CANVAS` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `CASE` | [Part of a statement](../language/04-control-flow.md#select-case) |
| `CATCH` | [Part of a statement; does not compile in this build](../language/11-errors.md#try) |
| `CIRCLE` | [Statement](../riscos/03-graphics.md#circle) |
| `CIRCLEF` | [Statement](../riscos/03-graphics.md#circlef) |
| `CLASS` | [Statement](../language/09-classes.md#class) |
| `CLEAR` | [Method or function](../library/07-collection-methods.md#clear) |
| `CLG` | [Statement](../riscos/03-graphics.md#gcls) |
| `CLOSE` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `CLS` | [Statement](../library/01-console-io.md#cls) |
| `COLOR` | [Statement](../library/01-console-io.md#color) |
| `COLOR_RESET` | [Statement](../library/01-console-io.md#color_reset) |
| `COLOUR` | Reserved: not used as a statement or function |
| `COMMAND` | [Does not compile in this build](03-roslin-build.md#console-and-keyboard) |
| `COMMANDCOUNT` | [Does not compile in this build](03-roslin-build.md#console-and-keyboard) |
| `COMPLEX` | [Type name](../library/06-complex-numbers.md#the-complex-type) |
| `CONSOLE` | [Statement](../library/01-console-io.md#console) |
| `CONSTANT` | [Statement](../language/02-types-and-variables.md#constant) |
| `CONSTRUCTOR` | [Part of a statement](../language/09-classes.md#constructor) |
| `CONTAINS` | [Method or function](../library/07-collection-methods.md#contains) |
| `COPY` | [Method or function](../library/07-collection-methods.md#copy) |
| `CREATE` | [Operator](../language/08-user-defined-types.md#create) |
| `CSRLIN` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `CURSOR_HIDE` | [Statement](../library/01-console-io.md#cursor_hide) |
| `CURSOR_OFF` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `CURSOR_ON` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `CURSOR_RESTORE` | [Statement](../library/01-console-io.md#cursor_restore) |
| `CURSOR_SAVE` | [Statement](../library/01-console-io.md#cursor_save) |
| `CURSOR_SHOW` | [Statement](../library/01-console-io.md#cursor_show) |
| `CURVE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `DATA` | [Statement](../language/13-data.md#data) |
| `DEC` | [Statement](../language/02-types-and-variables.md#dec) |
| `DEF` | [Statement](../language/05-procedures.md#def-fn) |
| `DELETE` | [Statement](../language/09-classes.md#delete) |
| `DESCENDING` | [Part of a statement](../library/05-array-functions.md#descending) |
| `DESTRUCTOR` | [Part of a statement](../language/09-classes.md#destructor) |
| `DETECTSTRING` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `DIALOG` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `DIM` | [Statement](../language/02-types-and-variables.md#dim) |
| `DO` | [Statement](../language/04-control-flow.md#do) |
| `DONE` | Reserved: not used as a statement or function |
| `DOUBLE` | [Type name](../language/02-types-and-variables.md#the-types) |
| `DRAWTEXT` | [Statement](../riscos/03-graphics.md#drawtext) |
| `EACH` | [Part of a statement](../language/04-control-flow.md#for-each) |
| `ELLIPSE` | [Statement](../riscos/03-graphics.md#ellipse) |
| `ELSE` | [Part of a statement](../language/04-control-flow.md#if) |
| `ELSEIF` | [Part of a statement](../language/04-control-flow.md#if) |
| `EMPTY` | [Method or function](../library/07-collection-methods.md#empty) |
| `END` | [Statement](../language/04-control-flow.md#end) |
| `ENDCASE` | [Part of a statement](../language/04-control-flow.md#select-case) |
| `ENDFUNCTION` | [Part of a statement](../language/05-procedures.md#function) |
| `ENDIF` | [Part of a statement](../language/04-control-flow.md#if) |
| `ENDMATCH` | [Part of a statement](../language/10-lists-and-hashmaps.md#match-type) |
| `ENDPAINT` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `ENDSUB` | [Part of a statement](../language/05-procedures.md#sub) |
| `ENDTYPE` | [Part of a statement](../language/08-user-defined-types.md#type) |
| `ENDWORKER` | [Part of a statement](../language/12-workers.md#worker) |
| `EQV` | [Operator](../language/03-expressions.md#precedence) |
| `ERASE` | [Statement](../language/06-arrays.md#erase) |
| `ERL` | [Function](../language/11-errors.md#erl) |
| `ERR` | [Function](../language/11-errors.md#err) |
| `ERROR` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `EVERY` | [Statement](../language/12-workers.md#timers) |
| `EXIT` | [Statement](../language/04-control-flow.md#exit) |
| `EXPLICIT` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `EXTEND` | [Method or function](../library/07-collection-methods.md#extend) |
| `EXTENDS` | [Part of a statement](../language/09-classes.md#extends) |
| `EXTERN` | [Statement; does nothing](../language/05-procedures.md#extern) |
| `FIELD` | [Does nothing in this build](03-roslin-build.md#file-statements) |
| `FILL` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `FILLAREA` | [Statement](../riscos/03-graphics.md#fillarea) |
| `FINALLY` | [Part of a statement; does not compile in this build](../language/11-errors.md#try) |
| `FLIP` | [Statement](../riscos/03-graphics.md#flip) |
| `FLUSH` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `FN` | [Part of a statement](../language/05-procedures.md#def-fn) |
| `FOR` | [Statement](../language/04-control-flow.md#for) |
| `FORCE_YIELD` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `FRAMES` | [Part of `WAIT FRAMES`, which does not compile](../library/01-console-io.md#wait), and [a unit of a timer's duration](../language/12-workers.md#timers) |
| `FUNCTION` | [Statement](../language/05-procedures.md#function) |
| `FUTURE` | Reserved: not used as a statement or function |
| `GCLS` | [Statement](../riscos/03-graphics.md#gcls) |
| `GCOLLIDESETUP` | [Does nothing in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `GCOLLIDESRC` | [Does nothing in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `GCOLLIDETEST` | [Does nothing in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `GCOMMIT` | [Does nothing in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `GET` | [Method; also a file statement that does nothing](../library/07-collection-methods.md#get) |
| `GLINE` | [Statement](../riscos/03-graphics.md#line) |
| `GLOBAL` | [Statement](../language/02-types-and-variables.md#global) |
| `GOSUB` | [Statement](../language/04-control-flow.md#gosub) |
| `GOTO` | [Statement](../language/04-control-flow.md#goto) |
| `GPOKE` | [Statement; writes memory unchecked](../riscos/03-graphics.md#gpoke) |
| `GRAPHICS` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `GSCROLL` | [Statement](../riscos/03-graphics.md#gscroll) |
| `GWAIT` | [Does nothing in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `HASHMAP` | [Type name](../language/10-lists-and-hashmaps.md#hashmap) |
| `HASKEY` | [Method or function](../library/07-collection-methods.md#haskey) |
| `HASMESSAGE` | [Function](../language/12-workers.md#hasmessage) |
| `HEAD` | [Method or function](../library/07-collection-methods.md#head) |
| `HLINE` | [Statement](../riscos/03-graphics.md#line) |
| `IF` | [Statement](../language/04-control-flow.md#if) |
| `IIF` | [Function](../language/03-expressions.md#iif) |
| `IMAGE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `IMP` | [Operator](../language/03-expressions.md#precedence) |
| `IN` | [Part of a statement](../language/04-control-flow.md#for-each) |
| `INC` | [Statement](../language/02-types-and-variables.md#inc) |
| `INCLUDE` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `INDEXOF` | [Method or function](../library/07-collection-methods.md#indexof) |
| `INKEY` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `INPUT` | [Statement](../library/01-console-io.md#input) |
| `INSERT` | [Method or function](../library/07-collection-methods.md#insert) |
| `INTEGER` | [Type name](../language/02-types-and-variables.md#the-types) |
| `INVERSE` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `IS` | [Operator](../language/03-expressions.md#is) |
| `ITALIC` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `JOIN` | [Method or function](../library/07-collection-methods.md#join) |
| `KBCLEAR` | [Statement](../library/01-console-io.md#kbflush) |
| `KBCODE` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KBCOUNT` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KBECHO` | [Statement](../library/01-console-io.md#kbecho) |
| `KBFLUSH` | [Statement](../library/01-console-io.md#kbflush) |
| `KBGET` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KBHIT` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KBINPUT` | Reserved: not used as a statement or function |
| `KBMOD` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KBPEEK` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KBRAW` | [Statement](../library/01-console-io.md#kbraw) |
| `KBSPECIAL` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `KEYS` | [Method or function](../library/07-collection-methods.md#keys) |
| `LEFT` | [Function](../library/03-string-functions.md#left) |
| `LEFT$` | [Function](../library/03-string-functions.md#left) |
| `LENGTH` | [Method or function](../library/07-collection-methods.md#length) |
| `LET` | [Statement](../language/02-types-and-variables.md#let) |
| `LINE` | [Statement](../riscos/03-graphics.md#line) |
| `LINEPALETTE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `LINEWIDTH` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `LIST` | [Type name](../language/10-lists-and-hashmaps.md#list) |
| `LOC` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `LOCAL` | [Statement](../language/02-types-and-variables.md#local) |
| `LOCATE` | [Statement](../library/01-console-io.md#locate) |
| `LOF` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `LOGICAL` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `LONG` | [Type name](../language/02-types-and-variables.md#the-types) |
| `LOOP` | [Part of a statement](../language/04-control-flow.md#do) |
| `LSET` | [Does nothing in this build](03-roslin-build.md#file-statements) |
| `MARSHALL` | [Function](../language/12-workers.md#marshall) |
| `MARSHALLED` | [Type name](../language/12-workers.md#marshall) |
| `MAT` | [Statement](../language/06-arrays.md#mat) |
| `MATCH` | [Statement](../language/10-lists-and-hashmaps.md#match-type) |
| `ME` | [Part of a statement](../language/09-classes.md#me) |
| `MENU` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `METHOD` | [Part of a statement](../language/09-classes.md#method) |
| `MID` | [Function](../library/03-string-functions.md#mid) |
| `MID$` | [Function](../library/03-string-functions.md#mid) |
| `MINUTES` | [A unit of a timer's duration](../language/12-workers.md#timers) |
| `MOD` | [Operator](../language/03-expressions.md#precedence) |
| `MOVE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `MS` | [A unit of a timer's duration](../language/12-workers.md#timers) |
| `MULT` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `NEON` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `NEW` | [Operator](../language/09-classes.md#new) |
| `NEXT` | [Part of a statement](../language/04-control-flow.md#for) |
| `NOFILL` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `NORMAL` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `NOT` | [Operator](../language/03-expressions.md#precedence) |
| `NOTHING` | [Part of a statement](../language/09-classes.md#nothing) |
| `OF` | [Part of a statement](../language/10-lists-and-hashmaps.md#list) |
| `OFF` | Reserved: not used as a statement or function |
| `ON` | [Statement](../language/04-control-flow.md#on) |
| `ONCE` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `ONEVENT` | Reserved: not used as a statement or function |
| `OPEN` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `OPTION` | [Statement; always an error](../language/01-lexical-structure.md#option) |
| `OR` | [Operator](../language/03-expressions.md#precedence) |
| `ORELSE` | [Operator](../language/03-expressions.md#precedence) |
| `OTHERWISE` | [Part of a statement](../language/04-control-flow.md#select-case) |
| `PALCYCLE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALETTE` | [Statement](../riscos/03-graphics.md#palette) |
| `PALFADE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALGRADIENT` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALPAUSE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALPULSE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALRESUME` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALSTOP` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALSTOPALL` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PALSTROBE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `PAPER` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `PARENT` | [Part of a statement](../language/12-workers.md#parent) |
| `PATH` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `PLACE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `POKE` | [Statement](../riscos/01-sys.md#poke) |
| `POKEW` | [Statement](../riscos/01-sys.md#pokew) |
| `POLYGON` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `POLYLINE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `POP` | [Method or function](../library/07-collection-methods.md#pop) |
| `POS` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `PREPEND` | [Method or function](../library/07-collection-methods.md#prepend) |
| `PRESERVE` | [Part of a statement](../language/06-arrays.md#redim) |
| `PRINT` | [Statement](../library/01-console-io.md#print) |
| `PSET` | [Statement](../riscos/03-graphics.md#pset) |
| `PUT` | [Does nothing in this build](03-roslin-build.md#file-statements) |
| `READ` | [Statement](../language/13-data.md#read) |
| `READY` | [Function](../language/12-workers.md#ready) |
| `RECEIVE` | [Function](../language/12-workers.md#receive) |
| `RECT` | [Statement](../riscos/03-graphics.md#rect) |
| `REDIM` | [Statement](../language/06-arrays.md#redim) |
| `REM` | [Statement](../language/01-lexical-structure.md#rem) |
| `REMOVE` | [Method or function](../library/07-collection-methods.md#remove) |
| `REPEAT` | [Statement](../language/04-control-flow.md#repeat) |
| `RESETPALETTE` | [Statement](../riscos/03-graphics.md#resetpalette) |
| `RESOLUTION` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `REST` | [Method or function](../library/07-collection-methods.md#rest) |
| `RESTORE` | [Statement](../language/13-data.md#restore) |
| `RETURN` | [Statement](../language/04-control-flow.md#return) |
| `REVERSE` | [Method or function](../library/07-collection-methods.md#reverse) |
| `RGB` | Reserved: not used as a statement or function |
| `RGBBG` | Reserved: not used as a statement or function |
| `RGBFG` | Reserved: not used as a statement or function |
| `RIGHT` | [Function](../library/03-string-functions.md#right) |
| `RIGHT$` | [Function](../library/03-string-functions.md#right) |
| `ROW` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `RSET` | [Does nothing in this build](03-roslin-build.md#file-statements) |
| `SAMM` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `SCREEN` | [Statement](../riscos/03-graphics.md#screen) |
| `SCREENCLOSE` | [Statement](../riscos/03-graphics.md#screenclose) |
| `SCREENHEIGHT` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `SCREENMODE` | [Statement](../riscos/03-graphics.md#screenmode) |
| `SCREENSAVE` | [Does not compile in this build](../riscos/03-graphics.md#graphics-statements-this-build-cannot-run) |
| `SCREENTITLE` | [Statement](../riscos/03-graphics.md#screentitle) |
| `SCREENWIDTH` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `SCREEN_ALTERNATE` | [Statement](../library/01-console-io.md#screen_alternate) |
| `SCREEN_MAIN` | [Statement](../library/01-console-io.md#screen_main) |
| `SECS` | [A unit of a timer's duration](../language/12-workers.md#timers) |
| `SEEK` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `SELECT` | [Statement](../language/04-control-flow.md#select-case) |
| `SEND` | [Statement](../language/12-workers.md#send) |
| `SETSCROLL` | [Statement](../riscos/03-graphics.md#setscroll) |
| `SETTARGET` | [Statement](../riscos/03-graphics.md#settarget) |
| `SHARED` | [Statement](../language/02-types-and-variables.md#shared) |
| `SHELL` | [Statement](../library/01-console-io.md#shell) |
| `SHIFT` | [Method or function](../library/07-collection-methods.md#shift) |
| `SHORT` | [Type name](../language/02-types-and-variables.md#the-types) |
| `SINGLE` | [Type name](../language/02-types-and-variables.md#the-types) |
| `SIZE` | [Method or function](../library/07-collection-methods.md#size) |
| `SLEEP` | [Statement](../library/01-console-io.md#sleep) |
| `SLURP` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `SPAWN` | [Operator](../language/12-workers.md#spawn) |
| `SPIT` | [Does not compile in this build](03-roslin-build.md#file-statements) |
| `SPRITECOUNT` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEGETFRAME` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEGETROT` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEHIT` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEOVERLAP` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEVISIBLE` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEX` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SPRITEY` | [Function](../riscos/03-graphics.md#the-sprites-functions) |
| `SRC` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `STEP` | [Part of a statement](../language/04-control-flow.md#for) |
| `STOP` | [Part of `TIMER STOP`](../language/12-workers.md#timers) |
| `STRING` | [Type name](../language/02-types-and-variables.md#the-types) |
| `STROKE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `STYLE_RESET` | [Statement](../library/01-console-io.md#style_reset) |
| `SUB` | [Statement](../language/05-procedures.md#sub) |
| `SUPER` | [Part of a statement](../language/09-classes.md#super) |
| `SWAP` | [Statement](../language/02-types-and-variables.md#swap) |
| `SYS` | [Statement](../riscos/01-sys.md#sys) |
| `SYSTEM` | [Statement](../library/01-console-io.md#shell) |
| `TAIL` | [Method or function](../library/07-collection-methods.md#tail) |
| `TEXT` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `THEN` | [Part of a statement](../language/04-control-flow.md#if) |
| `THROW` | [Statement](../language/11-errors.md#throw) |
| `TIMER` | [Function](../library/02-numeric-functions.md#timer); `TIMER STOP` is a [statement](../language/12-workers.md#timers) |
| `TO` | [Part of a statement](../language/04-control-flow.md#for) |
| `TRIANGLE` | [Statement](../riscos/03-graphics.md#triangle) |
| `TRY` | [Part of a statement; does not compile in this build](../language/11-errors.md#try) |
| `TYPE` | [Statement](../language/08-user-defined-types.md#type) |
| `TYPEOF` | Reserved: not used as a statement or function |
| `UBYTE` | [Type name](../language/02-types-and-variables.md#the-types) |
| `UINTEGER` | [Type name](../language/02-types-and-variables.md#the-types) |
| `ULONG` | [Type name](../language/02-types-and-variables.md#the-types) |
| `UNDERLINE` | [Does not compile in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `UNICODE` | [Reserved: not used as a statement or function](../language/01-lexical-structure.md#option) |
| `UNMARSHALL` | [Statement](../language/12-workers.md#unmarshall) |
| `UNTIL` | [Part of a statement](../language/04-control-flow.md#repeat) |
| `USHORT` | [Type name](../language/02-types-and-variables.md#the-types) |
| `USING` | Reserved: not used as a statement or function |
| `VDUCLS` | Reserved: not used as a statement or function |
| `VDUCOLOR` | Reserved: not used as a statement or function |
| `VDUCOLOUR` | Reserved: not used as a statement or function |
| `VDUCURSOR` | Reserved: not used as a statement or function |
| `VDUDOWN` | Reserved: not used as a statement or function |
| `VDUEOL` | Reserved: not used as a statement or function |
| `VDUEOS` | Reserved: not used as a statement or function |
| `VDUHEIGHT` | Reserved: not used as a statement or function |
| `VDULEFT` | Reserved: not used as a statement or function |
| `VDUMOVE` | Reserved: not used as a statement or function |
| `VDUPOS` | Reserved: not used as a statement or function |
| `VDUPOSX` | Reserved: not used as a statement or function |
| `VDUPOSY` | Reserved: not used as a statement or function |
| `VDURESET` | Reserved: not used as a statement or function |
| `VDURGB` | Reserved: not used as a statement or function |
| `VDURIGHT` | Reserved: not used as a statement or function |
| `VDUSCREEN` | Reserved: not used as a statement or function |
| `VDUSIZE` | Reserved: not used as a statement or function |
| `VDUSTYLE` | Reserved: not used as a statement or function |
| `VDUUP` | Reserved: not used as a statement or function |
| `VDUWIDTH` | Reserved: not used as a statement or function |
| `VIEWPORT` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `VIRTUALSIZE` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `VLINE` | [Statement](../riscos/03-graphics.md#line) |
| `VSYNC` | [Statement](../riscos/03-graphics.md#vsync) |
| `WAIT` | [Statement](../library/01-console-io.md#wait) |
| `WAIT_MS` | [Statement](../library/01-console-io.md#wait_ms) |
| `WEND` | [Part of a statement](../language/04-control-flow.md#while) |
| `WHEN` | [Part of a statement](../language/04-control-flow.md#select-case) |
| `WHILE` | [Statement](../language/04-control-flow.md#while) |
| `WINDOW` | [Does not compile in this build](03-roslin-build.md#desktop-windows) |
| `WITH` | [Statement](../language/08-user-defined-types.md#with) |
| `WORKER` | [Statement](../language/12-workers.md#worker) |
| `WRCH` | [Does nothing in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `WRSTR` | [Does nothing in this build](../library/01-console-io.md#statements-and-functions-this-build-cannot-run) |
| `XOR` | [Operator](../language/03-expressions.md#precedence) |


## Compound keywords

These consist of two or three words. The words after the first must follow on the same line, separated by spaces.

| Keyword | Use |
|---|---|
| `LINE INPUT` | [Statement](../library/01-console-io.md#line-input) |
| `END IF`, `END SELECT`, `END CASE`, `END SUB`, `END FUNCTION`, `END TYPE`, `END MATCH`, `END WORKER`, `END WITH` | Close their blocks; the same as `ENDIF`, `ENDCASE`, `ENDSUB`, `ENDFUNCTION`, `ENDTYPE`, `ENDMATCH`, `ENDWORKER` and `ENDWITH` |
| `END TRY`, `END CLASS`, `END CONSTRUCTOR`, `END DESTRUCTOR`, `END METHOD` | Close their blocks, written as two words |
| `SPRITE`, `SPRITE DEF`, `SPRITE DATA`, `SPRITE PALETTE`, `SPRITE FRAMES`, `SPRITE POS`, `SPRITE MOVE`, `SPRITE ROT`, `SPRITE SCALE`, `SPRITE ANCHOR`, `SPRITE FLIP`, `SPRITE SHOW`, `SPRITE HIDE`, `SPRITE ALPHA`, `SPRITE PRIORITY`, `SPRITE COLLIDE`, `SPRITE FRAME` (with one value inside a block, or with two), `SPRITE ANIMATE`, `SPRITE REMOVE`, `SPRITE REMOVE ALL`, `SPRITE SYNC`, `SPRITE BEGIN`, `SPRITE END`, `SPRITE ROW`, `SPRITE LOAD` | [Statements](../riscos/03-graphics.md#sprites) |
| `SPRITE COMMIT`, `SPRITE STD PAL` | [Does nothing in this build](03-roslin-build.md#sprites) |
| `SPRITE BLEND`, `SPRITE GLOW`, `SPRITE OUTLINE`, `SPRITE SHADOW`, `SPRITE TINT`, `SPRITE FLASH`, `SPRITE FX`, `SPRITE FX PARAM`, `SPRITE FX COLOUR`, `SPRITE FX COLOR`, `SPRITE FX OFF`, `SPRITE PAL OVERRIDE`, `SPRITE PAL RESET` | [Does not compile in this build](03-roslin-build.md#sprites) |
| `SOUND` and `BEEP`, `ZAP`, `EXPLODE`, `BIGEXPLODE`, `SMALLEXPLODE`, `DISTANTEXPLODE`, `METALEXPLODE`, `BANG`, `COIN`, `JUMP`, `POWERUP`, `HURT`, `SHOOT`, `CLICK`, `BLIP`, `PICKUP`, `SWEEPUP`, `SWEEPDOWN`, `RANDOMBEEP`, `TONE`, `NOTE`, `NOISE`, `FM`, `FILTER TONE`, `FILTER NOTE`, `REVERB`, `DELAY`, `DISTORT`, `PLAY`, `FREE`, `FREE ALL`, `VOLUME`, `STOP` | [Sound](03-roslin-build.md#sound): do nothing or do not compile in this build |
| `MUSIC` and `PLAY`, `LOAD`, `STOP`, `PAUSE`, `RESUME`, `VOLUME`, `FREE`, `FREE ALL`, `RENDER`, `RENDER WAV`, `EXPORT MIDI` | [Sound](03-roslin-build.md#sound) |
| `VS` and `WAVEFORM`, `FREQUENCY`, `NOTE`, `NOTENAME`, `PULSE`, `ENVELOPE`, `GATE`, `VOLUME`, `PAN`, `MASTER`, `FILTER TYPE`, `FILTER CUTOFF`, `FILTER RESONANCE`, `FILTER ON`, `FILTER OFF`, `FILTER ROUTE`, `RING`, `SYNC`, `PORTAMENTO`, `DETUNE`, `DELAY`, `DELAY TIME`, `DELAY FEEDBACK`, `DELAY MIX`, `LFO WAVEFORM`, `LFO RATE`, `LFO RESET`, `LFO PITCH`, `LFO VOLUME`, `LFO FILTER`, `LFO PULSE`, `PHYSICAL`, `PHYSICAL DAMPING`, `PHYSICAL BRIGHTNESS`, `PHYSICAL EXCITATION`, `PHYSICAL RESONANCE`, `PHYSICAL TENSION`, `PHYSICAL PRESSURE`, `PHYSICAL TRIGGER`, `RESET`, `STOP`, `RECORD START`, `RECORD TEMPO`, `RECORD WAIT`, `RECORD SAVE`, `RECORD PLAY`, `RECORD WAV` | [Sound](03-roslin-build.md#sound) |
| `WAIT FRAMES` | [Does not compile](../library/01-console-io.md#wait) |
| `TIMER STOP`, `TIMER STOP ALL` | [Statement](../language/12-workers.md#timers) |

## Built-in function names

These names are not keywords, but are recognised as functions when they are followed by brackets. Each links to its entry.

| Function | Chapter |
|---|---|
| `ABS` | [Numeric functions](../library/02-numeric-functions.md#abs) |
| `ABSZ` | [Complex numbers](../library/06-complex-numbers.md#absz) |
| `ACOS` | [Numeric functions](../library/02-numeric-functions.md#acos) |
| `ALL` | [Array and matrix functions](../library/05-array-functions.md#all) |
| `ANY` | [Array and matrix functions](../library/05-array-functions.md#any) |
| `ARG` | [Complex numbers](../library/06-complex-numbers.md#arg) |
| `ASC` | [Conversion and bit functions](../library/04-conversion-and-bits.md#asc) |
| `ASIN` | [Numeric functions](../library/02-numeric-functions.md#asin) |
| `ATAN` | [Numeric functions](../library/02-numeric-functions.md#atn) |
| `ATAN2` | [Numeric functions](../library/02-numeric-functions.md#atan2) |
| `ATN` | [Numeric functions](../library/02-numeric-functions.md#atn) |
| `AVG` | [Array and matrix functions](../library/05-array-functions.md#avg) |
| `BIN$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bin) |
| `BITCLR` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitclr) |
| `BITCLRF` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitclrf) |
| `BITFIELD` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitfield) |
| `BITGET` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitget) |
| `BITINS` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitins) |
| `BITREV` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitrev) |
| `BITSET` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitset) |
| `BITSFIELD` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bitsfield) |
| `BITTGL` | [Conversion and bit functions](../library/04-conversion-and-bits.md#bittgl) |
| `BLOCK` | [SWIs and memory](../riscos/01-sys.md#block) |
| `BYTEREV` | [Conversion and bit functions](../library/04-conversion-and-bits.md#byterev) |
| `CBRT` | [Numeric functions](../library/02-numeric-functions.md#cbrt) |
| `CDBL` | [Numeric functions](../library/02-numeric-functions.md#cdbl) |
| `CEIL` | [Numeric functions](../library/02-numeric-functions.md#ceil) |
| `CENTER$` | [String functions](../library/03-string-functions.md#center) |
| `CHR$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#chr) |
| `CINT` | [Numeric functions](../library/02-numeric-functions.md#cint) |
| `CLAMP` | [Numeric functions](../library/02-numeric-functions.md#clamp) |
| `CLNG` | [Numeric functions](../library/02-numeric-functions.md#clng) |
| `CLZ` | [Conversion and bit functions](../library/04-conversion-and-bits.md#clz) |
| `CMPLX` | [Complex numbers](../library/06-complex-numbers.md#cmplx) |
| `CON` | [Array and matrix functions](../library/05-array-functions.md#con) |
| `CONJ` | [Complex numbers](../library/06-complex-numbers.md#conj) |
| `COS` | [Numeric functions](../library/02-numeric-functions.md#cos) |
| `COSH` | [Numeric functions](../library/02-numeric-functions.md#cosh) |
| `COUNT` | [Array and matrix functions](../library/05-array-functions.md#count) |
| `CSNG` | [Numeric functions](../library/02-numeric-functions.md#csng) |
| `CTZ` | [Conversion and bit functions](../library/04-conversion-and-bits.md#ctz) |
| `CVD` | [Conversion and bit functions](../library/04-conversion-and-bits.md#cvd) |
| `CVI` | [Conversion and bit functions](../library/04-conversion-and-bits.md#cvi) |
| `CVS` | [Conversion and bit functions](../library/04-conversion-and-bits.md#cvs) |
| `DELETE$` | [String functions](../library/03-string-functions.md#delete) |
| `DOT` | [Array and matrix functions](../library/05-array-functions.md#dot) |
| `ENVIRON$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#environ) |
| `EXP` | [Numeric functions](../library/02-numeric-functions.md#exp) |
| `EXTRACT$` | [String functions](../library/03-string-functions.md#extract) |
| `FIRST` | [List and hashmap routines](../library/07-collection-methods.md#first) |
| `FIX` | [Numeric functions](../library/02-numeric-functions.md#fix) |
| `FLOOR` | [Numeric functions](../library/02-numeric-functions.md#floor) |
| `GINKEY` | [Graphics statements](../riscos/03-graphics.md#ginkey) |
| `GINKEY$` | [Graphics statements](../riscos/03-graphics.md#ginkey) |
| `GKEYDOWN` | [Graphics statements](../riscos/03-graphics.md#gkeydown) |
| `GMOUSEBUTTON` | [Graphics statements](../riscos/03-graphics.md#gmousebutton) |
| `GMOUSESCROLL` | [Graphics statements](../riscos/03-graphics.md#gmousescroll) |
| `GMOUSEX` | [Graphics statements](../riscos/03-graphics.md#gmousex) |
| `GMOUSEY` | [Graphics statements](../riscos/03-graphics.md#gmousey) |
| `GPEEK` | [Graphics statements](../riscos/03-graphics.md#gpeek) |
| `GSCREENHEIGHT` | [Graphics statements](../riscos/03-graphics.md#gscreenheight) |
| `GSCREENWIDTH` | [Graphics statements](../riscos/03-graphics.md#gscreenwidth) |
| `HEX$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#hex) |
| `HYPOT` | [Numeric functions](../library/02-numeric-functions.md#hypot) |
| `IDN` | [Array and matrix functions](../library/05-array-functions.md#idn) |
| `IMAG` | [Complex numbers](../library/06-complex-numbers.md#imag) |
| `INDEX` | [Array and matrix functions](../library/05-array-functions.md#index) |
| `INSERT$` | [String functions](../library/03-string-functions.md#insert) |
| `INSTR` | [String functions](../library/03-string-functions.md#instr) |
| `INSTRREV` | [String functions](../library/03-string-functions.md#instrrev) |
| `INT` | [Numeric functions](../library/02-numeric-functions.md#int) |
| `INV` | [Array and matrix functions](../library/05-array-functions.md#inv) |
| `JOYAXIS` | [Graphics statements](../riscos/03-graphics.md#joyaxis) |
| `JOYBUTTON` | [Graphics statements](../riscos/03-graphics.md#joybutton) |
| `JOYCOUNT` | [Graphics statements](../riscos/03-graphics.md#joycount) |
| `LAST` | [List and hashmap routines](../library/07-collection-methods.md#last) |
| `LBOUND` | [Array and matrix functions](../library/05-array-functions.md#lbound) |
| `LCASE$` | [String functions](../library/03-string-functions.md#lcase) |
| `LEN` | [String functions](../library/03-string-functions.md#len) |
| `LERP` | [Numeric functions](../library/02-numeric-functions.md#lerp) |
| `LOG` | [Numeric functions](../library/02-numeric-functions.md#log) |
| `LOG10` | [Numeric functions](../library/02-numeric-functions.md#log10) |
| `LPAD$` | [String functions](../library/03-string-functions.md#lpad) |
| `LTRIM$` | [String functions](../library/03-string-functions.md#ltrim) |
| `MATMUL` | [Array and matrix functions](../library/05-array-functions.md#matmul) |
| `MAX` | [Array and matrix functions](../library/05-array-functions.md#max) |
| `MAXCOL` | [Array and matrix functions](../library/05-array-functions.md#maxcol) |
| `MAXROW` | [Array and matrix functions](../library/05-array-functions.md#maxrow) |
| `MIN` | [Array and matrix functions](../library/05-array-functions.md#min) |
| `MKD$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#mkd) |
| `MKI$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#mki) |
| `MKS$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#mks) |
| `NORM` | [Array and matrix functions](../library/05-array-functions.md#norm) |
| `OCT$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#oct) |
| `PEEK` | [SWIs and memory](../riscos/01-sys.md#peek) |
| `PEEK$` | [SWIs and memory](../riscos/01-sys.md#peek-1) |
| `PEEKW` | [SWIs and memory](../riscos/01-sys.md#peekw) |
| `PGET` | [Graphics statements](../riscos/03-graphics.md#pget) |
| `POLAR` | [Complex numbers](../library/06-complex-numbers.md#polar) |
| `POPCNT` | [Conversion and bit functions](../library/04-conversion-and-bits.md#popcnt) |
| `POW` | [Numeric functions](../library/02-numeric-functions.md#pow) |
| `PRODUCT` | [Array and matrix functions](../library/05-array-functions.md#product) |
| `QSORT` | [Array and matrix functions](../library/05-array-functions.md#qsort) |
| `RANGE` | [Array and matrix functions](../library/05-array-functions.md#range) |
| `REAL` | [Complex numbers](../library/06-complex-numbers.md#real) |
| `REMOVE$` | [String functions](../library/03-string-functions.md#remove) |
| `REPEAT$` | [String functions](../library/03-string-functions.md#repeat) |
| `REPLACE$` | [String functions](../library/03-string-functions.md#replace) |
| `REVERSE$` | [String functions](../library/03-string-functions.md#reverse) |
| `RMS` | [Array and matrix functions](../library/05-array-functions.md#rms) |
| `RND` | [Numeric functions](../library/02-numeric-functions.md#rnd) |
| `ROUND` | [Numeric functions](../library/02-numeric-functions.md#round) |
| `RPAD$` | [String functions](../library/03-string-functions.md#rpad) |
| `RTRIM$` | [String functions](../library/03-string-functions.md#rtrim) |
| `SCREENACTIVE` | [Graphics statements](../riscos/03-graphics.md#screenactive) |
| `SGN` | [Numeric functions](../library/02-numeric-functions.md#sgn) |
| `SIN` | [Numeric functions](../library/02-numeric-functions.md#sin) |
| `SINH` | [Numeric functions](../library/02-numeric-functions.md#sinh) |
| `SLURP` | [String functions](../library/03-string-functions.md#slurp) |
| `SLURP$` | [What this build provides](03-roslin-build.md#file-statements) |
| `SPACE$` | [String functions](../library/03-string-functions.md#space) |
| `SPC` | [String functions](../library/03-string-functions.md#space) |
| `SQR` | [Numeric functions](../library/02-numeric-functions.md#sqr) |
| `SQRT` | [Numeric functions](../library/02-numeric-functions.md#sqr) |
| `STDEV` | [Array and matrix functions](../library/05-array-functions.md#stdev) |
| `STR$` | [Conversion and bit functions](../library/04-conversion-and-bits.md#str) |
| `STRCENTER$` | [String functions](../library/03-string-functions.md#center) |
| `STRDELETE$` | [String functions](../library/03-string-functions.md#delete) |
| `STREXTRACT$` | [String functions](../library/03-string-functions.md#extract) |
| `STRING$` | [String functions](../library/03-string-functions.md#string) |
| `STRINSERT$` | [String functions](../library/03-string-functions.md#insert) |
| `STRINSTRREV` | [String functions](../library/03-string-functions.md#instrrev) |
| `STRLPAD$` | [String functions](../library/03-string-functions.md#lpad) |
| `STRREMOVE$` | [String functions](../library/03-string-functions.md#remove) |
| `STRREPEAT$` | [String functions](../library/03-string-functions.md#repeat) |
| `STRREPLACE$` | [String functions](../library/03-string-functions.md#replace) |
| `STRREVERSE$` | [String functions](../library/03-string-functions.md#reverse) |
| `STRRPAD$` | [String functions](../library/03-string-functions.md#rpad) |
| `STRTALLY` | [String functions](../library/03-string-functions.md#tally) |
| `SUM` | [Array and matrix functions](../library/05-array-functions.md#sum) |
| `SUMCOL` | [Array and matrix functions](../library/05-array-functions.md#sumcol) |
| `SUMROW` | [Array and matrix functions](../library/05-array-functions.md#sumrow) |
| `SUMSQ` | [Array and matrix functions](../library/05-array-functions.md#sumsq) |
| `TALLY` | [String functions](../library/03-string-functions.md#tally) |
| `TAN` | [Numeric functions](../library/02-numeric-functions.md#tan) |
| `TANH` | [Numeric functions](../library/02-numeric-functions.md#tanh) |
| `TEXTHEIGHT` | [Graphics statements](../riscos/03-graphics.md#textheight) |
| `TEXTWIDTH` | [Graphics statements](../riscos/03-graphics.md#textwidth) |
| `TIMER` | [Numeric functions](../library/02-numeric-functions.md#timer) |
| `TRIM$` | [String functions](../library/03-string-functions.md#trim) |
| `TRN` | [Array and matrix functions](../library/05-array-functions.md#trn) |
| `UBOUND` | [Array and matrix functions](../library/05-array-functions.md#ubound) |
| `UCASE$` | [String functions](../library/03-string-functions.md#ucase) |
| `VAL` | [Conversion and bit functions](../library/04-conversion-and-bits.md#val) |
| `VARIANCE` | [Array and matrix functions](../library/05-array-functions.md#variance) |
| `ZER` | [Array and matrix functions](../library/05-array-functions.md#zer) |

## Symbols

| Symbol | Meaning |
|---|---|
| `'` | Comment to the end of the line |
| `?` | `PRINT` |
| `:` | Separates statements; ends a label |
| `+ - * / \ ^` | Arithmetic |
| `&` | Joins strings; `LONG` suffix; hexadecimal prefix |
| `= <> != < <= > >=` | Comparison |
| `% & ^ @ ! # $` | Type suffixes |
| `:=` | Names a field in `CREATE` |
| `#` | Marks a file number |
| `""" ... """` | A string over several lines |

## See also

- [Lexical structure](../language/01-lexical-structure.md)
- [What this build provides](03-roslin-build.md)
