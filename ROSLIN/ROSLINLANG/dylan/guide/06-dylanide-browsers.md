# !DylanIDE: the browsers

A browser shows one item and what is related to it. A window can move from one item to another, and Back and Forward step through what it has shown.

## A class

![The browser of square, with its subclass tile selected](../pictures/class-browser.jpg)

Double-click a class in the project's window, or type a class's name in the field of any class browser and press Return.

The left side lists the classes related to this one:

| Heading | Contains |
|---|---|
| Precedence | The class and all it inherits from, in the order in which methods are searched for |
| Subclasses | The classes below it |
| Superclasses | The classes above it, and those above them |

Click one to see its slots and methods on the right. Double-click one to open its own browser. Show its classes here, in the menu, makes the window show that class instead.

The right side lists its slots, with their types, their keywords for `make` and their initial values. Below are the methods that accept an object of the class, grouped under their generic functions. Those marked "direct" are written for this class, and "from" names the class that another is written for. "next" is the method that `next-method()` calls.

| Choice | Adds |
|---|---|
| Inherited | What it inherits from its superclasses |
| From other libraries | Methods that other libraries define for it |

## A generic function

![The generic function area, applied to a tile](../pictures/generic-browser.jpg)

This browser lists the methods, and after each the one that `next-method()` calls.

To see what a call would do, type the classes of the arguments in Apply to, separated by commas, and press Return. The method that would be called is listed first, then those that `next-method()` would reach, then those that do not apply to such arguments. "perhaps" marks a method that depends on the object itself, which only the program can tell. All methods shows them all again.

Next method moves from the selected method to the one that its `next-method()` calls.

Methods that a program defines on an operator are listed with a backslash, such as `\+`.

## Uses

F7, or Find uses in a menu, shows on the left the definitions that use this one, and on the right those it uses.

![What uses the method area: main calls it, in line 4](../pictures/uses.jpg)

How shows what is done with it: calls, sets, makes, takes, inherits, or only names. Open a row to see the uses of that definition.

A method is called through its generic function, so the uses of a method are those of the function. Macros are not examined, and `a + b` is not counted as a use of `+`.

## Find

F3 finds definitions by part of their names, as you type it. Return opens the selected definition, or the first. In the libraries too also searches the language's own libraries.

![The definitions with "are" in their names](../pictures/find.jpg)
