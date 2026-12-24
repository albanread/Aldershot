# !Snazzy

!Snazzy makes pictures from nothing: marble, wood, cloth, sky and patterns, and words that look like gold, stone or neon. You begin with one of its thirty ready-made pictures and change what you like. You can also write filters of your own in Lua, and this chapter teaches you how.

## The first five minutes

1. Open `Apps.Media` and double-click !Snazzy. Its window opens with the word *Snazzy* in the colours of a sunset.
2. Type a word of your own in **Your words**. The picture follows as you type. A `|` starts a new line.
3. Click on some of the small pictures at the right: **Gold letters**, **Neon tube**, **Stamp**. Each shows your own words.
4. Click on **Surprise me** a few times. If you liked the one before better, click on the curved arrow to go back.
5. Click on **Save...** and drag the icon to a directory. You have a picture that any other program can use, and there is nothing behind the letters: what you put it on shows through.

![Words in neon, with the ready-made pictures beside them](../pictures/snazzy-01.jpg)

## Common tasks

### Making a texture

Scroll down the ready-made pictures. After the ones with words come marble, bricks, oak, linen, honeycomb and others. **Shuffle** makes the same texture again with its veins or stones in other places.

A texture can be repeated, like wallpaper, if its edges meet. **Edges meet** makes sure that they do. To see it, click on the button with the small squares: the picture is shown four times, side by side.

### Changing how it looks

Click on **Steps**. A picture is made in steps, from the top of the list down. *Sunset*, for example, is a gradient of colours, then words cut out of it, then an edge, a block and a shadow.

- Click on a step to see its settings below. Drag a slider and watch the picture.
- Double-click on a step to turn it off, and again to turn it on. That is the quickest way to learn what it does.
- Drag a step up or down to do it earlier or later. The order matters: a shadow made before the words is not a shadow of the words.
- **Add a step...** shows every texture and filter as a small picture. Click on one to put it after the chosen step.
- **Copy** makes a second one of the chosen step, and **Remove** takes it away.

![The steps of a picture, and the settings of one of them](../pictures/snazzy-02.jpg)

If something goes wrong, the curved arrow at the top undoes it. It goes back a hundred changes.

### Laying one thing on another

Most textures have a setting called **Laid**. It says how the texture meets what is already there: on top, behind, darkening it, and so on. **Strength** says how much of it there is. Clouds laid **To darken** at a strength of 30 make anything look old.

### Choosing the size

Type the size in dots beside **Size**. It is the same picture at any size, only finer, so you can try things at 256 by 256 and save at 2000 by 2000. A side can have 4096 dots at most, and the whole picture four million. A large picture takes longer to save. The window goes on working meanwhile, and **Stop** gives up.

### Saving and using a picture

The menu beside **Save...** has three kinds of file.

| Kind | What it is for |
|---|---|
| **PNG picture** | Other programs, other machines, a web page |
| **Sprite** | RISC OS programs, and !Paint |
| **Recipe** | Going on with it in !Snazzy another day |

You can drag the icon straight into a document in !Publish or !Scribe, for example. To put the picture on the clipboard, press Ctrl-C or click on the button with the two sheets.

A recipe is a small text file that says how the picture is made. Double-click on one to open it. It has any filters of yours inside it, so you can send it to a friend.

## Write your own filter

A filter is a few lines of Lua. You need not know Lua to begin: change the examples here and see what happens. Nothing you write can harm your files or stop your machine, so try anything.

### Your first filter

1. Choose any ready-made picture, such as **Old bricks**, and click on **Steps**.
2. Click on **Add a step...**, then on **Your own**, then on **New filter**. A window opens with a short script in it, and it is at work on your picture already.
3. Delete all of it, and type this:

```lua
filter "Swap"

function pixel(x, y, r, g, b)
  return b, g, r
end
```

The bricks turn blue. Now read it from the top.

