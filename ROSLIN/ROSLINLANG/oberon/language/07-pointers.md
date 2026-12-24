# Pointers and memory

`POINTER TO T` points to a record or an array that `NEW` has created. `p.x` is a field of the object that p points to, and `p^` is the whole object. A pointer that points to nothing is `NIL`, and every pointer starts with that value.

```oberon
MODULE Tree;
  IMPORT Out;
  TYPE Node = POINTER TO RECORD key: INTEGER; left, right: Node END;
  VAR root: Node; i: INTEGER;

  PROCEDURE Add (VAR n: Node; key: INTEGER);
  BEGIN
    IF n = NIL THEN NEW(n); n.key := key
    ELSIF key < n.key THEN Add(n.left, key)
    ELSE Add(n.right, key)
    END
  END Add;

  PROCEDURE Show (n: Node);
  BEGIN
    IF n # NIL THEN Show(n.left); Out.Int(n.key, 3); Show(n.right) END
  END Show;

BEGIN
  FOR i := 1 TO 8 DO Add(root, i * 5 MOD 11) END;
  Show(root); Out.Ln
END Tree.
```

```text
  2  3  4  5  7  8  9 10
```

## What is no longer used

There is no way to free an object. When memory is needed, objects that no variable leads to are found and their memory is reused. A pointer therefore never points to an object that has been freed.

If a type has the procedure `PROCEDURE (p: T) FINALIZE-`, it is called once, some time after nothing leads to the object. Its purpose is to release what the collector does not know about, such as memory allocated by C. Do not rely on it for anything important, because it is not called for objects that remain when the program ends.

## An array with a length chosen later

```oberon
MODULE Later;
  IMPORT Out;
  VAR a: POINTER TO ARRAY OF INTEGER; i, n: INTEGER;
BEGIN
  n := 5; NEW(a, n);
  FOR i := 0 TO LEN(a) - 1 DO a[i] := i * i END;
  Out.Int(a[4], 0); Out.Ln
END Later.
```

```text
16
```

Using a pointer that is `NIL` causes a trap:

```oberon
MODULE Nothing;
  VAR p: POINTER TO RECORD x: INTEGER END;
BEGIN
  p.x := 1
END Nothing.
```

```trap
line 4: a NIL pointer was used, in Nothing
```
