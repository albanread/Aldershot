# Macros

A macro adds a form to the language. It describes how a piece of program written in one form is to be rewritten in another, and the compiler rewrites it before compiling the result. Use a function where one is sufficient. A macro is for what a function cannot do: leaving an argument unevaluated, evaluating a body several times, or creating definitions.

## define macro

```
define macro NAME
  { PATTERN } => { REPLACEMENT }
  { PATTERN } => { REPLACEMENT }
end macro NAME;
```

The patterns are tried in order, and the first that matches is used.

A pattern consists of words that must appear exactly as written, and parts that stand for whatever appears in their place:

| Part | Stands for |
|---|---|
| `?x:expression` | an expression |
| `?x:name` | a name |
| `?x:body` | statements, up to the word that comes next in the pattern |
| `?x:variable` | a name, perhaps with a type |
| `?x:token` | any single word or sign |
| `?x:*` | anything |
| `...` | the part before it again, any number of times |

In the replacement, `?x` is whatever the part stood for.

## The three kinds

### Statements

The name begins the form, and `end` ends it.

```dylan
define macro repeat-until
  { repeat-until (?test:expression) ?:body end }
    => { begin ?body; until (?test) ?body end end }
end macro;

define function doubled ()
  let n = 1;
  repeat-until (n > 100) n := n * 2 end;
  n
end function;

doubled()                           // => 128
```

`?:body` is short for `?body:body`.

### Functions

The pattern looks like a call. Unlike a function, the macro can assign to its arguments, and does not have to evaluate them.

```dylan
define macro swap!
  { swap!(?a:expression, ?b:expression) }
    => { begin let saved = ?a; ?a := ?b; ?b := saved end }
end macro;

define function turned ()
  let v = vector(1, 2);
  swap!(v[0], v[1]);
  v
end function;

turned()                            // => #[2, 1]
```

`saved` in this macro is not confused with a variable `saved` in the program that uses it. The names that a macro creates for itself are private to it.

### Definitions

The macro's name ends with `-definer`, and the form begins with `define`. It may create several definitions.

```dylan
define macro unit-definer
  { define unit ?:name = ?metres:expression }
    => { define constant "$" ## ?name = ?metres;
         define function "as-" ## ?name (m) m / ?metres end }
end macro;

define unit mile = 1609.344;
define unit fathom = 1.8288;
$mile                               // => 1609.344
as-fathom(3.6576)                   // => 2.0
```

`##` joins the parts of a name. `?"name"` is the name as a string, and `?#"name"` is the name as a symbol.

## Repeated parts

`...` after a separator repeats the part in braces before it.

```dylan
define macro in-brackets
  { in-brackets({ ?item:expression }, ...) }
    => { begin { format-out("[%s]", ?item) }; ... end }
end macro;

in-brackets(1 + 2, "tea", 'c');     // prints [3][tea][c]
```

## Limits

Macros can be used in the file that defines them and in the files after it. A macro may use another macro, and may use itself with fewer parts. Auxiliary rules, which Dylan writes as `NAME:` sections of a macro, are the least tested feature described here.
