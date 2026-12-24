# Streams

A stream reads or writes a sequence one element at a time, keeping its place. `ReadStream` reads an existing collection, `WriteStream` builds a new one, and `ReadWriteStream` does both through one position. Streams in this world work on collections in memory, and files are read and written whole (see [files and paths](../riscos/04-files-and-paths.md)).

## Building text

The usual use of a `WriteStream` is to build a string from many pieces, which is faster and clearer than joining them with `,`.

```smalltalk
| out |
out := WriteStream on: String new.
out nextPutAll: 'Squares:'; nl.
1 to: 5 do: [ :i | out print: i; nextPutAll: ' -> '; print: i * i; nl ].
Transcript show: out contents
```

`String streamContents:` does the same with a block:

```smalltalk
String streamContents: [ :s | #(1 2 3) do: [ :x | s print: x ] separatedBy: [ s nextPutAll: ', ' ] ]
"'1, 2, 3'"
```

## Reading text

```smalltalk
| in total |
in := ReadStream on: '12 7 30'.
total := 0.
[ in atEnd ] whileFalse: [
    in skipSeparators.
    total := total + (in upTo: $ ) asNumber ].
total        "49"
```

## ReadStream

### ReadStream

- Superclass: `Object`.
- Instance variables: `collection`, `position`.
- Defined in: `24_readstream.mst`, `53_string_stream_ext.mst`, `84_object_stream_completion.mst`.

A `ReadStream` reads a `String`, an `Array` or any other sequence from its start. `next` answers one element, `upTo:` answers the elements up to a separator, and `atEnd` answers true when none remain. `contents` answers the whole collection, read or not, and `upToEnd` answers the remainder.

#### next

```smalltalk
aStream next
aStream next: n
aStream peek
```

`next` reads one element, `next: n` reads n of them, and `peek` answers the next element without reading it.

Errors: `next` at the end signals an `Error` with the text `end of stream`, but `peek` at the end answers `nil`.

#### upTo:

```smalltalk
aStream upTo: anObject
aStream nextLine
```

Reads up to and past the next element equal to the object and answers what came before it. At the end of the stream it answers what is left. `nextLine` reads up to a line feed.

Class side of `ReadStream`:

| Message | What it does |
|---|---|
| `on: aCollection` | Answers a stream that reads the collection from its start. |

Instance side of `ReadStream`:

| Message | What it does |
|---|---|
| `atEnd` | Answers true when every element has been read. |
| `collect: aBlock` | Answers an `OrderedCollection` of the block's value for each element not yet read, and reads them. |
| `contents` | Answers a copy of the whole collection, read or not. |
| `do: aBlock` | Evaluates the block with each element not yet read, and reads them. |
| `next` | Reads and answers the next element. At the end it signals an `Error` with the text `end of stream`. |
| `next: anInteger` | Reads and answers the next n elements, in a collection of the same kind. |
| `nextLine` | Reads up to the next line feed and answers the text before it. |
| `peek` | Answers the next element without reading it, or `nil` at the end. |
| `peekFor: anObject` | Reads the next element when it is equal to the object and answers true; otherwise answers false. |
| `position` | Answers how many elements have been read. |
| `position: p` | Sets how many elements have been read. |
| `reset` | Returns to the start. |
| `size` | Answers the size of the collection. |
| `skip: n` | Advances the position by n elements. |
| `skipSeparators` | Reads past any separator characters. |
| `skipTo: anObject` | Reads past the next element equal to the object and answers true. When there is none, it stops at the end and answers false. |
| `upTo: anObject` | Reads up to and past the next element equal to the object, and answers the elements before it. |
| `upToEnd` | Reads and answers every element not yet read. |

Internal methods, used by the class itself: `setOn:`.

## WriteStream

### WriteStream

- Superclass: `Object`.
- Instance variables: `collection`, `position`.
- Defined in: `18_writestream.mst`, `53_string_stream_ext.mst`, `84_object_stream_completion.mst`.

A `WriteStream` writes into a collection, which it replaces with a larger one when it is full. Create one with `WriteStream on: String new` for text, or on `Array new: 0` for objects. `contents` answers what has been written.

#### nextPutAll:

```smalltalk
aStream nextPutAll: aCollection
aStream nextPut: anElement
aStream print: anObject
aStream << anObject
```

`nextPutAll:` writes every element of a collection, usually a string, and `nextPut:` writes one element, usually a character. `print:` writes an object's `printString`. `<<` writes a string unchanged and anything else in its printed form.

#### nl

```smalltalk
aStream nl
aStream cr
aStream tab
aStream space
```

Write a line feed, a carriage return, a tab or a space. Text on ROSLIN ends its lines with `nl`.

#### contents

```smalltalk
aStream contents
```

Answers a new collection of the elements written so far.

Class side of `WriteStream`:

| Message | What it does |
|---|---|
| `on: aCollection` | Answers a stream that writes into the collection, which grows as needed. The collection is usually an empty `String`. |

Instance side of `WriteStream`:

| Message | What it does |
|---|---|
| `<< anObject` | Writes a string, a character, or any other object's `printString`. Answers the receiver. |
| `contents` | Answers a new collection of what has been written. |
| `cr` | Writes a carriage return. |
| `nextPut: e` | Writes one element and answers it. |
| `nextPutAll: aColl` | Writes every element of the collection and answers it. |
| `nl` | Writes a line feed. |
| `position` | Answers how many elements have been written. |
| `print: anObject` | Writes the object's `printString`. |
| `reset` | Returns to the start, so that later writes overwrite the existing contents. |
| `space` | Writes a space. |
| `tab` | Writes a tab. |

Internal methods, used by the class itself: `grow`, `growTo:`, `setOn:`.

## ReadWriteStream

### ReadWriteStream

- Superclass: `Object`.
- Instance variables: `collection`, `position`, `size`.
- Defined in: `31_readwritestream.mst`.

A `ReadWriteStream` reads and writes one collection through one position. `reset` returns to the start, so a program can write and then read what it wrote.

```smalltalk
| rw |
rw := ReadWriteStream on: String new.
rw nextPutAll: 'abc'.
rw reset.
rw next          "$a"
```

Class side of `ReadWriteStream`:

| Message | What it does |
|---|---|
| `on: aCollection` | Answers a stream over the collection, empty at the start. |
| `on: aCollection numElements: n` | Answers a stream over the collection whose first n elements are already its contents. |

Instance side of `ReadWriteStream`:

| Message | What it does |
|---|---|
| `<< anObject` | Writes a string, a character, or any other object's `printString`. |
| `atEnd` | Answers true when the position is at the end of what has been written. |
| `contents` | Answers everything written. |
| `contentsRemaining` | Answers what lies after the position. |
| `contentsWritten` | Answers what lies before the position. |
| `cr` | Writes a carriage return. |
| `do: aBlock` | Evaluates the block with each element after the position, and reads them. |
| `next` | Reads and answers the next element. At the end it signals an `Error`. |
| `nextPut: e` | Writes one element at the position. |
| `nextPutAll: aColl` | Writes every element of the collection. |
| `nl` | Writes a line feed. |
| `peek` | Answers the next element without reading it, or `nil` at the end. |
| `position` | Answers the position. |
| `position: p` | Sets the position. |
| `reset` | Returns to the start. |
| `size` | Answers how many elements have been written. |
| `skip: n` | Advances the position by n elements. |
| `space` | Writes a space. |
| `tab` | Writes a tab. |
| `upToEnd` | Reads and answers everything after the position. |

Internal methods, used by the class itself: `grow`, `setOn:`, `setSize:`.
