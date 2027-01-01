# !TimePlanner

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!TimePlanner**

Plan a piece of work: what has to be done, by whom, in which order and by when. You type the tasks in a grid, and the chart above draws them as bars along the days. It suits a shed, a wedding, a house move or a year's work for twenty people.

**New in rr40.** The downloads today are rr38.

![!TimePlanner: a garden shed, with its bars and links above and its tasks below](pictures/timeplanner.jpg)

## How to start

1. Open !TimePlanner from the Office tab of !Launch, and click SELECT on its icon on the icon bar. An empty plan opens.
2. Type `Buy the paint` under Name, press Tab, type `4h` for its length, and press Return.
3. Type `Wash the walls` with `1d`, and `Paint` with `3d`, in the same way.
4. Click the cell of Paint under **Waits for**, and type `1, 2`. Its bar moves to the day when both are done.
5. Click its cell under **Who**, and type the names, with commas between them.
6. Press F3, type a name, and drag the icon to a Filer window.

For a larger plan to look at, open GardenShed in Documents.Samples.Plans, in Home.

## Common jobs

| To do this | Do this |
| --- | --- |
| Begin from a plan that is made | New plan, on the icon's menu: stages, sprints, a building job or an event |
| Move a task | drag its bar |
| Link two tasks | drag from one bar to the other with ADJUST |
| Make a row of tasks follow each other | select them and press Ctrl-L |
| Put tasks inside another | select them and press Ctrl and the right arrow |
| Mark a day that matters | a task with the length `0`, which is drawn as a diamond |
| Say who is away, and when | Plan > People... |
| Spread the work when somebody has too much | Plan > Even out the work |
| See everything about a task | double-click its bar |

## What you can type

| Column | For example |
| --- | --- |
| Length | `3d`, `4h`, `2w`, `1mo`, or `5ed` for days that count weekends too |
| Start | `3 May`, `fri`, `today`, or `+5` for five days from now |
| Who | `Asha 50%, Ben` |
| Waits for | `3`, or `3+2d` to wait two working days more |

## Keys

| Key | What it does |
| --- | --- |
| Return, Tab | enter, then go down or to the right |
| F2 | change what is in the cell |
| Insert, Ctrl-K | a new task, delete the chosen ones |
| Ctrl-L, Ctrl-U | link, unlink |
| Ctrl-D | everything about the task |
| Ctrl-B | turn the red colour off, and on again |
| F5, Shift-F5 | go to today, show the whole plan |
| Ctrl-E | export |
| Ctrl-Z, Ctrl-Y | undo, redo |

## Files

| | |
| --- | --- |
| Opens | its own plans, CSV files, and Microsoft Project's XML |
| Exports | seven kinds of chart as PDF, SVG, PNG or Draw files, the table as CSV for [!Ledger](ledger.md), and the plan as XML for Microsoft Project |

## Advice

- **Type the tasks first, and link them second.** At the start all the bars begin on the same day. The links give you the dates.
- **Watch the red bars.** If one of them slips, the end of the whole plan slips. The others have some slack, and the foot says how much.
- **Let links set the dates.** A task that you drag is pinned, and then starts no earlier than that day. Clear its Start cell to take the pin out.
- **Look for red names.** That person has more work on a day than time for it.
- **Set the baseline when everybody has agreed.** It is on the Plan menu. A grey line then stays where each bar was, and the column Slip says how late a task has become.
- **Put a deadline on what must not be late.** It moves nothing, and warns you when the task will miss it.
- **Use Plan on a page for a meeting.** It is one of the charts in Export, and has only the main parts and the milestones.

**In rr41** there is a second sample, Year2026: the work that became ROSLIN, as a plan of 234 tasks. Its groups are folded, so click the triangle beside a name to open one.

## More

- [The guide to !TimePlanner](../ROSLINLANG/rosapps/apps/timeplanner.md) has typing in the grid, links, days and people, charts and the keys.
- [!Ledger](ledger.md) takes the table for sums of your own.
- [!Trammel](trammel.md) draws flowcharts and diagrams, and [!Present](present.md) makes the slides for the meeting.
