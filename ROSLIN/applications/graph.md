# !Graph

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Graph**

!Graph draws up to four functions of x on one set of axes, each in its own colour. Click on the curve to read its value. It is for homework, for checking a formula, and for seeing what a function does.

![!Graph: a sine and a cosine](pictures/graph.jpg)

## How to start

1. Open !Graph from Tools in !Launch. It shows a sine and a cosine.
2. Clear **y1 =** and type `x^2-2` there. The curve changes as you type.
3. Clear **y2 =** to remove the second curve.
4. Click on the graph where the curve crosses the axis. The values at that point appear at the right.

**Examples** has six sets to look at, from polynomials to a damped wave.

## What you can write

| Write | For |
| --- | --- |
| `+ - * / ^` and brackets | arithmetic and powers |
| `sin` `cos` `tan` `asin` `acos` `atan` | angles, in radians |
| `sinh` `cosh` `tanh` | the hyperbolic functions |
| `sqrt` `abs` `exp` `floor` `ceil` `sign` | as they say |
| `ln` or `log`, `log10` | logarithms, natural and to base 10 |
| `min(a,b)` `max(a,b)` `fmod(a,b)` | two values |
| `pi`, `e` | the constants |

## Move about

| To do this | Do this |
| --- | --- |
| read the values at a point | SELECT on the graph |
| put a point in the middle | ADJUST on the graph |
| enlarge or reduce | **Zoom in**, **Zoom out** |
| move the view | the four arrow buttons |
| set the edges yourself | type in **x from**, **to**, **y from**, **to**, and press Return |
| go back to the example | **Reset** |

## Advice

- **Write every multiplication sign.** Type `2*x`, not `2x`. A mistake is explained beside its line.
- **Use `ln` when you mean the natural logarithm.** `log` is the same function here, and many people read it as base 10.
- **Turn degrees into radians.** For the sine of x degrees, type `sin(x*pi/180)`, and set x from 0 to 360.
- **Find where two curves meet by their difference.** Draw both, then type the first less the second in **y3 =**. It crosses the axis where they meet. Centre that point with ADJUST and zoom in.
- **Use Fit y to the curves when you are lost.** Zooming turns it off. Turn it on again and the curves fill the height.
- **Copy the formulas you want to keep.** They last until you close the window, and **Reset** and **Examples** replace them.

## More

- [!Units](units.md) and [!Purlin](purlin.md) do other sums
- [!Ledger](ledger.md) makes charts from a table of numbers
- !Graph is written in Lua, and its formulas are Lua too: [the Lua book](../ROSLINLANG/luajit/README.md)
