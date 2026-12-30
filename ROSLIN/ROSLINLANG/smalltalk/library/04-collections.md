# Collections

A collection is an object that holds other objects. The collection classes share one large protocol, defined once in `Collection` and its abstract subclasses, so the same messages iterate, search, filter and convert an `Array`, an `OrderedCollection`, a `Set` or a `String`. Indices start at 1.

```mermaid
flowchart TD
    C["Collection"] --> SC["SequenceableCollection"]
    C --> HC["HashedCollection"]
    C --> BG["Bag"]
    SC --> AC["ArrayedCollection"]
    SC --> OC["OrderedCollection"]
    SC --> IV["Interval"]
    AC --> AR["Array"]
    AC --> BA["ByteArray"]
    AC --> ST["String"]
    AC --> FA["FloatArray"]
    OC --> SO["SortedCollection"]
    HC --> SE["Set"]
    HC --> DI["Dictionary"]
    SE --> IS["IdentitySet"]
    DI --> ID["IdentityDictionary"]
```

## Choosing a collection

| Class | Ordered | Grows | Duplicates | Look up by | Literal |
|---|---|---|---|---|---|
| `Array` | yes | no | yes | index | `#(1 2 3)`, `{ a. b }` |
| `ByteArray` | yes | no | yes | index; bytes only | `#[1 2 3]` |
| `String` | yes | no | yes | index; characters | `'abc'` |
| `OrderedCollection` | yes | at both ends | yes | index | none |
| `SortedCollection` | by its sort block | yes | yes | index | none |
| `Interval` | yes | no | no | index; numbers only | `1 to: 10` |
| `Set`, `IdentitySet` | no | yes | no | the element | none |
| `Bag` | no | yes | counted | the element | none |
| `Dictionary`, `IdentityDictionary` | no | yes | keys unique | key | none |

`Set` and `Dictionary` use `=` and `hash`, whereas `IdentitySet` and `IdentityDictionary` use `==` and `identityHash`. None of them accepts `nil` as an element or a key.

## Iterating

These messages work on every collection. The examples use an `Array`.

```smalltalk
| a |
a := #(3 1 4 1 5 9 2 6).
a do: [ :x | Transcript show: x printString; show: ' ' ].
a select: [ :x | x even ].                  "OrderedCollection (4 2 6 )"
a reject: [ :x | x even ].                  "OrderedCollection (3 1 1 5 9 )"
a collect: [ :x | x * x ].                  "#(9 1 16 1 25 81 4 36)"
a detect: [ :x | x > 4 ].                   "5"
a detect: [ :x | x > 10 ] ifNone: [ 0 ].    "0"
a inject: 0 into: [ :sum :x | sum + x ].    "31"
a anySatisfy: [ :x | x > 8 ].               "true"
a count: [ :x | x = 1 ].                    "2"
a max.                                      "9"
a asSet size.                               "7"
a asSortedCollection asArray.               "#(1 1 2 3 4 5 6 9)"
```

`select:` and `reject:` answer an `OrderedCollection` for every class except `Dictionary`, which answers a dictionary. `collect:` answers an `Array` for an `Array`, `ByteArray` or `Interval`, and an `OrderedCollection` otherwise.

## Collection

### Collection

- Superclass: `Object`.
- Defined in: `10_array.mst`, `15_ordered.mst`, `21_collections_ext.mst`, `22_set.mst`, `24_readstream.mst`, `25_sortedcollection.mst`, `26_bag.mst`, `32_object_protocol_gaps.mst`, `52_collection_ext.mst`, `55_iteration_ext.mst`, `57_format_iter_ext.mst`, `79_collection_completion.mst`, `84_object_stream_completion.mst`.

`Collection` is the abstract class of all collections. A subclass defines `do:`, and `add:` and `remove:ifAbsent:` if it can grow and shrink, and `Collection` builds everything else from those.

#### do:

```smalltalk
aCollection do: [ :each | ... ]
aCollection do: [ :each | ... ] separatedBy: [ ... ]
```

Evaluates the block with each element. A `Dictionary` passes its values, and a `Bag` passes each element once for each time it occurs. The second form also evaluates the second block between elements.

```smalltalk
#('a' 'b' 'c') do: [ :s | Transcript show: s ] separatedBy: [ Transcript show: ', ' ]
```

#### select:

```smalltalk
aCollection select: [ :each | ... ]
aCollection reject: [ :each | ... ]
```

Answer the elements for which the block answers true, or false.

#### collect:

```smalltalk
aCollection collect: [ :each | ... ]
```

Answers a collection of the block's value for each element.

#### detect:ifNone:

```smalltalk
aCollection detect: [ :each | ... ]
aCollection detect: [ :each | ... ] ifNone: [ ... ]
```

Answers the first element for which the block answers true. When there is none, the first form signals an `Error` with the text `element not found`, and the second answers the value of the second block.

#### inject:into:

```smalltalk
aCollection inject: initialValue into: [ :accumulator :each | ... ]
```

Starts with the initial value and, for each element, replaces it with the block's value for it and the element. Answers the last value.

