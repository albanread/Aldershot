# Keywords and tokens

This appendix lists every keyword of BBC BASIC with its token, its shortest abbreviation and its kind, and links each to the entry that describes it. It also lists the tokens that are not keywords, and the words of the language that BASIC reads as a keyword followed by something more. [Program text](../language/01-program-text.md#tokenising) explains tokens and abbreviations.

## How tokens are numbered

A token is the byte, or pair of bytes, that stands for a keyword in a stored program:

| Range | Meaning |
|---|---|
| &7F to &C5 | Single-byte tokens of operators, functions and words used inside statements |
| &C6 followed by a byte | Two-byte function tokens: `SUM` and `BEAT` |
| &C7 followed by a byte | Two-byte command tokens: `APPEND` to `INSTALL` |
| &C8 followed by a byte | Two-byte statement tokens: `CASE` to `OVERLAY` |
| &C9 to &FF | Single-byte statement tokens |

`PTR`, `PAGE`, `TIME`, `LOMEM` and `HIMEM` have two tokens each: one for their use in an expression and one for their use at the start of a statement, where they are assigned to. The table gives both.

## The keyword table

The keywords are in the order of BASIC's own table. Within one first letter the order matters, because an abbreviation stands for the first keyword in the table that it matches. That is why `P.` is `PRINT` and `OR.` is `ORIGIN`.

The kinds are: a statement, which starts a statement; a function, which returns a value in an expression; an operator; a command, which works only at the prompt; and a part, a word that belongs to another statement's syntax.

| Keyword | Token | Shortest abbreviation | Kind |
|---|---|---|---|
| [`AND`](../language/05-expressions-and-operators.md#and) | &80 | `A.` | operator |
| [`ABS`](../library/02-arithmetic-functions.md#abs) | &94 | `AB.` | function |
| [`ACS`](../library/02-arithmetic-functions.md#acs) | &95 | `AC.` | function |
| [`ADVAL`](../library/12-system.md#adval) | &96 | `AD.` | function |
| [`ASC`](../library/03-string-functions.md#asc) | &97 | `AS.` | function |
| [`ASN`](../library/02-arithmetic-functions.md#asn) | &98 | `ASN` | function |
| [`ATN`](../library/02-arithmetic-functions.md#atn) | &99 | `AT.` | function |
| [`AUTO`](../library/01-program-commands.md#auto) | &C7 &8F | `AU.` | command |
| [`APPEND`](../library/01-program-commands.md#append) | &C7 &8E | `AP.` | command |
| [`BGET`](../library/07-files.md#bget) | &9A | `B.` | function |
| [`BPUT`](../library/07-files.md#bput) | &D5 | `BP.` | statement |
| [`BEATS`](../library/11-sound.md#beats) | &C8 &9E | `BE.` | statement, function |
| [`BEAT`](../library/11-sound.md#beat) | &C6 &8F | `BEAT` | function |
| [`COLOUR`](../library/08-screen-modes-and-colour.md#colour) | &FB | `C.` | statement |
| [`CALL`](../library/12-system.md#call) | &D6 | `CA.` | statement |
| [`CASE`](../language/06-control-flow.md#case) | &C8 &8E | `CAS.` | statement |
| [`CHAIN`](../library/01-program-commands.md#chain) | &D7 | `CH.` | statement |
| [`CHR$`](../library/03-string-functions.md#chr) | &BD | `CHR.` | function |
| [`CLEAR`](../language/03-variables.md#clear) | &D8 | `CL.` | statement |
| [`CLOSE`](../library/07-files.md#close) | &D9 | `CLO.` | statement |
| [`CLG`](../library/08-screen-modes-and-colour.md#clg) | &DA | `CLG` | statement |
| [`CLS`](../library/04-text-output.md#cls) | &DB | `CLS` | statement |
| [`COS`](../library/02-arithmetic-functions.md#cos) | &9B | `COS` | function |
| [`COUNT`](../library/04-text-output.md#count) | &9C | `COU.` | function |
| [`CIRCLE`](../library/09-drawing.md#circle) | &C8 &8F | `CI.` | statement |
| [`CRUNCH`](../library/01-program-commands.md#crunch) | &C7 &90 | `CR.` | command |
| [`COLOR`](../library/08-screen-modes-and-colour.md#colour) | &FB | `C.` | statement |
| [`DATA`](../library/06-data.md#data) | &DC | `D.` | statement |
| [`DEG`](../library/02-arithmetic-functions.md#deg) | &9D | `DE.` | function |
| [`DEF`](../language/07-procedures-and-functions.md#def) | &DD | `DEF` | statement |
| [`DELETE`](../library/01-program-commands.md#delete) | &C7 &91 | `DEL.` | command |
| [`DIV`](../language/05-expressions-and-operators.md#div) | &81 | `DI.` | operator |
| [`DIM`](../language/04-arrays.md#dim) | &DE | `DIM` | statement, function |
| [`DRAW`](../library/09-drawing.md#draw) | &DF | `DR.` | statement |
| [`ENDPROC`](../language/07-procedures-and-functions.md#endproc) | &E1 | `E.` | statement |
| [`EDIT`](../library/01-program-commands.md#edit) | &C7 &92 | `ED.` | command |
| [`ENDWHILE`](../language/06-control-flow.md#endwhile) | &CE | `ENDW.` | statement |
| [`ENDCASE`](../language/06-control-flow.md#endcase) | &CB | `ENDC.` | statement |
| [`ENDIF`](../language/06-control-flow.md#endif) | &CD | `ENDI.` | statement |
| [`END`](../language/06-control-flow.md#end) | &E0 | `END` | statement, function |
| [`ENVELOPE`](../library/11-sound.md#envelope) | &E2 | `ENV.` | statement |
| [`ELSE`](../language/06-control-flow.md#else) | &8B | `EL.` | part, statement |
| [`EVAL`](../library/03-string-functions.md#eval) | &A0 | `EV.` | function |
| [`ERL`](../language/09-errors.md#erl) | &9E | `ER.` | function |
| [`ERROR`](../language/09-errors.md#error) | &85 | `ERR.` | statement, part |
| [`EOF`](../library/07-files.md#eof) | &C5 | `EO.` | function |
| [`EOR`](../language/05-expressions-and-operators.md#eor) | &82 | `EOR` | operator |
| [`ERR`](../language/09-errors.md#err) | &9F | `ERR` | function |
| [`EXP`](../library/02-arithmetic-functions.md#exp) | &A1 | `EX.` | function |
| [`EXT`](../library/07-files.md#ext) | &A2 | `EXT` | function, statement |
| [`ELLIPSE`](../library/09-drawing.md#ellipse) | &C8 &9D | `ELL.` | statement |
| [`FOR`](../language/06-control-flow.md#for) | &E3 | `F.` | statement |
| [`FALSE`](../language/02-values-and-types.md#false) | &A3 | `FA.` | function |
| [`FILL`](../library/09-drawing.md#fill) | &C8 &90 | `FI.` | statement |
| [`FN`](../language/07-procedures-and-functions.md#fn) | &A4 | `FN` | function |
| [`GOTO`](../language/06-control-flow.md#goto) | &E5 | `G.` | statement |
| [`GET$`](../library/05-keyboard-input.md#get-1) | &BE | `GE.` | function |
| [`GET`](../library/05-keyboard-input.md#get) | &A5 | `GET` | function |
| [`GOSUB`](../language/06-control-flow.md#gosub) | &E4 | `GOS.` | statement |
| [`GCOL`](../library/08-screen-modes-and-colour.md#gcol) | &E6 | `GC.` | statement |
| [`HIMEM`](../language/10-memory-and-indirection.md#himem) | &93 or &D3 | `H.` | function, statement |
| [`HELP`](../library/01-program-commands.md#help) | &C7 &93 | `HE.` | command |
| [`INPUT`](../library/05-keyboard-input.md#input) | &E8 | `I.` | statement |
| [`IF`](../language/06-control-flow.md#if) | &E7 | `IF` | statement |
| [`INKEY$`](../library/05-keyboard-input.md#inkey-1) | &BF | `INK.` | function |
| [`INKEY`](../library/05-keyboard-input.md#inkey) | &A6 | `INKEY` | function |
| [`INT`](../library/02-arithmetic-functions.md#int) | &A8 | `INT` | function |
| [`INSTR(`](../library/03-string-functions.md#instr) | &A7 | `INS.` | function |
| [`INSTALL`](../language/08-libraries.md#install) | &C7 &9F | `INSTA.` | command |
| [`LIST`](../library/01-program-commands.md#list) | &C7 &94 | `L.` | command |
| [`LINE`](../library/09-drawing.md#line) | &86 | `LIN.` | statement, part |
| [`LOAD`](../library/01-program-commands.md#load) | &C7 &95 | `LO.` | command |
| [`LOMEM`](../language/10-memory-and-indirection.md#lomem) | &92 or &D2 | `LOM.` | function, statement |
| [`LOCAL`](../language/07-procedures-and-functions.md#local) | &EA | `LOC.` | statement |
| [`LEFT$(`](../library/03-string-functions.md#left) | &C0 | `LE.` | function, statement |
| [`LEN`](../library/03-string-functions.md#len) | &A9 | `LEN` | function |
| [`LET`](../language/03-variables.md#let) | &E9 | `LET` | statement |
| [`LOG`](../library/02-arithmetic-functions.md#log) | &AB | `LOG` | function |
| [`LN`](../library/02-arithmetic-functions.md#ln) | &AA | `LN` | function |
| [`LIBRARY`](../language/08-libraries.md#library) | &C8 &9B | `LIB.` | statement |
| [`LVAR`](../library/01-program-commands.md#lvar) | &C7 &96 | `LV.` | command |
| [`MID$(`](../library/03-string-functions.md#mid) | &C1 | `M.` | function, statement |
| [`MODE`](../library/08-screen-modes-and-colour.md#mode) | &EB | `MO.` | statement, function |
| [`MOD`](../language/05-expressions-and-operators.md#mod) | &83 | `MOD` | operator, function |
| [`MOVE`](../library/09-drawing.md#move) | &EC | `MOV.` | statement |
| [`MOUSE`](../library/10-the-mouse.md#mouse) | &C8 &97 | `MOU.` | statement |
| [`NEXT`](../language/06-control-flow.md#next) | &ED | `N.` | statement |
| [`NEW`](../library/01-program-commands.md#new) | &C7 &97 | `NEW` | command |
| [`NOT`](../language/05-expressions-and-operators.md#not) | &AC | `NO.` | operator |
| [`OLD`](../library/01-program-commands.md#old) | &C7 &98 | `O.` | command |
| [`ON`](../language/06-control-flow.md#on) | &EE | `ON` | statement |
| [`OFF`](../library/04-text-output.md#off) | &87 | `OF.` | statement, part |
| [`OF`](../language/06-control-flow.md#of) | &CA | `OF` | part |
| [`ORIGIN`](../library/09-drawing.md#origin) | &C8 &91 | `OR.` | statement |
| [`OR`](../language/05-expressions-and-operators.md#or) | &84 | `OR` | operator |
| [`OPENIN`](../library/07-files.md#openin) | &8E | `OP.` | function |
| [`OPENOUT`](../library/07-files.md#openout) | &AE | `OPENO.` | function |
| [`OPENUP`](../library/07-files.md#openup) | &AD | `OPENU.` | function |
| [`OSCLI`](../library/12-system.md#oscli) | &FF | `OS.` | statement |
| [`OTHERWISE`](../language/06-control-flow.md#otherwise) | &7F | `OT.` | statement |
| [`OVERLAY`](../language/08-libraries.md#overlay) | &C8 &A3 | `OV.` | statement |
| [`PRINT`](../library/04-text-output.md#print) | &F1 | `P.` | statement |
| [`PAGE`](../language/10-memory-and-indirection.md#page) | &90 or &D0 | `PA.` | function, statement |
| [`PTR`](../library/07-files.md#ptr) | &8F or &CF | `PT.` | function, statement |
| [`PI`](../library/02-arithmetic-functions.md#pi) | &AF | `PI` | function |
| [`PLOT`](../library/09-drawing.md#plot) | &F0 | `PL.` | statement |
| [`POINT(`](../library/09-drawing.md#point-1) | &B0 | `PO.` | function |
| [`POINT`](../library/09-drawing.md#point) | &C8 &92 | `POINT` | statement |
| [`PROC`](../language/07-procedures-and-functions.md#proc) | &F2 | `PRO.` | statement |
| [`POS`](../library/04-text-output.md#pos) | &B1 | `POS` | function |
| [`QUIT`](../library/12-system.md#quit) | &C8 &98 | `Q.` | statement, function |
| [`RETURN`](../language/06-control-flow.md#return) | &F8 | `R.` | statement, part |
| [`REPEAT`](../language/06-control-flow.md#repeat) | &F5 | `REP.` | statement |
| [`REPORT`](../language/09-errors.md#report) | &F6 | `REPO.` | statement, function |
| [`READ`](../library/06-data.md#read) | &F3 | `REA.` | statement |
| [`REM`](../language/01-program-text.md#rem) | &F4 | `REM` | statement |
| [`RUN`](../library/01-program-commands.md#run) | &F9 | `RU.` | statement |
| [`RAD`](../library/02-arithmetic-functions.md#rad) | &B2 | `RA.` | function |
| [`RESTORE`](../library/06-data.md#restore) | &F7 | `RES.` | statement |
| [`RIGHT$(`](../library/03-string-functions.md#right) | &C2 | `RI.` | function, statement |
| [`RND`](../library/02-arithmetic-functions.md#rnd) | &B3 | `RN.` | function |
| [`RECTANGLE`](../library/09-drawing.md#rectangle) | &C8 &93 | `REC.` | statement |
| [`RENUMBER`](../library/01-program-commands.md#renumber) | &C7 &99 | `REN.` | command |
| [`STEP`](../language/06-control-flow.md#step) | &88 | `S.` | part |
| [`SAVE`](../library/01-program-commands.md#save) | &C7 &9A | `SA.` | command |
| [`SGN`](../library/02-arithmetic-functions.md#sgn) | &B4 | `SG.` | function |
| [`SIN`](../library/02-arithmetic-functions.md#sin) | &B5 | `SI.` | function |
| [`SQR`](../library/02-arithmetic-functions.md#sqr) | &B6 | `SQ.` | function |
| [`SOUND`](../library/11-sound.md#sound) | &D4 | `SO.` | statement |
| [`SPC`](../library/04-text-output.md#spc) | &89 | `SP.` | part |
| [`STR$`](../library/03-string-functions.md#str) | &C3 | `STR.` | function |
| [`STRING$(`](../library/03-string-functions.md#string) | &C4 | `STRI.` | function |
| [`STOP`](../language/06-control-flow.md#stop) | &FA | `STO.` | statement |
| [`STEREO`](../library/11-sound.md#stereo) | &C8 &A2 | `STER.` | statement |
| [`SUM`](../language/04-arrays.md#sum) | &C6 &8E | `SU.` | function |
| [`SWAP`](../language/03-variables.md#swap) | &C8 &94 | `SW.` | statement |
| [`SYS`](../library/12-system.md#sys) | &C8 &99 | `SY.` | statement |
| [`TAN`](../library/02-arithmetic-functions.md#tan) | &B7 | `T.` | function |
| [`TAB(`](../library/04-text-output.md#tab) | &8A | `TAB.` | part |
| [`TEMPO`](../library/11-sound.md#tempo) | &C8 &9F | `TE.` | statement, function |
| [`TEXTLOAD`](../library/01-program-commands.md#textload) | &C7 &9B | `TEX.` | command |
| [`TEXTSAVE`](../library/01-program-commands.md#textsave) | &C7 &9C | `TEXTS.` | command |
| [`THEN`](../language/06-control-flow.md#then) | &8C | `TH.` | part |
| [`TIME`](../library/12-system.md#time) | &91 or &D1 | `TI.` | function, statement |
| [`TINT`](../library/08-screen-modes-and-colour.md#tint) | &C8 &9C | `TIN.` | statement, function |
| [`TO`](../language/06-control-flow.md#to) | &B8 | `TO` | part, function |
| [`TRACE`](../language/09-errors.md#trace) | &FC | `TR.` | statement, function |
| [`TRUE`](../language/02-values-and-types.md#true) | &B9 | `TRU.` | function |
| [`TWINO`](../library/01-program-commands.md#twin) | &C7 &9E | `TW.` | command |
| [`TWIN`](../library/01-program-commands.md#twin) | &C7 &9D | `TWIN` | command |
| [`UNTIL`](../language/06-control-flow.md#until) | &FD | `U.` | statement |
| [`USR`](../library/12-system.md#usr) | &BA | `US.` | function |
| [`VDU`](../library/04-text-output.md#vdu) | &EF | `V.` | statement, function |
| [`VAL`](../library/03-string-functions.md#val) | &BB | `VA.` | function |
| [`VPOS`](../library/04-text-output.md#vpos) | &BC | `VP.` | function |
| [`VOICES`](../library/11-sound.md#voices) | &C8 &A0 | `VO.` | statement |
| [`VOICE`](../library/11-sound.md#voice) | &C8 &A1 | `VOICE` | statement |
| [`WHILE`](../language/06-control-flow.md#while) | &C8 &95 | `W.` | statement |
| [`WHEN`](../language/06-control-flow.md#when) | &C9 | `WHE.` | statement |
| [`WAIT`](../library/12-system.md#wait) | &C8 &96 | `WA.` | statement |
| [`WIDTH`](../library/04-text-output.md#width) | &FE | `WI.` | statement, function |

`COLOUR` and `COLOR` share a token, and `LIST` shows it as `COLOUR`.

## Other tokens

These tokens are not keywords of the table:

| Token | Meaning |
|---|---|
| &8D and three bytes | A line number after `GOTO`, `GOSUB`, `RESTORE`, `THEN`, `ELSE` and the others that take one, stored so that `RENUMBER` can find it |
| &CC | `ELSE` at the start of a line, which belongs to a block `IF` |
| &CF to &D3 | `PTR`, `PAGE`, `TIME`, `LOMEM` and `HIMEM` at the start of a statement |
| &C8 &9A | An old form of `INSTALL`, found only in old programs. It raises `INSTALL cannot be used in a program`. |

## Words made of a keyword and more

These words are not entries of the table. BASIC stores a keyword followed by other characters or another keyword, and the statement that reads them recognises the combination.

| Word | Stored as | Described in |
|---|---|---|
| `TOP` | `TO` then `P` | [TOP](../language/10-memory-and-indirection.md#top) |
| `TIME$` | `TIME` then `$` | [TIME$](../library/12-system.md#time-1) |
| `REPORT$` | `REPORT` then `$` | [REPORT](../language/09-errors.md#report) |
| `SUMLEN` | `SUM` then `LEN` | [SUMLEN](../language/04-arrays.md#sumlen) |
| `LISTO` | `LIST` then `O` | [LISTO](../library/01-program-commands.md#listo) |
| `TEXTSAVEO` | `TEXTSAVE` then `O` | [TEXTSAVE](../library/01-program-commands.md#textsave) |
| `BGET#`, `BPUT#`, `CLOSE#`, `EOF#`, `EXT#`, `INPUT#`, `PRINT#`, `PTR#`, `GET$#` | The keyword then `#` | [Files](../library/07-files.md) |
| `INPUT LINE`, `LINE INPUT` | Two keywords | [INPUT LINE](../library/05-keyboard-input.md#input-line) |
| `ON ERROR`, `ON ERROR LOCAL`, `ON ERROR OFF` | Two or three keywords | [ON ERROR](../language/09-errors.md#on-error) |
| `LOCAL ERROR`, `RESTORE ERROR`, `ERROR EXT` | Two keywords, or a keyword and a word | [Errors](../language/09-errors.md#local-error) |
| `LOCAL DATA`, `RESTORE DATA` | Two keywords | [LOCAL DATA](../library/06-data.md#local-data) |
| `DIM ... LOCAL` | Two keywords | [DIM LOCAL](../language/10-memory-and-indirection.md#dim-local) |
| `TRACE ON`, `TRACE OFF`, `TRACE STEP`, `TRACE PROC`, `TRACE ENDPROC`, `TRACE TO`, `TRACE CLOSE` | Two keywords | [TRACE](../language/09-errors.md#trace) |
| `CIRCLE FILL`, `ELLIPSE FILL`, `RECTANGLE FILL` | Two keywords | [Drawing](../library/09-drawing.md) |
| `MOUSE ON`, `MOUSE OFF`, `MOUSE TO`, `MOUSE STEP`, `MOUSE RECTANGLE`, `MOUSE COLOUR`, `POINT TO` | Two keywords | [The mouse](../library/10-the-mouse.md) |
| `SOUND ON`, `SOUND OFF` | Two keywords | [SOUND](../library/11-sound.md#sound) |
| `BY` | The letters `B` and `Y`, which are not tokenised | [DRAW](../library/09-drawing.md#draw) |

## See also

- [Program text](../language/01-program-text.md), for how BASIC reads keywords and names.
- [Error messages](01-error-messages.md), for the errors these keywords raise.
