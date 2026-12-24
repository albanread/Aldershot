# Words and lists

Everything in Logo is a word, a list or an array.

A **word** is some characters with no space between them. `"` before it shows that the word itself is meant, and not the procedure of that name. There is no `"` after it.

A **list** is written in square brackets, and contains words and other lists, in order. Nothing in it is evaluated until something runs it.

A **number** is also a word. `"12` and `12` are the same thing.

```logo
? print "hello
hello
? print [a list of words]
a list of words
? show [a list of words]
[a list of words]
? show sum "12 30
42
? show count "hello
5
? show count [one [two three] four]
3
```

`print` omits a list's outer brackets, and `show` includes them.

## Taking apart, and putting together

```logo
? show first "logo
l
? show butfirst "logo
ogo
? show last [red green blue]
blue
? show butlast [red green blue]
[red green]
? show item 2 [red green blue]
green
? show word "some "thing
something
? show sentence "red [green blue]
[red green blue]
? show fput "red [green blue]
[red green blue]
? show list "red [green blue]
[red [green blue]]
```

`sentence` joins its inputs into one flat list. `fput` adds one item at the front, and `lput` adds one at the end. `list` makes a list of its two inputs. `butfirst` is also `bf`, `butlast` is `bl` and `sentence` is `se`.

## Characters that mean something

A word can contain a space, a bracket, `;` or an operator if the character is between `|` and `|`, or has `\` before it.

```logo
? print "|two words|
two words
? show count "|two words|
9
? print "a\ b
a b
```

Upper and lower case letters are treated as the same when words are compared, and in names.

```logo
? show equalp "Logo "LOGO
true
```

`;` begins a comment, which continues to the end of the line. `~` at the end of a line means that the next line continues it.
