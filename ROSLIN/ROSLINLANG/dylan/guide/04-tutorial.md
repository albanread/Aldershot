# A tutorial

This tutorial builds a small program step by step, for a library that lends books. Type each step into `!Dylan`'s editor and press F5. It takes about half an hour, and uses most of the features that are particular to Dylan.

## A class

A book has a title, and it is either in the library or with someone.

```dylan
Module: lending

define class <book> (<object>)
  constant slot title :: <string>, required-init-keyword: title:;
  slot borrower = #f;
end class <book>;

define function main () => ()
  let b = make(<book>, title: "The Dylan Reference Manual");
  format-out("%s is with %=\n", b.title, b.borrower);
  b.borrower := "Ada";
  format-out("%s is with %=\n", b.title, b.borrower);
end function main;
```

```text
The Dylan Reference Manual is with #f
The Dylan Reference Manual is with "Ada"
```

The first line names the module that the file belongs to, and the blank line after it is required. `define class` creates a class with two slots. A title must be given to `make`, and cannot be changed afterwards. The borrower is `#f`, which is false, until there is one.

Leave out `title:` in the call of `make`, or write `titel:`, and run it again to see what happens.

## Functions

Lending is more than setting a slot, because a book that is out cannot be lent again.

```dylan
Module: lending

define class <book> (<object>)
  constant slot title :: <string>, required-init-keyword: title:;
  slot borrower = #f;
end class <book>;

define function lend (b :: <book>, name :: <string>) => ()
  if (b.borrower)
    error("%s is with %s", b.title, b.borrower);
  end if;
  b.borrower := name;
end function lend;

define function main () => ()
  let b = make(<book>, title: "Emma");
  lend(b, "Ada");
  block ()
    lend(b, "Alan");
  exception (e :: <error>)
    format-out("Sorry: %s\n", e);
  end block;
end function main;
```

```text
Sorry: Emma is with Ada
```

`error` leaves the function immediately. The `block` in `main` catches the error, and runs the code after `exception` instead of the rest of its body. Without it the program would end there with the message.

## Methods

A library also has films, which are lent for a shorter time, and maps, which are not lent at all. The three have something in common, so there is a class above them.

```dylan
Module: lending

define abstract class <item> (<object>)
  constant slot title :: <string>, required-init-keyword: title:;
  slot borrower = #f;
end class <item>;

define class <book> (<item>) end class;
define class <film> (<item>) end class;
define class <map> (<item>) end class;

// For how many days an item is lent
define generic days (i :: <item>) => (n :: <integer>);

define method days (b :: <book>) => (n :: <integer>) 21 end;
define method days (f :: <film>) => (n :: <integer>) 3 end;

define method lend (i :: <item>, name :: <string>) => ()
  if (i.borrower) error("%s is with %s", i.title, i.borrower) end;
  i.borrower := name;
  format-out("%s has %s for %d days\n", name, i.title, days(i));
end method lend;

define method lend (m :: <map>, name :: <string>) => ()
  error("%s is for reading here", m.title);
end method lend;

define function try-to-lend (i :: <item>, name :: <string>) => ()
  block ()
    lend(i, name);
  exception (e :: <error>)
    format-out("Sorry: %s\n", e);
  end block;
end function try-to-lend;

define function main () => ()
  for (i in list(make(<book>, title: "Emma"),
                 make(<film>, title: "Metropolis"),
                 make(<map>, title: "The Fens")))
    try-to-lend(i, "Ada");
  end for;
end function main;
```

```text
Ada has Emma for 21 days
Ada has Metropolis for 3 days
Sorry: The Fens is for reading here
```

`days` and `lend` are generic functions. The method that is called depends on the class of the item. The method of `lend` for `<map>` is more specific to a map than the one for `<item>`, so it is chosen. Nothing in the first method had to know about maps.

A method may depend on more than one argument. Suppose that members of staff may take maps home. Make `<reader>` and `<staff>` classes, let `lend` take one of those instead of a name, and write `define method lend (m :: <map>, who :: <staff>)`.

## Collections

The library needs a catalogue, to find an item by its title and to list what is out.

```dylan
Module: lending

define class <book> (<object>)
  constant slot title :: <string>, required-init-keyword: title:;
  slot borrower = #f, init-keyword: borrower:;
end class <book>;

define constant $catalogue = make(<string-table>);

define function add-book (title :: <string>, #key borrower) => ()
  $catalogue[title] := make(<book>, title: title, borrower: borrower);
end function;

define function find-book (title :: <string>) => (b :: <book>)
  element($catalogue, title, default: #f) | error("there is no %s", title)
end function;

define function titles-out () => (titles :: <sequence>)
  let out = choose(method (title) find-book(title).borrower end, key-sequence($catalogue));
  sort(out, test: \<)
end function;

define function main () => ()
  add-book("Emma");
  add-book("Dune", borrower: "Alan");
  add-book("Ulysses", borrower: "Ada");
  format-out("%s\n", find-book("Dune").borrower);
  format-out("Out: %s\n", join(titles-out(), ", "));
end function main;
```

```text
Alan
Out: Dune, Ulysses
```

A table finds its elements by a key. `choose` takes a function and a sequence, and returns the elements for which the function is true. The function is written where it is used, with `method`. `sort` takes the function to compare with, and `\<` is the function that `<` calls.

## What next

- Combine the parts in one program, with a loop that reads commands from the keyboard: see [Streams and files](../library/07-streams-and-files.md#the-screen-and-the-keyboard).
- Keep the catalogue in a file, with `with-open-file`.
- Give it a window: see [Windows](../riscos/02-windows.md).
- Open it in `!DylanIDE`, and change `days` while it runs: see [The listener](07-dylanide-listener.md).