```smalltalk
#(1 2 3 4) inject: 1 into: [ :p :x | p * x ]    "24"
```

#### includes:

```smalltalk
aCollection includes: anObject
```

Answers true when an element is equal to the object.

#### isEmpty

```smalltalk
aCollection isEmpty
aCollection notEmpty
aCollection ifEmpty: [ ... ] ifNotEmpty: [ :c | ... ]
```

Test whether the collection is empty.

#### asArray

```smalltalk
aCollection asArray
aCollection asOrderedCollection
aCollection asSet
aCollection asBag
aCollection asSortedCollection
aCollection asSortedCollection: [ :a :b | ... ]
```

Answer a new collection of the other class with the same elements.

Class side of `Collection`:

| Message | What it does |
|---|---|
| `withAll: aCollection` | Answers a new collection holding the elements of the argument. |

Instance side of `Collection`:

| Message | What it does |
|---|---|
| `= other` | Answers true for the same object, or one of the same class with the same elements in any order. |
| `addAll: aCollection` | Adds each element of the argument and answers the argument. |
| `addIfNotPresent: anObject` | Adds the object unless it is already an element, and answers the object. |
| `allSatisfy: aBlock` | Answers true when the block answers true for every element. |
| `anyOne` | Answers some element. An empty collection signals an `Error`. |
| `anySatisfy: aBlock` | Answers true when the block answers true for at least one element. |
| `asArray` | Answers an `Array` of the elements. |
| `asBag` | Answers a `Bag` of the elements. |
| `asDictionary` | Answers a `Dictionary` made from elements that are associations. |
| `asOrderedCollection` | Answers an `OrderedCollection` of the elements. |
| `asSet` | Answers a `Set` of the elements. |
| `asSortedCollection` | Answers a `SortedCollection` of the elements in ascending order. |
| `asSortedCollection: aSortBlock` | Answers a `SortedCollection` ordered by the two-argument sort block. |
| `average` | Answers the sum divided by the size. |
| `collect: aBlock` | Answers an `OrderedCollection` of the block's value for each element. `Array`, `ByteArray` and `Interval` answer an `Array`. |
| `copyWith: newElement` | Answers a copy with the object added. |
| `copyWithout: oldElement` | Answers a copy without any element equal to the object. |
| `count: aBlock` | Answers how many elements the block answers true for. |
| `detect: aBlock` | Answers the first element for which the block answers true. When there is none, it signals an `Error` with the text `element not found`. |
| `detect: aBlock ifNone: exceptionBlock` | Answers the first element for which the block answers true, or the value of the second block. |
| `detectMax: aBlock` | Answers the element for which the block answers the largest value, or `nil` when empty. |
| `detectMin: aBlock` | Answers the element for which the block answers the smallest value, or `nil` when empty. |
| `do: aBlock` | Evaluates the block with each element. Each subclass defines it. |
| `do: aBlock separatedBy: sepBlock` | Evaluates the first block with each element and the second block between elements. |
| `flatCollect: aBlock` | Answers an `Array` of all the elements of the collections the block answers. |
| `fold: aBlock` | Combines the elements from left to right with the two-argument block. An empty collection signals an `Error`. |
| `groupBy: aBlock` | Answers a `Dictionary` from each value of the block to an `OrderedCollection` of the elements that produced it. |
| `hasSameElementsAs: other` | Answers true when both collections have the same elements, counting repeats. |
| `ifEmpty: aBlock` | Answers the block's value when the collection is empty, otherwise the receiver. |
| `ifEmpty: emptyBlock ifNotEmpty: notEmptyBlock` | Evaluates the first block when empty, otherwise the second with the receiver. |
| `ifNotEmpty: aBlock` | Evaluates the block with the receiver when it is not empty, and answers `nil` when it is empty. |
| `ifNotEmpty: notEmptyBlock ifEmpty: emptyBlock` | As `ifEmpty:ifNotEmpty:` with the blocks the other way round. |
| `includes: anObject` | Answers true when an element is equal to the object. |
| `includesAll: aCollection` | Answers true when every element of the argument is an element of the receiver. |
| `includesAny: aCollection` | Answers true when some element of the argument is an element of the receiver. |
| `inject: thisValue into: aBinaryBlock` | Folds the elements into an accumulator. The block takes the accumulator and an element and answers the next accumulator. Answers the last one. |
| `isCollection` | Answers true. |
| `isEmpty` | Answers true when there are no elements. |
| `max` | Answers the greatest element. An empty collection signals an `Error`. |
| `min` | Answers the least element. An empty collection signals an `Error`. |
| `noneSatisfy: aBlock` | Answers true when the block answers true for no element. |
| `notEmpty` | Answers true when there is at least one element. |
| `occurrencesOf: anObject` | Answers how many elements are equal to the object. |
| `readStream` | Answers a `ReadStream` on the receiver. |
| `reject: aBlock` | Answers the elements for which the block answers false. |
| `remove: oldObject` | Removes the object. When it is absent, it signals an `Error` with the text `object not found`. |
| `removeAllSuchThat: aBlock` | Removes every element for which the block answers true. |
| `select: aBlock` | Answers an `OrderedCollection` of the elements for which the block answers true. |
| `size` | Answers the number of elements. |
| `storeOn: aStream` | Writes source that rebuilds the collection with `new` and `add:`. |
| `sum` | Answers the sum of the elements. An empty collection signals an `Error`. |
| `sum: aBlock` | Answers the sum of the block's values, or 0 for an empty collection. |

