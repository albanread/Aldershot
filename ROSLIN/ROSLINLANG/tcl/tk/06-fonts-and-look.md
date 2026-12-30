# Fonts and the look

A Tk program on ROSLIN looks like the desktop it runs on. Its text is drawn in RISC OS's outline fonts, its widgets in the colours of the desktop's theme, and its ttk widgets as the desktop's own controls. When the theme is changed in `!Appearance`, every Tk window follows immediately, without any action by the program.

## Fonts

Tk's fonts are RISC OS's outline fonts, found in the Fonts directory and drawn anti-aliased, as the desktop draws them. The names Tk programs use for the three kinds of face are mapped to ROSLIN's three families:

| Tk's names | The RISC OS font |
|---|---|
| `Helvetica`, `Arial`, `sans-serif`, `Verdana`, and other sans-serif names | Homerton |
| `Times`, `serif`, `Georgia`, `Palatino`, and other serif names | Trinity |
| `Courier`, `monospace`, `fixed`, `TkFixedFont`, and other fixed-width names | Corpus |
| `TkDefaultFont`, and the names `system` and `desktop` | The desktop's font |

Any other family in the Fonts directory is used by its own name, and `font families` lists them. A RISC OS font's full name, such as `Trinity.Bold`, is accepted unchanged.

```tcl
font families                                   ;# Corpus Homerton Trinity ...
label .a -text "Heading" -font {Trinity 18 bold}
label .b -text "Body text" -font {Homerton 11}
label .c -text "set x 42" -font TkFixedFont
font create Big -family Homerton -size 24 -weight bold
label .d -text "Big" -font Big
pack .a .b .c .d -anchor w
font measure Big "Big"                          ;# its width in pixels
```

| Font option | On ROSLIN |
|---|---|
| `-size` | Points, at 90 to an inch. A negative size is in pixels |
| `-weight bold` | The family's Bold |
| `-slant italic` | The family's Oblique, or Trinity's Italic |
| `-underline`, `-overstrike` | Lines drawn by Tk |
| An angle, a canvas text's `-angle` | The text is rotated |

Each character is placed at a whole pixel, as Tk places text from X's fonts, so text in a `text` widget lines up as Tk expects. The outline fonts cover Latin-1 and more of Latin, the quotation marks, dashes and the Euro. A character that the font lacks is drawn from another: Greek and mathematics from Sidney, dingbats from Selwyn, and Cyrillic and accented Greek from DejaVu. A character that none of them has, such as those of the scripts of East Asia, is drawn as a box. There is no shaping and no right-to-left text.

## The theme roslin

ttk, Tk's themed widgets, draws each widget from a theme. On ROSLIN the theme is `roslin`, which draws the desktop's own controls through the desktop's look, in whichever theme the desktop has:

| ttk widget | Drawn as |
|---|---|
| `ttk::button` | The desktop's action button; with `-default active`, its default action button |
| `ttk::entry` | A writable field |
| `ttk::checkbutton`, `ttk::radiobutton` | The option and radio icons |
| `ttk::combobox` | A writable field, with the pop-up menu icon as its arrow |
| `ttk::spinbox` | A writable field, with the adjuster arrows |
| `ttk::scrollbar` | The desktop's scroll bar, in the theme's style and thickness |
| `ttk::menubutton` | An action button with the pop-up menu icon |
| The others: notebook, progress bar, scale, tree view, frames, labels | ttk's default theme, in the theme's colours |

```tcl
ttk::style theme use                ;# roslin
ttk::style theme names              ;# roslin, with default, clam, alt and classic
```

ttk's own themes remain available to a program that selects one with `ttk::style theme use`. A program that sets its own colours or styles keeps them.

## The classic widgets

Tk's classic widgets, `button`, `entry`, `listbox` and the rest, are drawn by Tk as on other systems, but their default colours are the theme's system colours, described below, so a classic program that sets no colours takes the theme's face, text, selection and fields. A classic `scrollbar` is the desktop's scroll bar, and a classic check button's or radio button's indicator is the desktop's option or radio icon. No widget has a focus ring.

## System colours

These colour names stand for the theme's colours. A widget that uses one is drawn in the theme's colour at the time it is drawn, so it changes with the theme.

| Colour | The theme's |
|---|---|
| `systemButtonFace`, `systemButtonText` | A dialogue's face and its text |
| `systemWindow`, `systemWindowText` | A writable field's background and text |
| `systemHighlight`, `systemHighlightText` | The selection |
| `systemDisabledText` | Shaded text |
| `systemButtonLight`, `systemButtonShadow` | The bevels' light and dark sides |
| `systemMenu`, `systemMenuText`, `systemMenuHighlight`, `systemMenuHighlightText` | The menus' |
| `systemTrough` | A scroll bar's well |
| `systemActiveFace` | A button under the pointer |
| `systemFocus` | A field with the caret |
| `systemActionText` | An action button's text |

```tcl
frame .panel -background systemButtonFace
label .panel.l -text "Follows the theme" -background systemButtonFace -foreground systemButtonText
```

## A change of theme

When the desktop's theme changes, every Tk window is redrawn in the new theme, scroll bars take the new theme's thickness, ttk's theme is applied again, and every widget is sent the virtual event `<<ThemeChanged>>`. A program that draws in a canvas with its own colours can bind that event to redraw:

```tcl
bind .c <<ThemeChanged>> redraw_chart
```

These are not implemented in the theme `roslin`: a notebook's tabs, a progress bar or scale drawn as the desktop's slider, a tree view's headings as buttons, and a painted theme's texture behind a frame.

## See also

- [Widgets and geometry managers](02-widgets.md)
- [Tk on ROSLIN](01-tk-on-roslin.md)