- `filter "Swap"` is the filter's name. It is what the list of steps shows.
- `function pixel(...)` and `end` hold what is to be done for **every dot** of the picture, one after another.
- `x` and `y` say where the dot is. `x` is 0 at the left and 1 at the right. `y` is 0 at the top.
- `r`, `g` and `b` are how much red, green and blue it has now, each from 0 (none) to 1 (all).
- `return` gives back the new red, green and blue. This filter gives back the blue as red and the red as blue.

There is no button to run it. The picture follows a moment after you stop typing.

![A filter being written, with the picture that it changes](../pictures/snazzy-03.jpg)

### Doing sums with colours

Colours are numbers, so you can do sums with them. This makes a negative, as on a film: what was bright is dark.

```lua
filter "Negative"

function pixel(x, y, r, g, b)
  return 1 - r, 1 - g, 1 - b
end
```

If you give back one number and not three, it is used for all three colours, which makes grey. `grey(r, g, b)` says how bright a colour is.

```lua
filter "Black and white"

function pixel(x, y, r, g, b)
  return grey(r, g, b)
end
```

### Adding a slider

A filter is more useful when you can adjust it. Put this in place of the last one:

```lua
filter "Fade to grey"

slider("amount", "Amount", 0, 100, 50)

function pixel(x, y, r, g, b)
  local light = grey(r, g, b)
  local t = amount / 100
  return mix(r, light, t), mix(g, light, t), mix(b, light, t)
end
```

A slider called **Amount** appears among the step's settings. The line has its name for use in the script, the words to show, the smallest number, the largest, and where it begins. In the script, `amount` is the number that the slider is at.

`local light = ...` keeps a number under a name that you choose, to use it again.

`mix(a, b, t)` is the most useful of all. It goes from `a` to `b` as `t` goes from 0 to 1. Halfway, at 0.5, it is half of each.

### Using the place

So far every dot has been treated alike. This one looks at `x` and `y` to make the corners darker:

```lua
filter "Dark corners"

slider("dark", "Darkness", 0, 100, 70)

function pixel(x, y, r, g, b)
  local dx = x - 0.5
  local dy = y / tall - 0.5
  local far = math.sqrt(dx * dx + dy * dy)
  local light = 1 - smooth(0.3, 0.7, far) * dark / 100
  return r * light, g * light, b * light
end
```

`far` is how far the dot is from the middle. `smooth(0.3, 0.7, far)` is 0 when `far` is less than 0.3, 1 when it is more than 0.7, and climbs gently between.

`tall` is how high the picture is when it is 1 across. In a square picture it is 1. In one that is twice as wide as it is high it is 0.5.

### Choosing colours

`colour` gives you a colour to choose, and `between` goes from one colour to another as `mix` does with numbers:

```lua
filter "Stripes"

colour("one", "One colour", "#F4F1DE")
colour("two", "The other", "#3D405B")
slider("many", "How many", 2, 40, 12)

function pixel(x, y)
  local wave = math.sin(x * many * 2 * math.pi)
  return between(one, two, smooth(-0.1, 0.1, wave))
end
```

This one does not look at `r`, `g` and `b`, so it makes a picture of its own over what was there. `math.sin` goes up and down like a wave, and `smooth` sharpens the wave to stripes. Try `x + y` in place of `x`, and then `x + math.sin(y * 20) / 40`.

### Looking somewhere else

`at(x, y)` is the picture in another place. If each dot takes its colour from a little way off, the picture bends:

```lua
filter "Wobble"

slider("far", "How far", 0, 100, 30)
slider("waves", "Waves", 1, 20, 5)

function pixel(x, y)
  local push = math.sin(y * waves * 2 * math.pi) * far / 1000
  return at(x + push, y)
end
```

This turns it upside down in one line: `return at(x, tall - y)`.

### Some chance

`noise(x, y, 8)` is soft and cloudy, with about eight bumps across the picture. It makes things look less like the work of a machine:

```lua
filter "Rust"

colour("rust", "Rust", "#8A3B12")
slider("much", "How much", 0, 100, 50)

function pixel(x, y, r, g, b)
  local patch = noise(x, y, 6, 5)
  local t = smooth(1 - much / 100, 1.15 - much / 100, patch)
  return mix(r, rust.r, t), mix(g, rust.g, t), mix(b, rust.b, t)
end
```

