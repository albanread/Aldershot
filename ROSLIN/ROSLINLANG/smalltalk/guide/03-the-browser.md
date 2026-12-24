# The Browser

The Browser shows the source of every class in the system and lets you change it while the system runs. When you accept a method, it is compiled immediately, every object of the class uses it from the next message, and it is kept in your layer.

## The window

The Browser has three lists across the top, a bar of controls, and a code pane:

| Part | What it holds |
|---|---|
| Packages | Each file of the world's sources, the BOX layer's files, `changes` for what you have filed in, and a package for each program file filed in |
| Classes | The classes of the chosen package |
| Methods | The chosen class's selectors. A star marks a method your layer changes |
| Class side | When ticked, the methods list shows the class-side methods |
| Accept, Senders, Implementors, Versions | Buttons, described below |
| The status text | What the Browser last did, or what to choose next |
| The code pane | The chosen method's source |

Choose a package, then a class, then a method, and its source appears in the code pane.

## Changing a method

1. Choose the method, and edit its source in the code pane.
2. Press Ctrl-S, or click Accept.

The method is compiled. If it does not compile, the status text and the Transcript show the compiler's message, and nothing changes. If it does, it replaces the old method in the running system and is kept as a new version in your layer.

To add a method, choose the class, write the whole method (its pattern and body) in the code pane, and accept it.

```smalltalk
squaredPlusOne
    ^self * self + 1
```

The code pane shows the method alone, that is, its pattern and the statements of its body, without the surrounding class definition.

## The menu

| Item | What it does |
|---|---|
| Accept ^S | Compiles and keeps the source in the code pane |
| Class definition | Shows the chosen class's definition: its superclass, instance variables and class variables |
| Senders | Opens a list of the methods that send the chosen method's selector |
| Implementors | Opens a list of the classes that define the chosen selector |
| Versions | Opens the chosen method's versions |
| Back to shipped | Restores the method as the world ships it, as a new version |
| Your changes | Opens the list of your changes |
| Workspace | Opens a Workspace |
| Restart | Restarts the engine |

A Senders or Implementors window lists the methods it found. Choose one to see its source, which you can change and accept there as in the Browser.

## A class's variables

A running Smalltalk cannot change a class's instance variables or its superclass, because its objects are laid out according to the definition they were created with. What happens when you accept a definition that changes them depends on whose class it is:

| Class | What happens |
|---|---|
| A class of yours, kept in your layer | The new definition is kept, and the class has its new shape when Smalltalk next starts. Methods that use a new variable can be accepted after the restart. A program run with `*Smalltalk` has the new shape immediately |
| A class of a program file filed in | The file's definition is changed. `*Smalltalk` runs it with the new shape immediately, and the IDE has it after a Restart and File it in |
| A class of the world | Refused, since the world's methods rely on its variables. Define a subclass to add variables |

Class variables can be added at any time.

## Versions

Versions opens a window of the chosen method's versions, newest first, with the method as the world ships it last. Choose one to see its source. Tick Differences from shipped to see what it changes, as lines marked `-` for the shipped text and `+` for yours.

| Button | What it does |
|---|---|
| Use this one | Makes the chosen version current again, as a new version |
| Back to shipped | Restores the shipped method, as a new version |

Neither button loses anything, because each creates a new version, which can be reverted in turn. When Back to shipped is used on a method that the world does not ship, the method is removed when Smalltalk next starts.

## Your changes

Your changes, in the Browser's menu or the icon bar menu, lists every item your layer changes, latest first. Choose one to see it.

| Control | What it does |
|---|---|
| Versions | Opens the chosen method's versions |
| Back to shipped | Restores the chosen method as shipped |
| Checkpoint | Names the current state of your layer by the date and time |
| Go back to | Chooses a checkpoint |
| Go back | Restores every item changed since the chosen checkpoint to the text it had then |
| Restart | Restarts the engine to apply what Go back changed |

[Your world](04-your-world.md) describes the layer itself.
