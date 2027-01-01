# !Tango

!Tango writes, edits and plays music. Its window shows a tune twice, as notes on a stave and as letters in ABC notation. You can work in either one, and the other changes with it.

The sound comes from the synthesisers that are built into ROSLIN. There are more than two hundred voices, and you can change any of them or make new ones. !Tango also opens MIDI files, ABC files and the Music files that !Maestro uses.

!Tango is a separate program, so its windows, menus and keys differ from those in [Working with the applications](../guide/01-working-with-the-applications.md).

## The first five minutes

1. Double-click !Tango. Its icon appears on the icon bar. Press Menu on the icon, move to **Tunes** and then **Tangos**, and click **Under the Lamp**.
2. Press Shift-Space to play it from the beginning. The notes that sound are marked on the stave and in the ABC. Press Space to stop.
3. Click Select on the icon bar's icon. A new tune opens, with one empty stave.
4. Click the third note in the toolbar, the crotchet, and then click on the stave. The note sounds and stays there.
5. Type `D E F`. Three more notes follow, and a bar line is added because the bar is full.
6. Look at the ABC at the right. The same notes are there as letters. Click after the `F`, delete it and type `G`. The note on the stave moves up.
7. Press Ctrl-Z. Undo works for both views, because they are the same tune.
8. Click **Choose...** in the pane at the right. A menu has the families of voices. Move to one and click a voice to give it to your tune.
9. Press F3, type a name, and drag the icon to a Filer window.

