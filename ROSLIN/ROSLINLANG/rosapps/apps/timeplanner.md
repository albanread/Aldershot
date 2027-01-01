# !TimePlanner

!TimePlanner plans a piece of work: what has to be done, by whom, in which order and by when. Its window has a chart above and a grid of tasks below. You type the tasks in the grid, and the chart draws them as bars along the days. If you drag a bar in the chart, the dates in the grid change with it.

It suits a shed, a wedding, a house move or a year's work for twenty people. A plan of 5,000 tasks is as quick to type in as a plan of five.

!TimePlanner is a separate program, so its windows, menus and keys differ from those in [Working with the applications](../guide/01-working-with-the-applications.md).

## The first five minutes

This example plans the painting of a room.

1. Double-click !TimePlanner. Its icon appears on the icon bar. Click Select on the icon, and an empty plan opens.
2. The first empty cell under **Name** is chosen. Type `Choose the colours` and press Tab. The next cell is the length. Type `2d`, for two days, and press Return. You are back under Name, in the next row.
3. Type three more tasks in the same way: `Buy the paint` with `4h`, `Wash the walls` with `1d`, and `Paint` with `3d`.
4. Type `The room is ready`, press Tab, type `0` and press Return. A task with no length is a **milestone**, and the chart shows it as a diamond.
5. All the bars start on the same day, because nothing says what comes first. Click the number of the first row, hold Shift and click the number of the fifth. Press Ctrl-L. Each task now waits for the one above it, and arrows join the bars.
6. You can wash the walls while somebody buys the paint. Click the cell of Wash the walls under **Waits for**, type `1` and press Return. It now waits for task 1.
7. Paint has to wait for both, so type `2, 3` in its cell under Waits for.
8. Click the cell of Paint under **Who**, type `Asha, Ben` and press Return.
9. Press Shift-F5, which makes the days as wide as the plan allows. Drag the bar of Buy the paint a day or two to the right. The foot of the window says when it will start. Every task that waits for it moves too. Press Ctrl-Z to undo that.
10. Press F3, type a name in the Save as box, and drag its icon to a Filer window to save the plan.

