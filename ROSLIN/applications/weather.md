# !Weather

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Weather**

The weather for a place: now, and for seven days. It is also a short program to read and change, written in Tcl and Tk.

![!Weather: London today, and the week ahead](pictures/weather.jpg)

## How to start

1. Open !Weather from the Internet tab of !Launch. It shows London the first time.
2. Type a place in the field at the top.
3. Press Return, or click Find.

You see the temperature, the conditions and the wind now. Below is a row of days, today first, each with a symbol and its highest and lowest temperature. !Weather remembers the place.

## Units

Click MENU on the window and choose `Units`: °C and km/h, or °F and mph.

## Advice

- **Check the country beside the name.** Many places share a name, and the window shows which one it found.
- **Press Return again for fresh figures.** A window left open all day shows the weather as it was when you asked.
- **Take it apart.** Hold Shift and double-click !Weather to open it, and drag `!RunImage` to an editor. It is about 400 lines in six parts, and shows how to fetch data from the web, read it and draw it.

## More

- The forecast is from [Open-Meteo](https://open-meteo.com), whose data is under CC BY 4.0. It needs the network.
- [Tk on ROSLIN](../ROSLINLANG/tcl/tk/01-tk-on-roslin.md) is the start of the book's part on programs like this one. [!Wish](wish.md) runs them.
