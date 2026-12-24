# Syntax summary

Anything in `[ ]` may be omitted, `...` means that it may be repeated, and `|` separates alternatives, of which one is used. Capitals mark what you supply.

## Programs and units

```
program NAME;                      unit NAME;
[uses UNIT, ...;]                  interface
[DECLARATIONS]                     [uses UNIT, ...;]
begin                              [DECLARATIONS, first lines of procedures]
  STATEMENTS                       implementation
end.                               [uses UNIT, ...;]
                                   [DECLARATIONS]
                                   [begin STATEMENTS]
                                   end.
```

## Declarations

```
label NAME, ...;
const NAME = VALUE; ...
const NAME: TYPE = VALUE; ...
type  NAME = TYPE; ...
var   NAME, ...: TYPE [absolute VARIABLE]; ...

procedure NAME [(PARAMETERS)]; [forward; | assembler;]
function NAME [(PARAMETERS)]: TYPENAME; [forward; | assembler;]
  [DECLARATIONS] begin STATEMENTS end;

PARAMETERS:  [var] NAME, ...: TYPENAME; ...
             var NAME
```

## Types

```
TYPENAME                           UNIT.TYPENAME
FIRST..LAST                        (NAME, ...)
string                             string[LENGTH]
array[TYPE, ...] of TYPE           set of TYPE
record FIELD, ...: TYPE; ... [case [TAG:] TYPENAME of VALUE, ...: (FIELDS); ...] end
^TYPENAME
file of TYPE                       file                    Text
```

## Values of typed constants

```
VALUE                              (VALUE, ...)            (FIELD: VALUE; ...)
```

## Statements

```
VARIABLE := VALUE
PROCEDURE [(VALUE, ...)]
begin STATEMENTS end
if TEST then STATEMENT [else STATEMENT]
case VALUE of VALUES: STATEMENT; ... [else STATEMENTS] end
for VARIABLE := FIRST to|downto LAST do STATEMENT
while TEST do STATEMENT
repeat STATEMENTS until TEST
with RECORD, ... do STATEMENT
goto LABEL                         LABEL: STATEMENT
Exit
asm INSTRUCTIONS end
```

## Values

```
123  $7F  1.5  1E10                'text'  #13  ^G
VARIABLE  V[INDEX, ...]  V.FIELD  V^
FUNCTION [(VALUE, ...)]            TYPENAME(VALUE)
[VALUE, FIRST..LAST, ...]          @VARIABLE               nil
```

The operators, starting with those that are applied first:

```
@  not
*  /  div  mod  and  shl  shr
+  -  or  xor
=  <>  <  <=  >  >=  in
```

## Directives

```
{$R+}  {$I-}  {$S+}                {$I FILE}
{$DEFINE NAME}  {$UNDEF NAME}
{$IFDEF NAME} ... [{$ELSE} ...] {$ENDIF}
{$IFNDEF NAME} ... [{$ELSE} ...] {$ENDIF}
```
