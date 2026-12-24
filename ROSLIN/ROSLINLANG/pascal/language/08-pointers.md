# Pointers

A pointer holds the location of a value. With pointers, a program can create as many records as it turns out to need, and link them.

```
type
  LINK = ^TYPE;
```

`New(P)` creates a value and makes P point to it, `P^` is the value, and `Dispose(P)` frees its memory. `nil` is a pointer to nothing.

The type after `^` may be declared later in the same `type` part. This allows a record to point to others of the same type.

```pascal
program Links;
type
  Link = ^Item;
  Item = record
    Name: string[10];
    Next: Link
  end;
var
  first, p: Link;

procedure Add(s: string);
var p: Link;
begin
  New(p);
  p^.Name := s;
  p^.Next := first;
  first := p
end;

begin
  first := nil;
  Add('three');
  Add('two');
  Add('one');
  p := first;
  while p <> nil do begin
    Write(p^.Name, ' ');
    p := p^.Next
  end;
  Writeln;
  while first <> nil do begin
    p := first^.Next;
    Dispose(first);
    first := p
  end
end.
```

```text
one two three 
```

When the list is freed, the next pointer is read before the record is disposed of.

Pointers can be assigned to others of the same type, and compared with `=` and `<>`. `Pointer` is a type that fits all of them, but has no `^`.

## nil

Reading or changing `P^` when P is `nil` ends the program with run-time error 52, at its line.

```pascal
program Nothing;
var
  p: ^Integer;
begin
  p := nil;
  Writeln('before');
  Writeln(p^)
end.
```

```text
before
Runtime error 52 (invalid memory access) at Nothing:7
```

Test for `nil` first, in a separate `if`:

```pascal
program Careful;
type
  Number = ^Integer;
var
  p: Number;
begin
  p := nil;
  if p <> nil then
    if p^ > 5 then Writeln('more than five');
  Writeln('safe')
end.
```

```text
safe
```

One `if` with `and` is not enough, because [both sides are always worked out](05-expressions.md#truth-values).

A pointer that was never assigned a value, and one whose memory has been freed with `Dispose`, are not `nil` but invalid. The program may then continue with a wrong value, or end with error 52, which in this case may have no line. Set a pointer to `nil` after `Dispose` if you continue to use it.

## Memory

A new value is all zeros, so numbers are 0 and strings are empty. [Memory and the program](../library/05-memory-and-the-program.md) describes `GetMem`, which allocates a number of bytes, and how much memory there is.

## Addresses

`@X` is a pointer to the variable X, or to a procedure. It fits any pointer type, and it is not checked that the type is the right one.

```pascal
program Address;
var
  n: Integer;
  p: ^Integer;
begin
  n := 5;
  p := @n;
  p^ := p^ + 1;
  Writeln(n)
end.
```

```text
6
```

An address has 64 bits. It does not fit in a `LongInt`, and the compiler refuses to convert it to one.
