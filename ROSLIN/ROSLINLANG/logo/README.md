# Logo

Logo is a language in which a beginner draws a star in the first minute, and which is still a whole language once the star is not enough. Its turtle moves forward and turns, leaving a line. Behind the turtle are words and lists, procedures that are data, and recursion that costs nothing. ROSLIN provides it as `!Logo`, which compiles each line to machine code as it is typed.

## Where it comes from

Logo was created in 1967 by Wally Feurzeig, Seymour Papert and Cynthia Solomon, for children to think with. It took its lists from Lisp. The turtle came soon after, first as a robot on the floor. ROSLIN's Logo follows Berkeley Logo (UCBLogo), the fullest of the Logos that people still use, so programs and books written for UCBLogo also apply to this one. It is a new implementation, written for ROSLIN. It also has several turtles, as Acornsoft's Logo for the BBC Micro had. [Differences](appendix/02-differences.md) lists what is added and what is missing.

## A first picture

Click on `!Logo`'s icon, and type this at the `?`:

```logo
? repeat 5 [forward 100 right 144]
```

The turtle draws a star. [First steps](guide/02-first-steps.md) continues from here, and the Examples menu has thirty-one programs to run.

## How this manual is arranged

Using Logo covers `!Logo` and the turtle. The language reference describes how Logo is read and run. Primitives by subject describes what it can do, and RISC OS and ROSLIN covers files, pictures and sound, and programs with windows of their own. The appendices list the messages, the differences from other Logos, and every primitive by name. The [glossary](glossary.md) explains the words.

In the examples, what you type comes after `?`, or after `>` within a procedure. The other lines are what Logo prints. Every example has been run.

### Using Logo

- [The Logo window](guide/01-the-window.md): its parts, its menu and its keys.
- [First steps](guide/02-first-steps.md): the turtle, and your first procedures.
- [The examples](guide/03-examples.md): what you can run and read.
- [Keeping your work](guide/04-keeping-your-work.md): saving, loading and editing.

### Language reference

- [Words and lists](language/01-words-and-lists.md).
- [Procedures](language/02-procedures.md): `to`, inputs and results, and how a line is read.
- [Variables](language/03-variables.md): names, what can see them, and properties.
- [Choosing and repeating](language/04-control.md): also templates, recursion and errors.
- [Arrays and macros](language/05-arrays-and-macros.md).

### Primitives by subject

- [The turtle](library/01-the-turtle.md): moving, turning and asking.
- [Pens and colours](library/02-pens-and-colours.md): also filling, and writing on the picture.
- [Several turtles](library/03-several-turtles.md).
- [Numbers](library/04-numbers.md).
- [More on words and lists](library/05-more-words-and-lists.md).
- [Reading and printing](library/06-reading-and-printing.md): the window, and files.
- [The workspace](library/07-the-workspace.md): examining its contents, and tracing.

### RISC OS and ROSLIN

- [Files, pictures and sound](riscos/01-files-pictures-and-sound.md): also the `*Logo` command.
- [Windows and applications](riscos/02-windows-and-applications.md): desktop programs in Logo, and `!LogoIDE`.

### Appendices

- [Error messages](appendix/01-error-messages.md).
- [Differences](appendix/02-differences.md) from UCBLogo and the Acorn Logos.
- [The primitives](appendix/03-primitives.md) by name.