The last number, 5, adds finer bumps to the large ones. The parts of a colour setting are `rust.r`, `rust.g` and `rust.b`. **Shuffle** moves the patches.

### A choice, and a tick

```lua
filter "Posterise"

slider("steps", "Shades", 2, 10, 4)
choice("ink", "Ink", {"Colours", "Grey", "Blue"})
tick("swap", "Dark for light", false)

function flat(v)
  return math.floor(v * steps) / (steps - 1)
end

function pixel(x, y, r, g, b)
  if swap then r, g, b = 1 - r, 1 - g, 1 - b end
  if ink == "Grey" then return flat(grey(r, g, b)) end
  if ink == "Blue" then
    local v = flat(grey(r, g, b))
    return v * 0.6, v * 0.8, mix(0.4, 1, v)
  end
  return flat(r), flat(g), flat(b)
end
```

`choice` gives you the word that was chosen, and `tick` gives you `true` or `false`. You can also write functions of your own, such as `flat`, and use them in `pixel`.

### When it does not work

If !Snazzy cannot follow the script, it marks the line in red and says what is wrong below it. The picture is shown as if the filter were not there, until you have put it right.

- *drak has no number in it here. Is it spelt right?* There is nothing called `drak`. Perhaps you meant `dark`.
- *There is no function called nois. Is it spelt right?* The same, for a function.
- *An end is missing...* Every `function` and every `if ... then` needs its own `end`.

`print(x)` shows a value at the foot of the window. It is called for every dot, so use it on one: `if x < 0.01 and y < 0.01 then print(r) end`.

A filter that never finishes is stopped after a few seconds.

### Keeping it

A filter is kept in the picture's recipe. To have it for other pictures too, click on **Keep in Your own**. It is then among the others in **Add a step...**. To give it to somebody else, click on **Save...** and send them the file. A filter from somebody else can be dragged to the window.

**Old photo**, **Rainbow**, **Spiral**, **Two inks**, **Water** and **Weaver** come with !Snazzy. Add one and click on **Change the script...** to see how it is done. The one that is kept in !Snazzy does not change.

### All that a filter can use

Click on **What can it use?** for this list in a window. Double-click on a line of it to put it in your script.

| | |
|---|---|
| `slider("name", "Label", 0, 100, 50)` | A number to choose. A last piece of text, if you add one, is its help |
| `colour("name", "Label", "#FF8000")` | A colour to choose: `name.r`, `name.g`, `name.b` |
| `tick("name", "Label", true)` | Yes or no |
| `choice("name", "Label", {"A", "B"})` | One word of several |
| `pixel(x, y, r, g, b, a)` | The function that you write. `a` is 1 where the picture is solid and 0 where there is nothing. If you do not give back a fourth number, it stays as it was |
| `at(x, y)` | The picture in another place: `r, g, b, a` |
| `tall` | The picture's height when it is 1 across |
| `mix(a, b, t)` | From `a` to `b` as `t` goes from 0 to 1 |
| `between(one, two, t)` | The same for two colours |
| `smooth(low, high, v)` | 0 below `low`, 1 above `high`, and gently between |
| `limit(v, low, high)` | `v`, but never outside the two |
| `grey(r, g, b)` | How bright a colour is |
| `hsv(h, s, v)` | A colour of the rainbow: `h` goes once round it from 0 to 1, `s` is how strong, `v` how bright |
| `noise(x, y, many, layers)` | Soft chance, from 0 to 1 |
| `chance(i, j)` | A number from 0 to 1, always the same for the same `i` and `j` |
| `math.sin`, `math.floor`, `math.sqrt` ... | Lua's own functions for sums, words and tables |

A filter can have ten settings. It cannot open files, start programs or use the network, and the memory and time that it can use are limited.

## Good to know

- The same recipe makes the same picture on every machine that has the same fonts.
- !Snazzy does not open photographs. For those, use [!Palette](palette.md) or [!Canvas](canvas.md).
- Words use the fonts of the machine. If a recipe asks for one that you do not have, !Snazzy uses another and says so.