![The plan of the room, in !TimePlanner's window](../pictures/timeplanner-01.jpg)

For a larger plan to look at, open **GardenShed**, which is in Documents.Samples.Plans in your home directory.

**Year2026**, beside it, is larger still. It is the work of 2026 that became ROSLIN: the programming languages first, then the emulator that our RISC OS work is checked with, the desktop, the applications, the games and the releases. It was made afterwards, so it shows what was done and when. Most of its groups are folded. Click the triangle beside a name to open one, and press Shift-F5 to see the whole year. The column Dates says which dates are estimated, and the notes say how.

## Starting from a plan that is made

Press Menu on the icon bar icon and move to **New plan**. Each of these has tasks, links and people that you can change into your own, and starts today.

| Plan | What it has |
|---|---|
| Empty | nothing |
| Stages and gates | five stages, with a gate after each at which it is decided whether to go on |
| Sprints | four sprints of two weeks and a release |
| Building job | an extension to a house, with its inspections |
| Event | a day with speakers and stands |

To open a plan, double-click its file or drag the file to the icon. A CSV file or a Microsoft Project XML file that you drag to the icon opens as a new plan.

## The window

![The window with the plan of the garden shed](../pictures/timeplanner-02.jpg)

- **The toolbar** has Save, Export and Print, Undo and Redo, then a new task, the task's details, inside and outside, link and unlink, Find, Today, and three buttons for the scale. Hold the pointer over a button for its help.
- **The chart** has a row for each task, with the days along its top. Days on which nobody works are grey, and today has a green line.
- **The bar between the chart and the grid** can be dragged up and down, to give one of them more room.
- **The grid** has the same rows as the chart. If you scroll one, the other follows. A task that you choose in one is chosen in the other.
- **The foot** describes the task that is chosen: its dates, what it waits for, how far it can slip, and anything that is wrong with it.

## Typing in the grid

What you type takes the place of what was in the cell. To change part of it, press F2 or click the cell again. Return enters what you have typed and goes down. Tab enters it and goes to the right, and the next Return goes back to the column in which you began. Escape leaves the cell as it was.

The last row is always empty. Type in it to add a task. Insert adds one above the row that you are in.

| Column | What you can type |
|---|---|
| Name | any words |
| Length | `3` or `3d` for days, `4h`, `2w`, `1mo`, `5ed` for days that count weekends too, and `0` for a milestone |
| Start | a date, before which the task does not start. A pin marks it, and clearing the cell takes it away |
| Finish | a date. The length changes to suit it |
| Done | how much is done, from 0 to 100 |
| Who | names with commas between them, and a share for somebody who does not give it all of their time: `Asha 50%, Ben` |
| Waits for | the numbers of other tasks. See [Links](#links) |
| Priority | Low, Normal, High or Urgent, or the first letter |
| Cost | what the task costs besides its people's time. The cell then shows the whole cost |
| Notes | anything that is worth remembering |

A date can be `3 May`, `3/5`, `3.5.27`, `2027-05-03`, `fri`, `today`, or `+5` for five days from now.

**Choose the columns.** Press Menu over the heading of a column to sort by it, hide it or move it. **Columns**, on the View menu, has them all, with a tick beside those that are shown. There are 24, among them the deadline, the slack, the state, what was spent, and the dates in the baseline. Drag a heading to move the column, and drag the edge of a heading to change its width.

**Fields of your own.** Choose **Fields...** from the Plan menu, and type a name such as Room. The kind can be words, a number, a date, a choice from a list, or yes and no. The field is then a column like the others.

### Tasks inside tasks

Choose some tasks and press Ctrl and the right arrow to put them inside the task above. That becomes a **summary task**. Its dates, its cost and how much of it is done follow from the tasks inside it, so you do not type them. Ctrl and the left arrow brings tasks out again. Click the arrow beside a summary task's name to fold it.

Ctrl and the up or down arrow moves the tasks that are chosen. If you drag a row by its number, it moves too. Cut, Copy and Paste work on whole tasks, and also take rows from a spreadsheet.

## The chart

| Do this | For this |
|---|---|
| Drag the middle of a bar | to move the task |
| Drag its right-hand end | to change its length |
| Drag its left-hand end | to say how much is done |
| Drag from one bar to another with Adjust | to link the two |
| Drag the ring beside the chosen bar to another bar | to link them, with Select |
| Double-click a bar | for a box with everything about the task |
| Drag an empty place | to move the chart |
| Turn the wheel with Ctrl held | to make the days wider or narrower |

Escape gives up a drag. A task that you move is fixed to start no earlier than the day where you leave it, and a pin in the grid marks that.

A dark band in a bar shows how much is done. A bar is red if the task is **critical**, which means that the end of the whole plan slips if this task does. Every other task has some **slack**. Ctrl-B turns the red colour off and on.

F5 goes to today, and Shift-F5 shows the whole plan.

## Links

In the simplest link, one task waits for another to finish. There are four kinds.

| Type | Meaning |
|---|---|
| `3` | starts when task 3 has finished |
| `3SS` | starts when task 3 starts |
| `3FF` | finishes when task 3 finishes |
| `3SF` | finishes when task 3 starts |

Add a time to wait longer or less long. `3+2d` starts two working days after task 3 has finished, and `3-1d` starts one day before that. `3+5ed` counts weekends too, which suits concrete and paint. For several links, put commas between them.

Tasks cannot wait for each other in a ring. If a link would make one, !TimePlanner refuses it and names the tasks.

To make a task keep to a day whatever its links say, open its details with Ctrl-D and choose **Must start on** or **Must finish on** beside Date. The foot warns you if the links do not allow it. A **deadline**, in the same box, moves nothing but gives a warning when the task will be late.

## Days and people

**Title and calendar...**, on the Plan menu, has the day on which the plan starts, the days of the week that are worked and the hours in a day. **Holidays...** has the days on which nobody works. Type `24 Dec to 1 Jan` for a run of days.

**People...** lists everybody who is in the plan. A name that you type under Who is added to it. For each person you can give the share of the day that they have for this work, what they cost for an hour, and the days on which they are away. Their tasks wait until they are back.

If somebody has more work on a day than they have time for, their name is red under Who, and the list of people says when. Choose **Even out the work** from the Plan menu to put tasks off until their people are free. Tasks with a higher priority go first. A task that has begun is not moved. **Clear the delays** puts the tasks back.

![The list of people](../pictures/timeplanner-03.jpg)

## Following the work

1. When the plan is agreed, choose **Set the baseline** from the Plan menu. The chart then has a grey line under each bar, which stays where the bar was.
2. While the work goes on, type how much is done under Done. If a task began or ended on another day, the columns Began and Ended take the real dates.
3. Compare the bars with the grey lines. The column Slip says how much later each task will finish.

**Figures...**, on the Plan menu, compares money as well. *Planned value* is the cost of the work that was to be done by now, *earned value* is the budget of what is done, and *spent* is what it cost. If the schedule index is less than 1, the work is behind. If the cost index is less than 1, it is dearer than was planned. The forecast is what the whole will cost if the work goes on as it has until now.

## Charts and paper

Press Ctrl-E, or choose **Export...** from the File menu. The window shows the chart as it will be.

![The Export window, with the network diagram](../pictures/timeplanner-04.jpg)

| Chart | What it is for |
|---|---|
| Time chart | the whole plan, with the columns of the grid at its left |
| Plan on a page | the main parts and the milestones, for a slide or a meeting |
| Network diagram | what waits for what |
| Breakdown | the parts of the work, as a tree |
| Load | how busy each person is, day by day or week by week |
| Progress | the money that was planned, earned and spent |
| Table of tasks | the grid, as a table |

Choose PDF for reading and printing, SVG for the web and !Draft, a Draw file for !Draw and !Publish, or PNG for a picture. The table can also be a CSV file for !Ledger. **The plan, for another program** is an XML file that Microsoft Project and many others can read.

**Print...** has the same charts, on one sheet or on several. Each sheet of a long time chart has the names and the days again, so that the sheets can be put side by side.

## Keys

| Key | What it does |
|---|---|
| Return, Tab | enter, then go down or to the right |
| F2 | change what is in the cell |
| Insert | a new task |
| Ctrl-K | delete the chosen tasks |
| Ctrl and an arrow | right: inside. Left: outside. Up and down: move |
| Ctrl-L, Ctrl-U | link and unlink |
| Ctrl-D | everything about the task |
| Ctrl-Z, Ctrl-Y | undo and redo |
| Ctrl-X, Ctrl-C, Ctrl-V | cut, copy and paste |
| Ctrl-A | choose all the tasks |
| Ctrl and - or + | fold and unfold |
| Ctrl-B | show the critical path |
| F3 | save |
| Ctrl-E, Print | export and print |
| F4, Shift-F4 | find, and find the next |
| F5, Shift-F5 | go to today, and show the whole plan |
| Ctrl-F2 | close the window |
| F1 | this guide |

## The file

A plan is a text file of type TimePlan (&A97), so a program can write one and !Edit can open it.

```
TimePlan 1
title: Paint the room
start: 2027-03-01
person: Asha
  rate: 18.50

task: 1 Buy the paint
  length: 4h
  who: Asha
task: 2 Paint
  length: 3d
  after: 1 FS+1d
```

Each line has a key, a colon and a value, and a line that begins with spaces belongs to the thing above it. The number of a task is its own, and links use it even when the task moves to another row. If a file is damaged, !TimePlanner opens what it can under another name and lists what it could not read.
