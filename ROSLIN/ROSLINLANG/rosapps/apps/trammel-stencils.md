# Choosing a stencil for !Trammel

A stencil is a set of symbols and kinds of line for one sort of diagram. This page helps you to choose one, and the pages after it show the symbols in each. The guide to [!Trammel](trammel.md) explains how to use them.

## Which stencil do I need?

Find what you want to draw in the first column. The last column is the group in the menu above the symbols.

| I want to draw... | Stencil | Group |
|---|---|---|
| Boxes and arrows of any kind, headings, notes and tables | [Shapes](#shapes) | Basic |
| An office process, or the steps of any task and the decisions in it | [Flowchart](trammel-processes.md#flowchart) | Processes |
| Who does each step, or when | [Lanes](trammel-processes.md#lanes) | Processes |
| A process in an organisation, in BPMN | [Business process](trammel-processes.md#business-process) | Processes |
| What a customer sees and what is behind it, a customer journey, or a chain of events | [Services and event chains](trammel-processes.md#services-and-event-chains) | Processes |
| Where work and stock wait between supplier and customer | [Value stream](trammel-processes.md#value-stream) | Processes |
| Where data comes from and where it is kept | [Data flow](trammel-processes.md#data-flow) | Processes |
| The states of a machine or a program | [States](trammel-processes.md#states) | Processes |
| What could go wrong, and what prevents it | [Faults and hazards](trammel-processes.md#faults-and-hazards) | Processes |
| The architecture of a computer: its memory, buses and devices | [Memory, buses and devices](trammel-computers.md#memory-buses-and-devices) | Computers |
| The inside of a processor | [Processors](trammel-computers.md#processors) | Computers |
| The other parts of a chip, or a chip built from several dies | [Systems on a chip](trammel-computers.md#systems-on-a-chip) | Computers |
| A motherboard, its slots and connectors, and the case | [Boards and enclosures](trammel-computers.md#boards-and-enclosures) | Computers |
| Addresses, registers and the layout of a message | [Memory maps and registers](trammel-computers.md#memory-maps-and-registers) | Computers |
| Instructions passing through a pipeline | [Pipelines](trammel-computers.md#pipelines) | Computers |
| Signals against time | [Timing](trammel-computers.md#timing) | Computers |
| Gates, flip-flops and counters | [Logic gates](trammel-computers.md#logic-gates) | Computers |
| Lists, trees, tables and records in memory | [Data structures](trammel-computers.md#data-structures) | Computers |
| Discs, files and backups | [Storage](trammel-computers.md#storage) | Computers |
| Halls, racks, power and cooling | [Data centre](trammel-computers.md#data-centre) | Computers |
| The machines in an office and how they are joined | [Servers and networks](trammel-networks.md#servers-and-networks) | Networks |
| Services that another company runs for you, and their security | [Hosted services](trammel-networks.md#hosted-services) | Networks |
| The parts of a program and where they run | [Software and deployment](trammel-software.md#software-and-deployment) | Software |
| A system for people who do not know it, one level at a time | [Software in levels](trammel-software.md#software-in-levels) | Software |
| Classes, objects and use cases, in UML | [Classes and use](trammel-software.md#classes-and-use) | Software |
| Activities, components, deployment and requirements, in UML | [Activities and components](trammel-software.md#activities-and-components) | Software |
| Messages between programs, in order | [Sequences](trammel-software.md#sequences) | Software |
| The tables of a database | [Data models](trammel-software.md#data-models) | Software |
| Data that is collected, checked and learned from | [Data pipelines and learning](trammel-software.md#data-pipelines-and-learning) | Software |
| The windows and menus of a program you are planning | [Windows and dialogues](trammel-software.md#windows-and-dialogues) | Software |
| The people in an organisation | [Organisation charts](trammel-planning.md#organisation-charts) | Planning |
| What is to be done, when and by whom | [Plans and progress](trammel-planning.md#plans-and-progress) | Planning |
| A plan of a room or an office, to scale | [Rooms and offices](trammel-planning.md#rooms-and-offices) | Planning |
| Mind maps, causes, comparisons and decisions | [Thinking and choosing](trammel-planning.md#thinking-and-choosing) | Planning |
| Resistors, transistors and other components | [Circuits](trammel-engineering.md#circuits) | Engineering |
| Tanks, pumps, valves and pipes | [Process plant](trammel-engineering.md#process-plant) | Engineering |

If you know the usual name of a diagram, such as Gantt, kanban, SWOT or fishbone, type it in **Find**, above the symbols, which looks in all the stencils. If a stencil is not in the menu, choose **Stencils...** at the end of the menu and tick it.

## Combining stencils

You can use symbols from several stencils in one diagram. Choose another stencil from the menu at any time, and what is on the page does not change. Add headings and notes from Shapes to any diagram.

| Diagram | Start with | Then add |
|---|---|---|
| An office process | [Lanes](trammel-processes.md#lanes), with a lane for each person or department | Steps and decisions from [Flowchart](trammel-processes.md#flowchart) |
| The architecture of a computer | [Memory, buses and devices](trammel-computers.md#memory-buses-and-devices) for the buses, the memory and the devices | Cores and caches from [Processors](trammel-computers.md#processors), and discs from [Storage](trammel-computers.md#storage). Show the addresses on another page with [Memory maps and registers](trammel-computers.md#memory-maps-and-registers) |
| The design of a chip | [Processors](trammel-computers.md#processors) | Domains, networks and links from [Systems on a chip](trammel-computers.md#systems-on-a-chip) |
| An office network | [Servers and networks](trammel-networks.md#servers-and-networks) | Discs and backups from [Storage](trammel-computers.md#storage), and rented services from [Hosted services](trammel-networks.md#hosted-services) |
| The design of a program | [Software in levels](trammel-software.md#software-in-levels) for the whole | [Sequences](trammel-software.md#sequences) for how the parts work together, [Data models](trammel-software.md#data-models) for its database and [Windows and dialogues](trammel-software.md#windows-and-dialogues) for its windows |
| A project | [Plans and progress](trammel-planning.md#plans-and-progress) | [Organisation charts](trammel-planning.md#organisation-charts) for the people, and the list of risks from [Faults and hazards](trammel-processes.md#faults-and-hazards) |

Two of these have an example that you can follow step by step:

- **For an office process**, choose New... from the icon bar menu, double-click Lanes and follow [The first five minutes](trammel.md#the-first-five-minutes) and [The bicycle diagram](trammel-examples.md#the-bicycle-diagram). Use your own departments and steps in place of the shop's. You do not have to type positions as that example does, because the shapes snap into line as you drag them.
- **For the architecture of a computer**, choose New... from the icon bar menu, double-click Block diagram and follow [The design of a computer](trammel-examples.md#the-design-of-a-computer). For a small computer you need only one page, with a processor, a bus, the memory and the devices, so omit the layers and the other pages.

## Choosing between similar stencils

Some stencils have symbols with the same name, such as Rack, Switch, Container and Cache. The difference is in how much each symbol shows and who will read the diagram.

### Processes

- **Flowchart** is right for most processes, because everybody can read it.
- **Business process** has more kinds of event and task. Use it if your readers know BPMN, or if the process has to be agreed between organisations.
- **Services and event chains** is for what a customer experiences. Its event chains are for organisations that already use them.
- **Value stream** is about time. Use it to find where work waits, and not to explain how a step is done.
- **Data flow** shows where information goes, and has no order of steps. For data that programs process in quantity, use **Data pipelines and learning**.

### Computers

- **Memory, buses and devices** shows the whole computer as blocks and connections. Start here for a computer's architecture.
- **Processors** shows what is inside the processor block, such as cores, caches and execution units.
- **Systems on a chip** adds what a large chip has beside its cores, such as power domains, a mesh or stacked memory.
- **Boards and enclosures** shows how the parts look and where they are plugged in, and not how they work together.
- **Memory maps and registers** shows addresses and bits as a hardware manual does. **Data structures** shows how a program arranges its own data.
- **Pipelines** shows instructions at each tick. **Timing** shows the levels of signals.
- **Logic gates** is for 0 and 1. **Circuits** is for components and voltages.

### Networks and machines

- **Servers and networks** shows which machines there are and how they are joined.
- **Hosted services** shows services that you rent, where you do not see the machines.
- **Data centre** shows where the machines are, with their power and cooling.

### Software

- **Software and deployment** has simple symbols with short names. Use it for a picture of layers, or of which program runs on which machine.
- **Software in levels** has room for a sentence in every box. Use it to explain a system to people who do not know it.
- **Classes and use** and **Activities and components** are UML, for readers who know it. The first shows what a program consists of, and the second what it does and where it runs.

### Plans and reasons

- **Plans and progress** is for work that has been decided on. **Thinking and choosing** is for the discussion before it.
- For the cause of a problem in a meeting, use **Cause and effect** in Thinking and choosing. For a formal study of safety, use a fault tree from **Faults and hazards**.

## Reading the pictures

Each picture shows every symbol of a stencil as it first appears, with its name below it. A large stencil has two or three pictures, and the kinds of line are at the end of the last. The red rings are the points where connectors join. They are not part of the symbols, and are not printed.

Most symbols have properties of their own in the right pane, and many draw themselves from a table there. Look at the pane before you draw something by hand.

## Shapes

Use these when no other stencil fits. **Words** is text without a box, **Heading** is larger, and **Container** is a plain shape that holds others. **Title block** contains the document's title, author, date and page number, which come from File > Document.

![The Shapes stencil](../pictures/trammel-set-shapes.jpg)

## The other stencils

- [Stencils for processes](trammel-processes.md)
- [Stencils for computers](trammel-computers.md)
- [Stencils for networks](trammel-networks.md)
- [Stencils for software](trammel-software.md)
- [Stencils for planning](trammel-planning.md)
- [Stencils for engineering](trammel-engineering.md)

## Your own symbols

If no stencil has the symbol you need, make your own as described in [Making your own symbols](trammel.md#making-your-own-symbols).