Internal methods, used by the class itself: `deepCopyStructureWith:`.

## Sequences

### SequenceableCollection

- Superclass: `Collection`.
- Defined in: `10_array.mst`, `40_seqcltn_search.mst`, `52_collection_ext.mst`, `55_iteration_ext.mst`, `57_format_iter_ext.mst`, `79_collection_completion.mst`.

The abstract class of collections whose elements have positions 1 to `size`. Its methods read and copy by index, search, reverse and sort.

#### first

```smalltalk
aSequence first
aSequence last
aSequence first: n
aSequence last: n
aSequence allButFirst
aSequence allButLast
```

Answer the first or last element, or the first or last n elements, or all but the first or last.

#### indexOf:

```smalltalk
aSequence indexOf: anObject
```

Answers the index of the first element equal to the object, or 0 when there is none.

#### copyReplaceAll:with:

```smalltalk
aSequence copyReplaceAll: oldPart with: newPart
```

Answers a copy with every occurrence of one run of elements replaced by another.

```smalltalk
'one two one' copyReplaceAll: 'one' with: '1'    "'1 two 1'"
```

#### reversed

```smalltalk
aSequence reversed
aSequence reverseDo: [ :each | ... ]
```

Answer the elements in reverse order, or visit them that way.

#### sort

```smalltalk
aSequence sort
aSequence sort: [ :a :b | ... ]
aSequence sorted
aSequence sorted: [ :a :b | ... ]
```

`sort` and `sort:` sort the receiver in place, whereas `sorted` and `sorted:` answer a sorted `Array` and leave the receiver unchanged. The sort block answers true when its first argument should come before its second.

```smalltalk
#('pear' 'fig' 'apple') sorted: [ :a :b | a size <= b size ]   "#('fig' 'pear' 'apple')"
```

#### doWithIndex:

```smalltalk
aSequence doWithIndex: [ :each :index | ... ]
aSequence keysAndValuesDo: [ :index :each | ... ]
```

Visit each element with its index. The two messages pass the arguments in different orders.

#### with:do:

```smalltalk
aSequence with: otherSequence do: [ :a :b | ... ]
```

Visits the two sequences side by side.

Errors: sequences of different sizes signal an `Error` with the text `with:do: collections must be the same size`.

Instance side of `SequenceableCollection`:

| Message | What it does |
|---|---|
| `, other` | Answers a new collection of the same class containing the receiver's elements followed by the argument's. |
| `= other` | Answers true for a collection of the same class with equal elements in the same order. |
| `allButFirst` | Answers a copy without the first element. |
| `allButFirst: n` | Answers a copy without the first n elements. |
| `allButLast` | Answers a copy without the last element. |
| `allButLast: n` | Answers a copy without the last n elements. |
| `at: index ifAbsent: aBlock` | Answers the element at the index, or the block's value when the index is outside the collection. |
| `atAll: anIndexCollection put: anObject` | Stores the object at each index of the argument collection. |
| `atAllPut: anObject` | Stores the object at every index. |
| `collectWithIndex: aBlock` | Answers `withIndexCollect:`. |
| `copyFrom: from to: to` | Answers the elements from the first index to the second, in a collection of the same class. |
| `copyReplaceAll: oldSub with: newSub` | Answers a copy with every occurrence of the first subcollection replaced by the second. |
| `copyWith: newElement` | Answers a copy with the object added at the end. |
| `copyWithout: oldElement` | Answers a copy, of the same kind, without any element equal to the object. |
| `count: aBlock` | Answers how many elements the block answers true for. |
| `do: aBlock` | Evaluates the block with each element in order. |
| `doWithIndex: aBlock` | Evaluates the two-argument block with each element and its index. |
| `findFirst: aBlock` | Answers the index of the first element for which the block answers true, or 0. |
| `findLast: aBlock` | Answers the index of the last element for which the block answers true, or 0. |
| `first` | Answers the first element. |
| `first: n` | Answers the first n elements. |
| `fourth` | Answers the fourth element. |
| `from: start to: stop do: aBlock` | Evaluates the block with the elements from the first index to the second. |
| `hasSameElementsAndOrderAs: other` | Answers true when both have equal elements in the same order, of any class. |
| `includesSubCollection: sub` | Answers true when the argument occurs as a run of elements. |
| `indexOf: anObject` | Answers the index of the first element equal to the object, or 0. |
| `indexOf: anObject ifAbsent: absentBlock` | Answers the index of the first element equal to the object, or the block's value. |
| `indexOfSubCollection: sub` | Answers the index where the argument first occurs as a run of elements, or 0. |
| `indexOfSubCollection: sub startingAt: start` | As `indexOfSubCollection:`, searching from the index. |
| `indexOfSubCollection: sub startingAt: start ifAbsent: exceptionBlock` | As `indexOfSubCollection:startingAt:`, with the block's value when absent. |
| `isSorted` | Answers true when each element is not greater than the next. |
| `isSortedBy: aBlock` | Answers true when each adjacent pair is ordered by the two-argument block. |
| `keysAndValuesDo: aBlock` | Evaluates the two-argument block with each index and its element. |
| `last` | Answers the last element. |
| `last: n` | Answers the last n elements. |
| `matchesSubCollection: sub at: index` | Answers true when the argument occurs at exactly the index. |
| `overlappingPairsDo: aBlock` | Evaluates the two-argument block with elements 1 and 2, 2 and 3, and so on. |
| `pairsDo: aBlock` | Evaluates the two-argument block with elements 1 and 2, 3 and 4, and so on. A final odd element is omitted. |
| `replaceAll: oldObject with: newObject` | Replaces every element equal to the first object with the second. |
| `reverse` | Answers `reversed`. |
| `reversed` | Answers a copy with the elements in reverse order. |
| `reverseDo: aBlock` | Evaluates the block with each element, last first. |
| `second` | Answers the second element. |
| `sort` | Sorts the receiver in place in ascending order and answers it. |
| `sort: aSortBlock` | Sorts the receiver in place by the two-argument block and answers it. |
| `sorted` | Answers an `Array` of the elements in ascending order. The receiver is not changed. |
| `sorted: aSortBlock` | Answers an `Array` of the elements ordered by the two-argument block. |
| `third` | Answers the third element. |
| `with: aCollection do: aBlock` | Evaluates the two-argument block with the elements at each index of the receiver and the argument. Different sizes signal an `Error`. |
| `withIndexCollect: aBlock` | Answers an `Array` of the two-argument block's values for each element and its index. |
| `withIndexDo: aBlock` | Answers `doWithIndex:`. |
| `writeStream` | Answers a `WriteStream` on a new empty collection of a suitable kind. |

