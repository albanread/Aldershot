# M44a !Trammel's stencils

This chapter gives the form of a stencil, and lists every symbol that [!Trammel](M44-trammel.md) has. The symbols themselves are files, in `M44-trammel/stencils/`, and the pictures here are drawn from those files.

## 1. Purpose

A **stencil** is a file of **symbols** and of kinds of line. A symbol says how a shape is drawn at any size, where connectors join it, which words it has, and which properties of its own it has.

| Path | Content |
|---|---|
| `M44-trammel/stencils/` | The stencils |
| `M44-trammel/sheets/` | A picture of each, made by `M44-trammel/tools/make_sheets.py` |
| `M44-trammel/tools/make_sheets.py` | Makes the pictures and section 4 of this chapter, and checks every symbol |

A symbol is drawn by rule and is not a picture that is stretched. A cache can say how many ways it has, a register has the fields it is given, and corners and line widths stay the same at every size that has room for them.

## 2. The form of a stencil

A stencil is a text file in JSON, of type &A94. Lengths are in millimetres, and angles are in degrees.

```json
{"trammel-stencil": 1, "id": "processor", "name": "Processors", "group": "Computers", "about": "Inside a processor.",
 "symbols": [
  {"id": "cache", "name": "Cache", "size": [24, 12],
   "look": {"fill": "@green", "line": "@green.deep"},
   "props": [{"id": "holds", "name": "Size", "kind": "text", "value": "64 KB"},
             {"id": "ways", "name": "Ways", "kind": "count", "value": 4, "from": 0, "to": 64}],
   "points": "sides",
   "art": [{"rect": "0 0 w h", "round": 0.5}, {"path": "M 1.8 0 V h"}],
   "text": [["main", "2.4 0.6 w-3 h/2", "Cache", "centre middle bold"]]}],
 "lines": [{"id": "path", "name": "Data path", "look": {"width": 0.6, "end": "arrow"}}]}
```

The groups of our own stencils are Basic, Processes, Computers, Networks, Software, Planning and Engineering. A user's stencil may have any, and one with none is under Mine.

A stencil may also have `next`, before its symbols: lists of the symbols that commonly come after one another, as `[["step", "decision", "document"]]`. A click on a ring offers the others of the list that the shape's symbol is in, or of the first list if it is in none. `make_sheets.py` checks the names.

### 2.1 A symbol

| Key | Meaning |
|---|---|
| `id`, `name` | The name in files, and the name that is shown |
| `find` | More words by which Find in all stencils finds it |
| `size` | Width and height when it is first dropped |
| `least` | The smallest width and height that it is worked out for, below. Half of `size` if it is not given |
| `keep` | The width and height keep their proportion |
| `look` | The style that it starts with. A shape's own style comes first |
| `props` | Its own properties, below |
| `let` | Names for sums that are used more than once |
| `points` | The connection points: `sides`, `ends`, `top`, `none`, or a list |
| `body` | The part that `sides` refers to, where the words are outside the picture |
| `holds` | The part that holds other shapes, which makes it a container |
| `through` | Connectors may cross it, as they do a heading |
| `art` | The drawing, below |
| `text` | The places for words: a name, a rectangle, the first words, and how they are placed |
| `of`, `set` | It is another symbol of the same stencil, `of`, with some properties set |

A connection point is a name, two sums for its place and the direction in which a line leaves it. A fifth part repeats it: `["l{i}", "0", "h*(i-.5)/pins", "left", ["i", "1", "pins"]]` is one point for each pin.

**A small shape.** An edge that is 4 mm from the side of a symbol has no room in a shape 6 mm wide. So when a shape is smaller than `least` in either direction, its sums are worked out for a shape that is as many times larger as it takes, and the drawing, the connection points, the places for words and the grips are then made smaller by as much. Lines keep their width. The words keep the size of the look if the symbol has one place for words and none in its drawing, so that a small shape can still be read. With several, they would lie in a heap, so they are made smaller with the rest, unless the shape or its style says a size of its own. A property that is a `length` stays that length. The user's own connection points stay where they were put. A symbol that tells its own size, as a room tells how many metres wide it is, has a `least` of `[0, 0]`, which is never.

### 2.2 The properties of a symbol

| Kind | In the pane | In the file |
|---|---|---|
| `count` | A number with arrows, `from` and `to` | A whole number |
| `length` | A number with a unit | Millimetres |
| `percent` | A slider and a number | 0 to 100 |
| `text` | A field | Words |
| `choice` | A menu | One of `choices` |
| `tick` | A tick | true or false |
| `colour` | A colour | `@name` or `#rrggbb` |
| `letters` | A field | Words that are used one letter at a time |
| `list` | A table, with a row for each | A list of rows, with the named `columns` |

`handle` puts a violet grip on the shape, and dragging it changes the property. It has a place, as two sums, and the direction in which the grip moves when the value grows: `["w-head", "0", "left"]`. !Trammel finds the value that puts the grip under the pointer, so the sum may be any that only rises or only falls. A list with `divides` of `w` or `h` has a grip between each two rows, across or down, as the fields of a register have. It takes from one row what it gives to the next.

A column has `id`, `name`, `kind`, a first `value`, and `choices` for a choice. A cell of a choice may also be empty, for nothing chosen. With `adds`, the values of the column are added up: `r.NAME_before` is the sum of the rows before the row `r`, and `LIST_NAME` is the sum of all.

### 2.3 The drawing

| Part | Meaning |
|---|---|
| `rect` | `x y w h`, and `round`, the radius of its corners. It is left out if it has no width or height |
| `oval` | `x y w h` of the box round it |
| `path` | The letters `M L H V C S Q T A Z` of an SVG path, always capitals, with a sum for each number. The things in it are parted by spaces, so a sum has none |
| `for`, `begin`, `finish` | With `path`: the path is `begin`, then `path` once for each turn of `for`, then `finish` |
| `words` | Words, with `at` for their place, `align` (`left`, `centre`, `right`; first `centre`), `size` in mm (first 2.6), `bold`, `mono` for a font of one width, and `turn` in degrees. `at` is on the middle line of the letters |
| `each` | Its `art` is drawn once for each turn. `let` in it gives names to sums for that turn |
| `when` | It is drawn if a sum is true |

