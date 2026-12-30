# M38 !Purlin, engineering calculations

!Purlin shows standard engineering calculations with a form, a result, a drawing and an explanation worked with the user's own numbers. This chapter specifies the program and the file that a calculation is. The design, with the reasons for it, is `docs/PURLIN.md`.

## 1. Purpose

A learner finds a calculation with no network, uses it, and learns from it. It is for learning and checking, and never the basis of a real design.

| Path | Content |
|---|---|
| `apps/purlin/Main,fd1` | The program, in WimpBASIC |
| `apps/purlin/Layout,a8b` | Its window and its save box |
| `apps/purlin/Calcs/` | The calculations, one file each |
| `apps/purlin/README.md` | How to write one. It is `Adding` in the application |
| `apps/purlin/purlin.mk` | How it is compiled, for a Mac and for each processor |

- A **calculation** is a text file in UTF-8: its head, a line `---`, and its explanation in Markdown.
- A **name** in a calculation is a symbol of letters, digits and underlines, with one value.

## 2. Context

```mermaid
flowchart LR
    U[the user] --> P["!Purlin"]
    C["!Purlin.Calcs, read-only"] --> P
    H["Choices.Purlin.Calcs, the user's own"] --> P
    P -->|"the sheet, as Markdown"| S["a file, where the user says"]
```

The program is compiled by rosbas and runs on [Declaritive](../key/K13-declaritive.md).

## 3. Behaviour

### 3.1 Reading

1. At the start, the title, category and words of each file are read, from the application and then from `Choices.Purlin.Calcs`. A file with no title is passed over. A second file with a title that is there already is passed over too.
2. The whole of a file is read each time that its calculation is chosen.
3. Each name in a formula is replaced with its place in an array. Any other word must be one of the functions in `known$`, and any other character one of the signs of arithmetic. If not, the calculation has no answer, and a message says what was found.

### 3.2 Working

At each change of a field, in this order: every field is read and compared with its limits; the checks are worked; the steps and results are worked from the top of the file down; the results, the notes, the explanation and the drawing are shown.

If a field or a check fails, words beside the field say why, the results are blank, and each value in the explanation is a question mark. An error of arithmetic gives a sentence, and never BASIC's own error.

### 3.3 The list and Find

1. With no words in Find and all categories chosen, the list has each category as a heading, with the number of its calculations, and they follow it by name.
2. Choosing a heading, or a category, shows that category's calculations alone.
3. Each word in Find must begin a word of the calculation's name, other words, category or description. Case, hyphens and other signs, and a final *s* on a word of four letters or more do not matter. If nothing is found so, the words are looked for inside words too.
4. The order is: those with every word in the name; those that need the other words; those that need the description or category.
5. Return in Find opens the first.

### 3.4 Units

The file's units are SI. In US customary units the fields and the results are multiplied by the unit's factor. So are the values in the drawing's labels. The formulas and the explanation stay in SI.

### 3.5 What is kept

Nothing is written but the sheet that the user saves, and a scrap file that is deleted as soon as the explanation has been read from it.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M38-R01 | The window, `!Help`, the guide and every saved sheet shall say that a real design needs a qualified engineer and the current code. | |
| M38-R02 | Each calculation shall be tested with at least three sets of numbers, against answers found by a method that is not the file's. | |
| M38-R03 | No input shall give an error of BASIC's, an infinite number or no response. Each shall give an answer or a reason in plain words. | |
| M38-R04 | A formula shall be able to do arithmetic only: no file, address, variable of the program or operating system call shall be within its reach. | |
| M38-R05 | A calculation shall be added by one file, with nothing compiled. | |
| M38-R06 | The words, examples and drawings shall be written for !Purlin. No table of a design code or a maker shall be in it. | |
| M38-R07 | It shall need no network. | |
| M38-R08 | A calculation shall be found by its category, by a word of its name or by another word for it, with no more than a hundred others in the way: a word shall be matched at the beginning of words, and the names that have it shall come first. | |

## 5. Tests

| Suite | What |
|---|---|
| `purlin` | The application, by its windows (R01 to R05 and R08): 1041 sets of numbers against `tests/purlin/cases.tab`, some 13 500 unwanted inputs, every sheet and drawing, finding, links, units, a user's own file and faults in it |

`tests/purlin/answers.py --check` says whether the table of answers is what the second methods give.

## 6. Limits

- 250 calculations; in each 8 inputs, 7 results, 40 names, 40 parts of a drawing and 250 lines of text.
- A line of the head has 255 characters at most. A longer line of text is read as several.
- The working is in SI units only.
