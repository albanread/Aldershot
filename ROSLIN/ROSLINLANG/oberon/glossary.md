# Glossary

**abstract**: a type that cannot have objects, although the types that extend it can. [Extending records](language/08-extending-records.md)

**base type**: the record that another record extends.

**bound procedure**: a procedure that belongs to a type. Other languages call it a method.

**collector**: the part of a program that finds objects that are not used any more.

**command**: a word that a button, a menu entry or a key sends to a window. [A first window](desktop/01-a-first-window.md)

**export**: to allow other modules to use something, by writing `*` or `-` after its name.

**guard**: `p(T)`, which asserts that p is a T, and causes a trap if it is not.

**import**: to use another module.

**module**: a named part of a program, in its own file.

**object**: what `NEW` creates.

**open array**: an array whose length is not part of its type, `ARRAY OF T`.

**predeclared**: available without an import.

**rider**: a position in a file, at which the file is read and written. [Files](library/03-files.md)

**trap**: the ending of a program that has done something it is not allowed to do.

**type of a file**: a number from 000 to FFF in hexadecimal that RISC OS keeps with each file, and that identifies the application it belongs to. [Documents](desktop/02-documents.md)

**untagged**: a record or array laid out as in C, which the collector does not know about.
