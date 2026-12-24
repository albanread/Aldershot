# Text editing model

The IDE's code panes keep their text in these classes. A `Rope` is a document held as a balanced tree of string pieces that is never changed. Instead, an edit answers a new rope that shares every piece it did not touch. A `TextBuffer` holds the current rope and the earlier ones, which makes undo and redo a matter of returning to an older rope. An `EditorSession` adds a caret and handles key presses. A program can use them for any large text that it edits often.

```smalltalk
| r buf |
r := Rope fromString: 'hello world'.
(r insert: 'big ' at: 7) asString.     "'hello big world'"
r asString.                            "still 'hello world'"
buf := TextBuffer on: 'one'.
buf insert: ' two' at: 4.
buf asString.                          "'one two'"
buf undo.
buf asString                           "'one'"
```

Positions in these classes count from 1, as a string's indices do. `insert:at:` inserts the new text so that it begins at the position, and `delete:to:` deletes the characters from the first position to the second inclusive.

### Rope

- Superclass: `Object`.
- Defined in: `60_editor.mst`.

Class side of `Rope`: `balancedFrom:from:to:`, `empty`, `fromString:`, `leafMax`.

Instance side of `Rope`: `asString`, `at:`, `balanced`, `collectLeavesInto:`, `concat:`, `copyFrom:to:`, `delete:to:`, `depth`, `insert:at:`, `isEmpty`, `isLeaf`, `lineCount`, `lineOfOffset:`, `linesFrom:to:`, `newlines`, `newlinesBefore:`, `offsetAfterNewline:`, `offsetOfLine:`, `plainConcat:`, `putOn:`, `size`, `splitAt:`.

### RopeLeaf

- Superclass: `Rope`.
- Instance variables: `str`, `nl`.
- Defined in: `60_editor.mst`.

A rope node that holds one piece of text.

Class side of `RopeLeaf`: `on:`.

Instance side of `RopeLeaf`: `at:`, `collectLeavesInto:`, `depth`, `isLeaf`, `newlines`, `newlinesBefore:`, `offsetAfterNewline:`, `putOn:`, `setString:`, `size`, `splitAt:`, `str`.

### RopeBranch

- Superclass: `Rope`.
- Instance variables: `left`, `right`, `weight`, `leftNls`, `size`, `newlines`, `depth`.
- Defined in: `60_editor.mst`.

A rope node with two children, which records its length and its number of line feeds.

Class side of `RopeBranch`: `left:right:`.

Instance side of `RopeBranch`: `at:`, `balancedIfDeep`, `collectLeavesInto:`, `depth`, `newlines`, `newlinesBefore:`, `offsetAfterNewline:`, `putOn:`, `setLeft:right:`, `size`, `splitAt:`.

### TextBuffer

- Superclass: `Object`.
- Instance variables: `root`, `undo`, `redo`.
- Defined in: `60_editor.mst`.

Class side of `TextBuffer`: `empty`, `on:`.

Instance side of `TextBuffer`: `asString`, `canRedo`, `canUndo`, `commit:`, `delete:to:`, `insert:at:`, `lineCount`, `redo`, `rope`, `setString:`, `size`, `undo`.

### EditorSession

- Superclass: `Object`.
- Instance variables: `buffer`, `cursor`.
- Class variables: `Current`.
- Defined in: `60_editor.mst`.

Class side of `EditorSession`: `current`, `openOn:`.

Instance side of `EditorSession`: `backspace`, `cursorOffset`, `deleteForward`, `documentString`, `handleCommand:`, `handleKey:at:`, `insertString:`, `lineCount`, `render`, `replaceFrom:length:with:`, `setString:`, `size`.
