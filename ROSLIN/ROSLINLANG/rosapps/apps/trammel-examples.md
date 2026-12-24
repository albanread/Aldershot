# Two examples for !Trammel

This page describes how to make two diagrams with [!Trammel](trammel.md). The first is a small process on one page. The second is a computer, on four linked pages with six layers, and its method suits any large diagram.

## The bicycle diagram

This continues the example in [The first five minutes](trammel.md#the-first-five-minutes). The diagram has three lanes, and the Workshop lane contains Look it over, Worth mending? and List the parts. The finished diagram has 16 shapes in its lanes, and 18 connectors.

![The finished diagram: Mending a bicycle](../pictures/trammel-02.jpg)

Seven shapes only just fit across the Workshop lane, so give those their exact places as you make them. To do so, select a shape and type its figures from [the table of places](#the-places-and-sizes) in X, Y, W and H at the foot of the window. Click X once, and press Return after each figure to go on to the next field.

1. **Make room.** Type the figures for Look it over, Worth mending? and List the parts.
2. **Add the repair sheet.** A dashed connector shows that only information passes. Press Escape until nothing is selected, and click **Data** in the list of lines, so that the next connectors are of that kind. If a connector is selected when you click a kind of line, that connector changes too. Click the ring on the right of List the parts, choose Document, type `Repair sheet` and press Escape. Type its figures. Then add a Step to the right of it in the same way, with the text `Fit the parts`, and type its figures.
3. **Finish the Workshop lane.** Press Escape again, and click **Next** in the list of lines to return to solid connectors. Add the Step `Ride it` to the right of Fit the parts and type its figures. Then add the Decision `Rides well?` to the right of that, and type its figures.
4. **Fill the Stores lane.** Click the ring at the bottom of List the parts, choose Decision and type `In stock?`. Drag it down into the Stores lane. Click the ring on its right, choose Step and type `Fetch the parts`. Drag that step to the right until it is below Fit the parts. Drag another Step from the symbols to a place between the two and lower down, and type `Order them`. Click the ring on its right, choose Wait and type `Wait for the post`. Finally, drag a Database to the left of In stock?, and type `Stock list`.
5. **Fill the Customer lane.** Drag in three of **Start or end**, with the text `Brings it in`, `Takes it home` and `Rides away`. Drag a Step to the right of them, and type `Pays and collects it`.
6. **Draw the other connectors.** The rings have already made nine of the 18. The table below lists the nine that remain. For each one, drag from the ring of the first shape to the ring of the second. The ring turns green when the connector will join it. Before the last one, press Escape and click **Data**. Afterwards, press Escape and click **Next** again.
7. **Label the answers.** Double-click each connector that has a label in the table, and type it. Do the same for the connector from In stock? to Fetch the parts, which needs `Yes`. The connector from Worth mending? to List the parts already has its label.
8. **Add the title.** Choose **Basic > Shapes** from the menu above the symbols, drag a Heading above the lanes and type `Mending a bicycle`. Give it its figures from the table, and press Ctrl-S to save the diagram.

| From | To | Line | Label |
|---|---|---|---|
| Brings it in, bottom | Look it over, top | Next | |
| Worth mending?, top | Takes it home, bottom | Next | No |
| In stock?, bottom | Order them, left | Next | No |
| Wait for the post, top | Fetch the parts, bottom | Next | |
| Fetch the parts, top | Fit the parts, bottom | Next | |
| Rides well?, top | Pays and collects it, bottom | Next | Yes |
| Rides well?, bottom | Fit the parts, bottom | Next | No |
| Pays and collects it, left | Rides away, right | Next | |
| Stock list, right | In stock?, left | Data | |

### The places and sizes

The shapes in the Customer and Stores lanes do not have to be in exactly these places. However, if you want the same picture, type these figures for all of them. They are in millimetres.

| Text | Symbol | Lane | X | Y | W | H |
|---|---|---|---|---|---|---|
| Mending a bicycle | Heading | above the lanes | 10 | 10 | 200 | 12 |
| the lanes themselves | Lanes across | all three | 10 | 28 | 277 | 170 |
| Brings it in | Start or end | Customer | 24 | 46 | 32 | 14 |
| Takes it home | Start or end | Customer | 64 | 46 | 32 | 14 |
| Rides away | Start or end | Customer | 184 | 46 | 32 | 14 |
| Pays and collects it | Step | Customer | 251.5 | 45 | 32 | 16 |
| Look it over | Step | Workshop | 24 | 95 | 32 | 16 |
| Worth mending? | Decision | Workshop | 62 | 90 | 36 | 26 |
| List the parts | Step | Workshop | 106.5 | 95 | 32 | 16 |
| Repair sheet | Document | Workshop | 146 | 93 | 28 | 20 |
| Fit the parts | Step | Workshop | 186 | 95 | 28 | 16 |
| Ride it | Step | Workshop | 221.5 | 95 | 22 | 16 |
| Rides well? | Decision | Workshop | 250.5 | 91 | 34 | 24 |
| Stock list | Database | Stores | 49.5 | 141.5 | 26 | 22 |
| In stock? | Decision | Stores | 105.5 | 141.5 | 34 | 22 |
| Fetch the parts | Step | Stores | 184 | 144.5 | 32 | 16 |
| Order them | Step | Stores | 144 | 174.5 | 32 | 16 |
| Wait for the post | Wait | Stores | 184 | 174.5 | 32 | 16 |

These are the nine connectors that the rings make. If one is missing or is of the wrong kind, compare it with this table.

| From | To | Line | Label |
|---|---|---|---|
| Look it over, right | Worth mending?, left | Next | |
| Worth mending?, right | List the parts, left | Next | Yes |
| List the parts, right | Repair sheet, left | Data | |
| Repair sheet, right | Fit the parts, left | Data | |
| Fit the parts, right | Ride it, left | Next | |
| Ride it, right | Rides well?, left | Next | |
| List the parts, bottom | In stock?, top | Next | |
| In stock?, right | Fetch the parts, left | Next | Yes |
| Order them, right | Wait for the post, left | Next | |

## The design of a computer

This example has a computer with eight cores on its first page, and the details on others.

![The first page of the computer diagram](../pictures/trammel-05.jpg)

The steps explain the method, and [the tables below](#the-blocks-of-the-computer) have the place of every block and what joins what. You can also stop when you have the cores and one bus, because the rest is the same work again. For a computer diagram that is ready to change, look in the [New diagram window](trammel.md#starting) under Computers.

1. **Start with the page.** Choose New... from the icon bar menu and double-click **Block diagram**, under Empty pages. Nothing is selected yet, so the right pane has the properties of the page. Type `The computer` in Name, 594 in Width and 398 in Height. Type `An eight-core desktop computer` in Title, under Document. Press F5 to see the whole page.
2. **Create the layers.** Click the Layers tab. A new block diagram already has five layers. From the bottom to the top they are Blocks, Data paths, Clocks, Power and Notes. Data paths already has Connectors go here, and Notes is not printed, so that you can keep remarks there. Double-click Clocks and change its name to `Interrupts`. Click New, double-click the new layer and call it `Frame`. Then drag Frame to the bottom of the list.
3. **Draw the outlines on Frame.** Click Frame in the list to make it the current layer. Click the Symbols tab, choose **Computers > Processors** from the menu above the symbols and drag a Processor to the page. Type 15 in X, 28 in Y, 382 in W and 197 in H. Drag two more into it. Type `Fast cores` in the first, press Escape, and type 22, 38, 166 and 76 in the four fields. Type `Small cores` in the second, and type 222, 38, 166 and 76. Make the fill of both Paper. Add a Heading and a Title block from **Basic > Shapes**. The Title block shows the title of the document. Then tick Lock for Frame on the Layers tab, so that you cannot move the outlines by mistake.
4. **Draw one core on Blocks.** Click Blocks in the list. Place a Core in Fast cores, and type `Core 0`. Place two small caches below it, and a larger cache below those. The first table below has their figures. Set the level, size and ways of each cache in the right pane, under What it is. The symbols show these figures themselves. Shift-F5 shows what is selected as large as possible, which helps when you join small shapes. Draw the four connectors of the second table.
5. **Copy the core.** Press Escape. Start on an empty part of Fast cores, drag a rectangle round the core, its caches and their connectors to select them all, and press Ctrl-D to make a copy. X and Y now show the position of the whole copy, and a new value moves all its shapes together. The cores are 40 mm apart, so type 67 in X, and type 48 in Y to keep the copy level with the first. Press Ctrl-D twice more, and each copy is the same distance from the last.
6. **Copy the four cores.** Start inside Fast cores, drag a rectangle round everything in it and press Ctrl-D. Type 227 in X and 48 in Y, which places the copy in Small cores. Change the numbers of the cores to run from 0 to 7, and give the caches of the small cores smaller sizes.
7. **Add the buses.** Choose **Computers > Memory, buses and devices**. Drag a Bus to a place below the cores, and type 20 in X, 122 in Y, 370 in W and 8 in H. Points a side, in the right pane, sets how many connectors can join each side. Type 37. Press Escape, click the line Link both ways, which has an arrow at each end, and drag from the bottom of each L2 cache to the bus. Add the memory, the bridges and the devices in the same way.
8. **Draw the interrupts on their own layer.** The Interrupt controller is in Processors. Press Escape, and click Interrupts in the list of layers. In the right pane, open **Layer: Interrupts** and tick Connectors go here, because that setting decides the layer of a connector. Then draw the interrupt lines, using the line Interrupt.
9. **Draw the power on its own layer.** Click Power in the list and tick Connectors go here for it too. Because Power is now also the current layer, the shapes you place are on it too. Place the power supply, the regulators and the signal names, and join them with the line Power. You can then hide everything about the power together. When you have finished, tick Connectors go here for Data paths again, and click Blocks.
10. **Give the details their own pages.** Click + beside the page tab to add a page, double-click its tab and call it `Inside a core`. Return to the first page, press Menu over Core 0 and choose the new page from Link > A page. Do the same for the memory map, and for the software and the network.
11. **Change things together.** Press F4 and type `L2`. Find lists eight results, or nine when the page for the core has its L2 as well. Click Select all to select those on the page you see. A new value for Ways in the right pane then changes them all.
12. **Export one view for each reader.** In the Export window, untick Interrupts and Power for a simple block diagram. For a power diagram, tick only Frame, Blocks and Power. The shapes and connectors are in the same places in both.

![The computer diagram in the window, with four caches selected and the Power layer hidden](../pictures/trammel-04.jpg)

### The blocks of the computer

These are the shapes of one core. The other cores have the same shapes, 40 mm further to the right each time. The small cores begin at 227, and have 1 thread, 2.8 GHz, 32 KB, 32 KB and 512 KB.

| Shape | Symbol | X | Y | W | H | Its own properties |
|---|---|---|---|---|---|---|
| Core 0 | Core | 27 | 48 | 36 | 16 | 2 threads, 4.2 GHz |
| L1I cache | Cache | 27 | 72 | 17 | 12 | level L1I, 64 KB |
| L1D cache | Cache | 46 | 72 | 17 | 12 | level L1D, 64 KB |
| L2 cache | Cache | 27 | 93.5 | 36 | 13 | level L2, 1 MB, 8 ways |

A core has four connectors, and one from its L2 to the interconnect. They look best with Width 0.5 mm, Corners 0 and Size of the ends 70%.

| From | To | Line |
|---|---|---|
| L1I cache, top | Core 0, bottom | Data path |
| Core 0, bottom | L1D cache, top | Link both ways |
| L2 cache, top | L1I cache, bottom | Data path |
| L2 cache, top | L1D cache, bottom | Link both ways |
| L2 cache, bottom | Coherent interconnect, top | Link both ways |

These are the other blocks. Drag each one roughly to its place, and type its figures. A few have no text of their own, and are called here by what they are. Both of the long buses have 37 points a side, and the upright one has 20.

| Text | Symbol | Stencil | X | Y | W | H |
|---|---|---|---|---|---|---|
| Coherent interconnect | Bus | Memory, buses and devices | 20 | 122 | 370 | 8 |
| L3, first | Cache | Processors | 30 | 143 | 30 | 14 |
| L3, second | Cache | Processors | 70 | 143 | 30 | 14 |
| L3, third | Cache | Processors | 110 | 143 | 30 | 14 |
| L3, fourth | Cache | Processors | 150 | 143 | 30 | 14 |
| Graphics, 24 units | Graphics or accelerator | Processors | 183 | 143 | 44 | 38 |
| Memory controller 0 | Memory controller | Memory, buses and devices | 239 | 143 | 32 | 16 |
| DMA | DMA controller | Memory, buses and devices | 281 | 143 | 28 | 16 |
| Memory controller 1 | Memory controller | Memory, buses and devices | 319 | 143 | 32 | 16 |
| PCIe root | Bridge | Memory, buses and devices | 361 | 143 | 28 | 16 |
| Interrupt controller | Interrupt controller | Processors | 35 | 185 | 40 | 20 |
| Slow bridge | Bridge | Memory, buses and devices | 90 | 187 | 30 | 16 |
| Core timers | Timer | Memory, buses and devices | 140 | 188 | 30 | 14 |
| Boot keys | Key or secret | Software and deployment | 364 | 191 | 22 | 18 |
| Memory 1 | Memory module | Memory, buses and devices | 223 | 236 | 64 | 14 |
| Memory 2 | Memory module | Memory, buses and devices | 223 | 256 | 64 | 14 |
| Memory 3 | Memory module | Memory, buses and devices | 303 | 236 | 64 | 14 |
| Memory 4 | Memory module | Memory, buses and devices | 303 | 256 | 64 | 14 |
| PCIe, 24 lanes | Bus, upright | Memory, buses and devices | 440 | 36 | 8 | 200 |
| Slot 1, x16 | Expansion slot | Memory, buses and devices | 465 | 45 | 54 | 12 |
| Slot 2, x4 | Expansion slot | Memory, buses and devices | 465 | 65 | 54 | 12 |
| SSD 0, 1 TB | Solid-state disc | Storage | 465 | 85 | 26 | 18 |
| SSD 1, 2 TB | Solid-state disc | Storage | 465 | 105 | 26 | 18 |
| Disc controller | Bridge | Memory, buses and devices | 465 | 134 | 30 | 14 |
| Network, 10 Gb/s | Network interface | Memory, buses and devices | 465 | 154 | 34 | 14 |
| Network, 1 Gb/s | Network interface | Memory, buses and devices | 465 | 174 | 34 | 14 |
| USB controller | USB | Memory, buses and devices | 465 | 204 | 40 | 14 |
| Disc array | Disc array | Storage | 526 | 128 | 44 | 26 |
| Office switch | Switch | Servers and networks | 526 | 176.8 | 44 | 14 |
| Keyboard | Keyboard | Memory, buses and devices | 460 | 243 | 36 | 14 |
| Camera | Camera | Servers and networks | 509 | 241 | 22 | 18 |
| Stick | Volume | Storage | 541 | 242 | 22 | 16 |
| Monitor 1 | Display output | Memory, buses and devices | 159 | 235 | 32 | 16 |
| Monitor 2 | Display output | Memory, buses and devices | 159 | 255 | 32 | 16 |
| Peripheral bus | Bus | Memory, buses and devices | 20 | 290 | 370 | 8 |
| Serial | Serial port | Memory, buses and devices | 19 | 309 | 32 | 14 |
| Pins | General pins | Memory, buses and devices | 59 | 309 | 32 | 14 |
| Two-wire bus | Device | Memory, buses and devices | 99 | 309 | 32 | 14 |
| Flash port | Device | Memory, buses and devices | 139 | 309 | 32 | 14 |
| Watchdog | Timer | Memory, buses and devices | 179 | 309 | 32 | 14 |
| Clock and date | Timer | Memory, buses and devices | 219 | 309 | 32 | 14 |
| Sound | Sound | Memory, buses and devices | 259 | 309 | 32 | 14 |
| Fan control | Device | Memory, buses and devices | 299 | 309 | 32 | 14 |
| Power control | Device | Memory, buses and devices | 339 | 309 | 32 | 14 |
| Console | Pin header | Memory, buses and devices | 23 | 341 | 24 | 8 |
| Header, 40 pins | Pin header | Memory, buses and devices | 58.6 | 341 | 32 | 8 |
| Heat 1 | Sensor | Memory, buses and devices | 102 | 339 | 26 | 12 |
| Boot flash | ROM or flash | Memory, buses and devices | 141 | 338 | 28 | 14 |
| Battery | Battery | Memory, buses and devices | 224 | 340 | 22 | 10 |
| Speakers | Sound | Memory, buses and devices | 270 | 339 | 30 | 12 |
| Fans 1 to 3 | Device | Memory, buses and devices | 311 | 339 | 28 | 12 |
| Heat 2 | Sensor | Memory, buses and devices | 102 | 357 | 26 | 12 |
| Crystal | Crystal | Memory, buses and devices | 186 | 340 | 18 | 10 |
| Supply | Power supply | Memory, buses and devices | 409 | 292 | 32 | 16 |
| 0.6 to 1.3 V | Regulator | Memory, buses and devices | 480 | 280 | 30 | 10 |
| cores | Signal name | Memory, buses and devices | 531 | 281.5 | 28 | 7 |
| 1.1 V | Regulator | Memory, buses and devices | 480 | 296 | 30 | 10 |
| memory | Signal name | Memory, buses and devices | 531 | 297.5 | 28 | 7 |
| 3.3 V | Regulator | Memory, buses and devices | 480 | 312 | 30 | 10 |
| devices | Signal name | Memory, buses and devices | 531 | 313.5 | 28 | 7 |
| 5 V | Regulator | Memory, buses and devices | 480 | 328 | 30 | 10 |
| USB | Signal name | Memory, buses and devices | 531 | 329.5 | 28 | 7 |

These are the other connectors. One shape on the left joins each of those on the right. The wide paths have an arrow at each end, so set Start, under Connector, to Arrow for them.

| Shape | Joined to | Line |
|---|---|---|
| Coherent interconnect | L3, first; L3, second; L3, third; L3, fourth; Graphics, 24 units; Memory controller 0; DMA; Memory controller 1; PCIe root; Interrupt controller; Slow bridge | Link both ways |
| Memory controller 0 | Memory 1 | Wide path |
| Memory 1 | Memory 2 | Wide path |
| Memory controller 1 | Memory 3 | Wide path |
| Memory 3 | Memory 4 | Wide path |
| PCIe, 24 lanes | PCIe root | Wide path |
| PCIe, 24 lanes | Slot 1, x16; Slot 2, x4; SSD 0, 1 TB; SSD 1, 2 TB; Disc controller; Network, 10 Gb/s; Network, 1 Gb/s; USB controller | Link both ways |
| Disc controller | Disc array | Cable |
| Network, 10 Gb/s | Office switch | Cable |
| Network, 1 Gb/s | Office switch | Cable |
| USB controller | Keyboard; Camera; Stick | Cable |
| Graphics, 24 units | Monitor 1; Monitor 2 | Cable |
| Peripheral bus | Slow bridge; Serial; Pins; Two-wire bus; Flash port; Watchdog; Clock and date; Sound; Fan control; Power control | Link both ways |
| Serial | Console | Wire |
| Pins | Header, 40 pins | Wire |
| Two-wire bus | Heat 1; Heat 2 | Wire |
| Flash port | Boot flash | Wire |
| Clock and date | Battery; Crystal | Wire |
| Sound | Speakers | Wire |
| Fan control | Fans 1 to 3 | Wire |
| Interrupt controller | Core timers; DMA; Serial; Pins; Sound | Interrupt |
| Coherent interconnect | Interrupt controller | Interrupt |
| Supply | 0.6 to 1.3 V; 1.1 V; 3.3 V; 5 V | Power |
| 0.6 to 1.3 V | cores | Power |
| 1.1 V | memory | Power |
| 3.3 V | devices | Power |
| 5 V | USB | Power |
