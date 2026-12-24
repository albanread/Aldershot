# The IDE's classes

The Workspace, the Browser, the Transcript, the Inspector, the version windows and the program runner are written in Smalltalk, in the BOX layer's files `00_shells.mst` to `05_run.mst` and ROSLIN's `06_roslin.mst`. They are ordinary classes, so the Browser shows them and a program can use them. This chapter describes each one, and [the Workspace](../guide/02-the-workspace.md) and [the Browser](../guide/03-the-browser.md) describe how to use the tools.

## The loop

### BoxStart

- Superclass: `Object`.
- Defined in: `00_shells.mst`, `05_run.mst`.

`BoxStart run`, from `start.mst`, is the first thing the engine runs after the world is compiled. It says hello, waits for the session and the start line, compiles your changes over the world, and then runs `BoxIde run` or `BoxRun run:`.

Class side of `BoxStart`: `awaitStart`, `run`.

### BoxIde

- Superclass: `Object`.
- Class variables: `Windows`, `Focus`, `Quit`, `Transcript`, `InTranscript`, `Pending`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

The IDE's loop and its error reporting. `BoxIde serveUntil:` reads the front end's lines one at a time and passes each to its window. When no line arrives for 200 milliseconds, it ticks the windows and shows waiting Transcript text. An error raised while a line is handled is shown in the Transcript, and the loop continues.

#### evaluate:

```smalltalk
BoxIde evaluate: aString
```

Runs source text as Do it runs it, through `Worker primEvalDoit:`, and answers its value, a compile error's text, or a `BoxIdeError` with the error's text and the part of the stack down to the Do it.

```smalltalk
(BoxIde evaluate: '3 + 4').           "7"
(BoxIde evaluate: 'nil foo') text     "'does not understand foo'"
```

Class side of `BoxIde`: `anyOpen`, `benchmarks`, `doItPartOf:`, `evaluate:`, `focus:`, `forget:`, `openTool:`, `report:`, `reportError:`, `run`, `serveUntil:`, `take:`, `window:is:`, `windows`.

### BoxIdeError

- Superclass: `Object`.
- Instance variables: `text`, `trace`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

The failure of a Do it. `text` answers the error's text and `trace` answers the stack.

Instance side of `BoxIdeError`: `printString`, `text`, `text:`, `trace`, `trace:`.

### BoxRun

- Superclass: `Object`.
- Class variables: `Arguments`, `Path`.
- Defined in: `00_shells.mst`, `05_run.mst`.

Runs a program for `*Smalltalk`. `BoxRun arguments` answers the command's arguments after the file name, as an `Array` of strings, `BoxRun path` answers the file's Linux path, and `BoxRun leafName` answers the file's name. [Running programs](../guide/05-running-programs.md) describes the steps.

Class side of `BoxRun`: `arguments`, `end`, `fail:`, `failed:`, `isSignalling:`, `leafName`, `mainClassIn:`, `path`, `run:`, `startOf:`, `whereOf:`.

### BoxLayer

- Superclass: `Object`.
- Class variables: `Dir`, `Safe`, `Notes`.
- Defined in: `00_shells.mst`, `05_run.mst`.

Compiles your changes over the world as the engine starts, and keeps the notes it has for the Transcript.

Class side of `BoxLayer`: `failed:`, `isSafe`, `load`, `nameOf:`, `note:`, `notes`, `putOver`, `report`.

## The tools

### BoxWorkspace

- Superclass: `Object`.
- Instance variables: `id`, `tool`, `editor`, `saveBox`, `bindings`, `path`, `loaded`.
- Class variables: `Count`, `Current`, `All`.
- Defined in: `00_shells.mst`, `04_tools.mst`, `06_roslin.mst`.

A Workspace, consisting of a code pane, its menu, its variables and the file it was loaded from. `BoxWorkspace openWith: aString` opens one containing the text.

```smalltalk
BoxWorkspace openWith: '3 + 4'
```

Class side of `BoxWorkspace`: `bindings`, `fileChanged:`, `leafOf:`, `openFile:`, `openWith:`, `welcome`.

Instance side of `BoxWorkspace`: `bindings`, `doIt`, `evaluate:`, `event:value:`, `fileChanged:`, `fileIn`, `inspectIt`, `load:`, `path:loaded:`, `printIt`, `runIn:`, `savedAs:`, `setUp:title:`, `text`, `undeclaredIn:`, `wrap:names:`.

### BoxTranscript

- Superclass: `Object`.
- Class variables: `Tool`, `Editor`, `Held`, `Busy`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

The Transcript window. Text shown while it is busy is held and drawn later.

Class side of `BoxTranscript`: `event:value:`, `flush`, `open`, `show:`.

### BoxBrowser

- Superclass: `Object`.
- Instance variables: `id`, `tool`, `editor`, `packages`, `package`, `classes`, `klass`, `side`, `selectors`, `selector`, `status`, `changed`.
- Class variables: `Count`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

