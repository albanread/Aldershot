# Syntax summary

Words in capitals stand for something that the program supplies. Anything in square brackets may be omitted, and `...` means more of the same.

## Definitions

```
define constant $NAME [:: TYPE] = EXPRESSION;
define variable *NAME* [:: TYPE] = EXPRESSION;

define function NAME (PARAMETERS) [=> (VALUES)] BODY end [function] [NAME];
define generic NAME (PARAMETERS) [=> (VALUES)];
define method NAME (PARAMETERS) [=> (VALUES)] BODY end [method] [NAME];

define [abstract] [sealed | open] class <NAME> (SUPERCLASS, ...)
  [constant | class | each-subclass | virtual] slot NAME [:: TYPE] [= EXPRESSION] [, OPTION: X] ...;
  inherited slot NAME [= EXPRESSION];
  [required] keyword NAME: [, init-value: EXPRESSION];
end [class] [<NAME>];

define macro NAME { PATTERN } => { REPLACEMENT } ... end [macro] [NAME];
define sealed domain NAME (TYPE, ...);
define c-function NAME (PARAMETERS) => (RESULT) c-name: "NAME"; library: "NAME"; end;

define library NAME use LIBRARY; ... export MODULE, ...; end [library] [NAME];
define module NAME use MODULE; ... export NAME, ...; end [module] [NAME];
```

## Parameters

```
NAME [:: TYPE], ...  [#rest NAME]  [#key [KEYWORD:] NAME [:: TYPE] [= DEFAULT], ...]  [#all-keys]
NAME == OBJECT
```

The second is for methods.

## In a body

```
let NAME [:: TYPE] = EXPRESSION;
let (NAME, ... [, #rest NAME]) = EXPRESSION;
let handler (CLASS) = FUNCTION;
local method NAME (PARAMETERS) BODY end, ...;
PLACE := EXPRESSION;
```

## Statements

```
begin BODY end
if (TEST) BODY [elseif (TEST) BODY] ... [else BODY] end [if]
unless (TEST) BODY end [unless]
case TEST => BODY; ... [otherwise => BODY;] end [case]
select (EXPRESSION [by FUNCTION]) MATCH, ... => BODY; ... [otherwise => BODY;] end [select]
while (TEST) BODY end [while]
until (TEST) BODY end [until]
for (CLAUSE, ... [, until: TEST | while: TEST]) BODY [finally BODY] end [for]
iterate NAME (NAME = EXPRESSION, ...) BODY end [iterate]
block ([NAME]) BODY [cleanup BODY] [exception (NAME :: CLASS) BODY] ... end [block]
method (PARAMETERS) [=> (VALUES)] BODY end [method]
```

## Clauses of for

```
NAME from A [to B | below B | above B] [by STEP]
NAME in COLLECTION
NAME keyed-by NAME in COLLECTION
NAME = FIRST [then NEXT]
```

## Expressions

```
f(ARGUMENT, ..., KEYWORD: ARGUMENT, ...)    x.f    c[KEY]    (EXPRESSION)
- ~    ^    * /    + -    = ~= == ~== < > <= >=    & |    :=
```

## Literals

```
42  -7  #xFF  #b101  #o17          integers
1.5  2.5e3                         floats
'a'  '\n'  '\<41>'                 characters
"text"                             strings
#"name"  name:                     symbols
#t  #f                             true and false
#(1, 2)  #(1 . 2)  #[1, 2]         lists, pairs and vectors
\+  \=                             the functions of operators
```

## Words

`define`, `end`, `handler`, `let`, `local`, `macro`, `otherwise`, `begin`, `block`, `case`, `class`, `cleanup`, `constant`, `else`, `elseif`, `exception`, `finally`, `for`, `function`, `generic`, `if`, `library`, `method`, `module`, `select`, `unless`, `until`, `variable`, `while`.

## A program with one of each

```dylan
Module: summary

define constant $limit = 3;
define variable *seen* :: <integer> = 0;

define generic show (x) => ();
define method show (x) => () format-out("%= ", x); end;
define method show (x == 1) => () format-out("one "); end;

define function main () => ()
  local method note (x) *seen* := *seen* + 1; show(x) end;
  for (i from 1 to $limit) note(i) end;
  for (x keyed-by k in #["a", "b"]) note(k) end;
  let (q, r) = floor/(7, 2);
  case q > 5 => note("big"); r = 1 => note("odd"); otherwise => note("even"); end case;
  until (*seen* > 7) note(#f) end;
  format-out("%d\n", *seen*);
end function main;
```

```text
one 2 3 0 one "odd" #f #f 8
```
