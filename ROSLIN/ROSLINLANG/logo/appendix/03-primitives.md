# The primitives

This appendix lists every primitive that Logo has, by name. Where there are several names, they are the same primitive. `"name` is the name of something, and a list is in square brackets. The chapters of [Primitives by subject](../library/01-the-turtle.md) give more detail.

The operators `+ - * /` and `= <> < > <= >=` are written between their inputs. `?` is the thing that a template is given, `?rest` is what comes after it, and `#` is its number. `` ` `` before a list puts values in it: `,[...]` is run, and `,@[...]` is run and joined in. `.macro` begins a macro as `to` begins a procedure.

| Name | How it is used | What it does |
|---|---|---|
| `allopen` | `allopen` | the open files, as a list |
| `and` | `and a b` | true if both are; more in round brackets |
| `apply` | `apply template inputs` | runs a template with a list of inputs |
| `arc` | `arc angle radius` | draws part of a circle round the turtle |
| `arctan` | `arctan x` | in degrees; `(arctan x y)` is the angle of a point |
| `arity` | `arity "name` | how many inputs: the least, the usual and the most |
| `array` | `array n` | an array of n places; `(array n first)` |
| `arrayp`, `array?` | `arrayp x` | whether it is an array |
| `arraytolist` | `arraytolist a` | its things, as a list |
| `ascii` | `ascii c` | a character's number |
| `ashift` | `ashift n places` | n's bits shifted left, or right if places is negative; the sign is kept |
| `ask` | `ask n list` | runs the list with turtle n alone told |
| `back`, `bk` | `back n` | the turtle moves back |
| `background`, `bg`, `backgroundcolour` | `background` | the background's colour |
| `beforep`, `before?` | `beforep a b` | whether word a comes before b, by the characters' numbers |
| `bitand` | `bitand a b` | the bits that both have |
| `bitnot` | `bitnot n` | every bit inverted |
| `bitor` | `bitor a b` | the bits that either has |
| `bitxor` | `bitxor a b` | the bits that one has and not the other |
| `buried` | `buried` | what is buried: procedures, variables and properties |
| `buriedp`, `buried?` | `buriedp list` | whether they are |
| `bury` | `bury "name` | hides it from `poall`, `erall` and `save` |
| `buryall` | `buryall` | buries everything |
| `buryname` | `buryname "name` | buries a variable |
| `butfirst`, `bf` | `butfirst x` | all but the first |
| `butfirsts`, `bfs` | `butfirsts list` | `butfirst` of each thing in it |
| `butlast`, `bl` | `butlast x` | all but the last |
| `bye` | `bye` | ends Logo |
| `cascade` | `cascade times template start` | a template used on its own result, so many times, or until a test |
| `case` | `case value clauses` | the clause whose list has the value |
| `catch` | `catch "name list` | runs the list, until `throw` with that name |
| `char` | `char n` | the character with that number |
| `clean` | `clean` | clears the picture and leaves the turtle |
| `clearscreen`, `cs` | `clearscreen` | clears the picture and sends the turtle home |
| `cleartext`, `ct` | `cleartext` | clears the text |
| `close` | `close "file` | closes a file |
| `closeall` | `closeall` | closes them all |
| `closewindow` | `closewindow win` | hides a window |
| `combine` | `combine a b` | `word` if b is a word, and `fput` if it is a list |
| `cond` | `cond clauses` | the first clause whose test is true |
| `contents` | `contents` | the names of everything that is not buried |
| `continue`, `co` | `continue` | resumes after `pause` |
| `control` | `control win "id` | a control's value |
| `copydef` | `copydef "new "old` | copies a procedure to another name |
| `cos` | `cos x` | in degrees |
| `count` | `count x` | how many characters or things |
| `crossmap` | `crossmap template lists` | a template with every choice of one thing from each list |
| `cslsload` | `cslsload "name` | loads a program from the book *Computer Science Logo Style*, if you have them |
| `define` | `define "name text` | makes a procedure from a list |
| `definedp`, `defined?` | `definedp "name` | whether you made a procedure of that name |
| `.defmacro` | `.defmacro "name text` | `define`, for a macro |
| `dequeue` | `dequeue "name` | takes the first thing from a queue |
| `desktop` | `desktop "name` | makes the program a desktop task |
| `difference` | `difference a b` | a - b |
| `do.until` | `do.until list test` | runs the list, and again until the test is true |
| `do.while` | `do.while list test` | runs the list, and again while the test is true |
| `dribble` | `dribble "file` | keeps a copy of what is typed and printed |
| `dump` | `dump` | shows how Logo has compiled what was run, for its developers |
| `edall` | `edall` | edits everything |
| `edit`, `ed` | `edit "name` | edits a procedure, or a list of them |
| `edn` | `edn "name` | edits a variable |
| `edns` | `edns` | edits all the variables |
| `edpl` | `edpl "name` | edits a name's properties |
| `edpls` | `edpls` | edits all the properties |
| `edps` | `edps` | edits all the procedures |
| `emptyp`, `empty?` | `emptyp x` | whether it is empty |
| `end` | `end` | ends a procedure |
| `eofp`, `eof?` | `eofp` | whether the file has been read to its end |
| `.eq` | `.eq a b` | whether they are the same object |
| `equalp`, `equal?` | `equalp a b` | whether they are the same |
| `erall` | `erall` | erases everything |
| `erase`, `er` | `erase "name` | erases a procedure, or a list of them |
| `erasefile`, `erf` | `erasefile "file` | removes a file |
| `ern` | `ern "name` | erases a variable |
| `erns` | `erns` | erases all the variables |
| `erpl` | `erpl "name` | erases a name's properties |
| `erpls` | `erpls` | erases all the properties |
| `erps` | `erps` | erases all the procedures |
| `error` | `error` | the last mistake: its number, its message, the procedure and the line |
| `event` | `event` | the event being handled, as a list |
| `eventloop` | `eventloop` | runs what `when` set for each event, until the window is closed |
| `exp` | `exp x` | e to the power x |
| `fence` | `fence` | leaving the picture is an error |
| `filep`, `file?` | `filep "file` | whether there is such a file |
| `fill` | `fill` | fills round the turtle, up to the lines |
| `filled` | `filled colour list` | runs the list, and fills the shape it drew |
| `filter` | `filter template list` | those for which the template is true |
| `find` | `find template list` | the first for which it is |
| `first` | `first x` | the first character or thing |
| `firsts` | `firsts list` | `first` of each thing in it |
| `for` | `for [name a b step] list` | runs the list for each number |
| `foreach` | `foreach list template` | runs the template for each thing |
| `forever` | `forever list` | runs the list until something stops it |
| `forget` | `forget n` | removes a turtle |
| `form` | `form x width places` | a number as text |
| `forward`, `fd` | `forward n` | the turtle moves forward |
| `fput` | `fput x list` | x at the front of the list |
| `fullscreen`, `fs` | `fullscreen` | the picture alone |
| `fulltext` | `fulltext "name` | a procedure as a list of its lines, as they were typed |
| `gensym` | `gensym` | a word not used before |
| `global` | `global "name` | names a variable that belongs to no procedure |
| `goto` | `goto "name` | goes to `tag "name` in the same procedure |
| `gprop` | `gprop "name "property` | the property's value |
| `greaterequalp`, `greaterequal?` | `greaterequalp a b` | a >= b |
| `greaterp`, `greater?` | `greaterp a b` | a > b |
| `hatch` | `hatch n shape` | makes turtle n |
| `heading` | `heading` | which way the turtle points |
| `hideturtle`, `ht` | `hideturtle` | the turtle is not drawn |
| `home` | `home` | the turtle moves to the middle, pointing up |
| `if` | `if test list` | runs the list if the test is true; a second list is run when it is not |
| `ifelse` | `ifelse test list list` | runs the first list, or the second |
| `iffalse`, `iff` | `iffalse list` | runs it if the last `test` was false |
| `iftrue`, `ift` | `iftrue list` | runs it if the last `test` was true |
| `ignore` | `ignore x` | does nothing with a result |
| `int` | `int x` | x without its fractional part |
| `invoke` | `invoke template x` | runs a template with one input, or more in round brackets |
| `iseq` | `iseq a b` | the whole numbers from a to b |
| `item` | `item n x` | the one in place n |
| `keyp`, `key?` | `keyp` | whether a character is waiting |
| `label` | `label x` | writes on the picture |
| `labelsize` | `labelsize` | how big a label is |
| `last` | `last x` | the last character or thing |
| `left`, `lt` | `left n` | the turtle turns left |
| `lessequalp`, `lessequal?` | `lessequalp a b` | a <= b |
| `lessp`, `less?` | `lessp a b` | a < b |
| `list` | `list a b` | a list of them; more in round brackets |
| `listp`, `list?` | `listp x` | whether it is a list |
| `listtoarray` | `listtoarray list` | an array of the same things |
| `ln` | `ln x` | the natural logarithm |
| `load` | `load "file` | runs a file |
| `loadwindow` | `loadwindow "file` | opens a window drawn in !Glazier; `(loadwindow "file "id)` one of several |
| `local` | `local "name` | a variable local to this procedure |
| `localmake` | `localmake "name x` | the same, with a value |
| `log10` | `log10 x` | the logarithm to 10 |
| `logoplatform` | `logoplatform` | `ROSLIN` |
| `logoversion` | `logoversion` | the UCBLogo that this one follows |
| `lowercase` | `lowercase w` | in lower case |
| `lput` | `lput x list` | x at the end of the list |
| `lshift` | `lshift n places` | the same as `ashift`, but the sign moves too |
| `macroexpand` | `macroexpand list` | what a macro returns, without running it |
| `macrop`, `macro?` | `macrop "name` | whether it is a macro |
| `make` | `make "name x` | gives a variable a value |
| `makewindow` | `makewindow "json` | opens a window from Declaritive's description |
| `map` | `map template list` | the template's result for each thing |
| `map.se` | `map.se template list` | the results joined, as `sentence` does |
| `.maybeoutput` | `.maybeoutput x` | `output` if x has a result, and `stop` if not |
| `mdarray` | `mdarray sizes` | an array of several dimensions |
| `mditem` | `mditem places array` | what is there |
| `mdsetitem` | `mdsetitem places array x` | stores x there |
| `member` | `member x list` | the list from x on, or an empty one |
| `memberp`, `member?` | `memberp x list` | whether x is in it |
| `minus` | `minus n` | -n |
| `modulo` | `modulo a b` | the remainder, with b's sign |
| `name` | `name x "name` | `make`, with its inputs reversed |
| `namep`, `name?` | `namep "name` | whether a variable has a value |
| `names` | `names` | the names of the variables |
| `nextevent` | `nextevent` | one event, or `[]` |
| `nodribble` | `nodribble` | ends `dribble` |
| `norefresh` | `norefresh` | does nothing here |
| `not` | `not x` | true if x is false |
| `notequalp`, `notequal?` | `notequalp a b` | whether they differ |
| `numberp`, `number?` | `numberp x` | whether it is a number |
| `openappend` | `openappend "file` | opens a file to add to it |
| `openread` | `openread "file` | opens a file to read |
| `openupdate` | `openupdate "file` | opens a file to read and write |
| `openwindow` | `openwindow win` | shows a window again |
| `openwrite` | `openwrite "file` | creates a new file, or empties an existing one |
| `or` | `or a b` | true if either is |
| `output`, `op` | `output x` | ends the procedure, and x is its result |
| `palette` | `palette n` | a colour of the palette |
| `pause` | `pause` | stops in a procedure, with a prompt |
| `pencolor`, `pc`, `pencolour` | `pencolor` | the pen's colour |
| `pendown`, `pd` | `pendown` | the pen draws |
| `pendownp`, `pendown?` | `pendownp` | whether it does |
| `penerase`, `pe` | `penerase` | the pen erases |
| `penmode` | `penmode` | `paint`, `erase` or `reverse` |
| `penpaint`, `ppt` | `penpaint` | the pen draws in its colour |
| `penreverse`, `px` | `penreverse` | the pen inverts colours |
| `pensize` | `pensize` | how wide it is |
| `penup`, `pu` | `penup` | the pen does not draw |
| `pick` | `pick list` | one of its things, at random |
| `play` | `play abc` | plays a tune |
| `playingp`, `playing?` | `playingp` | whether a tune is still playing |
| `plist` | `plist "name` | a name's properties |
| `plistp`, `plist?` | `plistp "name` | whether it has any |
| `plists` | `plists` | the names that have properties |
| `po`, `printout` | `po "name` | prints a procedure |
| `poall` | `poall` | prints everything |
| `pon` | `pon "name` | prints a variable |
| `pons` | `pons` | prints all the variables |
| `pop` | `pop "name` | takes the first thing from a stack |
| `popl` | `popl "name` | prints a name's properties |
| `popls` | `popls` | prints all the properties |
| `pops` | `pops` | prints all the procedures |
| `pos` | `pos` | where the turtle is |
| `pot` | `pot "name` | prints a procedure's first line |
| `pots` | `pots` | prints the first line of every procedure |
| `power` | `power a b` | a to the power b |
| `pprop` | `pprop "name "property x` | gives a property a value |
| `primitivep`, `primitive?` | `primitivep "name` | whether it is Logo's own |
| `primitives` | `primitives` | all their names |
| `print`, `pr` | `print x` | prints it, with a new line |
| `procedurep`, `procedure?` | `procedurep "name` | whether it is a procedure |
| `procedures` | `procedures` | the names of yours |
| `product` | `product a b` | a * b |
| `programdir` | `programdir` | the directory of the program being run |
| `property` | `property win "id "prop` | one of a control's properties |
| `push` | `push "name x` | puts x on a stack |
| `queue` | `queue "name x` | adds x at the end of a queue |
| `quoted` | `quoted x` | a word with `"` before it, and a list unchanged |
| `quotient` | `quotient a b` | a / b |
| `radarctan` | `radarctan x` | `arctan`, in radians |
| `radcos` | `radcos x` | `cos`, in radians |
| `radsin` | `radsin x` | `sin`, in radians |
| `random` | `random n` | a whole number from 0 to n - 1; `(random a b)` from a to b |
| `readchar`, `rc` | `readchar` | one character |
| `readchars`, `rcs` | `readchars n` | n characters |
| `reader` | `reader` | the file that is read, or an empty list |
| `readlist`, `rl` | `readlist` | a line, as a list |
| `readpos` | `readpos` | the place in the file that is read |
| `readrawline` | `readrawline` | a line, unchanged |
| `readword`, `rw` | `readword` | a line, as a word |
| `reduce` | `reduce template list` | the template between all of them |
| `refresh` | `refresh` | does nothing here |
| `remainder` | `remainder a b` | the remainder, with a's sign |
| `remdup` | `remdup list` | each thing once |
| `remove` | `remove x list` | without x |
| `remprop` | `remprop "name "property` | removes a property |
| `repcount` | `repcount` | the number of the current repetition of `repeat` |
| `repeat` | `repeat n list` | runs the list n times |
| `report` | `report text` | shows the text in the desktop's error box |
| `rerandom` | `rerandom` | the same random numbers from here |
| `reverse` | `reverse list` | the other way round |
| `right`, `rt` | `right n` | the turtle turns right |
| `round` | `round x` | to the nearest whole number |
| `rseq` | `rseq a b n` | n numbers from a to b |
| `run` | `run list` | runs it |
| `runparse` | `runparse list` | the list as it is read to be run |
| `runresult` | `runresult list` | runs it, and returns a list with its result, or an empty one |
| `save` | `save "file` | writes the workspace to a file |
| `savel` | `savel list "file` | writes some of it |
| `savepict` | `savepict "file` | the picture as a Draw file |
| `savesprite` | `savesprite "file` | the picture as a sprite |
| `screensize` | `screensize` | the picture's width and height |
| `scrunch` | `scrunch` | how x and y are stretched |
| `sentence`, `se` | `sentence a b` | one flat list of them |
| `setbackground`, `setbg`, `setbackgroundcolour` | `setbackground c` | the background's colour |
| `.setbf` | `.setbf list x` | changes what follows the first thing of a list, itself |
| `setcontrol` | `setcontrol win "id x` | sets a control's value |
| `.setfirst` | `.setfirst list x` | changes the first thing of a list, itself |
| `setheading`, `seth` | `setheading n` | points the turtle |
| `setitem` | `setitem n array x` | stores x in place n |
| `.setitem` | `.setitem n array x` | `setitem`, without checking whether the array would contain itself |
| `setlabelheight` | `setlabelheight n` | how tall a label is |
| `setpalette` | `setpalette n c` | changes a colour of the palette |
| `setpencolor`, `setpc`, `setpencolour` | `setpencolor c` | the pen's colour |
| `setpensize` | `setpensize n` | how wide the pen is |
| `setpos` | `setpos [x y]` | the turtle moves there |
| `setproperty` | `setproperty win "id "prop x` | sets one of its properties |
| `setread` | `setread "file` | the file to read; `[]` is the window |
| `setreadpos` | `setreadpos n` | the place in it |
| `setscreensize` | `setscreensize [w h]` | the picture's size |
| `setshape`, `setsh` | `setshape name` | the turtle's shape |
| `setturtle` | `setturtle n` | tells turtle n, creating it if it does not exist |
| `setwrite` | `setwrite "file` | the file to print to; `[]` is the window |
| `setwritepos` | `setwritepos n` | the place in it |
| `setx` | `setx n` | the turtle moves across to there |
| `setxy` | `setxy x y` | the turtle moves there |
| `sety` | `sety n` | the turtle moves up or down to there |
| `shape` | `shape` | the turtle's shape |
| `show` | `show x` | prints it, a list with its brackets |
| `shownp`, `shown?` | `shownp` | whether the turtle is drawn |
| `showturtle`, `st` | `showturtle` | the turtle is drawn |
| `sin` | `sin x` | in degrees |
| `sound` | `sound list` | notes as BBC BASIC's SOUND has them |
| `splitscreen`, `ss` | `splitscreen` | the picture and the text |
| `sqrt` | `sqrt x` | the square root |
| `stamp` | `stamp` | prints the turtle's shape on the picture |
| `stay` | `stay` | in the handler of a quit or a close: `eventloop` continues |
| `step` | `step "name` | stops before each line of it |
| `steppedp`, `stepped?` | `steppedp "name` | whether it does |
| `stop` | `stop` | ends the procedure |
| `stopevents` | `stopevents` | ends `eventloop` after this event |
| `substringp`, `substring?` | `substringp a b` | whether word a is in b |
| `sum` | `sum a b` | a + b |
| `tag` | `tag "name` | a place for `goto` |
| `tell` | `tell n` | the turtle, or the list of them, that obeys |
| `test` | `test x` | keeps it for `iftrue` and `iffalse` |
| `text` | `text "name` | a procedure as a list |
| `textscreen`, `ts` | `textscreen` | the text alone |
| `thing` | `thing "name` | a variable's value |
| `throw` | `throw "name` | returns to `catch` with that name; `(throw "name x)` passes x to it |
| `timemilli` | `timemilli` | milliseconds, on a clock that only goes forward |
| `to` | `to name inputs` | begins a procedure |
| `tone` | `tone hertz ms` | one note |
| `towards` | `towards [x y]` | the heading to there |
| `trace` | `trace "name` | reports when it is called |
| `tracedp`, `traced?` | `tracedp "name` | whether it does |
| `turtle` | `turtle` | the first turtle that was told |
| `turtlemode` | `turtlemode` | `wrap`, `window` or `fence` |
| `turtles` | `turtles` | all of them |
| `type` | `type x` | prints it, without a new line |
| `unbury` | `unbury "name` | undoes `bury` |
| `unburyall` | `unburyall` | undoes it for everything |
| `unburyname` | `unburyname "name` | undoes it for a variable |
| `unstep` | `unstep "name` | undoes `step` |
| `until` | `until test list` | runs the list until the test is true |
| `untrace` | `untrace "name` | undoes `trace` |
| `uppercase` | `uppercase w` | in upper case |
| `use` | `use "name` | loads that file from `programdir` |
| `wait` | `wait n` | waits n sixtieths of a second |
| `when` | `when "name list` | what an event does |
| `while` | `while test list` | runs the list while the test is true |
| `who` | `who` | the turtles that were told |
| `window` | `window` | the turtle may leave the picture |
| `word` | `word a b` | one word made of them |
| `wordp`, `word?` | `wordp x` | whether it is a word |
| `wrap` | `wrap` | the turtle returns at the other side |
| `writepos` | `writepos` | the place in the file that is printed to |
| `writer` | `writer` | the file that is printed to, or an empty list |
| `xcor` | `xcor` | how far across the turtle is |
| `ycor` | `ycor` | how far up it is |
