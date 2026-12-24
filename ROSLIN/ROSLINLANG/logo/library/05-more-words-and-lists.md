# More on words and lists

The first of these are described in [Words and lists](../language/01-words-and-lists.md). Most procedures that work on a list also work on a word, character by character.

```logo
? print memberp "green [red green blue]
true
? show member "green [red green blue]
[green blue]
? print emptyp []
true
? show reverse [1 2 3]
[3 2 1]
? show remove "b [a b c b]
[a c]
? show remdup [a b a c b]
[a c b]
? print uppercase "logo
LOGO
? print substringp "log "analogy
true
? print beforep "ant "bee
true
? show combine "a [b c]
[a b c]
? show firsts [[a 1] [b 2]]
[a b]
```

`member` returns the part of the list from that member onwards. `beforep` compares by the characters' codes.

| What is it? | |
|---|---|
| `wordp`, `listp`, `arrayp` | which of the three |
| `numberp` | whether it can be worked with |
| `equalp a b`, `a = b` | the same value |
| `.eq a b` | the same object in memory |

Each of these names that ends in `p` can end in `?` instead, as in `empty?`.

## Characters

```logo
? print ascii "A
65
? print char 66
B
? show map "ascii [L o g o]
[76 111 103 111]
? foreach "abc [print word ? ?]
aa
bb
cc
```

A character is any Unicode character, and `ascii` returns its Unicode number.

## Choosing at random

`pick` chooses one thing from a list. `gensym` makes a word that has not been used before.
