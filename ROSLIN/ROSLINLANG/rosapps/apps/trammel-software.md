# Stencils for software

These stencils are in **Software** in the menu above the symbols. They show what a program consists of, how its parts work together, and how it looks. [Choosing a stencil for !Trammel](trammel-stencils.md) compares them with the others.

## Software and deployment

Use **Layers** for a simple picture of a system, or a separate **Layer** for each level if you want to put parts in it. For deployment, place the parts in a Node, Virtual machine or Container. The lines show whether a call waits for an answer. The symbols have little room for words, so if each part needs an explanation use [Software in levels](#software-in-levels).

![The Software and deployment stencil](../pictures/trammel-set-software.jpg)

## Software in levels

Use this to explain a system to people who do not know it. Draw each level on its own page, and link each box to the page that shows its inside:

1. The system as one box, with the people and the other systems around it.
2. The parts that run, such as programs and databases, inside the system.
3. The components inside one of those parts.

The method is known as C4, which calls the parts of the second level containers. Each box has a name, what it is made with and a sentence about what it does. The symbols called "outside" are for people and systems that are not yours. Put a Title of the view on every page, and a Key on the first.

![The Software in levels stencil, part 1 of 2](../pictures/trammel-set-context-1.jpg)

![The Software in levels stencil, part 2 of 2](../pictures/trammel-set-context-2.jpg)

## Classes and use

This is UML for the design of a program. Attributes and operations are tables in the right pane, and each row has its own connection point. The six kinds of line are the UML relationships.

![The Classes and use stencil](../pictures/trammel-set-classes.jpg)

## Activities and components

This has the UML diagrams that are not in [Classes and use](#classes-and-use). Use it when your readers know UML or a standard asks for it. For other readers, [Flowchart](trammel-processes.md#flowchart) and [Software and deployment](#software-and-deployment) are easier to follow.

- **Activities**: use Action, the signals and Object passed on, with a Partition for whoever does the work. Take Start, End, Choice, and Fork or join from [States](trammel-processes.md#states).
- **Components**: Component with ports has a table of ports for each side.
- **Deployment**: Device and Place programs run in are containers.
- **Requirements**: join a Requirement to its Test case with **Satisfies or proves**.

**Frame round a diagram** goes round any of them, and has a Kind for each type of diagram.

![The Activities and components stencil, part 1 of 2](../pictures/trammel-set-activity-1.jpg)

![The Activities and components stencil, part 2 of 2](../pictures/trammel-set-activity-2.jpg)

## Sequences

Place a **Taking part** for each person or program, side by side. Draw the messages between them from the top down, because time runs down the page. A Frame marks messages that repeat, or happen only sometimes.

![The Sequences stencil](../pictures/trammel-set-sequence.jpg)

## Data models

For the tables of a database, use **Entity** with a row for each column. The lines show how many of one thing belong to another. For a first sketch, use Plain entity, Relationship and Attribute.

![The Data models stencil](../pictures/trammel-set-entities.jpg)

## Data pipelines and learning

Use this for data that is collected, checked and stored by programs, and for machine learning. Draw it from left to right, from Source to Where it ends up. The lines **Stream** and **Batch** show whether data moves continuously or in quantities.

**Quality gate** has a table of checks, and separate connection points for the data that passes and the data that fails. Use the line **What failed** for the second. For learning, join Feature store, Training, Model, Evaluation and Serving. **Layers of a network** draws a neural network from a table of its layers.

![The Data pipelines and learning stencil, part 1 of 2](../pictures/trammel-set-data-flows-1.jpg)

![The Data pipelines and learning stencil, part 2 of 2](../pictures/trammel-set-data-flows-2.jpg)

## Windows and dialogues

Use this to plan a ROSLIN application before you write it. Sketch each window, show it to somebody who will use it, and change it while that is still easy.

1. Place a **Window** or a **Dialogue box**. Ticks in the right pane add and remove its Back, Close and Full size icons and its scroll bars.
2. Put fields, buttons and lists in it. Window, Dialogue box, Pane, Group of icons and Tabs are containers, so the icons move with them.
3. Type the entries of a **Menu** in its table, with their keys, ticks and submenus. Each entry has its own connection point.
4. Join a button or a menu entry to the window it opens with **Opens**. Use **Is explained by** for remarks.

The sketches are only drawings. To make windows that a program can use, build them in !Glazier.

![The Windows and dialogues stencil, part 1 of 2](../pictures/trammel-set-window-sketch-1.jpg)

![The Windows and dialogues stencil, part 2 of 2](../pictures/trammel-set-window-sketch-2.jpg)