Internal methods, used by the class itself: `copyEmptyForReplace`, `speciesFromReplace:`, `writeStreamSpecies`.

### ArrayedCollection

- Superclass: `SequenceableCollection`.
- Defined in: `40_seqcltn_search.mst`, `84_object_stream_completion.mst`.

The abstract class of fixed-size sequences: `Array`, `ByteArray`, `String` and `FloatArray`. A copy that changes the size, such as `copyWith:`, is a new object.

Instance side of `ArrayedCollection`:

| Message | What it does |
|---|---|
| `copyReplaceAll: oldSub with: newSub` | Answers a copy with every occurrence of the first subcollection replaced by the second. |
| `copyReplaceFrom: start to: stop with: replacement` | Answers a copy with the elements from the first index to the second replaced by the collection. |
| `copyWith: newElement` | Answers a copy, one element longer, with the object at the end. |
| `copyWithout: oldElement` | Answers a copy without any element equal to the object. |
| `with: aCollection collect: aBlock` | Answers a collection of the receiver's class of the block's value for each pair of elements. |

Internal methods, used by the class itself: `deepCopyStructureWith:`.

### Array

- Superclass: `ArrayedCollection`.
- Defined in: `10_array.mst`, `19_printing.mst`, `52_collection_ext.mst`, `82_vm_errors.mst`, `84_object_stream_completion.mst`.