Any part may have `fill`, `line`, `width` (times the line's width of the shape's look, first 1), `dash` (lengths in mm, in place of the look's) and `cap` (`flat`, or else round).

A **turn** is given as `["i", "1", "pins"]`, for a name that goes from one whole number to another, or as `["r", "rows"]`, for each row of a list. In the second, `i` is the number of the row from 0, `last` is true for the last row, `before` is the row before it, and `r.name` is the column `name` of the row.

`fill` and `line` in a part name a **role**, so that a symbol follows the style of its shape and the document's colours. The roles are:

| Role | Colour |
|---|---|
| `fill`, `line` | The look's |
| `none` | None |
| `paper` | White |
| `shade` | The fill with 16 parts in 100 of the line's colour |
| `soft` | The fill with 45 parts in 100 of the line's colour |
| `tint` | The fill with 55 parts in 100 of white |

A colour of the document, such as `@blue`, may be used where the symbol needs one of its own.

A **place for words** in `text` has a name, its box as four sums, the first words, and how they are placed: `left`, `centre` or `right`, `top`, `middle` or `bottom`, and any of `bold`, `italic`, `small` (85 parts in 100 of the size) and `up` (turned to be read from the right). A fifth part is a turn, and then the name has the turn in it, as `row{i}`.

In words and in names, `{sum}` is the value of the sum, `{=title}` is a field of the document, and everything else is itself.

A sum has numbers, words in single quotes, names, `+ - * / // %`, comparisons, `and`, `or`, `not` and the functions `min`, `max`, `floor`, `ceil`, `abs`, `sin`, `cos`, `len`, `hex` and `if`. `//` rounds down, angles are in degrees, and `if(test,a,b)` works out only the one that it needs. `w` and `h` are the shape's width and height, and every property is a name. It has nothing else: a stencil cannot open a file, run a program or repeat without end. A count is held within its limits, and one symbol has at most 20,000 parts. A division by nought and a number that is too large give 0 and the limit, 1,000,000,000, and !Trammel says so.

These are the other limits. A sum has at most 2,000 letters, 1,000 things and 40 brackets in one another. `each` is at most 8 deep. A symbol's paths have at most 400,000 numbers and its words 1 MB. What is beyond a limit is not drawn. No place is further than 1 km from the page.

### 2.4 How a user makes one

1. **From a drawing.** The user chooses some shapes on a page and takes "Make a symbol". The shapes become its drawing, their words become places for words, and it goes into a stencil of the user's.
2. **From another.** "Edit symbol" opens [the symbol's window](M44-trammel.md#97-the-symbol-editor) with a copy, because the stencils that come with !Trammel are not changed.
3. **From a file.** An SVG or a Draw file that is dropped on a stencil becomes a symbol, and its shapes stay shapes. On a page it becomes a symbol too, or objects that can each be changed, if it has no more than 2,000 parts.
4. **By hand.** The file is text, and !Trammel says which line is wrong.

In the window the user draws the parts, and marks what moves when the size changes by pulling an edge to a third or a half, to an edge or to a named sum. Sizes that are different from the first are shown below all the time, because that is where symbols go wrong.

#### What "Make a symbol" does

- **One shape** is copied with its own symbol. It keeps its sums, its properties and its points, with the shape's size, look, settings and words as the first ones.
- **Several shapes and connectors** are drawn, and what they draw becomes the new symbol. A place in it is a share of the width or the height, so that it can be any size. The words of upright shapes become places for words, `main` and then the others. Words that are turned, or have another size or colour than most, are part of the drawing.
- The fill, line, width and font that most of it has become the symbol's look, so that a style changes them. A part says only what is different in it.
- A symbol has one gradient, one kind of corner and no pictures. The gradient of the largest shape is kept, other gradients become their middle colour, and soft shadows are left out. What is left out is told to the user in a list.

#### What is read of an SVG and of a Draw file

| | Read | Left out, or changed, and told |
|---|---|---|
| SVG | Paths and all the basic shapes, groups, `use` and `symbol`, transforms, `viewBox`, styles by attribute and by CSS with names, classes, ids, and things inside others, linear and round gradients, dashes and where they begin, arrow heads, holes by odd and even, words with `tspan`, raised, lowered and turned letters, `switch` by language, PNG and JPEG inside the file, and what is cut off by an upright rectangle or by the edge of a drawing inside it | Filters, masks, patterns, scripts, movement, other files, a cut to any other shape, a line's gradient, an oval gradient (it is made round), a line round the letters of words, lines under words, words that are spread out or along a curve, colours that are written in a way that is not known |
| Draw | Paths with their dashes, ends and winding, words with their font and accents, groups, sprites of every depth with their own colours and masks, JPEG, turned words and sprites, columns of words | Columns are laid out again in one column. Words that were stretched or slanted are plain. A line has the same end at both ends, unless one is an arrow |

A millimetre of the file is a millimetre of the page. An SVG that gives its size in pixels has 96 to the inch. Nothing is ever fetched: what is in another file is left out. A file that is damaged is read as far as it can be, and the user is told that part of it is missing. An SVG may have 16 MB, 200,000 things in it and 20,000 that are drawn. A Draw file may have 32 MB, 20,000 objects and sprites of 8 million pixels each, and all its sprites together 24 million pixels and 32 MB as PNG. What is over a limit is left out, and the rest is read.

A few things in an SVG can be read in more than one way, and !Trammel does this:

- A file with its words in several languages gives the English ones, as ROSLIN's own words are English.
- A colour that cannot be read is as if it were not there, so the colour of the group around it is used, as browsers do. `light-dark()` gives the light one, and `var()` gives what is to be used if there is no such name.
- A transform of the whole drawing is in pixels of the page, outside the `viewBox`, as CSS has it.
- A cut to nothing leaves nothing.
- A style that says more than 2,000 letters for one thing is ignored for that thing. An SVG may have 20,000 groups that are used, and a million points of what is cut at an edge.
- The holes of a path that crosses itself in more than about 200,000 places may be filled, and the user is told.

## 3. The rules for our stencils

- The artwork is ours. No symbol was traced, or copied from another program or from a maker's set, and none has a trade mark.
- The shapes of common notations, such as the diamond of a flowchart and the crow's foot, are used as the standards describe them.
- Lines are 0.35 mm wide at first. Colours come from the document's sixteen, and the words have at least 4.5 to 1 of contrast with every one of the pale fills.
- A symbol says what it is without its colour.
- Every connection point is on the shape's box or in it, which `make_sheets.py` checks.
- No line of a symbol leaves its box when the shape is as small as !Trammel lets it be, a quarter of its size, a quarter as wide and four times as high, the other way round, or four times its size. A line that is outside at the symbol's own size may be outside by as great a part. `make_sheets.py` checks this too, and `make_sheets.py --extremes ID DIR` draws them. That is about lines. Words may go over the edges of a small shape. A name that is not made smaller does, unless its look says that it is made to fit, and at a quarter of their size the words of about a third of the symbols are more than 1 mm outside.

## 4. The sets

There are 618 symbols and 139 kinds of line in 36 stencils, in seven groups. The pane's menu has the groups, and each opens to its stencils. **Processes** use Flowchart, Lanes, Process, Data flow and States. **Computer architecture** uses Processors, Systems, Layouts, Pipelines, Timing, Storage, Network and Software. The others serve software design, data and people.

A connection point's letter says its side: `n` is the top, `e` the right, `s` the bottom and `w` the left.

### Basic

#### Shapes

`stencils/shapes.json`. Plain shapes for any diagram. 21 symbols and 2 kinds of line.

![Shapes](M44-trammel/sheets/shapes.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Box (`box`) | 30 x 18 | `n` `e` `s` `w` | Corners (length, 0 to 20) |
| Rounded box (`round-box`) | 30 x 18 | `n` `e` `s` `w` | As box, set to corner = 3 |
| Pill (`pill`) | 30 x 12 | `n` `e` `s` `w` | As box, set to corner = 20 |
| Oval (`oval`) | 30 x 18 | `n` `e` `s` `w` | - |
| Circle (`circle`) | 20 x 20 | `n` `e` `s` `w` | As oval |
| Triangle (`triangle`) | 24 x 20 | `n`, `e`, `s`, `w` | Peak (percent, 0 to 100) |
| Diamond (`diamond`) | 28 x 20 | `n` `e` `s` `w` | - |
| Parallelogram (`parallelogram`) | 32 x 16 | `n`, `e`, `s`, `w` | Lean (length, 0 to 30) |
| Trapezium (`trapezium`) | 32 x 16 | `n`, `e`, `s`, `w` | Lean (length, 0 to 30) |
| Polygon (`polygon`) | 22 x 22 | `p{i}` for each of 0 to sides-1 | Sides (count, 3 to 12) |
| Cylinder (`cylinder`) | 24 x 22 | `n` `e` `s` `w` | - |
| Cloud (`cloud`) | 36 x 22 | `n`, `e`, `s`, `w` | - |
| Note (`note`) | 32 x 20 | `n` `e` `s` `w` | - |
| Callout (`callout`) | 32 x 22 | `tip`, `n` | Tip (percent, 0 to 100) |
| Words (`text`) | 30 x 8 | `n` `e` `s` `w` | - |
| Heading (`heading`) | 80 x 10 | `n` `e` `s` `w` | - |
| Brace (`brace`) | 5 x 30 | `tip` | - |
| Block arrow (`arrow`) | 30 x 12 | `w` `e` | Head (length, 2 to 30) |
| Container (`group-box`) | 60 x 40 | `n` `e` `s` `w` | *holds other shapes* |
| Table (`table`) | 60 x 24 | `n` `e` `s` `w` | Rows (list: first, second, third) |
| Title block (`title-block`) | 90 x 18 | none | - |

Lines: **Line**; **Arrow**.

### Processes

#### Flowchart

`stencils/flow.json`. Steps, decisions and what they use. 20 symbols and 3 kinds of line.

![Flowchart](M44-trammel/sheets/flow.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Step (`step`) | 32 x 16 | `n` `e` `s` `w` | - |
| Decision (`decision`) | 34 x 22 | `n` `e` `s` `w` | - |
| Start or end (`terminal`) | 32 x 12 | `n` `e` `s` `w` | - |
| Input or output (`input`) | 34 x 16 | `n`, `e`, `s`, `w` | - |
| Document (`document`) | 32 x 20 | `n`, `e`, `s`, `w` | - |
| Documents (`documents`) | 34 x 23 | `n`, `e`, `s`, `w` | - |
| Routine (`routine`) | 34 x 16 | `n` `e` `s` `w` | - |
| Done by hand (`by-hand`) | 34 x 16 | `n`, `e`, `s`, `w` | - |
| Typed in (`typed`) | 32 x 16 | `n`, `e`, `s`, `w` | - |
| Preparation (`prepare`) | 34 x 16 | `n` `e` `s` `w` | - |
| Shown on a screen (`shown`) | 34 x 16 | `n` `e` `s` `w` | - |
| Wait (`wait`) | 32 x 16 | `n` `e` `s` `w` | - |
| Kept data (`kept`) | 32 x 16 | `n`, `e`, `s`, `w` | - |
| Database (`database`) | 26 x 22 | `n` `e` `s` `w` | - |
| Same page (`join`) | 10 x 10 | `n` `e` `s` `w` | - |
| Another page (`off-page`) | 14 x 14 | `n`, `s` | - |
| Loop, start (`loop-start`) | 34 x 12 | `n` `e` `s` `w` | - |
| Loop, end (`loop-end`) | 34 x 12 | `n` `e` `s` `w` | - |
| Together (`both`) | 40 x 3 | `n{i}` for each of 1 to 3, `s{i}` for each of 1 to 3 | - |
| Remark (`remark`) | 32 x 14 | `w` | - |

Lines: **Next**; **Data**; **To a remark**.

#### Lanes

`stencils/lanes.json`. Who does each step, and when. 5 symbols.

![Lanes](M44-trammel/sheets/lanes.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Lanes across (`lanes`) | 120 x 60 | none | Lanes (list: name, height, colour); *holds other shapes* |
| Lanes down (`lanes-down`) | 80 x 90 | none | Lanes (list: name, width, colour); *holds other shapes* |
| Phases (`phases`) | 120 x 8 | none | Phases (list: name, width) |
| Phase line (`phase-line`) | 2 x 60 | none | - |
| Milestone (`milestone`) | 8 x 8 | `n` `e` `s` `w` | - |

#### Business process

`stencils/process.json`. Events, tasks and gateways, in the manner of BPMN 2. 16 symbols and 4 kinds of line.

![Business process](M44-trammel/sheets/process.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Event (`event`) | 12 x 12 | `n` `e` `s` `w` | When (start, middle, end); Mark (none, message, timer, error, signal, condition, stop, link); Stops the task (tick) |
| Timer (`timer`) | 12 x 12 | `n` `e` `s` `w` | As event, set to when = middle, mark = timer |
| Message arrives (`message-event`) | 12 x 12 | `n` `e` `s` `w` | As event, set to when = middle, mark = message |
| Error (`error`) | 12 x 12 | `n` `e` `s` `w` | As event, set to when = middle, mark = error |
| End (`end`) | 12 x 12 | `n` `e` `s` `w` | As event, set to when = end |
| Stop everything (`stop`) | 12 x 12 | `n` `e` `s` `w` | As event, set to when = end, mark = stop |
| Task (`task`) | 32 x 18 | `n` `e` `s` `w` | Done by (none, person, service, hand, script, rule); Again (no, loop, together, in turn); A process of its own (tick) |
| Person's task (`person-task`) | 32 x 18 | `n` `e` `s` `w` | As task, set to by = person |
| Service task (`service-task`) | 32 x 18 | `n` `e` `s` `w` | As task, set to by = service |
| Sub-process (`sub-process`) | 32 x 18 | `n` `e` `s` `w` | As task, set to whole = true |
| Gateway (`gateway`) | 14 x 14 | `n` `e` `s` `w` | Kind (plain, one, all, any, event) |
| All of these (`all-of`) | 14 x 14 | `n` `e` `s` `w` | As gateway, set to kind = all |
| Any of these (`any-of`) | 14 x 14 | `n` `e` `s` `w` | As gateway, set to kind = any |
| Data (`data`) | 12 x 15 | `n` `e` `s` `w` | Several (tick) |
| Data store (`store`) | 18 x 14 | `n` `e` `s` `w` | - |
| Group (`group`) | 60 x 40 | none | *holds other shapes* |

Lines: **Sequence**; **Otherwise**; **Message**; **Uses data**.

#### Data flow

`stencils/dataflow.json`. Where data comes from, what is done with it and where it is kept. 5 symbols and 2 kinds of line.

![Data flow](M44-trammel/sheets/dataflow.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Outside party (`outside`) | 28 x 16 | `n` `e` `s` `w` | - |
| Process (`process`) | 28 x 22 | `n` `e` `s` `w` | Number (text) |
| Round process (`round-process`) | 24 x 24 | `n` `e` `s` `w` | Number (text) |
| Store (`store`) | 36 x 9 | `n` `e` `s` `w` | Number (text) |
| Trust boundary (`boundary`) | 60 x 40 | none | *holds other shapes* |

Lines: **Data**; **Both ways**.

#### States

`stencils/state.json`. The states a thing can be in and what changes them. 10 symbols and 1 kinds of line.

![States](M44-trammel/sheets/state.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| State (`state`) | 30 x 14 | `n` `e` `s` `w`, `nw`, `ne`, `sw`, `se` | - |
| State that does things (`state-does`) | 38 x 24 | `n` `e` `s` `w` | - |
| State with states in it (`whole`) | 70 x 44 | `n` `e` `s` `w` | *holds other shapes* |
| Start (`start`) | 6 x 6 | `n` `e` `s` `w` | - |
| End (`end`) | 8 x 8 | `n` `e` `s` `w` | - |
| Choice (`choice`) | 9 x 9 | `n` `e` `s` `w` | - |
| Fork or join (`fork`) | 30 x 2 | `n{i}` for each of 1 to 3, `s{i}` for each of 1 to 3 | - |
| Where it was (`history`) | 8 x 8 | `n` `e` `s` `w` | At every level (tick) |
| Way in (`way-in`) | 6 x 6 | `n` `e` `s` `w` | - |
| Way out (`way-out`) | 6 x 6 | `n` `e` `s` `w` | - |

Lines: **Change**.

#### Faults and hazards

`stencils/safety.json`. Fault trees, event trees, bow-ties and how bad a risk is. 23 symbols and 4 kinds of line.

![Faults and hazards](M44-trammel/sheets/safety.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Top event (`top-event`) | 40 x 18 | `n` `e` `s` `w` | At the top (tick); Chance (text) |
| Event with causes (`event`) | 40 x 16 | `n` `e` `s` `w` | As top event, set to top = false |
| Basic event (`basic`) | 32 x 31 | `n` | Kind (basic, undeveloped, expected); Number (text); Chance (text) |
| Undeveloped event (`undeveloped`) | 32 x 31 | `n` | As basic event, set to kind = undeveloped, number = e2 |
| Expected event (`house`) | 32 x 31 | `n` | As basic event, set to kind = expected, number = e3 |
| Condition (`condition`) | 34 x 13 | `n` `e` `s` `w` | - |
| And gate (`and-gate`) | 18 x 17 | `out`, `in{i}` for each of 1 to if(kind=='inhibit',0,inputs), `in{i}` for each of 1 to if(kind=='inhibit',1,0), `if{i}` for each of 1 to if(kind=='inhibit',1,0) | Kind (and, in order, or, either, some, inhibit); Inputs (count, 1 to 24); Needed, for some (count, 1 to 24) |
| Or gate (`or-gate`) | 18 x 17 | `out`, `in{i}` for each of 1 to if(kind=='inhibit',0,inputs), `in{i}` for each of 1 to if(kind=='inhibit',1,0), `if{i}` for each of 1 to if(kind=='inhibit',1,0) | As and gate, set to kind = or |
| Either gate (`either-gate`) | 18 x 17 | `out`, `in{i}` for each of 1 to if(kind=='inhibit',0,inputs), `in{i}` for each of 1 to if(kind=='inhibit',1,0), `if{i}` for each of 1 to if(kind=='inhibit',1,0) | As and gate, set to kind = either |
| Some-of gate (`some-gate`) | 18 x 17 | `out`, `in{i}` for each of 1 to if(kind=='inhibit',0,inputs), `in{i}` for each of 1 to if(kind=='inhibit',1,0), `if{i}` for each of 1 to if(kind=='inhibit',1,0) | As and gate, set to kind = some, inputs = 3 |
| In-order gate (`order-gate`) | 18 x 17 | `out`, `in{i}` for each of 1 to if(kind=='inhibit',0,inputs), `in{i}` for each of 1 to if(kind=='inhibit',1,0), `if{i}` for each of 1 to if(kind=='inhibit',1,0) | As and gate, set to kind = in order |
| Only-if gate (`inhibit-gate`) | 18 x 17 | `out`, `in{i}` for each of 1 to if(kind=='inhibit',0,inputs), `in{i}` for each of 1 to if(kind=='inhibit',1,0), `if{i}` for each of 1 to if(kind=='inhibit',1,0) | As and gate, set to kind = inhibit |
| On another sheet (`transfer`) | 15 x 13 | `n{i}` for each of 1 to if(way=='comes in',1,0), `w{i}` for each of 1 to if(way=='comes in',0,1) | Which way (comes in, goes out) |
| Event tree (`event-tree`) | 160 x 62 | `w`, `end{j}` for each of 1 to m | Barriers, 5 at most (list: barrier, works, %); Show the chances (tick) |
| Bow-tie (`bow-tie`) | 180 x 76 | none | Causes (list: cause, barriers); Consequences (list: consequence, barriers) |
| Hazard (`hazard`) | 38 x 16 | `n` `e` `s` `w` | - |
| Cause (`cause`) | 38 x 15 | `n` `e` `s` `w` | - |
| Loss of control (`loss`) | 26 x 26 | `n` `e` `s` `w` | - |
| Barrier (`barrier`) | 16 x 29 | `n` `e` `s` `w` | State (good, weak, missing) |
| What weakens it (`weakens`) | 34 x 13 | `n`, `e`, `w` | - |
| Consequence (`consequence`) | 38 x 15 | `n`, `e`, `s`, `w` | - |
| Risk matrix (`matrix`) | 66 x 58 | none | Steps across (count, 2 to 10); Steps up (count, 2 to 10); Low, up to (count, 0 to 100); High, from (count, 1 to 101); Marked, how bad (count, 0 to 10); Marked, how likely (count, 0 to 10) |
| List of risks (`risks`) | 150 x 34 | `w{i}` for each of rows, `e{i}` for each of rows | Risks (list: risk, how likely, how bad, what is done); Low, up to (count, 0 to 100); High, from (count, 1 to 101) |

Lines: **Is a cause of**; **Leads to**; **Only if**; **Weakens**.

#### Services and event chains

`stencils/service.json`. What a customer sees, what is behind it, and which event starts what. 23 symbols and 5 kinds of line.

![Services and event chains](M44-trammel/sheets/service.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Event in a chain (`event`) | 38 x 16 | `n` `e` `s` `w` | - |
| Function in a chain (`function`) | 38 x 18 | `n` `e` `s` `w` | Takes (text) |
| Organisation unit (`unit`) | 38 x 16 | `n` `e` `s` `w` | - |
| Information used (`information`) | 32 x 14 | `n` `e` `s` `w` | State (text) |
| And (`and`) | 10 x 10 | `n` `e` `s` `w` | Kind (and, or, either) |
| Or (`or`) | 10 x 10 | `n` `e` `s` `w` | As and, set to kind = or |
| Either (`either`) | 10 x 10 | `n` `e` `s` `w` | As and, set to kind = either |
| Goes on elsewhere (`onward`) | 40 x 20 | `n`, `e`, `s`, `w` | - |
| Service blueprint (`blueprint`) | 180 x 110 | none | Rows (list: name, height, line below, colour); *holds other shapes* |
| Line of visibility (`line`) | 120 x 6 | none | Kind (contact, visibility, inside contact) |
| Customer's step (`customer-step`) | 34 x 18 | `n` `e` `s` `w` | Where (customer, on stage, back room, support) |
| Step the customer sees (`stage-step`) | 34 x 18 | `n` `e` `s` `w` | As customer's step, set to place = on stage |
| Back-room step (`back-step`) | 34 x 18 | `n` `e` `s` `w` | As customer's step, set to place = back room |
| Support step (`support-step`) | 34 x 18 | `n` `e` `s` `w` | As customer's step, set to place = support |
| Proof (`proof`) | 34 x 13 | `n` `e` `s` `w` | - |
| Stages of the journey (`stages`) | 150 x 28 | none | Stages (list: name, what the customer wants, width) |
| Contact point (`contact`) | 14 x 14 | `n` `e` `s` `w` | Channel (in person, telephone, post, web, message, shop) |
| Feeling curve (`feelings`) | 150 x 42 | `p{i}` for each of steps | Points (list: point, feeling, -3 to 3) |
| Feeling (`face`) | 12 x 12 | `n` `e` `s` `w` | From cross to glad (percent, 0 to 100) |
| Waiting (`waiting`) | 12 x 21 | `n`, `e`, `s`, `w` | Time gone (percent, 0 to 100) |
| May go wrong (`trouble`) | 15 x 19 | `n`, `e`, `s`, `w` | - |
| Moment that matters (`moment`) | 15 x 19 | `n`, `e`, `s`, `w` | - |
| Customer card (`persona`) | 54 x 54 | `n` `e` `s` `w` | Facts (list: heading, words) |

Lines: **Starts**; **Information**; **Done by**; **Contact**; **Inside the business**.

#### Value stream

`stencils/value-stream.json`. How work and orders move from supplier to customer, and where they wait. 24 symbols and 6 kinds of line.

![Value stream](M44-trammel/sheets/value-stream.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Customer (`customer`) | 34 x 22 | `n`, `e`, `s`, `w` | - |
| Supplier (`supplier`) | 34 x 22 | `n`, `e`, `s`, `w` | As customer |
| Process and its figures (`process`) | 38 x 40 | `n`, `e`, `s`, `w` | People (count, 0 to 99); Shared with others (tick); Height of the box (length, 6 to 60); Figures (list: figure, value) |
| Work cell (`cell`) | 48 x 34 | `in`, `out`, `n`, `s`, `w` | Bench (length, 3 to 20); Places on each side (count, 1 to 10) |
| Stock between steps (`stock`) | 20 x 26 | `n`, `e`, `s`, `w` | How many (text); Lasts for (text) |
| Buffer or safety stock (`buffer`) | 16 x 24 | `n` `e` `s` `w` | Kind (buffer, safety); Room for (count, 1 to 20); There now (count, 0 to 20) |
| Supermarket (`supermarket`) | 16 x 26 | `n` `e` `s` `w` | Shelves (count, 1 to 12); Opens to the (left, right) |
| First in, first out (`first-in`) | 44 x 13 | `w` `e` | At most (text) |
| Push arrow (`push`) | 32 x 8 | `w` `e` | Bands (count, 1 to 40); Head (length, 2 to 30) |
| Pull (`pull`) | 15 x 15 | `n`, `e`, `s`, `w` | - |
| Lorry (`carrier`) | 32 x 16 | `n`, `e`, `s`, `w` | Goes by (road, rail, sea) |
| Making card (`card`) | 18 x 13 | `n`, `e`, `s`, `w` | It says to (make, fetch, batch); Several cards (tick) |
| Fetching card (`fetch-card`) | 18 x 13 | `n`, `e`, `s`, `w` | As making card, set to kind = fetch |
| Batch signal (`batch-card`) | 20 x 16 | `n`, `e`, `s`, `w` | As making card, set to kind = batch |
| Card post (`post`) | 14 x 20 | `e`, `s`, `w` | Cards in it (count, 0 to 8) |
| Levelling (`level`) | 36 x 9 | `n` `e` `s` `w` | The mix (letters) |
| Planning office (`planning`) | 42 x 19 | `n` `e` `s` `w` | Plans with (text) |
| Plan that is sent (`schedule`) | 34 x 10 | `n` `e` `s` `w` | How often (Hourly, Daily, Weekly, Monthly, Yearly) |
| Electronic message (`electronic`) | 44 x 8 | `w` `e` | Place of the bolt (percent, 10 to 85) |
| Improvement (`burst`) | 38 x 25 | `n` `e` `s` `w` | Depth of the points (percent, 5 to 45) |
| Go and see (`look`) | 22 x 10 | `n`, `e`, `w` | - |
| Operator (`operator`) | 15 x 13 | `n`, `e`, `s`, `w` | How many (count, 1 to 99) |
| Work of each step (`balance`) | 80 x 44 | none | Steps (list: step, time); Pace that is needed (count, 0 to 100000); Top of the scale (count, 1 to 100000); Unit (text) |
| Time ladder (`ladder`) | 150 x 20 | `w`, `e` | Steps (list: step, waits, work); Waits are in (text); Work is in (text) |

Lines: **Goods move**; **Pushed**; **Pulled**; **Told by hand**; **Sent electronically**; **Cards go back**.

### Computers

#### Processors

`stencils/processor.json`. Inside a processor: cores, caches, units and the paths between them. 20 symbols and 3 kinds of line.

![Processors](M44-trammel/sheets/processor.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Chip (`chip`) | 36 x 30 | `l{i}` for each of 1 to pins, `r{i}` for each of 1 to pins, `n`, `s` | Pins a side (count, 0 to 40); Pins at the top too (tick) |
| Processor (`processor`) | 70 x 50 | `n` `e` `s` `w` | *holds other shapes* |
| Core (`core`) | 24 x 20 | `n` `e` `s` `w` | Threads (count, 1 to 8); Clock (text) |
| Cores in a cluster (`cluster`) | 56 x 34 | `n` `e` `s` `w` | Cores (count, 1 to 128); In a row (count, 1 to 32); Shared cache (text) |
| Cache (`cache`) | 24 x 12 | `n` `e` `s` `w` | Level (L1, L1I, L1D, L2, L3, L4, SLC); Size (text); Ways (count, 0 to 64); Line, bytes (count, 0 to 1024) |
| Registers (`registers`) | 24 x 26 | `n` `e` `s` `w` | Shown (count, 2 to 32); Named (text); From (count, 0 to 999) |
| Arithmetic unit (`alu`) | 30 x 16 | `a`, `b`, `out`, `op`, `flags` | - |
| Multiplexer (`mux`) | 8 x 24 | `in{i}` for each of 0 to ways-1, `out`, `pick` | Inputs (count, 2 to 32) |
| Demultiplexer (`demux`) | 8 x 24 | `in`, `out{i}` for each of 0 to ways-1, `pick` | Outputs (count, 2 to 32) |
| Adder (`adder`) | 10 x 10 | `n` `e` `s` `w` | Sign (+, -, x, &, \|, =) |
| Register (`register`) | 26 x 8 | `n` `e` `s` `w` | Bits (count, 1 to 2048); Clock mark (tick) |
| Decoder (`decoder`) | 26 x 14 | `n`, `e`, `s`, `w` | - |
| Branch predictor (`predictor`) | 28 x 14 | `n` `e` `s` `w` | - |
| Address translation (`tlb`) | 28 x 14 | `n` `e` `s` `w` | Entries (count, 1 to 65536) |
| Execution unit (`unit`) | 28 x 12 | `n` `e` `s` `w` | - |
| Vector unit (`vector`) | 36 x 14 | `n` `e` `s` `w` | Lanes (count, 1 to 64) |
| Graphics or accelerator (`accelerator`) | 44 x 34 | `n` `e` `s` `w` | Units across (count, 1 to 40); Units down (count, 1 to 40) |
| Queue (`queue`) | 34 x 10 | `w` `e` | Places (count, 2 to 64); Filled (count, 0 to 64) |
| Interrupt controller (`interrupts`) | 40 x 16 | `in{i}` for each of 0 to lines-1, `out`, `n`, `s` | Lines in (count, 1 to 32) |
| Clock (`clock`) | 18 x 12 | `n` `e` `s` `w` | Rate (text) |

Lines: **Data path**; **Control**; **Wide path**.

#### Memory, buses and devices

`stencils/system.json`. What is on the board, and what joins it. 26 symbols and 5 kinds of line.

![Memory, buses and devices](M44-trammel/sheets/system.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Bus (`bus`) | 120 x 6 | `n{i}` for each of 1 to taps, `s{i}` for each of 1 to taps, `w`, `e` | Points a side (count, 1 to 64); Arrows at its ends (tick); Bits (count, 0 to 4096) |
| Bus, upright (`bus-down`) | 6 x 90 | `w{i}` for each of 1 to taps, `e{i}` for each of 1 to taps, `n`, `s` | Points a side (count, 1 to 64) |
| Bridge (`bridge`) | 30 x 14 | `n` `e` `s` `w` | - |
| Crossbar (`switch-fabric`) | 30 x 30 | `w{i}` for each of 1 to ways, `n{i}` for each of 1 to ways, `e{i}` for each of 1 to ways, `s{i}` for each of 1 to ways | Ways (count, 2 to 16) |
| Memory (`memory`) | 30 x 18 | `n` `e` `s` `w` | Size (text); Kind (text) |
| Memory module (`module`) | 60 x 14 | `n`, `s`, `w`, `e` | Chips (count, 1 to 18); Size (text) |
| ROM or flash (`rom`) | 26 x 14 | `n` `e` `s` `w` | Size (text) |
| Memory controller (`memory-controller`) | 32 x 12 | `n` `e` `s` `w` | - |
| DMA controller (`dma`) | 28 x 12 | `n` `e` `s` `w` | Channels (count, 1 to 256) |
| Device (`device`) | 28 x 12 | `n` `e` `s` `w` | - |
| Timer (`timer`) | 24 x 12 | `n` `e` `s` `w` | - |
| Serial port (`serial`) | 24 x 12 | `n` `e` `s` `w` | - |
| General pins (`pins`) | 28 x 12 | `n`, `p{i}` for each of 0 to count-1 | Pins (count, 1 to 40) |
| Expansion slot (`slot`) | 50 x 8 | `n` `e` `s` `w` | Lanes (x1, x2, x4, x8, x16) |
| USB (`usb`) | 28 x 12 | `n`, `w`, `e`, `p{i}` for each of 0 to ports-1 | Ports (count, 1 to 8) |
| Network interface (`network`) | 28 x 12 | `n` `e` `s` `w` | Rate (text) |
| Display output (`display`) | 28 x 14 | `n` `e` `s` `w` | - |
| Sound (`sound`) | 28 x 12 | `n` `e` `s` `w` | - |
| Sensor (`sensor`) | 24 x 12 | `n` `e` `s` `w` | - |
| Power supply (`power`) | 28 x 14 | `w`, `e`, `s`, `n` | Volts (text) |
| Regulator (`regulator`) | 26 x 10 | `w` `e` | In (text); Out (text) |
| Battery (`battery`) | 22 x 10 | `w` `e` | Charge (percent, 0 to 100) |
| Crystal (`crystal`) | 16 x 10 | `w`, `e` | Rate (text) |
| Pin header (`header`) | 30 x 8 | `p{i}` for each of 1 to across, `q{i}` for each of 1 to across | Pins across (count, 1 to 40); Rows (count, 1 to 4) |
| Keyboard (`keyboard`) | 36 x 14 | `n`, `w`, `e` | - |
| Signal name (`tag`) | 18 x 6 | `w`, `e` | - |

Lines: **Wire**; **Link both ways**; **Bundle**; **Power**; **Interrupt**.

#### Memory maps and registers

`stencils/layouts.json`. What is at which address, and what each bit means. 6 symbols.

![Memory maps and registers](M44-trammel/sheets/layouts.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Memory map (`memory-map`) | 60 x 100 | `w{i}` for each of areas, `e{i}` for each of areas | Areas (list: what, starts at, height, colour, not used); Top address (text) |
| Register, bit by bit (`register`) | 160 x 20 | `f{i}` for each of fields, `n{i}` for each of fields | Fields (list: name, bits, access, colour) |
| Record or packet (`record`) | 128 x 40 | `n`, `e`, `s`, `w` | Fields (list: name, first bit, bits, word, colour); Bits in a word (count, 4 to 128); Words (count, 1 to 64) |
| Stack (`stack`) | 34 x 60 | `e{i}` for each of items | Items (list: what, colour); Pointer at (count, 0 to 64) |
| Row of bytes (`bytes`) | 80 x 10 | `n{i}` for each of 0 to count-1, `s{i}` for each of 0 to count-1 | Bytes (count, 1 to 64); First address (count, 0 to 65535); Values (list: value) |
| Page table (`page-table`) | 36 x 40 | `n`, `w{i}` for each of 0 to rows-1, `e{i}` for each of 0 to rows-1 | Entries shown (count, 2 to 32); Marked entry (count, 0 to 31) |

#### Pipelines

`stencils/pipeline.json`. The stages of a pipeline, and what is in each at each tick. 7 symbols and 1 kinds of line.

![Pipelines](M44-trammel/sheets/pipeline.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Pipeline (`pipeline`) | 140 x 18 | `w`, `e`, `n{i}` for each of stages, `s{i}` for each of stages | Stages (list: name, width, colour) |
| Stage (`stage`) | 28 x 40 | `n` `e` `s` `w` | *holds other shapes* |
| Pipeline register (`latch`) | 4 x 40 | `w{i}` for each of 1 to 7, `e{i}` for each of 1 to 7 | - |
| Instructions by tick (`chart`) | 130 x 40 | `w{i}` for each of rows | Ticks (count, 1 to 60); Instructions (list: instruction, first tick, in each tick) |
| Bubble (`bubble`) | 12 x 12 | `n` `e` `s` `w` | - |
| Waiting places (`station`) | 26 x 24 | `n` `e` `s` `w` | Places (count, 1 to 32) |
| Reorder ring (`reorder`) | 28 x 28 | `n` `e` `s` `w` | Places (count, 4 to 64); Oldest (count, 0 to 63) |

Lines: **Forwarded result**.

#### Timing

`stencils/timing.json`. Signals against time. 6 symbols.

![Timing](M44-trammel/sheets/timing.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Clock (`clock`) | 140 x 8 | `t{i}` for each of 0 to ticks-1 | Ticks (count, 1 to 200); High for (percent, 5 to 95) |
| Signal (`signal`) | 140 x 8 | `t{i}` for each of levels | Levels (letters); Slope (length, 0 to 5) |
| Bus values (`bus`) | 140 x 8 | `v{i}` for each of values | Values (list: value, ticks, not driven) |
| Time scale (`ruler`) | 140 x 6 | none | Ticks (count, 1 to 200); Each is (count); Unit (text) |
| Moment (`marker`) | 2 x 50 | none | - |
| Time between (`span`) | 30 x 6 | none | - |

#### Storage

`stencils/storage.json`. Where data is kept, from a disc to an archive. 12 symbols.

![Storage](M44-trammel/sheets/storage.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Hard disc (`disc`) | 20 x 22 | `n` `e` `s` `w` | Size (text) |
| Solid-state disc (`ssd`) | 24 x 18 | `n` `e` `s` `w` | Size (text) |
| Tape (`tape`) | 24 x 20 | `n` `e` `s` `w` | - |
| Disc array (`array`) | 40 x 26 | `n` `e` `s` `w` | Discs (count, 2 to 24); Kind (JBOD, RAID 0, RAID 1, RAID 5, RAID 6, RAID 10, Pool); For safety (count, 0 to 23) |
| File server (`nas`) | 26 x 24 | `n` `e` `s` `w` | Bays (count, 1 to 12) |
| Volume (`volume`) | 22 x 20 | `n` `e` `s` `w` | Used (percent, 0 to 100) |
| File (`file`) | 16 x 22 | `n` `e` `s` `w` | - |
| Directory (`folder`) | 22 x 20 | `n`, `e`, `s`, `w` | - |
| Shared directory (`share`) | 22 x 20 | `n`, `e`, `s`, `w` | - |
| Object store (`objects`) | 24 x 22 | `n`, `e`, `s`, `w` | - |
| Backup (`backup`) | 24 x 22 | `n` `e` `s` `w` | - |
| Snapshots (`snapshot`) | 26 x 20 | `n` `e` `s` `w` | Kept (count, 1 to 8) |

#### Boards and enclosures

`stencils/boards.json`. What is on a motherboard, what plugs into it and the box round it. 20 symbols and 5 kinds of line.

![Boards and enclosures](M44-trammel/sheets/boards.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Motherboard (`board`) | 140 x 110 | `n` `e` `s` `w` | Connectors at (left, right, none); Holes across (count, 2 to 6); Holes down (count, 2 to 6); Measures (text); *holds other shapes* |
| Processor socket (`socket`) | 40 x 38 | `n` `e` `s` `w` | Contacts across (count, 5 to 41); Processor in it (tick) |
| Memory slots (`memory-slots`) | 80 x 32 | `w{i}` for each of 1 to slots, `e{i}` for each of 1 to slots | Slots (count, 1 to 32); Filled (count, 0 to 32); Each module (text); Every second one shaded (tick) |
| Expansion slots (`expansion`) | 104 x 48 | `w{i}` for each of slots, `e{i}` for each of slots | Slots (list: what, length, in use) |
| Drive bays (`bays`) | 50 x 40 | `n`, `s`, `w{i}` for each of 1 to down, `e{i}` for each of 1 to down | Across (count, 1 to 12); Down (count, 1 to 24); Filled (count, 0 to 288) |
| Fan (`fan`) | 26 x 32 | `n` `e` `s` `w` | Blades (count, 3 to 13); Blows (not shown, towards you, away) |
| Heat sink (`heat-sink`) | 44 x 28 | `n` `e` `s` `w` | Fins (count, 3 to 60); Fan on it (tick) |
| Connector (`connector`) | 22 x 18 | `n` `e` `s` `w` | Kind (small, either way up, flat, square, network, wide screen, screen, one corner cut, screen, 15 pins, round, for sound, round, for power, card) |
| Network connector (`network-connector`) | 22 x 18 | `n` `e` `s` `w` | As connector, set to kind = network |
| Screen connector (`screen-connector`) | 22 x 18 | `n` `e` `s` `w` | As connector, set to kind = wide screen |
| Sound connector (`sound-connector`) | 22 x 18 | `n` `e` `s` `w` | As connector, set to kind = round, for sound |
| Power connector (`power-connector`) | 42 x 18 | `n` `e` `s` `w` | Pins across (count, 1 to 16); Rows (count, 1 to 3) |
| Front panel header (`front-header`) | 64 x 26 | `n{i}` for each of top, `s{i}` for each of bottom | Top row (list: name, pins, colour, marked +, no pins); Bottom row (list: name, pins, colour, marked +, no pins) |
| Jumper (`jumper`) | 24 x 16 | `n` `e` `s` `w` | Pins (count, 2 to 8); Cap from pin, 0 for none (count, 0 to 7) |
| Expansion card (`card`) | 104 x 46 | `bracket`, `edge`, `n`, `e` | Edge (x1, x4, x8, x16); Fans (count, 0 to 3) |
| Cable (`cable`) | 72 x 16 | `w`, `e` | Kind (round, flat, separate wires); Wires (count, 2 to 64) |
| Enclosure, front (`front`) | 44 x 88 | `n` `e` `s` `w` | Drive bays (count, 0 to 8); Connectors (count, 0 to 8); Grille (tick) |
| Enclosure, back (`back`) | 44 x 88 | `n` `e` `s` `w` | Power supply (at the top, at the bottom); Card openings (count, 1 to 10); Cards in it (count, 0 to 10); Fan (tick) |
| Clock battery (`coin-cell`) | 20 x 24 | `n` `e` `s` `w` | Volts (text) |
| Power stages (`stages`) | 66 x 22 | `n` `e` `s` `w` | Stages (count, 1 to 24); Gives (text) |

Lines: **Data cable**; **Flat cable**; **Power lead**; **Panel wires**; **Air**.

#### Systems on a chip

`stencils/chip-parts.json`. What one chip holds, and chips that are built from several dies. 23 symbols and 6 kinds of line.

![Systems on a chip](M44-trammel/sheets/chip-parts.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Neural unit (`neural`) | 42 x 20 | `n` `e` `s` `w` | Speed (text); Engines (count, 1 to 32) |
| Matrix unit (`matrix`) | 36 x 38 | `weights`, `data`, `results`, `e` | Rows (count, 1 to 64); Columns (count, 1 to 64); Numbers (text) |
| Video codec (`codec`) | 42 x 20 | `n` `e` `s` `w` | Does (both, decode, encode); Size and rate (text) |
| Image processor (`image`) | 42 x 20 | `in{i}` for each of 0 to cameras-1, `n`, `e`, `s` | Cameras (count, 1 to 8); Picture size (text) |
| Display engine (`display`) | 42 x 20 | `w`, `n`, `s`, `out{i}` for each of 0 to outs-1 | Planes (count, 1 to 16); Screens (count, 1 to 8) |
| Security block (`security`) | 44 x 36 | `n` `e` `s` `w` | In it (list: what) |
| Always-on island (`always-on`) | 66 x 38 | `n` `e` `s` `w` | Supply (text); *holds other shapes* |
| Power domain (`power-domain`) | 66 x 38 | `n` `e` `s` `w` | Supply (text); State (on, asleep, off); *holds other shapes* |
| Clock domain (`clock-domain`) | 66 x 38 | `n` `e` `s` `w` | Rate (text); *holds other shapes* |
| Clock crossing (`crossing`) | 36 x 20 | `in`, `out`, `clock-in`, `clock-out` | Made of (flip-flops, queue); Stages (count, 1 to 16) |
| Tile (`tile`) | 36 x 32 | `n` `e` `s` `w` | Cores (count, 1 to 8); Its cache (text); Router (tick) |
| Mesh of tiles (`mesh`) | 76 x 66 | `n`, `s{i}` for each of 1 to across, `w{i}` for each of 1 to down, `e{i}` for each of 1 to down | Across (count, 1 to 24); Down (count, 1 to 24); Memory tiles (none, top and bottom, sides); Ends are joined (tick); Numbers (tick) |
| Ring of stops (`ring`) | 64 x 60 | `p{i}` for each of 0 to min(0,len(stops)-1), `p{i}` for each of 1 to (n-1)//2, `p{i}` for each of n//2 to if(n%2==0,n//2,0-1), `p{i}` for each of n//2+1 to n-1 | Stops (list: what, colour); Goes both ways (tick) |
| Router on a chip (`router`) | 28 x 28 | `n` `e` `s` `w`, `tile` | Places in each queue (count, 1 to 8) |
| Chiplet (`chiplet`) | 44 x 34 | `n` `e` `s` `w` | Joints at (none, left, right, both sides); Process (text); *holds other shapes* |
| Base die (`base-die`) | 110 x 15 | `n{i}` for each of 1 to places, `s`, `w`, `e` | Bumps below (count, 2 to 80); Goes right through (tick); Points on top (count, 1 to 32) |
| Stacked memory (`stacked`) | 36 x 36 | `n`, `e`, `s`, `w` | Layers (count, 1 to 24); Size (text); Width (text) |
| Package (`package`) | 120 x 86 | `n{i}` for each of 1 to pads, `e{i}` for each of 1 to pads, `s{i}` for each of 1 to pads, `w{i}` for each of 1 to pads | Contacts a side (count, 1 to 60); Lid (tick); *holds other shapes* |
| Die-to-die link (`die-link`) | 42 x 24 | `w`, `e` | Lanes (count, 1 to 32); Runs (in turn, one way, both on each lane); Rate (text) |
| Shared cache slices (`slices`) | 72 x 22 | `w`, `e`, `n{i}` for each of 0 to slices-1, `s{i}` for each of 0 to slices-1 | Slices (count, 1 to 64); Each holds (text); Marked slice, 0 for none (count, 0 to 64) |
| Coherence directory (`directory`) | 62 x 36 | `n`, `s`, `w{i}` for each of rows, `e{i}` for each of rows | Lines (list: address, state, held by, 1 or 0 for each) |
| Memory ordering point (`ordering`) | 46 x 24 | `in{i}` for each of 0 to inputs-1, `out`, `n`, `s` | Sources (count, 1 to 16); In order (count, 1 to 16) |
| Debug and trace (`debug`) | 42 x 18 | `n` `e` `s` `w` | Reached by (text) |

Lines: **On-chip network**; **Coherent**; **Between dies**; **Supply**; **Clock**; **Trace**.

#### Data structures

`stencils/data-structures.json`. Arrays, lists, trees, tables and records as they lie in memory. 21 symbols and 5 kinds of line.

![Data structures](M44-trammel/sheets/data-structures.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Array (`array`) | 80 x 20 | `w`, `e`, `n{i}` for each of 1 to len(items)+spare, `s{i}` for each of 1 to len(items)+spare | Values (list: value, colour); Spare places (count, 0 to 32); First index (count, 0 to 999) |
| Array of rows (`grid`) | 64 x 50 | `n` `e` `s` `w` | Rows (count, 1 to 32); Across (count, 1 to 32); Kept in memory (row by row, column by column); Shade every other one (tick) |
| Linked list (`linked-list`) | 96 x 20 | `w`, `e`, `n{i}` for each of 1 to n | Values (list: value, colour); Links (forwards, both ways); The end (nothing, back to the start) |
| Doubly linked list (`double-list`) | 96 x 20 | `w`, `e`, `n{i}` for each of 1 to n | As linked list, set to links = both ways, items = [["12", "@teal"], ["7", "@teal"], ["31", "@teal"], ["4", "@teal"]] |
| List node (`node`) | 34 x 12 | `n` `e` `s` `w` | Points back too (tick); Points ahead to (somewhere, nothing) |
| Tree node (`tree-node`) | 30 x 16 | `n`, `w`, `e`, `c{i}` for each of 1 to places | Places for children (count, 0 to 16); In use (count, 0 to 16) |
| Binary heap (`heap`) | 92 x 66 | `n`, `s` for each of 1 to if(beneath,1,0) | Values, level by level (list: value, colour); Show the array beneath (tick) |
| Binary tree (`binary-tree`) | 72 x 44 | `n`, `s` for each of 1 to if(beneath,1,0) | As binary heap, set to beneath = false, items = [["50", "@green"], ["30", "@green"], ["70", "@green"], ["20", "@green"], ["40", "@green"], ["", "@green"], ["80", "@green"]] |
| Hash table (`hash-table`) | 96 x 58 | `n`, `s`, `b{i}` for each of 1 to len(buckets) | Buckets (list: first key, second key, third key) |
| Ring buffer (`ring`) | 56 x 56 | `n`, `s`, `w`, `e` | Places (count, 3 to 48); Taken from place (count, 0 to 47); Holding (count, 0 to 48); Word where taken (text); Word where put (text) |
| Queue of values (`queue`) | 88 x 18 | `w`, `e`, `n`, `s` | Values, first out first (list: value, colour); Room for (count, 1 to 40); Say which way it runs (tick) |
| Stack of values (`pile`) | 34 x 48 | `push`, `pop`, `w`, `e`, `s` | Values, top first (list: value, colour); Room for (count, 1 to 40) |
| Stack frame (`frame`) | 74 x 58 | `n`, `s`, `w{i}` for each of parts, `e{i}` for each of parts | In it, from the top (list: what, bytes, colour); Offsets from (the top, the bottom); Frame pointer (text); Stack pointer (text) |
| Structure (`struct`) | 78 x 48 | `n`, `s`, `w{i}` for each of 1 to len(fields), `e{i}` for each of 1 to len(fields) | Fields (list: name, type, bytes) |
| Pointer (`pointer`) | 30 x 10 | `n` `e` `s` `w` | Points to (something, nothing, weak) |
| Page of records (`page`) | 56 x 64 | `n` `e` `s` `w` | Records (count, 0 to 24); Free (percent, 0 to 100); Size (text) |
| Free list (`free-list`) | 104 x 24 | `w`, `s{i}` for each of blocks | Blocks (list: used by, size, free); Note (text) |
| B-tree node (`btree-node`) | 64 x 12 | `n`, `w`, `e`, `c{i}` for each of 1 to if(leaf,0,n+1), `s` for each of 1 to if(leaf,1,0) | Keys (list: value); A leaf, with no children (tick) |
| Bitmap (`bitmap`) | 62 x 28 | `n` `e` `s` `w` | Bits (letters); Bits in a row (count, 1 to 64) |
| Graph node (`graph-node`) | 18 x 18 | `n` `e` `s` `w` | Number under it (text); Marked (no, being looked at, seen, wanted) |
| String of bytes (`string`) | 74 x 20 | `n` `e` `s` `w` | Letters (letters); Its length (zero at the end, length first, kept elsewhere) |

Lines: **Points to**; **Weak pointer**; **Edge**; **Edge, one way**; **Index or label**.

#### Data centre

`stencils/datacentre.json`. Halls, racks, power and cooling, seen from above and from the front. 21 symbols and 6 kinds of line.

![Data centre](M44-trammel/sheets/datacentre.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Data hall (`room`) | 180 x 110 | `n` `e` `s` `w` | Floor tiles (tick); Door along (percent, 0 to 100); Area (text); *holds other shapes* |
| Row of racks (`row`) | 112 x 20 | `w`, `e`, `n{i}` for each of 1 to racks, `s{i}` for each of 1 to racks | Racks (count, 1 to 40); Empty places at the end (count, 0 to 40); Fronts face (down, up); Named (text); From (count, 0 to 999) |
| Rack, unit by unit (`rack`) | 56 x 116 | `n`, `s`, `w{i}` for each of units, `e{i}` for each of units | In it, from the top (list: what, units high, colour); Numbered (from the bottom, from the top) |
| Blade enclosure (`blades`) | 72 x 40 | `n`, `w`, `e`, `m{i}` for each of 1 to modules | Blades across (count, 1 to 32); Rows (count, 1 to 2); Filled (count, 0 to 64); Switch modules (count, 0 to 8) |
| Rack server (`server`) | 88 x 12 | `n` `e` `s` `w` | Drives (count, 0 to 48); Rows of drives (count, 1 to 4); Drives in it (count, 0 to 48) |
| Switch, top of rack (`rack-switch`) | 110 x 14 | `w`, `e`, `p{i}` for each of 1 to across, `q{i}` for each of 1 to across, `u{i}` for each of 1 to ceil(ups/2) | Ports in each row (count, 2 to 32); Uplinks (count, 0 to 8) |
| Patch panel (`patch`) | 110 x 14 | `w`, `e`, `n{i}` for each of 1 to ports, `s{i}` for each of 1 to ports | Sockets (count, 2 to 48); In use (count, 0 to 48); From (count, 0 to 9999) |
| Power strip, upright (`strip`) | 18 x 92 | `feed`, `w{i}` for each of 1 to outlets, `e{i}` for each of 1 to outlets | Outlets (count, 1 to 48); Three phases (tick); Load shown (text) |
| Power distribution board (`distribution`) | 58 x 50 | `feed`, `w`, `s`, `e{i}` for each of circuits | Circuits (list: feeds, amps, on) |
| Mains supply (`mains`) | 40 x 18 | `n` `e` `s` `w` | Volts (text) |
| Backup supply (`ups`) | 50 x 28 | `n` `e` `s` `w` | Power (text); Now (on mains, on battery, by-passed); Charge (percent, 0 to 100); Lasts (text) |
| Generator (`generator`) | 44 x 26 | `n` `e` `s` `w` | Power (text); Fuel (percent, 0 to 100) |
| Changeover switch (`changeover`) | 38 x 26 | `a`, `b`, `out` | Takes from (A, B) |
| Cooling unit (`cooling`) | 46 x 26 | `n` `e` `s` `w` | Power (text); Air at (text); Blows (down, up, left, right, not shown) |
| Chiller (`chiller`) | 60 x 28 | `n`, `w`, `e`, `supply`, `return` | Fans (count, 1 to 12); Power (text) |
| Cold aisle (`cold-aisle`) | 112 x 16 | `w` `e` | Kind (cold, hot); Closed in (tick); Arrows (count, 0 to 40) |
| Hot aisle (`hot-aisle`) | 112 x 16 | `w` `e` | As cold aisle, set to kind = hot |
| Locked cage (`cage`) | 120 x 70 | `n` `e` `s` `w` | Way in (text); *holds other shapes* |
| Cable tray (`tray`) | 112 x 15 | `w`, `e`, `n{i}` for each of 1 to taps, `s{i}` for each of 1 to taps | Kind (ladder, mesh, trough); Full (percent, 0 to 100); Carries (text); Points a side (count, 1 to 40) |
| Room sensor (`sensor`) | 20 x 24 | `n` `e` `s` `w` | Senses (temperature, humidity, smoke, water, movement, door); Reading (text) |
| Availability zone (`zone`) | 130 x 80 | `n` `e` `s` `w` | Letter (text); Region (text); *holds other shapes* |

Lines: **Data**; **Power, feed A**; **Power, feed B**; **Cooled water out**; **Warm water back**; **Watching**.

#### Logic gates

`stencils/logic.json`. Gates, latches and the blocks that are made from them. 24 symbols and 4 kinds of line.

![Logic gates](M44-trammel/sheets/logic.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| AND gate (`and`) | 22 x 14 | `in{i}` for each of 1 to n, `out` | Kind (and, or, xor, buffer); Inputs (count, 2 to 16); Output inverted (tick); Inputs inverted (tick); Shape (curved, rectangular) |
| NAND gate (`nand`) | 22 x 14 | `in{i}` for each of 1 to n, `out` | As and gate, set to invert = true |
| OR gate (`or`) | 22 x 14 | `in{i}` for each of 1 to n, `out` | As and gate, set to kind = or |
| NOR gate (`nor`) | 22 x 14 | `in{i}` for each of 1 to n, `out` | As and gate, set to kind = or, invert = true |
| Exclusive OR gate (`xor`) | 22 x 14 | `in{i}` for each of 1 to n, `out` | As and gate, set to kind = xor |
| Inverter (`not`) | 18 x 10 | `in{i}` for each of 1 to n, `out` | As and gate, set to kind = buffer, invert = true |
| Buffer (`buffer`) | 18 x 10 | `in{i}` for each of 1 to n, `out` | As and gate, set to kind = buffer |
| Three-state buffer (`three-state`) | 20 x 16 | `in`, `out`, `enable` | Enable is active low (tick); Output inverted (tick); Shape (curved, rectangular) |
| D flip-flop (`flip-flop`) | 24 x 24 | `in`, `in2` for each of 1 to if(two,1,0), `clock` for each of 1 to ck, `q`, `not-q` for each of 1 to if(both,1,0), `set` for each of 1 to if(set,1,0), `reset` for each of 1 to if(reset,1,0) | Kind (D, JK, T, SR); Changes on (rising edge, falling edge, high level, low level, no clock); Set pin (tick); Reset pin (tick); Set and reset are active low (tick); Inverted output (tick) |
| JK flip-flop (`jk`) | 24 x 28 | `in`, `in2` for each of 1 to if(two,1,0), `clock` for each of 1 to ck, `q`, `not-q` for each of 1 to if(both,1,0), `set` for each of 1 to if(set,1,0), `reset` for each of 1 to if(reset,1,0) | As d flip-flop, set to kind = jk, trigger = falling edge, set = true, reset = true |
| D latch (`d-latch`) | 24 x 20 | `in`, `in2` for each of 1 to if(two,1,0), `clock` for each of 1 to ck, `q`, `not-q` for each of 1 to if(both,1,0), `set` for each of 1 to if(set,1,0), `reset` for each of 1 to if(reset,1,0) | As d flip-flop, set to trigger = high level |
| SR latch (`sr-latch`) | 24 x 20 | `in`, `in2` for each of 1 to if(two,1,0), `clock` for each of 1 to ck, `q`, `not-q` for each of 1 to if(both,1,0), `set` for each of 1 to if(set,1,0), `reset` for each of 1 to if(reset,1,0) | As d flip-flop, set to kind = sr, trigger = no clock |
| Multiplexer with select lines (`selector`) | 18 x 32 | `in{i}` for each of 0 to ways-1, `out`, `s{i}` for each of 0 to sel-1, `enable` for each of 1 to if(enable,1,0) | Inputs (count, 2 to 32); Shape (tapered, rectangular); Enable pin (tick); Enable is active low (tick) |
| Decoder, one line of many (`line-decoder`) | 24 x 34 | `a{i}` for each of 0 to bits-1, `enable`, `y{i}` for each of 0 to outs-1 | Inputs (count, 1 to 4); Outputs are active low (tick) |
| Adder with carry (`adder`) | 24 x 24 | `a`, `b`, `carry-in` for each of 1 to if(kind=='full',1,0), `sum`, `carry-out` | Kind (full, half); Bits (count, 1 to 1024) |
| Comparator, digital (`comparator`) | 28 x 24 | `a`, `b`, `greater`, `equal`, `less` | Bits (count, 1 to 1024); Signed (tick) |
| Counter (`counter`) | 28 x 30 | `clock`, `enable`, `reset`, `q{i}` for each of 0 to bits-1 | Bits (count, 1 to 32); Counts (up, down, up or down); Counts this many, 0 for all (count, 0 to 65536) |
| Shift register (`shift`) | 64 x 24 | `in` for each of 1 to if(way=='right',1,0), `out` for each of 1 to if(way=='right',1,0), `in` for each of 1 to if(way=='right',0,1), `out` for each of 1 to if(way=='right',0,1), `clock`, `q{i}` for each of 0 to stages-1, `d{i}` for each of 0 to if(load,stages-1,-1) | Stages (count, 1 to 32); Moves (right, left); Loaded all at once (tick) |
| Shared line and its drivers (`shared-line`) | 30 x 40 | `in{i}` for each of 1 to drivers, `en{i}` for each of 1 to drivers, `n`, `s`, `e{i}` for each of 1 to drivers-1 | Drivers (count, 1 to 16); Driving now, 0 for none (count, 0 to 16) |
| Bus to wires (`bus-split`) | 18 x 30 | `bus`, `w{i}` for each of 0 to wires-1 | Wires (count, 1 to 64); First number (count, 0 to 1023); Named (text) |
| Constant 0 or 1 (`constant`) | 14 x 8 | `out` | Value (0, 1, X, Z) |
| Input pin (`pin`) | 22 x 7 | `e` for each of 1 to if(way=='out',0,1), `w` for each of 1 to if(way=='in',0,1) | Way (in, out, both ways); Bits (count, 1 to 4096) |
| Output pin (`output`) | 22 x 7 | `e` for each of 1 to if(way=='out',0,1), `w` for each of 1 to if(way=='in',0,1) | As input pin, set to way = out |
| Width mark (`width-mark`) | 10 x 8 | none | Bits (count, 2 to 4096) |

Lines: **Wire**; **Bus**; **Signal, one way**; **Clock**.

### Networks

#### Servers and networks

`stencils/network.json`. Machines, what joins them and where they are. 18 symbols and 4 kinds of line.

![Servers and networks](M44-trammel/sheets/network.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Server (`server`) | 22 x 26 | `n` `e` `s` `w` | - |
| Rack (`rack`) | 34 x 60 | `w{i}` for each of units, `e{i}` for each of units | In it (list: what, units high, colour) |
| Desktop computer (`desktop`) | 24 x 24 | `n` `e` `s` `w` | - |
| Laptop (`laptop`) | 24 x 22 | `n` `e` `s` `w` | - |
| Phone (`phone`) | 14 x 24 | `n` `e` `s` `w` | - |
| Tablet (`tablet`) | 20 x 24 | `n` `e` `s` `w` | - |
| Printer (`printer`) | 24 x 22 | `n` `e` `s` `w` | - |
| Router (`router`) | 24 x 20 | `n` `e` `s` `w` | - |
| Switch (`switch`) | 36 x 14 | `p{i}` for each of 1 to ports, `u{i}` for each of 1 to ports, `w`, `e` | Ports (count, 2 to 48) |
| Firewall (`firewall`) | 22 x 24 | `n` `e` `s` `w` | - |
| Load balancer (`balancer`) | 24 x 22 | `w`, `e`, `n` | - |
| Wireless point (`wireless`) | 22 x 20 | `n`, `e`, `s`, `w` | - |
| Internet (`internet`) | 24 x 26 | `n`, `e`, `s`, `w` | - |
| Person (`person`) | 14 x 24 | `n`, `e`, `s`, `w` | - |
| Camera (`camera`) | 22 x 18 | `n`, `e`, `s`, `w` | - |
| Subnet (`subnet`) | 90 x 50 | `n` `e` `s` `w` | Addresses (text); *holds other shapes* |
| Place (`site`) | 100 x 60 | `n` `e` `s` `w` | *holds other shapes* |
| Zone (`zone`) | 80 x 50 | `n` `e` `s` `w` | *holds other shapes* |

Lines: **Cable**; **Fibre**; **Radio**; **Tunnel**.

#### Hosted services

`stencils/hosting.json`. Services that someone else runs for you, and what guards them. 24 symbols and 6 kinds of line.

![Hosted services](M44-trammel/sheets/hosting.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Region (`region`) | 120 x 70 | `n` `e` `s` `w` | Zones (count, 0 to 6); *holds other shapes* |
| Private network (`private-network`) | 100 x 54 | `n` `e` `s` `w` | Addresses (text); *holds other shapes* |
| Auto-scaling group (`scaling`) | 74 x 40 | `n` `e` `s` `w` | At least (count, 0 to 24); Now (count, 0 to 24); At most (count, 1 to 24); *holds other shapes* |
| Virtual machine (`compute`) | 22 x 22 | `n`, `e`, `s`, `w` | How many (count, 1 to 999) |
| Function (`function`) | 22 x 22 | `n`, `e`, `s`, `w` | Started by (call, clock, message) |
| Container group (`containers`) | 22 x 22 | `n`, `e`, `s`, `w` | Containers (count, 1 to 9) |
| Queue service (`queue`) | 22 x 22 | `n`, `e`, `s`, `w` | Waiting (count, 0 to 5) |
| Publish and subscribe (`topic`) | 22 x 22 | `n`, `e`, `s`, `w` | Told (count, 1 to 9) |
| Managed database (`database`) | 22 x 22 | `n`, `e`, `s`, `w` | Standby copies (count, 0 to 3) |
| Cache service (`cache`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Gateway (`gateway`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Name service (`names`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Content delivery (`delivery`) | 22 x 22 | `n`, `e`, `s`, `w` | Places (count, 2 to 12) |
| Identity (`identity`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Secrets (`secrets`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Certificate (`certificate`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Monitoring (`monitoring`) | 22 x 22 | `n`, `e`, `s`, `w` | Shows (well, busy, failing) |
| Log store (`logs`) | 22 x 22 | `n`, `e`, `s`, `w` | Days kept (count, 0 to 3650) |
| Mail service (`mail`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Private link (`private-link`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Threat (`threat`) | 22 x 22 | `n`, `e`, `s`, `w` | How bad (slight, middling, grave) |
| Attacker (`attacker`) | 22 x 22 | `n`, `e`, `s`, `w` | - |
| Asset (`asset`) | 22 x 22 | `n`, `e`, `s`, `w` | Worth (little, some, much) |
| Control (`control`) | 22 x 22 | `n`, `e`, `s`, `w` | State (in place, planned, missing) |

Lines: **Calls**; **Tells**; **Keeps a copy**; **Private link**; **Threatens**; **Guards**.

### Software

#### Software and deployment

`stencils/software.json`. Layers, parts, and which machine each runs on. 19 symbols and 5 kinds of line.

![Software and deployment](M44-trammel/sheets/software.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Layers (`layers`) | 110 x 60 | `w{i}` for each of layers, `e{i}` for each of layers | Layers (list: name, about, height, colour) |
| Layer (`layer`) | 110 x 26 | `n` `e` `s` `w` | *holds other shapes* |
| Part (`part`) | 30 x 16 | `n` `e` `s` `w` | - |
| Service (`service`) | 30 x 16 | `n` `e` `s` `w` | - |
| Process running (`program`) | 30 x 16 | `n` `e` `s` `w` | Threads (count, 1 to 9) |
| Library (`library`) | 26 x 18 | `n` `e` `s` `w` | - |
| Program with a window (`window`) | 34 x 22 | `n` `e` `s` `w` | - |
| Container (`cell`) | 50 x 36 | `n` `e` `s` `w` | *holds other shapes* |
| Virtual machine (`machine`) | 56 x 40 | `n` `e` `s` `w` | *holds other shapes* |
| Node (`node`) | 60 x 40 | `n`, `e`, `s`, `w` | *holds other shapes* |
| Message queue (`queue`) | 36 x 12 | `w` `e` | - |
| Database (`database`) | 26 x 22 | `n` `e` `s` `w` | - |
| Interface offered (`interface`) | 12 x 6 | `w`, `e` | - |
| Interface needed (`needs`) | 12 x 8 | `w`, `e` | - |
| Released file (`bundle`) | 28 x 18 | `n` `e` `s` `w` | - |
| Boundary (`boundary`) | 80 x 50 | none | *holds other shapes* |
| Key or secret (`secret`) | 18 x 16 | `n`, `e`, `s`, `w` | - |
| Timed job (`job`) | 28 x 14 | `n` `e` `s` `w` | - |
| Log (`log`) | 22 x 18 | `n`, `e`, `s`, `w` | - |

Lines: **Calls**; **Calls and answers**; **Sends, and does not wait**; **Depends on**; **Runs on**.

#### Classes and use

`stencils/classes.json`. UML class, component and use case diagrams. 8 symbols and 6 kinds of line.

![Classes and use](M44-trammel/sheets/classes.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Class (`class`) | 44 x 34 | `n`, `s`, `a{i}` for each of attributes, `o{i}` for each of operations | Kind (text); Attributes (list: seen by, attribute); Operations (list: seen by, operation) |
| Interface (`interface`) | 44 x 34 | `n`, `s`, `a{i}` for each of attributes, `o{i}` for each of operations | As class, set to kind = interface, attributes = [] |
| Enumeration (`enumeration`) | 44 x 34 | `n`, `s`, `a{i}` for each of attributes, `o{i}` for each of operations | As class, set to kind = enumeration, attributes = [["", "red"], ["", "green"], ["", "blue"]], operations = [] |
| Object (`object`) | 34 x 14 | `n` `e` `s` `w` | - |
| Package (`package`) | 70 x 46 | `n`, `e`, `s`, `w` | *holds other shapes* |
| Component (`component`) | 34 x 18 | `n`, `e`, `s`, `w` | - |
| Actor (`actor`) | 14 x 26 | `n`, `e`, `s`, `w` | - |
| Use case (`use`) | 38 x 18 | `n` `e` `s` `w` | - |

Lines: **Knows**; **Is a kind of**; **Provides**; **Has**; **Is made of**; **Uses**.

#### Sequences

`stencils/sequence.json`. Who sends what to whom, in order of time. 5 symbols and 4 kinds of line.

![Sequences](M44-trammel/sheets/sequence.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Taking part (`lifeline`) | 30 x 90 | `r{i}` for each of 1 to (h-14)/step, `l{i}` for each of 1 to (h-14)/step, `w`, `e` | Drawn as (box, person, store); Spacing (length, 2 to 20); Ends here (tick) |
| Busy (`busy`) | 4 x 25 | `w{i}` for each of 0 to h/step, `e{i}` for each of 0 to h/step | Spacing (length, 2 to 20) |
| Frame (`frame`) | 90 x 40 | none | Kind (loop, if, if and else, together, one at a time, left out); Divided at (percent, 10 to 90); *holds other shapes* |
| Note over (`note`) | 36 x 9 | `n` `e` `s` `w` | - |
| From outside (`gate`) | 4 x 4 | `e`, `w` | - |

Lines: **Call**; **Send, and not wait**; **Reply**; **Lost**.

#### Data models

`stencils/entities.json`. Entities, their attributes and how they are related. 4 symbols and 5 kinds of line.

![Data models](M44-trammel/sheets/entities.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Entity (`entity`) | 44 x 32 | `n`, `s`, `w{i}` for each of rows, `e{i}` for each of rows | Attributes (list: key, name, type) |
| Plain entity (`plain`) | 30 x 14 | `n` `e` `s` `w` | Depends on another (tick) |
| Relationship (`relation`) | 30 x 18 | `n` `e` `s` `w` | - |
| Attribute (`attribute`) | 26 x 11 | `n` `e` `s` `w` | Key (tick); Worked out (tick); Several (tick) |

Lines: **One to many**; **One to none or many**; **One to one**; **One to none or one**; **Many to many**.

#### Activities and components

`stencils/activity.json`. UML activities, components, deployment and requirements. 24 symbols and 7 kinds of line.

![Activities and components](M44-trammel/sheets/activity.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Action (`action`) | 36 x 16 | `n` `e` `s` `w` | Is an activity of its own (tick) |
| Call of an activity (`call`) | 36 x 16 | `n` `e` `s` `w` | As action, set to calls = true |
| Action with pins (`pins`) | 54 x 26 | `n`, `s`, `in{i+1}` for each of ins, `out{i+1}` for each of outs | Pins in (list: takes); Pins out (list: gives) |
| Send a signal (`send`) | 38 x 14 | `n` `e` `s` `w` | - |
| Wait for a signal (`receive`) | 38 x 14 | `n`, `e`, `s`, `w` | - |
| Wait for a time (`time`) | 12 x 20 | `n`, `e`, `s`, `w` | - |
| Object passed on (`object`) | 34 x 14 | `n` `e` `s` `w` | State (text); Kind (object, buffer, data store) |
| Partition (`partition`) | 48 x 80 | none | Outside the system (tick); *holds other shapes* |
| Can be interrupted (`interruptible`) | 70 x 44 | `n` `e` `s` `w` | *holds other shapes* |
| For each of many (`expansion`) | 70 x 40 | `in`, `out`, `e`, `w` | They are done (parallel, in turn, stream); Boxes (count, 2 to 8); *holds other shapes* |
| End of one path (`flow-end`) | 8 x 8 | `n` `e` `s` `w` | - |
| Device (`device`) | 56 x 38 | `n`, `e`, `s`, `w` | Kind (text); How many (count, 1 to 999); *holds other shapes* |
| Place programs run in (`environment`) | 56 x 38 | `n`, `e`, `s`, `w` | As device, set to kind = execution environment |
| Component with ports (`component`) | 72 x 34 | `n`, `s`, `l{i+1}` for each of left, `r{i+1}` for each of right | Ports at the left (list: name, interface); Ports at the right (list: name, interface) |
| Port (`port`) | 4 x 4 | `n` `e` `s` `w` | - |
| Interface offered at a port (`offered`) | 18 x 6 | `w` `e` | - |
| Interface needed at a port (`needed`) | 18 x 8 | `w`, `e` | - |
| Interfaces joined (`joined`) | 22 x 8 | `w` `e` | - |
| Frame round a diagram (`frame`) | 120 x 76 | none | Kind (act, cmp, dep, sd, stm, uc, class, pkg, req); Heading (length, 34 to 110); *holds other shapes* |
| Collaboration (`collaboration`) | 70 x 40 | `n` `e` `s` `w` | *holds other shapes* |
| Holds at this point (`invariant`) | 34 x 9 | `n` `e` `s` `w` | Drawn as (state, words) |
| Constraint (`constraint`) | 44 x 18 | `n` `e` `s` `w` | Kind (text) |
| Requirement (`requirement`) | 58 x 40 | `n` `e` `s` `w` | Id (text); Kind (requirement, function, speed, interface, physical, design limit); Risk (low, medium, high); Proved by (test, trial, analysis, inspection) |
| Test case (`test`) | 44 x 16 | `n` `e` `s` `w` | Result (passed, failed, not run) |

Lines: **Next**; **Passes an object**; **Interrupts**; **Uses**; **Talks to**; **Satisfies or proves**; **Contains**.

#### Software in levels

`stencils/context.json`. A system, what is round it, and what is inside, a level at a time. 18 symbols and 4 kinds of line.

![Software in levels](M44-trammel/sheets/context.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Person (`person`) | 42 x 36 | `n`, `e`, `s`, `w` | Outside (tick) |
| Person outside (`person-outside`) | 42 x 36 | `n`, `e`, `s`, `w` | As person, set to outside = true |
| System (`system`) | 46 x 26 | `n` `e` `s` `w` | Outside (tick) |
| System outside (`system-outside`) | 46 x 26 | `n` `e` `s` `w` | As system, set to outside = true |
| Part that runs (`runnable`) | 46 x 28 | `n` `e` `s` `w` | Made with (text); Drawn as (plain, window, phone, command) |
| Part with a window (`window-part`) | 46 x 28 | `n` `e` `s` `w` | As part that runs, set to drawn = window, tech = c++ |
| Data part (`data`) | 42 x 32 | `n` `e` `s` `w` | Made with (text) |
| Files part (`files`) | 42 x 26 | `n`, `e`, `s`, `w` | Kept as (text) |
| Messages part (`messages`) | 50 x 26 | `n` `e` `s` `w` | Made with (text) |
| Component (`component`) | 44 x 26 | `n` `e` `s` `w` | Made with (text) |
| Piece of code (`code`) | 40 x 22 | `n` `e` `s` `w` | Kind (text) |
| Inside a system (`system-boundary`) | 110 x 70 | `n` `e` `s` `w` | Kind (text); *holds other shapes* |
| Inside a part that runs (`part-boundary`) | 90 x 56 | `n` `e` `s` `w` | As inside a system, set to kind = part that runs |
| Inside an organisation (`organisation`) | 120 x 76 | `n` `e` `s` `w` | *holds other shapes* |
| Where it runs (`place`) | 70 x 50 | `n`, `e`, `s`, `w` | Kind (text); How many (count, 1 to 99); *holds other shapes* |
| Words on a line (`relation`) | 38 x 11 | `n` `e` `s` `w` | By way of (text); Step number (count, 0 to 99) |
| Title of the view (`title`) | 100 x 14 | none | Level (Systems around it, Parts that run, Components, Code, Where it runs, Step by step) |
| Key (`key`) | 52 x 46 | none | Rows (list: meaning, drawn as, colour) |

Lines: **Uses**; **Sends, and does not wait**; **Uses each other**; **Runs in**.

#### Data pipelines and learning

`stencils/data-flows.json`. Moving data, checking it, keeping it and learning from it. 24 symbols and 5 kinds of line.

![Data pipelines and learning](M44-trammel/sheets/data-flows.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Source (`source`) | 38 x 16 | `n` `e` `s` `w` | Kind (any, database, file, sensor, web) |
| Where it ends up (`sink`) | 38 x 16 | `n` `e` `s` `w` | Kind (any, database, file, sensor, web) |
| Stream (`stream`) | 54 x 12 | `n` `e` `s` `w` | How fast (text) |
| Topic in partitions (`topic`) | 76 x 32 | `w{i+1}` for each of parts, `e{i+1}` for each of parts | Partitions (list: name, messages held); Places shown (count, 1 to 40) |
| Batch job (`batch`) | 40 x 17 | `n` `e` `s` `w` | How much at a time (text) |
| Transform (`transform`) | 38 x 16 | `n` `e` `s` `w` | What it does (change, filter, add up, sort, split) |
| Filter (`filter`) | 38 x 16 | `n` `e` `s` `w` | As transform, set to does = filter |
| Join (`join`) | 38 x 18 | `a`, `b`, `out`, `n`, `s` | Keeps (both, left, right, all); Joined on (text) |
| Window of time (`window`) | 64 x 26 | `n` `e` `s` `w` | Kind (fixed, sliding, sessions); Shown (count, 1 to 12) |
| Quality gate (`gate`) | 50 x 30 | `in`, `passed`, `failed`, `n` | Checks (list: check, passed) |
| Data table (`table`) | 56 x 28 | `n` `e` `s` `w` | Columns (list: column, key); Rows drawn (count, 1 to 12) |
| Lake (`lake`) | 74 x 28 | `n`, `e`, `s`, `w` | Parts (list: name, holds, width) |
| Warehouse of data (`warehouse`) | 50 x 36 | `n`, `e`, `s`, `w` | Shelves (count, 1 to 8); Boxes on each (count, 1 to 16) |
| Index (`index`) | 38 x 16 | `n` `e` `s` `w` | Finds by (order, words, nearest) |
| Cache (`cache`) | 38 x 16 | `n` `e` `s` `w` | Kept for (text) |
| Schedule (`schedule`) | 34 x 20 | `n`, `e`, `s`, `w` | Days a week (count, 0 to 7) |
| Feature store (`features`) | 56 x 32 | `in`, `train`, `serve`, `n`, `s` | Features (list: name) |
| Model (`model`) | 40 x 18 | `n` `e` `s` `w` | Version (text) |
| Training (`training`) | 40 x 18 | `n` `e` `s` `w` | Rounds (count, 0 to 100000) |
| Evaluation (`evaluation`) | 54 x 28 | `n` `e` `s` `w` | Measures (list: measure, score); Has to reach (percent, 0 to 100) |
| Serving (`serving`) | 40 x 16 | `n`, `e`, `s`, `w` | Copies (count, 1 to 999) |
| Dashboard (`dashboard`) | 56 x 36 | `n` `e` `s` `w` | Charts (list: kind, figure); Across (count, 1 to 8) |
| Notebook (`notebook`) | 44 x 46 | `n`, `e`, `s`, `w` | Cells (list: kind, words) |
| Layers of a network (`net`) | 100 x 56 | `w`, `e` | Layers (list: name, units, colour); Most drawn (count, 3 to 16) |

Lines: **Stream**; **Batch**; **Starts**; **What failed**; **Asks and is told**.

#### Windows and dialogues

`stencils/window-sketch.json`. Sketches of windows, menus and icons, to plan a program with. 24 symbols and 3 kinds of line.

![Windows and dialogues](M44-trammel/sheets/window-sketch.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Window (`window`) | 110 x 76 | `n` `e` `s` `w` | Has the input focus (tick); Back icon (tick); Close icon (tick); Full size icon (tick); Bar down its side (tick); Place down (percent, 0 to 100); Shown down (percent, 5 to 100); Bar along its foot (tick); Place along (percent, 0 to 100); Shown along (percent, 5 to 100); *holds other shapes* |
| Dialogue box (`dialogue`) | 80 x 50 | `n` `e` `s` `w` | As window, set to full = false, down = false, along = false, back = false |
| Pane (`pane`) | 50 x 36 | `n` `e` `s` `w` | Edge (raised, sunk, plain); *holds other shapes* |
| Group of icons (`group`) | 60 x 30 | `n`, `e`, `s`, `w` | Title (text); *holds other shapes* |
| Scroll bar (`scroll-bar`) | 5 x 50 | `n` `e` `s` `w` | Place (percent, 0 to 100); Shown (percent, 5 to 100) |
| Icon bar (`icon-bar`) | 170 x 14 | `l{i+1}` for each of left, `r{i+1}` for each of right | At the left (list: name, drawn as); At the right, from the edge (list: name, drawn as) |
| Menu (`menu`) | 46 x 49 | `in`, `e{i+1}` for each of entries | Entries (list: entry, key, ticked, leads on, dotted line after, faded); Chosen entry (count, 0 to 40) |
| Button (`button`) | 28 x 8 | `n` `e` `s` `w` | Default action (tick); Pressed (tick) |
| Default button (`default-button`) | 30 x 10 | `n` `e` `s` `w` | As button, set to main = true |
| Field (`field`) | 64 x 7 | `n`, `e`, `s`, `w` | Label (text); Room for the label (length, 0 to 60); At its end (none, menu, arrows); Cannot be typed in (tick) |
| Ticks (`ticks`) | 40 x 18 | `r{i+1}` for each of rows | Rows (list: words, ticked) |
| Choice buttons (`choices`) | 40 x 18 | `r{i+1}` for each of rows | Rows (list: words); Chosen (count, 0 to 40) |
| Slider (`slider`) | 50 x 8 | `n` `e` `s` `w` | Place (percent, 0 to 100); Shows its value (tick); Lowest (count, 0 to 10000); Highest (count, 1 to 10000); Unit (text) |
| List (`list`) | 60 x 33 | `n` `e` `s` `w` | Rows (list: first, second); Chosen row (count, 0 to 60); Scroll bar (tick); Headings (tick); First heading (text); Second heading (text); Second starts at (percent, 10 to 90) |
| Tabs (`tabs`) | 80 x 46 | `n`, `e`, `s`, `w` | Tabs (list: name); At the front (count, 1 to 20); *holds other shapes* |
| Tree (`tree`) | 54 x 33 | `n` `e` `s` `w` | Rows (list: name, depth, state); Chosen row (count, 0 to 60) |
| Tiles (`tiles`) | 80 x 40 | `t{i+1}` for each of rows | Tiles (list: name, drawn as); Across (count, 1 to 20); Chosen (count, 0 to 200) |
| Message box (`message`) | 90 x 38 | `n` `e` `s` `w` | Mark (note, question, warning); Buttons, the default last (list: words) |
| Save box (`save`) | 56 x 38 | `n` `e` `s` `w` | Name of the file (text) |
| Toolbar (`toolbar`) | 110 x 9 | `t{i+1}` for each of tools | Tools (list: mark, pressed, space after) |
| Caret (`caret`) | 2.4 x 7 | none | - |
| Pointer (`pointer`) | 6 x 9 | `tip` | Button (none, Select, Menu, Adjust, drag) |
| Picture place (`picture`) | 44 x 30 | `n` `e` `s` `w` | Words (text); Drawn as (cross, scene) |
| Lines of words (`lines`) | 60 x 24 | none | Lines (count, 1 to 30); Last line (percent, 5 to 100); Against (left, centre, right); A heading above (tick) |

Lines: **Opens**; **Goes back to**; **Is explained by**.

### Planning

#### Organisation charts

`stencils/people.json`. Who does what, and who they answer to. 5 symbols and 2 kinds of line.

![Organisation charts](M44-trammel/sheets/people.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Post (`post`) | 40 x 16 | `n` `e` `s` `w` | Stripe (colour) |
| Post with a picture (`person`) | 46 x 18 | `n` `e` `s` `w` | - |
| Assistant (`helper`) | 36 x 12 | `n` `e` `s` `w` | - |
| Vacant post (`vacant`) | 40 x 16 | `n` `e` `s` `w` | - |
| Team (`team`) | 70 x 40 | `n` `e` `s` `w` | *holds other shapes* |

Lines: **Reports to**; **Also works with**.

#### Plans and progress

`stencils/planning.json`. What is to be done, by when, by whom, and how far it is. 17 symbols and 4 kinds of line.

![Plans and progress](M44-trammel/sheets/planning.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Time line (`timeline`) | 170 x 44 | `w`, `e` | Starts at (count, 0 to 9999); Ends at (count, 1 to 9999); A mark every (count, 1 to 1000); Events (list: event, when, side, colour) |
| Dated flag (`flag`) | 28 x 20 | `s`, `w`, `e` | Date (text) |
| Bar plan (`gantt`) | 170 x 58 | `start{i}` for each of rows, `end{i}` for each of rows | How many weeks (count, 1 to 200); Number of the first (count, 0 to 9999); They are (text); Today, weeks gone (count, 0 to 200); Room for names (length, 10 to 100); Tasks (list: task, starts after, length, 0 for a milestone, done, colour) |
| Work package (`package`) | 38 x 21 | `n` `e` `s` `w` | Number (text); Effort (text); Done (percent, 0 to 100) |
| Activity and its times (`activity`) | 44 x 25 | `n` `e` `s` `w` | Earliest start (count, 0 to 99999); Takes (count, 0 to 99999); Latest start (count, 0 to 99999) |
| Card board (`board`) | 160 x 84 | none | Columns (list: name, cards at most, 0 for any, width, colour); *holds other shapes* |
| Card (`card`) | 34 x 22 | `n` `e` `s` `w` | Stripe (colour); Who, in letters (text); Size (text); Stuck (tick) |
| Release train (`train`) | 170 x 22 | `w` `e` | Wagons (list: name, weeks, colour) |
| Month (`calendar`) | 58 x 50 | `n` `e` `s` `w` | Days (count, 28 to 31); The 1st is a (Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday); Marked from (count, 0 to 31); Marked to (count, 0 to 31) |
| Go or stop gate (`gate`) | 16 x 24 | `n` `e` `s` `w` | State (waiting, go, stop) |
| Decisions made (`decisions`) | 150 x 36 | `w{i}` for each of rows, `e{i}` for each of rows | Decisions (list: decision, made by, date, state); First number (count, 0 to 9999) |
| Who is responsible (`duties`) | 120 x 48 | none | People (list: name); Tasks (list: task, a letter for each person); Show the key (tick) |
| Progress bar (`progress`) | 60 x 7 | `n`, `s`, `w` | Done (percent, 0 to 100) |
| Today's line (`today`) | 18 x 60 | none | - |
| Work left, day by day (`burn`) | 90 x 48 | none | At the start (count, 1 to 100000); Days (count, 1 to 100); Left at the end of each day (list: left) |
| Goal and its measures (`goal`) | 76 x 34 | `n` `e` `s` `w` | Measures (list: measure, reached) |
| List to tick off (`actions`) | 70 x 36 | `n` `e` `s` `w` | Things to do (list: what, who, done) |

Lines: **Then**; **No slack**; **Waits for others**; **Is part of**.

#### Rooms and offices

`stencils/rooms.json`. Plans of rooms to scale: 1 mm of paper is 50 mm of floor at first. 24 symbols and 6 kinds of line.

![Rooms and offices](M44-trammel/sheets/rooms.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Room (`room`) | 100 x 80 | `n` `e` `s` `w` | Wall (length, 0.4 to 12); Shows (area, sides, nothing); Scale, 1 to (count, 1 to 1000); *holds other shapes* |
| Wall (`wall`) | 60 x 2.4 | `w` `e` | Kind (solid, light, glass, to come down) |
| Door (`door`) | 18 x 20.4 | `n`, `s` | Hinge (left, right); Leaves (count, 1 to 2); Open, degrees (count, 0 to 90); Wall (length, 0.4 to 12) |
| Window (`window`) | 28 x 2.4 | `n`, `s` | Panes (count, 1 to 12) |
| Opening (`opening`) | 20 x 2.4 | `n`, `s` | - |
| Stairs (`stairs`) | 62 x 20 | `w` `e` | Steps (count, 2 to 60); Up is (to the right, to the left); Cut at (percent, 0 to 90) |
| Lift (`lift`) | 32 x 34 | `door`, `n` | Holds (count, 1 to 60); Door (length, 8 to 60) |
| Desk (`desk`) | 32 x 16 | `n` `e` `s` `w` | Screens (count, 0 to 6); Keyboard (tick); Drawers (none, left, right) |
| Chair (`chair`) | 10 x 10 | `n` `e` `s` `w` | Arms (tick) |
| Table and chairs (`table`) | 56 x 38 | `n` `e` `s` `w` | Seats (count, 0 to 40); Shape (long, round); Seats at the ends (tick) |
| Cupboard (`cupboard`) | 32 x 10 | `n` `e` `s` `w` | Doors (count, 1 to 12) |
| Shelves (`shelf`) | 36 x 7 | `n` `e` `s` `w` | Bays (count, 1 to 30); To the ceiling (tick) |
| Sofa (`sofa`) | 40 x 17 | `n` `e` `s` `w` | Seats (count, 1 to 8) |
| Plant (`plant`) | 12 x 12 | none | Leaves (count, 3 to 16) |
| Printer (`printer`) | 14 x 13 | `n` `e` `s` `w` | - |
| Sink (`sink`) | 24 x 12 | `n` `e` `s` `w` | Bowls (count, 1 to 4); Drainer (tick) |
| Toilet (`toilet`) | 8 x 14 | `n` `e` `s` `w` | - |
| Power socket (`socket`) | 9 x 8 | `n`, `s` | Sockets (count, 1 to 8) |
| Network outlet (`outlet`) | 9 x 8 | `n`, `s` | Ports (count, 1 to 24) |
| Fire exit (`exit`) | 34 x 12 | `n` `e` `s` `w` | It is (right, left, ahead) |
| Fire extinguisher (`extinguisher`) | 10 x 17 | `n`, `e`, `s`, `w` | - |
| Dimension (`dimension`) | 50 x 6 | none | In (m, cm, mm); Ends (strokes, arrows); Scale, 1 to (count, 1 to 1000) |
| North (`north`) | 18 x 18 | none | Turned, degrees (count, 0 to 359) |
| Scale bar (`scale-bar`) | 80 x 8 | none | Parts (count, 1 to 10); Scale, 1 to (count, 1 to 1000) |

Lines: **Wall**; **Light wall**; **Way out**; **Power cable**; **Network cable**; **Water pipe**.

#### Thinking and choosing

`stencils/thinking.json`. Mind maps, causes, comparisons and choices. 23 symbols and 4 kinds of line.

![Thinking and choosing](M44-trammel/sheets/thinking.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Main idea (`centre`) | 44 x 24 | `n` `e` `s` `w`, `ne`, `se`, `sw`, `nw` | Shape (oval, cloud) |
| Branch (`branch`) | 32 x 10 | `n` `e` `s` `w` | More is hidden (no, on the right, on the left) |
| Leaf (`leaf`) | 30 x 6.5 | `w`, `e` | - |
| Sticky note (`sticky`) | 28 x 28 | `n` `e` `s` `w` | Votes (count, 0 to 20) |
| Cause and effect (`fishbone`) | 180 x 84 | none | Ribs (list: kind of cause, first cause, second, third); Length of the head (length, 15 to 100) |
| Why, and why again (`whys`) | 110 x 56 | `n`, `s` | Answers (list: because) |
| Two by two (`matrix`) | 74 x 66 | none | Divided across at (percent, 10 to 90); Divided up at (percent, 10 to 90); *holds other shapes* |
| Strengths and weaknesses (`strengths`) | 116 x 74 | none | Name the sides (tick) |
| Two circles (`circles`) | 76 x 46 | none | Circles (count, 2 to 3); Overlap (percent, 15 to 65) |
| Three circles (`three-circles`) | 72 x 68 | none | As two circles, set to many = 3, over = 58 |
| Pyramid (`pyramid`) | 84 x 58 | none | Levels, from the top (list: name, colour); Width of the top (percent, 0 to 90); Upside down (tick) |
| Funnel (`funnel`) | 94 x 56 | `n`, `s` | Steps (list: step, how many); Width of the end (percent, 5 to 100); Show the numbers (tick) |
| Onion (`onion`) | 68 x 68 | `n` `e` `s` `w` | Rings, from outside (list: name, colour) |
| Cycle (`cycle`) | 76 x 76 | `p{i}` for each of 0 to ceil(n/2)-1, `p{i}` for each of ceil(n/2) to n-1 | Steps (list: step, colour); The other way round (tick) |
| Choice to make (`choice`) | 13 x 13 | `w`, `e`, `n{i}` for each of 1 to if(kind=='end',0,1), `s{i}` for each of 1 to if(kind=='end',0,1) | Kind (choice, chance, end); Worth (text) |
| Left to chance (`chance`) | 13 x 13 | `w`, `e`, `n{i}` for each of 1 to if(kind=='end',0,1), `s{i}` for each of 1 to if(kind=='end',0,1) | As choice to make, set to kind = chance |
| End of a branch (`end`) | 13 x 13 | `w` | As choice to make, set to kind = end |
| Options with scores (`options`) | 130 x 42 | none | Options (list: option, 1st score, 2nd score, 3rd score, 4th score); 1st counts (count, 0 to 100); 2nd counts (count, 0 to 100); 3rd counts (count, 0 to 100); 4th counts (count, 0 to 100); Good, from (count, 0 to 100000) |
| Scales (`scales`) | 50 x 36 | `s` | Tilt to the right (count, -10 to 10) |
| For and against (`forces`) | 150 x 54 | none | For (list: force, strength, 1 to 5); Against (list: force, strength, 1 to 5) |
| Target (`target`) | 20 x 20 | `n` `e` `s` `w` | Rings (count, 1 to 10); Off the middle (percent, 0 to 100); With an arrow (tick) |
| Question (`question`) | 40 x 16 | `n` `e` `s` `w` | - |
| Idea (`idea`) | 16 x 27 | `n`, `e`, `s`, `w` | - |

Lines: **Branch**; **Twig**; **Has to do with**; **Way or outcome**.

### Engineering

#### Circuits

`stencils/circuits.json`. Parts for circuit drawings. Two-ended parts stand up when made tall. 24 symbols and 5 kinds of line.

![Circuits](M44-trammel/sheets/circuits.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Resistor (`resistor`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0), `wiper` for each of 1 to if(adjust=='sliding contact',if(up,0,1),0), `wiper` for each of 1 to if(adjust=='sliding contact',if(up,1,0),0) | Value (text); Drawn as (rectangle, zigzag); Changed by (none, variable, preset, sliding contact, light, heat) |
| Variable resistor (`variable-resistor`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0), `wiper` for each of 1 to if(adjust=='sliding contact',if(up,0,1),0), `wiper` for each of 1 to if(adjust=='sliding contact',if(up,1,0),0) | As resistor, set to adjust = variable |
| Capacitor (`capacitor`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Value (text); Kind (plain, electrolytic, variable) |
| Electrolytic capacitor (`electrolytic`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | As capacitor, set to kind = electrolytic, value = 100 µf |
| Inductor (`inductor`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Value (text); Core (air, iron, ferrite) |
| Diode (`diode`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Type (text); Kind (plain, zener, Schottky, gives light, senses light) |
| Light-emitting diode (`led`) | 22 x 18 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | As diode, set to kind = gives light, value = red |
| Switch (`switch`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Note (text); Closed (tick) |
| Push button (`button`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Note (text); When pressed it (makes, breaks) |
| Fuse (`fuse`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Value (text) |
| Battery (`battery`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Value (text); Cells (count, 1 to 6) |
| Crystal (`crystal`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Value (text) |
| Motor (`motor`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | Value (text); Kind (motor, lamp, generator, voltmeter, ammeter, steady supply, alternating supply, current supply) |
| Lamp (`lamp`) | 22 x 16 | `a` for each of 1 to if(up,0,1), `b` for each of 1 to if(up,0,1), `a` for each of 1 to if(up,1,0), `b` for each of 1 to if(up,1,0) | As motor, set to kind = lamp, value = 6 v |
| Transistor (`transistor`) | 27 x 20 | `control`, `top`, `bottom` | Kind (NPN, PNP, N channel, P channel); Type (text); Circle round it (tick) |
| Op amp (`op-amp`) | 32 x 24 | `minus`, `plus`, `out`, `v_plus` for each of 1 to if(supplies,1,0), `v_minus` for each of 1 to if(supplies,1,0) | Minus input on top (tick); Show the supplies (tick); Type (text) |
| Relay (`relay`) | 44 x 28 | `coil_1`, `coil_2`, `common`, `rest`, `worked` | Coil on (tick); Type (text) |
| Speaker (`speaker`) | 22 x 18 | `a`, `b` | Kind (speaker, buzzer, microphone); Value (text) |
| Supply rail (`rail`) | 16 x 12 | `s` | Drawn as (bar, arrow, circle) |
| Ground (`ground`) | 12 x 12 | `n` | Kind (earth, signal, chassis); Words (text) |
| Integrated circuit (`chip`) | 52 x 46 | `l{i}` for each of 1 to len(lefts), `r{i}` for each of 1 to len(rights), `t{i}` for each of 1 to len(tops), `b{i}` for each of 1 to len(bottoms) | Type (text); Pins on the left (list: name, number, kind); Pins on the right (list: name, number, kind); Pins on top (list: name, number, kind); Pins beneath (list: name, number, kind); Mark pin 1 corner (tick) |
| Connector (`connector`) | 26 x 32 | `p{i}` for each of 1 to len(pins) | Pins (list: name); Kind (plug, socket) |
| Test point (`test-point`) | 16 x 10 | `s` | Cross in it (tick) |
| Junction (`junction`) | 3 x 3 | `n` `e` `s` `w` | Filled in (tick) |

Lines: **Wire**; **Bus, many wires**; **Supply**; **Ground return**; **Moves together**.

#### Process plant

`stencils/plant.json`. Tanks, machines, valves and instruments, joined by pipes. 24 symbols and 7 kinds of line.

![Process plant](M44-trammel/sheets/plant.svg)

| Symbol | Size, mm | Connection points | Its own properties |
|---|---|---|---|
| Tank (`tank`) | 28 x 26 | `n`, `in`, `w`, `e`, `high`, `s` | Roof (flat, cone, dome, open); Level (percent, 0 to 100) |
| Vessel (`vessel`) | 18 x 34 | `n` `e` `s` `w` | Level (percent, 0 to 100); Mist pad (tick) |
| Stirred reactor (`reactor`) | 24 x 38 | `in`, `vent`, `w`, `e`, `s`, `cool-in{i}` for each of 1 to if(jacket,1,0), `cool-out{i}` for each of 1 to if(jacket,1,0) | Stirrers (count, 1 to 4); Jacket (tick) |
| Column (`column`) | 14 x 54 | `n`, `feed`, `back`, `boil`, `s` | Inside (trays, packing, nothing); Trays or beds (count, 1 to 100); Height of the feed (percent, 5 to 95) |
| Separator (`separator`) | 46 x 22 | `w`, `gas`, `heavy`, `light{i}` for each of 1 to if(phases==3,1,0) | Parts it makes (count, 2 to 3); Place of the weir (percent, 35 to 85) |
| Cyclone (`cyclone`) | 16 x 30 | `n`, `in`, `s` | - |
| Pump (`pump`) | 15 x 15 | `w`, `e`, `n` | Kind (centrifugal, piston, gear); Running (tick) |
| Compressor (`compressor`) | 17 x 17 | `w`, `e` | Stages (count, 1 to 12) |
| Fan (`fan`) | 15 x 15 | `w`, `e` | Blades (count, 2 to 8) |
| Heat exchanger (`exchanger`) | 18 x 18 | `n`, `e`, `s`, `w` | What it does (exchanges, heats, cools) |
| Furnace (`furnace`) | 28 x 38 | `n`, `in`, `out`, `fuel` | Turns of the tube (count, 1 to 12) |
| Filter (`filter`) | 16 x 16 | `w`, `e`, `n` | Meshes (count, 1 to 8) |
| Mixer in a pipe (`mixer`) | 28 x 9 | `w`, `e`, `add` | Turns (count, 1 to 20) |
| Valve (`valve`) | 16 x 16 | `w{i}` for each of 1 to if(kind=='relief',0,1), `e`, `s{i}` for each of 1 to if(kind=='relief',1,if(kind=='three-way',1,0)), `n{i}` for each of 1 to if(drive and by!='nothing' and by!='hand',1,0) | Kind (plain, gate, globe, ball, butterfly, check, relief, three-way); Closed (tick); Worked by (nothing, hand, motor, air, magnet); If its power fails (not said, opens, closes, stays) |
| Control valve (`control-valve`) | 16 x 16 | `w{i}` for each of 1 to if(kind=='relief',0,1), `e`, `s{i}` for each of 1 to if(kind=='relief',1,if(kind=='three-way',1,0)), `n{i}` for each of 1 to if(drive and by!='nothing' and by!='hand',1,0) | As valve, set to kind = globe, by = air, fails = closes |
| Check valve (`check-valve`) | 16 x 16 | `w{i}` for each of 1 to if(kind=='relief',0,1), `e`, `s{i}` for each of 1 to if(kind=='relief',1,if(kind=='three-way',1,0)), `n{i}` for each of 1 to if(drive and by!='nothing' and by!='hand',1,0) | As valve, set to kind = check |
| Relief valve (`relief-valve`) | 16 x 16 | `w{i}` for each of 1 to if(kind=='relief',0,1), `e`, `s{i}` for each of 1 to if(kind=='relief',1,if(kind=='three-way',1,0)), `n{i}` for each of 1 to if(drive and by!='nothing' and by!='hand',1,0) | As valve, set to kind = relief |
| Instrument (`instrument`) | 15 x 15 | `n` `e` `s` `w` | Letters (text); Number (text); Mounted (on the plant, control room, behind the panel, local panel); Kind (instrument, shared display, computer, logic controller); Alarm when high (tick); Alarm when low (tick) |
| Conveyor (`conveyor`) | 64 x 8 | `on`, `off{i}` for each of 1 to if(left,0,1), `off{i}` for each of 1 to if(left,1,0) | Kind (belt, screw); Rollers or turns (count, 0 to 60); Goes to the left (tick); Thickness (length, 2 to 30) |
| Silo (`silo`) | 20 x 38 | `n`, `w`, `e`, `s` | Level (percent, 0 to 100); Legs (tick) |
| Motor (`motor`) | 13 x 13 | `n` `e` `s` `w` | Letter (text); Speed can change (tick) |
| Reducer (`reducer`) | 12 x 10 | `w`, `e` | Small end (percent, 10 to 100); Flat below (tick) |
| Drain (`drain`) | 11 x 12 | `n`, `s` | With a trap (tick) |
| Way of the flow (`arrow`) | 18 x 7 | `w` `e` | Stream number (text); To the left (tick) |

Lines: **Main pipe**; **Other pipe**; **Electric signal**; **Instrument air**; **Joins an instrument**; **Pipe kept warm**; **Solids**.