![Under the Lamp, in !Tango's window](../pictures/tango-01.jpg)

## The window

- **The toolbar** has Save, Undo and Redo, then Play, Repeat and the metronome. After them come the arrow, the six lengths, the dot, the triplet and the rest, and then flat, natural, sharp, tie and bar line. The last buttons change the size of the stave, open the voices and show the Parts pane. Hold the pointer over a button for its help.
- **The stave** shows every part, in lines that fit the width of the window.
- **The ABC** is the same tune as text. Drag the bar between the two views to share the width, or press F5 to see one of them alone.
- **The Parts pane** has the settings of one part.
- **The foot** shows where the caret is, what the note there is called, the tempo and the speed.

## Writing on the stave

Choose a length in the toolbar and click on the stave where you want a note. To go back to selecting, click the arrow. You can also write with the keys, which is quicker once you know them.

| Key | What it does |
|---|---|
| A to G | writes a note, in the octave nearest to the note before |
| 1 to 6 | choose the length, from semibreve to demisemiquaver |
| . | adds a dot |
| R | writes a rest |
| / | fills the bar with rests |
| + - = | make the note sharp, flat or natural |
| T | ties the note to the next one |
| S | slurs the notes that are selected |
| Ctrl-3 | makes three notes a triplet |
| Up and Down | move the note by a step, or with Ctrl by an octave |
| Left and Right | move the caret by a note, or with Ctrl by a bar |
| Tab and Shift-Tab | go to the next part, or to the one before |
| Delete | deletes the notes that are selected |

A note that is too long for its bar is divided over the bar line, with a tie. If a bar is too long or too short, a red mark appears above it. The bar still plays.

To change notes, click one, or drag a box round several with the arrow. A length, a sharp or a move then changes all of them. Delete takes them away. If they are a whole bar, the bar goes too, or becomes a rest if the tune has other parts. Drag a note up or down to change its pitch. Click Adjust beside a note to add another note to its chord, or on a note of a chord to remove it.

The **Note** menu also has marks such as staccato and accents, loudness from *ppp* to *fff*, chord symbols and words. The **Bar** menu has repeats, endings, and changes of key, metre and tempo. A repeat goes into every part, before the notes that are selected if it begins there and after them if it ends there.

To move the whole tune to another key, choose **Transpose...** from the **Tune** menu and type a number of semitones: 2 is a tone up and -12 is an octave down. The notes, the key and the chord symbols change together. Drums stay as they are.

## Words to sing

Select the first note of a line and press Ctrl-W, or choose **Words below...** from the **Note** menu. Type the words:

```
Twin-kle, twin-kle, lit-tle star,
```

A space or a hyphen goes on to the next note, so each note gets one syllable. Type `_` where a syllable is held for another note, and `*` for a note with no word. The words can go on past the end of the line on the stave.

In the ABC, the words are in a line that begins with `w:`, under the line of notes that they belong to.

## Writing ABC

ABC is a way of writing music as plain text, and thousands of folk tunes are written in it. Each tune starts with some headings:

```
X:1
T:The Goat and the Gate
M:6/8
L:1/8
Q:3/8=116
K:G
GBd gdB | cBA BGD |
```

`T:` is the title and `M:` the metre. `L:` is the length of a letter with no number after it, and `Q:` is the tempo. `K:` is the key, and the music starts after it.

| ABC | What it means |
|---|---|
| `C D E F G A B` | the notes from middle C up |
| `c d e` | the notes an octave higher |
| `C,` and `c'` | an octave lower than `C`, and an octave higher than `c` |
| `C2` `C/2` `C3/2` | twice as long, half as long, one and a half times as long |
| `z` | a rest |
| `^C` `_C` `=C` | sharp, flat, natural |
| `[CEG]` | a chord |
| `C-C` | a tie |
| `(CDE)` | a slur |
| `(3CDE` | a triplet |
| `C>D` | a long note and a short one |
| `\|` `\|:` `:\|` | a bar line, and the ends of a repeat |
| `.C` and `!accent!C` | staccato, and an accent |
| `w: Twin-kle` | words for the line of notes above |
| `% text` | a remark, which !Tango leaves alone |

Quavers that are written with no space between them share a beam.

The stave follows each letter that you type. While a line has a mistake, the reason appears under the line, and the stave shows the notes that the line had before, in grey. They become black again when the line is correct.

![A line with a mistake, and the reason under it](../pictures/tango-02.jpg)

If you change a note on the stave, only that note changes in the text. Your remarks, line ends and spaces stay where you put them.

Lines that begin with `%%tango` hold the settings that ABC has no words for, such as voices and volumes. Other ABC programs treat them as remarks.

## Playing

Space plays from the caret and stops. Shift-Space plays from the beginning.

To practise a passage, select it and click **Repeat**. It plays again and again until you click Repeat again or press Escape. If nothing is selected, the whole tune repeats.

**Speed**, at the foot, plays the tune slower or faster and leaves the tune unchanged. **Tempo** changes the tune itself. You can change both while it plays, and you can also edit the notes, the voices and the volumes.

## Parts

A tune can have sixteen parts. **Add a part**, in the Parts pane, adds a stave below the others. Choose the part that you want to set at the top of the pane, or click on its stave.

- **Voice** shows what the part sounds like. **Choose...** has a menu of the voices, by families, and **Edit...** opens this voice to change it.
- **Volume** and **Pan** set how loud the part is, and where it is between left and right.
- **Echo**, **Room** and **Chorus** set how much of each the part has. **Echo and room...** sets the echo and the room for the whole tune.
- **Mute** silences the part. **Solo** silences all the others.
- **Show it alone** shows only this part's stave.

For drums, choose one of the kits, which are in the family of that name, and set the clef to Drums. Each note then plays a different drum. They have the places on the stave that printed music gives them: the bass drum at the bottom, the snare drum in the third space, and the cymbals above, with crosses for heads. The foot shows the name of the drum under the pointer.

## Making a voice

Press Ctrl-L, or click Edit... in the Parts pane.

![The voices](../pictures/tango-03.jpg)

The list is at the left. Choose a family above it, or type part of a name in the box, to make it shorter. Click a voice to hear it. The keyboard at the foot plays it, and so do two rows of the computer's keys: Z to M is one octave and Q to U is the next. If a MIDI keyboard is connected, it plays the voice too.

The pane at the right has the settings, with pictures of the wave, of how the sound begins and ends, and of what the filter lets through. Drag the corners in the pictures, or drag the sliders. You hear each change immediately, in the note that sounds and in a tune that is playing.

Each voice uses one of the synthesiser's engines, and **New...** starts a voice with the engine that you choose:

| Engine | What it is good for |
|---|---|
| ANALOG | warm basses, brass, strings and pads |
| LOFI | rough and early digital sounds |
| TRIO | reeds, bowed strings and plucked strings, from three waves |
| WHEEL | electric organs, with their rotating loudspeaker |
| NOISE | drums, wind, rain and the sea |
| PHASE | pianos, bells and glass |
| CHIP | the sound of an early computer |
| General MIDI | recorded instruments, from the SoundFont |
| Kit of drums | a different voice on each key |

The family **General MIDI** has 128 recorded instruments and a set of drums, whose names begin with GM. ROSLIN's SoundFont supplies them. On a machine without one, a part that uses them plays with the nearest of !Tango's own voices.

**Compare**, F6, returns to the voice as it was before your changes, and pressed again returns to the changes. **As it was** discards them. **Surprise me** makes a voice by chance, which can be a good place to start.

To keep a voice, give it a name and click **Save**. It is then listed under **Yours**, in every tune. If you change one of !Tango's own voices and save it, yours is called My and its name, and the one that came with !Tango stays as it was. **Save as** makes a file of it that you can give to somebody else, who opens it by dragging it to !Tango. A tune that uses one of your voices has a copy of it in its file, so it sounds the same on another machine.

## Files

| File | Open | Save | What it cannot hold |
|---|---|---|---|
| Tango | yes | F3 | |
| ABC | yes | Export | our voices, volumes and effects |
| MIDI | yes | Export | how the notes are spelled, slurs, our voices |
| Music, from !Maestro | yes | Export | more than eight notes together, triplets, changes of tempo, words |
| WAV and FLAC | | Export | the notes, because they contain the sound |
| PDF | | Export | the sound, because it is sheet music |

To open a file, drag it to the icon on the icon bar or to any of !Tango's windows, or double-click a Tango file. Each tune opens in a window of its own. If a file lost something as it was read or saved, a message lists what.

A MIDI file has times and not note lengths, so !Tango chooses the lengths that fit best. A recording that was played freely can need some correction.

**Export**, Ctrl-E, can also save one part alone, which helps if you want to mix the sound in another program.

### Sheet music

**Sheet music...**, on the **File** menu, makes a PDF file, which you can print or read on a screen. Choose the paper, A4 or Letter, upright or sideways, and the size of the notes. The large size suits a music stand. Tick **The chosen part only** to make a page for one player.

The title, the composer, the words and the chord symbols are on the pages, and !PDF opens them.

## The tunes

**Tunes**, on the icon bar's menu, has six folders with 43 finished tunes.

**Folk** has songs that most people know, with their words under the notes: Auld Lang Syne, Amazing Grace, My Bonnie Lies over the Ocean, What Shall We Do with the Drunken Sailor?, Yankee Doodle, Twinkle, Twinkle, Little Star, and Au clair de la lune. Frère Jacques and Row, Row, Row Your Boat are rounds, whose parts come in one after another. Greensleeves has a lute. The Goat and the Gate is a jig, and Morning on the Moor is a slow air for flute, harp and strings.

**Carols** has Silent Night, Jingle Bells, Good King Wenceslas, Deck the Halls, O Come, All Ye Faithful, The First Nowell, Away in a Manger, and Joy to the World.

| Electronic | What it is |
|---|---|
| Robot Breakfast | toast, a kettle and a robot that dances |
| In the Hall of the Mountain King, Switched On | Grieg's tune for synthesisers, faster and faster |
| Martian Cha-Cha | a cha-cha with a sliding, wavering tune |
| Seven Hiccups | seven quavers to a bar, and most of them jump |
| Pop Goes the Weasel | the old tune, taken apart by a computer |
| Neon Hedgehog | quick arpeggios over a deep bass |
| Chip Shop | a tune for the chip |
| Six Engines | a part for each engine of the synthesiser, which start one after another |

| Tangos | What it is |
|---|---|
| Under the Lamp | a tango for bandoneon, violins, piano and bass |
| Platform Four | a newer kind of tango, whose bar is divided 3, 3 and 2 |
| The Last Tram | a milonga |
| Salt on the Quay | a vals, with its tune in running quavers at the end |
| Rain on the Red Road | a baião for the Brazilian accordion, the sanfona |
| El cuzquito | a tango by Vicente Greco, a bandoneon player in Buenos Aires |
| Brejeiro | a Brazilian tango by Ernesto Nazareth |
| Yara | a xote by Anacleto de Medeiros |

| Bands and Classics | What it is |
|---|---|
| Brass on the Green | a march for a small band |
| Corner Shop Rag | a rag for piano |
| Kettle Blues | twelve bars, for mouth organ and electric piano |
| Small Hours | a ballad for vibraphone and saxophone |
| First steps | a tune whose remarks explain ABC |
| Minuet in G | by Christian Petzold, from the notebook of Anna Magdalena Bach |
| A Canon for Tuesday | three voices that play the same notes, four bars apart |

A tune that you open from the menu is a copy, so you can change it freely.

The three South American tunes were read from old printed copies for piano. Their composers died between 1907 and 1934. The songs and carols are old enough to belong to everybody. The arrangements of all the old tunes are ours, and all 43 have the same licence as !Tango.

## If something is wrong

- **There is no sound.** Check that the part is not muted, and that no other part has Solo. Then check the volume in Choices, on the icon bar's menu, and in !Tango's own voices window by playing a key.
- **The sound breaks up.** Info, on the icon bar's menu, shows how often the sound came too late. Close other programs that are busy.
- **A line of ABC stays grey on the stave.** Read the reason under the line. The usual cause is a missing `]` or `)`, or a letter outside A to G.
- **!Tango stopped before you saved.** Start it again, and it offers the tune that was open.