An `Array` holds any objects at fixed positions. `Array new: 5` answers five `nil`s. A literal array, `#(1 $a 'text' #sym (2 3) nil true)`, contains literals only and is created when the method is compiled. A brace array, `{ x. y + 1. 'text' }`, contains the values of expressions and is created each time it is evaluated (see [lexical structure](../language/01-lexical-structure.md#arrays)).

#### new:

```smalltalk
Array new: size
Array with: a with: b
```

`new:` answers an array of `nil`s. `with:` and its longer forms, up to five elements, answer an array of the arguments.

```smalltalk
| a |
a := Array new: 3.
a at: 1 put: 'x'; at: 2 put: 'y'.
a                         "#('x' 'y' nil)"
```

#### at:put:

```smalltalk
anArray at: index
anArray at: index put: anObject
```

Read and write the element at an index.

Errors: an index outside 1 to `size` signals [`IndexOutOfBounds`](07-exceptions.md#indexoutofbounds).

Class side of `Array`:

| Message | What it does |
|---|---|
| `with: a` | Answers an array of one element. |
| `with: a with: b` | Answers an array of two elements. |
| `with: a with: b with: c` | Answers an array of three elements. |
| `with: a with: b with: c with: d` | Answers an array of four elements. |
| `with: a with: b with: c with: d with: e` | Answers an array of five elements. |
| `withAll: aCollection` | Answers an array holding the elements of the collection. |

Instance side of `Array`:

| Message | What it does |
|---|---|
| `at: i` | Answers the element at the index. Primitive 26. An index outside the array signals `IndexOutOfBounds`. |
| `at: i ifAbsent: absentBlock` | Answers the element at the index, or the block's value. |
| `at: i put: v` | Stores the object at the index and answers it. Primitive 27. An index outside the array signals `IndexOutOfBounds`. |
| `collect: aBlock` | Answers an `Array` of the block's value for each element. |
| `isArray` | Answers true. |
| `printOn: s` | Writes `#(`, the elements' printed forms separated by spaces, and `)`. |
| `replaceFrom: from to: to with: src` | Copies the argument's elements into the receiver from the first index to the second. |
| `size` | Answers the number of elements. Primitive 28. |
| `storeOn: aStream` | Writes source that rebuilds the array. |

### ByteArray

- Superclass: `ArrayedCollection`.
- Defined in: `11_bytearray.mst`, `19_printing.mst`, `06_roslin.mst`.

A `ByteArray` holds integers from 0 to 255. A literal is `#[1 2 255]`. `ByteArray new: n` answers n zeros. Programs use it for raw data and as the buffer of a sieve or a bitmap.

Instance side of `ByteArray`:

| Message | What it does |
|---|---|
| `, other` | Answers a new byte array containing the receiver's bytes followed by the argument's. |
| `= other` | Answers true for a byte array with the same bytes. |
| `at: i` | Answers the byte at the index, 0 to 255. Primitive 40. |
| `at: i ifAbsent: absentBlock` | Answers the byte at the index, or the block's value. |
| `at: i put: v` | Stores a byte, 0 to 255, at the index. Primitive 41. |
| `basicByteAt: i` | Answers the byte at the index. |
| `basicByteAt: i put: v` | Stores the byte at the index. |
| `byteAt: i` | Answers the byte at the index. |
| `byteAt: i put: v` | Stores a byte at the index. |
| `collect: aBlock` | Answers an `Array` of the block's value for each byte. |
| `compare: other` | Compares the bytes with another byte object. Primitive 45. |
| `copyFrom: from to: to` | Answers the bytes from the first index to the second. |
| `hash` | Answers a hash of the bytes. Primitive 44. |
| `printOn: s` | Writes `#[`, the bytes separated by spaces, and `]`. |
| `replaceFrom: from to: to with: src` | Copies the argument's bytes into the receiver. Primitive 43. |
| `replaceFrom: from to: to with: src startingAt: start` | Copies the argument's bytes from an index on into the receiver. |
| `size` | Answers the number of bytes. Primitive 28. |

### OrderedCollection

- Superclass: `SequenceableCollection`.
- Instance variables: `array`, `firstIndex`, `lastIndex`.
- Defined in: `15_ordered.mst`, `19_printing.mst`, `57_format_iter_ext.mst`, `59_reflection.mst`, `79_collection_completion.mst`.

An `OrderedCollection` is a growable list. It adds and removes elements at both ends in constant time, and in the middle by index.

#### add:

```smalltalk
anOrderedCollection add: anObject
anOrderedCollection addFirst: anObject
anOrderedCollection addLast: anObject
anOrderedCollection add: anObject beforeIndex: index
```

Add the object and answer it. `add:` adds at the end.

```smalltalk
| q |
q := OrderedCollection new.
q add: 1; add: 2; addFirst: 0.
q                        "OrderedCollection (0 1 2 )"
q removeFirst.           "0"
q removeLast.            "2"
```

#### removeFirst

```smalltalk
anOrderedCollection removeFirst
anOrderedCollection removeLast
anOrderedCollection remove: anObject
anOrderedCollection remove: anObject ifAbsent: [ ... ]
anOrderedCollection removeAtIndex: index
```

Remove an element and answer it.

Errors: `removeFirst` and `removeLast` on an empty collection signal an `Error` with the text `collection is empty`. `remove:` of an absent object signals `object not found`, and `at:` outside the collection signals `index out of range`.

Class side of `OrderedCollection`:

| Message | What it does |
|---|---|
| `new` | Answers an empty collection with room for 8 elements. |

Instance side of `OrderedCollection`:

| Message | What it does |
|---|---|
| `add: v` | Adds the object at the end and answers it. |
| `add: newObject beforeIndex: index` | Inserts the object so that it is at the index. An index one past the end adds at the end. |
| `addAllFirst: aCollection` | Adds the elements of the collection at the front, keeping their order. |
| `addAllLast: aCollection` | Adds the elements of the collection at the end. |
| `addFirst: v` | Adds the object at the front and answers it. |
| `addLast: v` | Adds the object at the end and answers it. |
| `at: i` | Answers the element at the index. An index outside the collection signals an `Error` with the text `index out of range`. |
| `at: i put: v` | Replaces the element at the index. |
| `collect: aBlock` | Answers an `OrderedCollection` of the block's values. |
| `do: aBlock` | Evaluates the block with each element in order. |
| `isEmpty` | Answers true when there are no elements. |
| `printOn: s` | Writes `OrderedCollection (`, the elements, and `)`. |
| `remove: oldObject` | Removes the first element equal to the object. When there is none, it signals an `Error` with the text `object not found`. |
| `remove: oldObject ifAbsent: anExceptionBlock` | Removes the first element equal to the object, or answers the block's value. |
| `removeAll: aCollection` | Removes one occurrence of each element of the collection. |
| `removeAllSuchThat: aBlock` | Removes every element for which the block answers true. |
| `removeAtIndex: i` | Removes the element at the index and answers it. |
| `removeFirst` | Removes the first element and answers it. An empty collection signals an `Error` with the text `collection is empty`. |
| `removeFirst: n` | Removes the first n elements and answers them in an `OrderedCollection`. |
| `removeLast` | Removes the last element and answers it. An empty collection signals an `Error` with the text `collection is empty`. |
| `removeLast: n` | Removes the last n elements and answers them. |
| `size` | Answers the number of elements. |

Internal methods, used by the class itself: `init`, `makeRoomAtEnd`, `makeRoomAtFront`, `postCopy`, `speciesFromReplace:`.

### SortedCollection

- Superclass: `OrderedCollection`.
- Instance variables: `sortBlock`.
- Defined in: `25_sortedcollection.mst`.

A `SortedCollection` keeps its elements in the order of its sort block, a two-argument block that answers true when its first argument should come first. The default is `[:a :b | a <= b]`. `add:` inserts each element at its place in the order.

```smalltalk
| s |
s := SortedCollection sortBlock: [ :a :b | a > b ].
s add: 3; add: 10; add: 1.
s first                  "10"
```

Class side of `SortedCollection`:

| Message | What it does |
|---|---|
| `new` | Answers an empty collection in ascending order. |
| `sortBlock: aBlock` | Answers an empty collection ordered by the two-argument block, which answers true when its first argument should come first. |

Instance side of `SortedCollection`:

| Message | What it does |
|---|---|
| `add: newObject` | Inserts the object in its place in the order and answers it. |
| `addFirst: v` | Inserts the object in its place, as `add:` does. |
| `isSorted` | Answers true when the elements are in the sort block's order. |
| `printOn: s` | Writes `SortedCollection (`, the elements, and `)`. |
| `sortBlock` | Answers the sort block. |

Internal methods, used by the class itself: `setSortBlock:`.

### Interval

- Superclass: `SequenceableCollection`.
- Instance variables: `start`, `stop`, `step`.
- Defined in: `17_interval.mst`, `19_printing.mst`, `55_iteration_ext.mst`, `79_collection_completion.mst`.

An `Interval` is an arithmetic sequence defined by a start, a stop and a step. Create one with `to:` and `to:by:`. It stores no elements, because each one is computed. It cannot be changed.

```smalltalk
(1 to: 10) asArray.             "#(1 2 3 4 5 6 7 8 9 10)"
(1 to: 10 by: 3) asArray.       "#(1 4 7 10)"
(10 to: 1 by: -1) first.        "10"
(1 to: 100) inject: 0 into: [ :a :b | a + b ]   "5050"
```

Class side of `Interval`:

| Message | What it does |
|---|---|
| `from: a to: b` | Answers the interval from the first number to the second in steps of 1. |
| `from: a to: b by: s` | Answers the interval from the first number to the second in steps of the third. |

Instance side of `Interval`:

| Message | What it does |
|---|---|
| `= other` | Answers true for any sequenceable collection with the same elements in the same order. |
| `at: i` | Answers the element at the index. An index outside the interval signals an `Error`. |
| `collect: aBlock` | Answers an `Array` of the block's value for each element. |
| `do: aBlock` | Evaluates the block with each number in turn. |
| `first` | Answers the first number. |
| `hash` | Answers a hash of the first and last numbers and the size. |
| `includes: anObject` | Answers true when the number is in the interval. |
| `isEmpty` | Answers true when the interval has no numbers. |
| `last` | Answers the last number. |
| `printOn: s` | Writes the interval as `(first to: last by: step)`. |
| `reverse` | Answers `reversed`. |
| `reversed` | Answers an `Array` of the numbers in reverse order. |
| `size` | Answers how many numbers the interval holds. |
| `step` | Answers the step. |

Internal methods, used by the class itself: `setStart:stop:step:`.

## Hashed collections

### HashedCollection

- Superclass: `Collection`.
- Defined in: `16_dictionary.mst`.

The abstract class of `Set` and `Dictionary`. It defines no methods itself.

### Set

- Superclass: `HashedCollection`.
- Instance variables: `tally`, `elements`.
- Defined in: `22_set.mst`, `56_dict_point_set_ext.mst`, `59_reflection.mst`, `79_collection_completion.mst`.

A `Set` holds each element once, so adding an element equal to one already present changes nothing. Its order is that of its hash table, not the order in which elements were added.

```smalltalk
| s |
s := Set new.
s add: 'a'; add: 'b'; add: 'a'.
s size.                              "2"
(s | (Set withAll: #('c'))) size.    "3"
(s & (Set withAll: #('a'))) size     "1"
```

Class side of `Set`:

| Message | What it does |
|---|---|
| `new` | Answers an empty set. |

Instance side of `Set`:

| Message | What it does |
|---|---|
| `& aCollection` | Answers a new set of the elements in both the receiver and the collection. |
| `= other` | Answers true for a set with the same elements. |
| `add: anObject` | Adds the object unless it is already present, and answers it. `nil` signals an `Error` with the text `nil is not a valid element`. |
| `difference: aCollection` | Answers a new set of the receiver's elements that are not in the collection. |
| `do: aBlock` | Evaluates the block with each element, in no particular order. |
| `hash` | Answers a hash that does not depend on the order of the elements. |
| `includes: anObject` | Answers true when an equal element is present. |
| `intersection: aCollection` | Answers `&`. |
| `isEmpty` | Answers true when there are no elements. |
| `printOn: s` | Writes `Set (`, the elements, and `)`. |
| `remove: anObject` | Removes the object. When it is absent, it signals an `Error`. |
| `remove: anObject ifAbsent: aBlock` | Removes the object, or answers the block's value when it is absent. |
| `removeAll: aCollection` | Removes each element of the collection. |
| `size` | Answers the number of elements. |
| `union: aCollection` | Answers `\|`. |
| `\| aCollection` | Answers a new set of the elements in either the receiver or the collection. |

Internal methods, used by the class itself: `checkGrow`, `fixCollisionsFrom:`, `grow`, `init`, `postCopy`, `scanFor:`.

### IdentitySet

- Superclass: `Set`.
- Defined in: `29_identity_collections.mst`.

A `Set` that compares its elements with `==`. Two equal but separate strings are two elements.

Instance side of `IdentitySet`:

| Message | What it does |
|---|---|
| `printOn: s` | Writes `IdentitySet (`, the elements, and `)`. |

Internal methods, used by the class itself: `scanFor:`.

### Bag

- Superclass: `Collection`.
- Instance variables: `contents`.
- Defined in: `26_bag.mst`, `32_object_protocol_gaps.mst`, `59_reflection.mst`, `79_collection_completion.mst`.

A `Bag` counts its elements. Each distinct element is held once, with its count.

```smalltalk
| b |
b := Bag new.
'mississippi' do: [ :c | b add: c ].
b occurrencesOf: $s.          "4"
b sortedCounts first          "the association 4->$i or 4->$s"
```

Class side of `Bag`:

| Message | What it does |
|---|---|
| `new` | Answers an empty bag. |

Instance side of `Bag`:

| Message | What it does |
|---|---|
| `= other` | Answers true for a bag with the same elements and counts. |
| `add: el` | Adds one occurrence of the object and answers it. |
| `add: el withOccurrences: oc` | Adds the given number of occurrences of the object. |
| `asSet` | Answers a `Set` of the distinct elements. |
| `do: aBlock` | Evaluates the block once for each occurrence of each element. |
| `includes: el` | Answers true when the object occurs at least once. |
| `occurrencesOf: o` | Answers how many times the object occurs. |
| `printOn: s` | Writes `Bag (`, the elements, and `)`. |
| `remove: el` | Removes one occurrence. When the object is absent, it signals an `Error`. |
| `remove: el ifAbsent: absentBlock` | Removes one occurrence, or answers the block's value. |
| `size` | Answers the total number of occurrences. |
| `sortedCounts` | Answers associations from count to element, the most frequent first. |
| `valuesAndCounts` | Answers a `Dictionary` from each element to its count. |

Internal methods, used by the class itself: `init`, `postCopy`.

### Dictionary

- Superclass: `HashedCollection`.
- Instance variables: `tally`, `keys`, `vals`.
- Defined in: `16_dictionary.mst`, `19_printing.mst`, `56_dict_point_set_ext.mst`, `59_reflection.mst`, `79_collection_completion.mst`, `84_object_stream_completion.mst`.

A `Dictionary` maps keys to values. The keys are compared with `=` and `hash`. Its order is that of its hash table, but `keysSortedSafely` answers the keys sorted. `do:`, `select:` and `collect:` work on the values.

#### at:put:

```smalltalk
aDictionary at: key put: value
```

Stores the value under the key, replacing any value it had, and answers the value.

Errors: a `nil` key signals an `Error` with the text `nil is not a valid key`.

#### at:ifAbsent:

```smalltalk
aDictionary at: key
aDictionary at: key ifAbsent: [ ... ]
aDictionary at: key ifAbsentPut: [ ... ]
aDictionary at: key ifPresent: [ :value | ... ]
```

Look up a key. `at:` alone signals an `Error` with the text `key not found` when the key is absent. The other forms take a block for that case.

```smalltalk
| d |
d := Dictionary new.
d at: #apples put: 3; at: #pears put: 5.
d at: #apples.                               "3"
d at: #plums ifAbsent: [ 0 ].                "0"
(d at: #figs ifAbsentPut: [ 1 ]).            "1, which is stored"
d keysSortedSafely.                          "the keys apples, figs, pears"
d keysAndValuesDo: [ :k :v | Transcript showCr: k , ': ' , v printString ]
```

#### removeKey:

```smalltalk
aDictionary removeKey: key
aDictionary removeKey: key ifAbsent: [ ... ]
```

Remove the key and answer its value.

Errors: `removeKey:` of an absent key signals an `Error` with the text `key not found`.

#### keysAndValuesDo:

```smalltalk
aDictionary keysAndValuesDo: [ :key :value | ... ]
aDictionary keysDo: [ :key | ... ]
aDictionary associationsDo: [ :association | ... ]
```

Visit every entry.

Class side of `Dictionary`:

| Message | What it does |
|---|---|
| `new` | Answers an empty dictionary. |

Instance side of `Dictionary`:

| Message | What it does |
|---|---|
| `= other` | Answers true for a dictionary with the same keys and values. |
| `associationAt: key` | Answers an `Association` of the key and its value. A missing key signals an `Error` with the text `key not found`. |
| `associationAt: key ifAbsent: aBlock` | Answers the association for the key, or the block's value. |
| `associations` | Answers an `OrderedCollection` of an association for each entry. |
| `associationsDo: aBlock` | Evaluates the block with an association for each entry. |
| `at: key` | Answers the value for the key. A missing key signals an `Error` with the text `key not found`. |
| `at: key ifAbsent: absentBlock` | Answers the value for the key, or the block's value when the key is absent. |
| `at: key ifAbsentPut: aBlock` | Answers the value for the key. When the key is absent, it stores the block's value first. |
| `at: key ifPresent: aBlock` | Evaluates the block with the value when the key is present, and answers `nil` otherwise. |
| `at: key ifPresent: presentBlock ifAbsent: absentBlock` | Evaluates the first block with the value, or the second block when the key is absent. |
| `at: key put: value` | Stores the value under the key and answers the value. A `nil` key signals an `Error` with the text `nil is not a valid key`. |
| `collectAssociations: aBlock` | Answers a new dictionary with the same keys, each mapped to the two-argument block's value for the key and value. |
| `do: aBlock` | Evaluates the block with each value. |
| `includesKey: key` | Answers true when the key is present. |
| `isDictionary` | Answers true. |
| `isEmpty` | Answers true when there are no entries. |
| `keyAtValue: aValue` | Answers the first key whose value is equal to the argument, or `nil`. |
| `keyAtValue: value ifAbsent: aBlock` | Answers the first key whose value is equal to the argument, or the block's value. |
| `keys` | Answers an `OrderedCollection` of the keys. |
| `keysAndValuesDo: aBlock` | Evaluates the two-argument block with each key and its value. |
| `keysDo: aBlock` | Evaluates the block with each key. |
| `keysSortedSafely` | Answers the keys sorted. Keys that cannot be compared are sorted by their printed forms. |
| `printOn: s` | Writes `Dictionary (`, each key and value, and `)`. |
| `removeKey: key` | Removes the key and answers its value. A missing key signals an `Error` with the text `key not found`. |
| `removeKey: key ifAbsent: aBlock` | Removes the key and answers its value, or the block's value. |
| `select: aBlock` | Answers a new dictionary of the entries whose value the block answers true for. |
| `size` | Answers the number of entries. |
| `storeOn: aStream` | Writes source that rebuilds the dictionary. |
| `values` | Answers an `OrderedCollection` of the values. |

Internal methods, used by the class itself: `checkGrow`, `deepCopyStructureWith:`, `fixCollisionsFrom:`, `grow`, `init`, `postCopy`, `privateAt:put:value:`, `scanFor:`.

### IdentityDictionary

- Superclass: `Dictionary`.
- Defined in: `29_identity_collections.mst`.

A `Dictionary` that compares its keys with `==`. Symbols are the usual keys.

Instance side of `IdentityDictionary`:

| Message | What it does |
|---|---|
| `printOn: s` | Writes `IdentityDictionary (`, each key and value, and `)`. |

Internal methods, used by the class itself: `scanFor:`.

### Association

- Superclass: `Object`.
- Defined in: `14_association.mst`, `19_printing.mst`, `58_final_ext.mst`.

An `Association` is a key and a value. Create one with `->`, for example `#apples -> 3`. Associations are ordered by key, so a sorted collection of them sorts by key.

Class side of `Association`:

| Message | What it does |
|---|---|
| `key: k value: v` | Answers the association of the key and the value. |

Instance side of `Association`:

| Message | What it does |
|---|---|
| `< anAssociation` | Compares by key. |
| `<= anAssociation` | Compares by key. |
| `= other` | Answers true for an association with an equal key and value. |
| `> anAssociation` | Compares by key. |
| `>= anAssociation` | Compares by key. |
| `hash` | Answers the key's hash. |
| `key` | Answers the key. |
| `key: k` | Sets the key. |
| `printOn: s` | Writes the key, `->` and the value. |
| `value` | Answers the value. |
| `value: v` | Sets the value. |

Internal methods, used by the class itself: `setKey:value:`.
