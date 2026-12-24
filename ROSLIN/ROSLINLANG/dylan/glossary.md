# Glossary

This glossary explains the terms used in this manual. Each entry refers to the chapter that has more detail.

## A to C

**Abstract class.** A class that exists only to be a superclass. Calling `make` on it is an error. See [Classes and objects](language/05-classes.md#words-before-class).

**Applicable method.** A method whose parameters fit the arguments of a call. See [Generic functions and methods](language/06-generic-functions.md).

**Body.** Expressions separated by `;` and evaluated in order. Its value is that of the last. See [Variables and expressions](language/02-variables-and-expressions.md#begin).

**Browser.** A window of `!DylanIDE` that shows a class, a generic function or the uses of a definition. See [The browsers](guide/06-dylanide-browsers.md).

**Class.** The kind of an object. It determines which slots the object has, and which methods accept it. See [Classes and objects](language/05-classes.md).

**Class precedence list.** A class and all the classes it inherits from, nearest first. See [Several superclasses](language/05-classes.md#several-superclasses).

**Closure.** A function that uses variables from the place where it was created, and keeps them. See [Functions as values](language/04-functions.md#functions-as-values).

**Collection.** An object that contains other objects, called its elements. See [Collections](library/04-collections.md).

**Collector.** The part of a program that reclaims the memory of objects when nothing refers to them. See [Memory](riscos/01-building-a-program.md#memory).

**Condition.** An object that describes what went wrong, or something else worth reporting. See [Conditions and errors](language/08-conditions.md).

## D to K

**Declaritive.** ROSLIN's library for windows that are described in text. See [Windows](riscos/02-windows.md).

**Definition.** A form that begins with `define`. Definitions are what `!DylanIDE` shows and changes.

**Deque.** A sequence whose elements can be added and removed at both ends. See [Deques](library/05-kinds-of-collection.md#deques).

**Exit function.** The function that `block (NAME)` creates, which leaves the block when it is called. See [Leaving early](language/03-control.md#leaving-early).

**Generic function.** A function with several methods, of which a call runs the one that fits its arguments most closely. See [Generic functions and methods](language/06-generic-functions.md).

**Getter.** The function that reads a slot. It has the slot's name.

**Handler.** A function that is called when a condition of a class is signalled. See [let handler](language/08-conditions.md#let-handler).

**Header.** The lines at the top of a file, such as `Module: hello`, up to a blank line. See [The header of a file](language/01-lexical-structure.md#the-header-of-a-file).

**Inspector.** The window of `!DylanIDE` that shows the contents of an object. See [The inspector](guide/07-dylanide-listener.md#the-inspector).

**Instance.** An object of a class, or of one of its subclasses.

**Keyword.** A name with a colon before an argument, as in `size: 3`. See [#key](language/04-functions.md#key).

## L to R

**Library.** A program, or a part of one that others can use. See [Libraries and modules](language/10-libraries-and-modules.md).

**LID.** A text file that names the files of a library. See [Several files](language/10-libraries-and-modules.md#several-files).

**Listener.** The window of `!DylanIDE` in which expressions are evaluated in the running program. See [The listener](guide/07-dylanide-listener.md).

**Macro.** A form that a program adds to the language. See [Macros](language/09-macros.md).

**Method.** One of the bodies of a generic function. It is also a function without a name, created by `method`. See [Functions](language/04-functions.md#method).

**Module.** A set of names. See [Libraries and modules](language/10-libraries-and-modules.md).

**Project.** The unit that `!DylanIDE` opens, which is a library or a single file. See [Projects](guide/05-dylanide-projects.md#projects).

**Reference.** A small file that names a definition. See [References](guide/05-dylanide-projects.md#references).

**Restart.** A condition that offers a way to continue after an error. See [Going on after an error](language/08-conditions.md#going-on-after-an-error).

## S to Z

**Sealed.** Describes a class or a function that other libraries may not extend. See [Sealing](language/06-generic-functions.md#sealing).

**Sequence.** A collection whose elements are ordered, and numbered from 0. See [Collections](library/04-collections.md).

**Setter.** The function that `:=` calls. Its name ends with `-setter`. See [Assignment](language/02-variables-and-expressions.md#assignment).

**Signal.** To pass a condition to its handlers. See [Conditions and errors](language/08-conditions.md).

**Slot.** A place in an object for a value. See [Slots](language/05-classes.md#slots).

**Stretchy vector.** A vector that grows. See [Stretchy vectors](library/05-kinds-of-collection.md#stretchy-vectors).

**Symbol.** A name used as a value, such as `#"red"`. See [Symbols](library/03-characters-and-strings.md#symbols).

**Type.** The set of objects that a variable, a parameter or a slot may hold. See [Types](language/07-types.md).
