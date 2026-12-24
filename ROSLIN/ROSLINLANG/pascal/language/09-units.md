# Units

A unit is a file of declarations that programs use. The library's [Crt](../library/06-crt.md), [Dos](../library/07-dos.md) and [Graph](../riscos/02-graphics.md) are units, and you can write your own.

```
unit NAME;
interface
uses UNITS;
DECLARATIONS
implementation
uses UNITS;
DECLARATIONS
begin
  STATEMENTS
end.
```

Anything in the interface can be used by others. A procedure has only its first line there, and its body is in the implementation. Anything declared in the implementation is private to the unit.

The statements are executed once, before the program begins. If there are none, omit the `begin`.

```pascal
unit Temperature;
interface
const
  Freezing = 32;
function ToCelsius(f: Real): Real;
function Asked: Integer;

implementation
var
  count: Integer;

function ToCelsius(f: Real): Real;
begin
  count := count + 1;
  ToCelsius := (f - Freezing) * 5 / 9
end;

function Asked: Integer;
begin
  Asked := count
end;

begin
  count := 0
end.
```

A program that uses it:

```pascal
program Weather;
uses Temperature;
begin
  Writeln(ToCelsius(212):0:1);
  Writeln(ToCelsius(50):0:1);
  Writeln('Asked ', Asked, ' times')
end.
```

```text
100.0
10.0
Asked 2 times
```

## Where the file is

The unit's file has the unit's name. In the editor, use Save as and the type Pascal, as for a program. Case does not matter, and a name ending in `.pas` is also found.

The compiler looks for it

1. beside the program,
2. in the directories that `PASCAL_UNITS` names,
3. in `!Pascal`'s `Units`,
4. in itself, for `Crt`, `Dos` and `Graph`.

A unit of your own called `crt` is therefore used in preference to the library's.

A unit is compiled from its source each time, with the program. There is no compiled form to keep or to distribute. A unit cannot be run. F5 and F9 in a unit report that a program is expected, so check it from a program that uses it.

## Names

If two units declare the same name, the one from the unit that comes last in `uses` is used. The program's own names take precedence over all of them. `UNIT.NAME` selects a particular one.

```pascal
program Which;
uses Temperature;
const
  Freezing = 0;
begin
  Writeln(Freezing, ' ', Temperature.Freezing)
end.
```

```text
0 32
```

The library's other names are in a unit called `System`, which needs no `uses`. If a program has declared `MaxInt` again, `System.MaxInt` is still the library's. This works for constants, types, variables and functions. A procedure, such as `Writeln`, cannot be reached in this way.

Two units cannot use each other in their interfaces, nor in any other way round.

```pascal wrong
program Missing;
uses Temprature;
begin
end.
```

```text
2:6: error: Unit not found: TEMPRATURE
```
