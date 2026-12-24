# List and hashmap routines

This chapter describes every routine that works on a list or a hashmap. The [lists and hashmaps chapter](../language/10-lists-and-hashmaps.md) explains the types themselves.

A routine is called as a method, after a dot: `names.APPEND("Ada")`. Many can also be called as a function with the collection as the first argument: `LENGTH(names)`, `HASKEY(ages, "bob")`. The routine names are keywords, but after a dot any keyword is read as a member name, so the method forms always work.

A routine that returns no value, such as `APPEND`, is written as a statement: `names.APPEND("Ada")`.

## List routines

In this section `list` is a list variable, and positions count from 1.

### APPEND

```
list.APPEND(value)
list.ADD(value)
list.PUSH(value)
```

`APPEND` adds a value at the end of the list. `ADD` and `PUSH` are other names. Appending a list to a `LIST OF ANY` adds it as one element.

```fasterbasic
DIM q AS LIST OF INTEGER = LIST()
q.APPEND(5)
q.APPEND(6)
PRINT q.LENGTH()            ' 2
```

See also: [PREPEND](#prepend), [EXTEND](#extend).

### PREPEND

```
list.PREPEND(value)
```

`PREPEND` adds a value at the start of the list.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
n.PREPEND(5)
PRINT n.JOIN(",")                   ' 5,10,20,30
```

See also: [APPEND](#append), [INSERT](#insert).

### INSERT

```
list.INSERT(position, value)
```

`INSERT` inserts a value at the given position and moves the later elements along.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
n.INSERT(2, 15)
PRINT n.JOIN(",")                   ' 10,15,20,30
```

See also: [APPEND](#append), [REMOVE](#remove).

### GET

```
list.GET(position)
```

`GET` returns the element at a position. A position that does not exist gives 0, or the empty string in a list of strings.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.GET(2)                      ' 20
```

See also: [HEAD](#head), [INDEXOF](#indexof).

### HEAD

```
list.HEAD()
list.FIRST()
HEAD(list)
```

`HEAD` returns the first element without removing it. `FIRST` is another name.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.HEAD(), HEAD(n)             ' 10 10
```

See also: [TAIL](#tail), [SHIFT](#shift), [REST](#rest).

### TAIL

```
list.TAIL()
list.LAST()
TAIL(list)
```

`TAIL` returns the last element without removing it. `LAST` is another name.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.TAIL()                      ' 30
```

See also: [HEAD](#head), [POP](#pop).

### FIRST

```
list.FIRST()
FIRST(list)
```

`FIRST` returns the first element without removing it. It is another name for [HEAD](#head).

```fasterbasic
DIM names AS LIST OF STRING = LIST("Ada", "Brian", "Cleo")
PRINT names.FIRST()         ' Ada
```

See also: [LAST](#last), [HEAD](#head).

### LAST

```
list.LAST()
LAST(list)
```

`LAST` returns the last element without removing it. It is another name for [TAIL](#tail).

```fasterbasic
DIM names AS LIST OF STRING = LIST("Ada", "Brian", "Cleo")
PRINT names.LAST()          ' Cleo
```

See also: [FIRST](#first), [TAIL](#tail).

### SHIFT

```
list.SHIFT()
```

`SHIFT` removes the first element and returns it. With `APPEND`, it makes the list a queue.

```fasterbasic
DIM jobs AS LIST OF STRING = LIST("a", "b", "c")
WHILE jobs.LENGTH() > 0
    PRINT jobs.SHIFT()
WEND
```

See also: [POP](#pop), [HEAD](#head).

### POP

```
list.POP()
```

`POP` removes the last element and returns it. With `APPEND`, it makes the list a stack.

```fasterbasic
DIM stack AS LIST OF INTEGER = LIST()
stack.APPEND(1)
stack.APPEND(2)
PRINT stack.POP(), stack.LENGTH()   ' 2 1
```

See also: [APPEND](#append), [SHIFT](#shift).

### REMOVE

```
list.REMOVE(position)
map.REMOVE(key$)
```

On a list, `REMOVE` removes the element at a position. A position that does not exist is ignored. On a hashmap, `REMOVE` removes a key and its value.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
n.REMOVE(1)
PRINT n.JOIN(",")                   ' 20,30
```

See also: [DELETE](#delete), [CLEAR](#clear).

### CLEAR

```
list.CLEAR()
map.CLEAR()
```

`CLEAR` removes every element of a list, or every key of a hashmap.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
n.CLEAR()
PRINT n.EMPTY()                     ' 1
```

See also: [REMOVE](#remove), [EMPTY](#empty).

### LENGTH

```
list.LENGTH()
list.SIZE()
list.COUNT()
LENGTH(list)
```

`LENGTH` returns the number of elements of a list. `SIZE` and `COUNT` are other names. On a hashmap, it returns the number of keys.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.LENGTH(), LENGTH(n)         ' 3 3
```

See also: [SIZE](#size), [EMPTY](#empty), [LEN](03-string-functions.md#len).

### SIZE

```
SIZE(collection)
collection.SIZE()
```

`SIZE` returns the number of elements of a list, or the number of keys of a hashmap. It is another name for [LENGTH](#length).

```fasterbasic
DIM ages AS HASHMAP
ages("ada") = 36
ages("bob") = 41
PRINT ages.SIZE()                   ' 2
```

See also: [LENGTH](#length).

### EMPTY

```
list.EMPTY()
EMPTY(list)
```

`EMPTY` returns 1 if the list has no elements, and 0 otherwise.

```fasterbasic
DIM todo AS LIST OF STRING = LIST()
IF todo.EMPTY() THEN PRINT "Nothing to do"
```

See also: [LENGTH](#length), [CLEAR](#clear).

### CONTAINS

```
list.CONTAINS(value)
CONTAINS(list, value)
```

`CONTAINS` returns 1 if the list contains an element equal to the value, and 0 otherwise. Strings are compared exactly, so capitals matter.

```fasterbasic
DIM names AS LIST OF STRING = LIST("Ada", "Brian")
PRINT names.CONTAINS("Ada"), names.CONTAINS("ada")   ' 1 0
```

See also: [INDEXOF](#indexof), [HASKEY](#haskey).

### INDEXOF

```
list.INDEXOF(value)
```

`INDEXOF` returns the position of the first element equal to the value, or 0 if there is none.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.INDEXOF(30), n.INDEXOF(99)  ' 3 0
```

See also: [CONTAINS](#contains), [GET](#get).

### JOIN

```
list.JOIN(separator$)
```

`JOIN` converts each element to text and returns them as one string, with the separator between them.

```fasterbasic
DIM parts AS LIST OF STRING = LIST("usr", "local", "bin")
PRINT "/" + parts.JOIN("/")     ' /usr/local/bin
```

See also: [EXTRACT$](03-string-functions.md#extract), [KEYS](#keys).

### COPY

```
list.COPY()
```

`COPY` returns a new list that contains the same elements. Elements that are objects or lists are shared, not copied.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
DIM m AS LIST OF INTEGER
m = n.COPY()
m.APPEND(40)
PRINT n.LENGTH(), m.LENGTH()        ' 3 4
```

See also: [REVERSED](#reversed), [SORTED](#sorted).

### REVERSE

```
list.REVERSE()
```

`REVERSE` reverses the order of the elements in the list itself, and returns the list.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
n.REVERSE()
PRINT n.JOIN(",")                   ' 30,20,10
```

See also: [REVERSED](#reversed), [REVERSE$](03-string-functions.md#reverse).

### REVERSED

```
list.REVERSED()
```

`REVERSED` returns a new list with the elements in the opposite order. The original is unchanged.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.REVERSED().JOIN(",")        ' 30,20,10
PRINT n.JOIN(",")                   ' 10,20,30
```

See also: [REVERSE](#reverse), [COPY](#copy).

### REST

```
list.REST()
```

`REST` returns a new list that contains every element except the first.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
PRINT n.REST().JOIN(",")            ' 20,30
```

See also: [HEAD](#head), [SHIFT](#shift).

### EXTEND

```
list.EXTEND(other)
```

`EXTEND` adds every element of another list at the end of this one.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(10, 20, 30)
DIM more AS LIST OF INTEGER = LIST(40, 50)
n.EXTEND(more)
PRINT n.JOIN(",")                   ' 10,20,30,40,50
```

See also: [APPEND](#append), [COPY](#copy).

### SORT

```
list.SORT()
list.SORT(DESCENDING)
```

`SORT` sorts a list of integers, floating-point numbers or strings in place, in ascending order, or in descending order with `DESCENDING`.

```fasterbasic
DIM w AS LIST OF STRING = LIST("pear", "apple", "fig")
w.SORT()
PRINT w.JOIN(" ")                   ' apple fig pear
w.SORT(DESCENDING)
PRINT w.JOIN(" ")                   ' pear fig apple
```

See also: [SORTED](#sorted), [QSORT](05-array-functions.md#qsort).

### SORTED

```
list.SORTED()
list.SORTED(DESCENDING)
```

`SORTED` returns a new sorted list. The original is unchanged.

```fasterbasic
DIM n AS LIST OF INTEGER = LIST(3, 1, 2)
PRINT n.SORTED().JOIN(",")      ' 1,2,3
PRINT n.JOIN(",")               ' 3,1,2
```

See also: [SORT](#sort), [REVERSED](#reversed).

## Hashmap routines

In this section `map` is a hashmap variable. Keys are strings.

### SET

```
map.SET(key$, value)
map.PUT(key$, value)
map(key$) = value
```

`SET` stores a value under a key, and replaces any value the key had. `PUT` is another name. The subscript form is the usual way to write it.

```fasterbasic
DIM stock AS HASHMAP
stock.SET("apples", 12)
stock("pears") = 4
PRINT stock.SIZE()                  ' 2
```

See also: [HASKEY](#haskey), [reading a value](#reading-a-value).

### HASKEY

```
map.HASKEY(key$)
HASKEY(map, key$)
```

`HASKEY` returns 1 if the key is in the hashmap, and 0 otherwise.

```fasterbasic
DIM stock AS HASHMAP
stock("apples") = 12
IF HASKEY(stock, "pears") = 0 THEN PRINT "no pears"
```

See also: [SET](#set), [KEYS](#keys), [CONTAINS](#contains).

### KEYS

```
map.KEYS()
KEYS(map)
```

`KEYS` returns a `LIST OF STRING` of the keys, in no defined order.

```fasterbasic
DIM stock AS HASHMAP
stock("apples") = 12
stock("pears") = 4
DIM k AS LIST OF STRING
k = KEYS(stock)
PRINT k.JOIN(", ")             ' apples, pears or pears, apples
```

See also: [HASKEY](#haskey), [JOIN](#join).

### DELETE

```
map.DELETE(key$)
```

`DELETE` is another name for [REMOVE](#remove) on a hashmap.

```fasterbasic
DIM stock AS HASHMAP
stock("apples") = 12
stock.DELETE("apples")
PRINT HASKEY(stock, "apples")       ' 0
```

See also: [REMOVE](#remove), [CLEAR](#clear).

### Reading a value

```
value = map(key$)
value = map.GET(key$)
```

The subscript form and `GET` return the value stored under the key. Read it into a variable of the type it was stored as; see [hashmaps](../language/10-lists-and-hashmaps.md#hashmap).

```fasterbasic
DIM ages AS HASHMAP
ages("ada") = 36
DIM a AS INTEGER
a = ages("ada")
PRINT a                             ' 36
```

See also: [SET](#set), [HASKEY](#haskey).

## See also

- [Lists and hashmaps](../language/10-lists-and-hashmaps.md)
- [Array and matrix functions](05-array-functions.md)