The class Browser. `BoxBrowser open` opens one.

Class side of `BoxBrowser`: `accept:in:`, `keepShape:`, `open`, `wroteInto:`.

Instance side of `BoxBrowser`: `accept`, `acceptDefinition:`, `backToShipped`, `caretToError:lines:`, `chooseClass:`, `choosePackage:`, `chooseSelector:`, `event:value:`, `isDefinition:`, `lines:`, `list:label:value:options:`, `listOf:`, `methodChanged`, `openVersions`, `refreshChanged`, `selectorOptions`, `setUp`, `showDefinition`, `spec`.

### BoxMethodList

- Superclass: `Object`.
- Instance variables: `id`, `tool`, `editor`, `title`, `entries`, `chosen`, `status`.
- Class variables: `Count`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

A window of methods, such as the senders or implementors of a selector, with the chosen one's source, which can be accepted there.

Class side of `BoxMethodList`: `of:selector:`.

Instance side of `BoxMethodList`: `accept`, `entryNamed:`, `event:value:`, `nameOf:`, `setVerb:selector:`, `spec`.

### BoxInspector

- Superclass: `Object`.
- Instance variables: `id`, `tool`, `editor`, `object`, `names`, `values`, `chosen`.
- Class variables: `Count`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

An Inspector, which shows an object's fields and the chosen one's value. `BoxInspector on: anObject` opens one.

Class side of `BoxInspector`: `on:`.

Instance side of `BoxInspector`: `event:value:`, `gather`, `setObject:`, `show:`, `spec`, `titleOf:`, `valueOf:`.

### BoxVersions

- Superclass: `Object`.
- Instance variables: `id`, `tool`, `editor`, `klass`, `side`, `selector`, `entries`, `chosen`, `status`, `diff`, `browser`.
- Class variables: `Count`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

The versions of one method, newest first, with the method as shipped.

Class side of `BoxVersions`: `on:side:selector:browser:`.

Instance side of `BoxVersions`: `changed:`, `chosenNumber`, `event:value:`, `gather`, `labelOf:`, `query:`, `setClass:side:selector:browser:`, `show`, `spec`, `title`.

### BoxChanges

- Superclass: `Object`.
- Instance variables: `id`, `tool`, `editor`, `entries`, `chosen`, `status`, `checkpoint`, `names`.
- Class variables: `Count`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

Your changes, newest first, with checkpoints.

Class side of `BoxChanges`: `open`.

Instance side of `BoxChanges`: `again:`, `entry`, `event:value:`, `gather`, `labelOf:`, `nameOf:`, `setUp`, `show`, `spec`.

### BoxHistory

- Superclass: `Object`.
- Defined in: `00_shells.mst`, `04_tools.mst`.

The questions the version windows ask the engine.

Class side of `BoxHistory`: `revert:side:selector:`, `tab`, `use:class:side:selector:`.

## The code pane

### BoxEditor

- Superclass: `Object`.
- Instance variables: `buffer`, `slot`, `caret`, `anchor`, `top`, `left`, `size`, `cw`, `lh`, `asc`, `margin`, `width`, `height`, `readOnly`, `commands`, `fg`, `bg`, `selBg`, `caretColour`, `dragging`, `goal`, `onChange`, `colouring`, `paintState`.
- Defined in: `00_shells.mst`, `03_editor.mst`.

The code pane of the Workspace, the Browser and the Transcript. It draws its text into a slot with the `Box` primitives, a line at a time, colours Smalltalk syntax, and handles the keys, the pointer, the clipboard and undo. `onKey: code do: aBlock` assigns a key its own action, as the Workspace does for Ctrl-D, Ctrl-P and Ctrl-G.

Class side of `BoxEditor`: `on:`, `spaces:`.

Instance side of `BoxEditor`: `afterEditFrom:lines:`, `append:`, `backspace`, `caret`, `changed`, `colourable`, `colouring:`, `column:`, `copySelection`, `deleteForward`, `deleteSelection`, `expandTabs:`, `fontSize:`, `handle:`, `hasSelection`, `indentOf:`, `insert:`, `key:`, `lineCount`, `lineEnd:`, `lineOf:`, `lineText:`, `measure`, `moveTo:extend:`, `offsetAtX:y:`, `offsetOfLine:column:`, `onChange:`, `onKey:do:`, `paintLinesFrom:to:`, `paintText:y:`, `readOnly:`, `redo`, `redraw`, `redrawFrom:to:`, `resized`, `rope`, `runsOf:from:`, `scrollBy:`, `scrollToCaret`, `selectAll`, `selectedText`, `selectionOrLine`, `selectWordAt:`, `selStart`, `selStop`, `setText:`, `size`, `slot`, `slot:`, `stateAtLine:`, `text`, `text:`, `undo`, `vertical:extend:`, `visibleColumns`, `visibleLines`.
