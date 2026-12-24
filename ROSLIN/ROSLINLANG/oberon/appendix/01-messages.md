# Messages

## Mistakes

The compiler continues after a mistake of meaning, and lists all that it finds. A mistake of syntax, such as a missing `;`, stops it at that point. Correct that mistake, and the compiler may find others after it. `Book^` in a message is the record that a `Book` points to, if `Book` is a pointer. These are some of the commonest:

```oberon
MODULE Mistakes;
  IMPORT Out;
  VAR i: INTEGER; b: BYTE; s: ARRAY 4 OF CHAR;
BEGIN
  i := 2.5;
  b := i;
  k := 1;
  Out.Int(i);
  Out.Sting("x");
  IF i THEN END;
  s[4] := "x"
END Mistakes.
```

```errors
line 5: this is REAL, and INTEGER is wanted: ENTIER( ) makes it one
line 6: this is INTEGER, and BYTE is wanted: SHORT( ) makes it smaller
line 7: k is not declared
line 8: this has 1 argument, and 2 are wanted
line 9: Out has no Sting
line 10: a BOOLEAN is wanted here, and this is INTEGER
line 11: 4 is not an index of an array of 4
```

## Traps

A trap ends a program. The editors show it at its line, and a built program reports the module, the procedure and the line. The following are always checked, even with `-O`:

| | |
|---|---|
| an index is outside its array | |
| a pointer is NIL | |
| a guard, such as `s(Square)`, is for a type that it is not | |
| a number does not fit, or a division is by 0 | |
| an element of a set is not from 0 to 63 | |
| a string does not fit, or has no `0X` | |
| a `CASE` or `WITH` has nothing for the value, and no `ELSE` | |
| a procedure with a result ends without `RETURN` | |
| a procedure has called itself too often | |
| `ASSERT(x)` and x is FALSE; `HALT(n)` | with your number |
