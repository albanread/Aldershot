# Stencils for processes

These stencils are in **Processes** in the menu above the symbols. They show how work is done, by people or by machines. For an ordinary office process, use Flowchart and Lanes. [Choosing a stencil for !Trammel](trammel-stencils.md) compares them with the others.

## Flowchart

Most flowcharts need only Step, Decision and Start or end. The other symbols show how a step is done, such as by hand, or what it uses, such as a document. Join steps with **Next**, and use the dashed **Data** where only information passes. **Same page** and **Another page** continue a line somewhere else.

![The Flowchart stencil](../pictures/trammel-set-flow.jpg)

## Lanes

Each lane belongs to a person or a department. Use **Lanes across** when the process runs from left to right, and **Lanes down** when it runs down the page. Release each step in the lane of whoever does it, and it stays in that lane when you move the lanes. Add Phases above the lanes to show when each part happens. The steps themselves come from [Flowchart](#flowchart) or [Business process](#business-process).

![The Lanes stencil](../pictures/trammel-set-lanes.jpg)

## Business process

This stencil follows BPMN 2. Use it when your readers know that notation, and Flowchart when they do not. Circles are events, boxes are tasks and diamonds are gateways, where the process divides or joins. The right pane sets the mark in each one, so you can change an event into a timer without replacing it.

![The Business process stencil](../pictures/trammel-set-process.jpg)

## Services and event chains

This stencil has symbols for three kinds of diagram:

- **An event chain** shows which event starts which piece of work. Place events and functions alternately, and join them with **Starts**. Use And, Or and Either where the chain divides. In other programs it is called an EPC.
- **A service blueprint** shows what the customer does, what the staff do in front of the customer, and what happens out of sight. Place the Service blueprint first, and put the steps in its rows. **Proof** is something the customer can see or keep, such as a receipt.
- **A customer journey** shows the stages a customer goes through, and how the customer feels at each. The points of the Feeling curve are a table in the right pane, from -3 for the worst to 3 for the best.

![The Services and event chains stencil, part 1 of 2](../pictures/trammel-set-service-1.jpg)

![The Services and event chains stencil, part 2 of 2](../pictures/trammel-set-service-2.jpg)

## Value stream

Use this to find where work waits. It is meant for a factory, but it also suits an office where papers wait between desks. Draw the steps from left to right with **Process and its figures**, and place **Stock between steps** where work waits. The orders go along the top, from the customer to the planning office and on to the supplier.

Place a **Time ladder** below the steps. You type the waiting time and the working time of each step, and it shows both totals. **Work of each step** shows which steps are slower than the pace you need. The cards are kanban cards, and **Go and see** marks a place where somebody has to look at the work itself.

![The Value stream stencil, part 1 of 2](../pictures/trammel-set-value-stream-1.jpg)

![The Value stream stencil, part 2 of 2](../pictures/trammel-set-value-stream-2.jpg)

## Data flow

This shows where data goes, and not the order in which things happen. Use Process or Round process throughout, and do not mix them. **Trust boundary** marks the part of a system that you control, for a review of its security.

![The Data flow stencil](../pictures/trammel-set-dataflow.jpg)

## States

Use this for something that is in one state at a time, such as a door or a connection. Write the cause of each change on its connector. A state that contains other states is a container, so you can drag them into it.

![The States stencil](../pictures/trammel-set-state.jpg)

## Faults and hazards

Use this to show what could go wrong, and what prevents it.

- **A fault tree** starts with the Top event and works down to its causes. An And gate needs all the causes below it, and an Or gate needs only one. The Inputs property sets how many causes can join a gate.
- **An event tree** starts with a fault and shows what happens if each barrier works or fails. List the barriers in the right pane, and the tree draws its own branches.
- **A bow-tie** has the causes on the left, the consequences on the right, and the barriers between them. **Bow-tie** draws the whole of a simple one from two tables. For a larger one, use Hazard, Cause, Barrier and Consequence.
- **Risk matrix** and **List of risks** show how serious each risk is. The list multiplies the two figures of each risk and colours the result.

![The Faults and hazards stencil, part 1 of 2](../pictures/trammel-set-safety-1.jpg)

![The Faults and hazards stencil, part 2 of 2](../pictures/trammel-set-safety-2.jpg)
