# Stencils for computers

These stencils are in **Computers** in the menu above the symbols. They show the hardware of a computer, from a gate to a hall of racks, and how data lies in its memory. For the architecture of a whole computer, start with Memory, buses and devices, and Processors. [Choosing a stencil for !Trammel](trammel-stencils.md) compares them with the others.

## Memory, buses and devices

Use this with [Processors](#processors) for the rest of the computer. Place a **Bus** first, with the processor above it and the memory and devices below, and join each to the bus with **Link both ways**. The bus is a shape and not a line, so you can make it as long as you need and choose how many connectors can join it. To avoid long power lines across the page, end them at a **Signal name**.

![The Memory, buses and devices stencil](../pictures/trammel-set-system.jpg)

## Processors

These symbols draw their own details. Set the level, size and ways of a cache, or the number of cores in a cluster, in the right pane. For a whole chip, use a few of Cores in a cluster. To show how one core works, use the units, queues and registers on a separate page. The kinds of line separate data from control.

![The Processors stencil](../pictures/trammel-set-processor.jpg)

## Systems on a chip

Use this for the parts of a large chip that are not processor cores, and for chips that are built from several dies. Take the cores and caches from [Processors](#processors).

**Power domain**, **Clock domain**, **Chiplet** and **Package** are containers. A power domain can be on, asleep or off, so copies of one page can show the chip in each state. **Mesh of tiles** draws a whole network of cores from the numbers across and down. **Ring of stops** draws a ring from a table. Base die and Stacked memory are seen from the side, and the other symbols from above.

![The Systems on a chip stencil, part 1 of 2](../pictures/trammel-set-chip-parts-1.jpg)

![The Systems on a chip stencil, part 2 of 2](../pictures/trammel-set-chip-parts-2.jpg)

## Boards and enclosures

These symbols look like the parts themselves, so use them to show somebody where a part is or where a cable is plugged in. Start with a **Motherboard**, which is a container, and place the socket and the slots on it. For a diagram of how the parts work together, use [Memory, buses and devices](#memory-buses-and-devices).

Memory slots and Drive bays have a number of places and a number that are filled. In **Expansion slots**, each slot is a row with its length and whether it is in use. **Connector** has a Kind for each common shape of plug.

![The Boards and enclosures stencil, part 1 of 2](../pictures/trammel-set-boards-1.jpg)

![The Boards and enclosures stencil, part 2 of 2](../pictures/trammel-set-boards-2.jpg)

## Memory maps and registers

These are the drawings in a hardware manual. **Memory map** shows what is at each address, and **Register, bit by bit** the fields of a register. **Record or packet** shows a layout of several words. Their rows and fields are tables in the right pane. For a structure in a program, use [Data structures](#data-structures) instead.

![The Memory maps and registers stencil](../pictures/trammel-set-layouts.jpg)

## Pipelines

**Pipeline** shows the stages in order. **Instructions by tick** shows which stage each instruction has reached at each tick, and where it waits. Use Stage and Pipeline register to draw the hardware in each stage.

![The Pipelines stencil](../pictures/trammel-set-pipeline.jpg)

## Timing

Place a Clock at the top, and a Signal or Bus values for each line below it. Give them all the same width, so that the ticks are above one another. **Time between** marks a delay, and **Moment** a point in time across all the signals.

![The Timing stencil](../pictures/trammel-set-timing.jpg)

## Logic gates

Use this for digital logic, where only 0 and 1 matter. For voltages and separate components, use [Circuits](trammel-engineering.md#circuits).

A gate has a property for its number of inputs, and its connection points change to match. Others invert the output or all the inputs, and change the shape from curved to rectangular. Therefore, you can change a NAND gate into a NOR gate without replacing it. The flip-flops have settings for the clock edge and for the set and reset pins. Use Input pin and Output pin at the edges of the page, and **Bus** for several wires together.

![The Logic gates stencil](../pictures/trammel-set-logic.jpg)

## Data structures

Use this to explain how a program keeps its data in memory. Each of the larger symbols draws a whole structure from a table of its values. For a structure that has to be drawn piece by piece, use List node, Tree node, B-tree node or Graph node, and join them with **Points to** or **Edge**.

**Structure** calculates the offset of every field, and the total size, from the bytes you type. A row without a name is shown as padding. **Stack frame** calculates its offsets in the same way. **Binary heap** can show the array beneath the tree, with the same values in both.

![The Data structures stencil, part 1 of 2](../pictures/trammel-set-data-structures-1.jpg)

![The Data structures stencil, part 2 of 2](../pictures/trammel-set-data-structures-2.jpg)

## Storage

Use this for backups and archives, and with the stencils for computers and networks. **Disc array** draws the discs you ask for, and names the kind of RAID.

![The Storage stencil](../pictures/trammel-set-storage.jpg)

## Data centre

Data hall, Row of racks, Cold aisle, Hot aisle and Locked cage are plans, seen from above. Rack, Blade enclosure, Rack server and Patch panel are seen from the front. Put plans and front views on separate pages, and link each row in the plan to the page with its racks.

In **Rack, unit by unit**, list what the rack contains from the top, with the number of units for each. The symbol numbers the units and shows how many there are. A row without a name is an empty space. Every row has its own connection points for cables. Two of the kinds of line are for power, so that you can show both feeds to a rack.

![The Data centre stencil, part 1 of 3](../pictures/trammel-set-datacentre-1.jpg)

![The Data centre stencil, part 2 of 3](../pictures/trammel-set-datacentre-2.jpg)

![The Data centre stencil, part 3 of 3](../pictures/trammel-set-datacentre-3.jpg)
