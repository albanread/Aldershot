# The examples

In `!OberonIDE` the examples are on the window's menu, under Examples, and each opens as a project of your own. In `!Oberon` the first nine are on the File menu, under Examples, and each opens as a new program. You can change them freely.

| | |
|---|---|
| Hello | the smallest program |
| Primes | the sieve of Eratosthenes, in an array |
| Queens | eight queens on a chessboard, with sets and recursion |
| Animals | records that extend another, and procedures bound to them |
| Words | counts words in a tree |
| Expenses | an application with a window, a menu and files. F5 runs it, and Ctrl-F6 builds it |
| Notes | an application for styled text, with a toolbar, a submenu, undo and a file that keeps the styles |
| Planner | furniture in a room, with shapes that the user drags and a table of the same pieces |
| Sketch | drawing with the pointer, in a control that the program draws itself, with undo |
| Calc | a calculator whose window is drawn in !Glazier, with keys in a grid that names its cells, memory and a history |
| Browser | a file browser drawn in !Glazier, with a toolbar, a tree of folders and a table of their files, in a split |
| Settings | a settings dialogue drawn in !Glazier, with tabs, options, sliders and colours, saved in Choices |
| Converter | a unit converter drawn in !Glazier, which shows the answer as you type |

The last four keep their window in `Layout`, beside the program, with the module that !Glazier generates from it (`CalcLayout`,
for example). Ctrl-L opens the layout in !Glazier, and so does Ctrl-E in `!OberonIDE`. Change it, generate the files again, and the program gains an empty procedure for each
new event.

The library's sources are in `!Oberon.lib`, and are intended to be read.
