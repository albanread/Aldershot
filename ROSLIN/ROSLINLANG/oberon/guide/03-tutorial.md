# A tutorial

We shall write a program that keeps a list of words in order, and then move the list into its own module.

## Printing

A program is a module. Its statements are between `BEGIN` and `END`, and its name is at both ends.

```oberon
MODULE Hello;
  IMPORT Out;
BEGIN
  Out.String("Hello"); Out.Ln
END Hello.
```

```text
Hello
```

`Out` is a library module. `;` separates statements, so there is none after the last one.

## A list

Each word is held in a record, with a pointer to the next one. `NEW` creates a record, and the program does not have to free it.

```oberon
MODULE Words1;
  IMPORT Out;

  TYPE
    Word = POINTER TO RECORD
      text: ARRAY 32 OF CHAR;
      next: Word
    END;

  VAR first, w: Word;

  PROCEDURE Add (text: ARRAY OF CHAR);
    VAR w: Word;
  BEGIN
    NEW(w); w.text := text$; w.next := first; first := w
  END Add;

BEGIN
  Add("pear"); Add("apple"); Add("plum");
  w := first;
  WHILE w # NIL DO Out.String(w.text); Out.Ln; w := w.next END
END Words1.
```

```text
plum
apple
pear
```

`text$` is the string held in the array `text`. The last word added comes first, because each was inserted at the front.

## In order

To keep the words in order, each is inserted before the first word that is greater. `Insert` receives the pointer to be changed as a `VAR` parameter, and calls itself for the rest of the list.

```oberon
MODULE Words2;
  IMPORT Out;

  TYPE
    Word = POINTER TO RECORD
      text: ARRAY 32 OF CHAR;
      count: INTEGER;
      next: Word
    END;

  VAR first, w: Word;

  PROCEDURE Insert (VAR at: Word; IN text: ARRAY OF CHAR);
    VAR w: Word;
  BEGIN
    IF (at = NIL) OR (text < at.text) THEN
      NEW(w); w.text := text$; w.count := 1; w.next := at; at := w
    ELSIF text = at.text THEN
      INC(at.count)
    ELSE
      Insert(at.next, text)
    END
  END Insert;

BEGIN
  Insert(first, "pear"); Insert(first, "apple");
  Insert(first, "plum"); Insert(first, "apple");
  w := first;
  WHILE w # NIL DO
    Out.Int(w.count, 2); Out.Char(" "); Out.String(w.text); Out.Ln;
    w := w.next
  END
END Words2.
```

```text
 2 apple
 1 pear
 1 plum
```

## A module of its own

The list is worth keeping separate, so that other programs can use it and none of them can spoil its order. A name marked `*` can be used from outside, and a name marked `-` can be read but not changed.

```oberon
MODULE WordList;
  (* Words in order, and how often each was added *)

  TYPE
    Word* = POINTER TO RECORD
      text-: ARRAY 32 OF CHAR;
      count-: INTEGER;
      next-: Word
    END;
    List* = RECORD
      first-: Word
    END;

  PROCEDURE Insert (VAR at: Word; IN text: ARRAY OF CHAR);
    VAR w: Word;
  BEGIN
    IF (at = NIL) OR (text < at.text) THEN
      NEW(w); w.text := text$; w.count := 1; w.next := at; at := w
    ELSIF text = at.text THEN
      INC(at.count)
    ELSE
      Insert(at.next, text)
    END
  END Insert;

  (* Adds a word *)
  PROCEDURE (VAR l: List) Add* (IN text: ARRAY OF CHAR), NEW;
  BEGIN
    Insert(l.first, text)
  END Add;

END WordList.
```

`Add` is bound to the type `List`, so it is called as `list.Add("pear")`. The program is now short:

```oberon
MODULE Words3;
  IMPORT Out, WordList;

  VAR list: WordList.List; w: WordList.Word;

BEGIN
  list.Add("pear"); list.Add("apple"); list.Add("plum"); list.Add("apple");
  w := list.first;
  WHILE w # NIL DO
    Out.Int(w.count, 2); Out.Char(" "); Out.String(w.text); Out.Ln;
    w := w.next
  END
END Words3.
```

```text
 2 apple
 1 pear
 1 plum
```

Save the two modules as `WordList` and `Words3` in the same directory, and press F5 in the second. To build a program that runs without `!Oberon`, press F6.
