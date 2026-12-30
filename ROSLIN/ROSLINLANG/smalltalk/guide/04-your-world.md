# Your world

Most Smalltalk systems keep their state in an image, a file holding every object. This one does not. The world is the set of class sources that ship inside `!Smalltalk`, and the engine compiles them each time it starts. What you change is kept separately, in your layer, and compiled over them at each start. An update of ROSLIN replaces the world and leaves your layer untouched.

```mermaid
flowchart TD
    W["world/world.list: the library, 94 files"] --> C["The engine compiles them in order"]
    B["boxworld/box.list: the IDE and the link to ROSLIN"] --> C
    C --> L["Your layer: Choices.Smalltalk.Changes"]
    L --> R["Each item compiled over the world, class definitions first"]
    R --> S["BoxStart run: the IDE or a program"]
```

## The layer

### Changes

Your layer is the file `Changes` in `Choices.Smalltalk` in your Home. Its full name is `<Choices$Write>.Smalltalk.Changes`, which is `$ROSLIN_HOME/Choices/Smalltalk/Changes,ffd` as a Linux path. It is an SQLite database, and it holds:

- every method you accept in the Browser, a version at a time;
- every class and method in a text filed in from a Workspace without a file;
- the definitions of your classes, including any new shape that waits for a restart;
- your checkpoints.

No version overwrites another, so any earlier one can be restored (see [versions](03-the-browser.md#versions)). Each version records the text of the shipped method it was made over.

`!Smalltalk` itself is never written to, because on a ROSLIN machine it is part of the read-only system.

## What happens at each start

1. The engine compiles the world, then the BOX layer.
2. It opens your layer.
3. It compiles each of your items over the world, as Accept does, with the class definitions first.
4. An item that does not compile is omitted, and the Transcript names it and gives the reason: `Account>>deposit: is left out: ...`. The rest are still compiled, and the Transcript reports how many did not compile.
5. A method whose shipped text has changed in a new release since you changed it is used as you changed it, and the Transcript reports `... has been changed in this release of Smalltalk since you changed it: your version is the one in use.`

A start that changes nothing leaves the Transcript closed.

## The world as shipped

There are three ways to run without your changes:

| Way | For how long | What happens to your changes |
|---|---|---|
| Hold Shift as `!Smalltalk` starts | This session | Kept, and used again at the next start. What you accept is still kept |
| `*Smalltalk -base FILE` | One program run | Untouched |
| World as shipped, in the icon bar menu | Until you rename the file back | The file is renamed `Changes-old`, and the engine starts again with an empty layer |

World as shipped discards nothing. To restore your changes, quit Smalltalk and rename `Changes-old` to `Changes`. A second World as shipped replaces the earlier `Changes-old`. If there are no changes to set aside, it reports `The world is as shipped: there are no changes of yours to put by.`

## What is not kept

- Statements filed in are run but not kept. Only classes and methods are kept.
- A Workspace's text is kept only by Save as. Should `!Smalltalk` stop before you save it, the text is offered to you at the next start.
- A program file's classes, filed in from a Workspace with that file, belong to the file. Accepted methods are written into the file and kept as its versions, not applied over the world.
- Workspace variables and the objects you made last only for the session.

A layer that holds no change at all is removed when Smalltalk quits, with its directory if that is then empty, so running a program leaves nothing in your Choices.
