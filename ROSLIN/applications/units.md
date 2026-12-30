# !Units

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Units**

!Units changes a measure from one unit to another: lengths, masses, volumes and temperatures. The answer follows as you type.

![!Units: one kilometre in miles](pictures/units.jpg)

## How to start

1. Open !Units from Tools in !Launch. It shows one kilometre in miles.
2. Choose what you measure from **Quantity**.
3. Type the number in **Amount**.
4. Choose the units in **From** and **To**. The answer is at the foot.

**Swap** turns the conversion round.

## What it knows

| Quantity | Units |
| --- | --- |
| Length | millimetres, centimetres, metres, kilometres, inches, feet, yards, miles |
| Mass | grams, kilograms, tonnes, ounces, pounds, stones |
| Volume | millilitres, litres, pints, gallons, US gallons |
| Temperature | Celsius, Fahrenheit, Kelvin |

## Advice

- **Mind the pint.** Pints and gallons are the British ones. A British gallon is about a fifth larger than a US gallon.
- **Type only the number.** Use a point for decimals and no commas. `1e6` works for a million.
- **Read a tonne as 1,000 kilograms.** It is the metric tonne.
- **Expect six figures.** Answers are rounded to that, which is enough for most work.

## More

- [!Purlin](purlin.md) works out beams, pipes, roads and loans, in SI or US units
- [!Graph](graph.md) draws functions
- !Units is a short program in Lua that you can read: in the Filer, hold Shift and double-click !Units, and open `!RunImage` in an editor. [The Lua book](../ROSLINLANG/luajit/README.md) explains the language.
