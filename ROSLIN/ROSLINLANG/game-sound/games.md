# Every game and how it makes its sound

This page lists the games in the Games folder of Apps, and the other games that come with ROSLIN. It was made by reading each game's source.

## Games that calculate their own sound

In the Voices column, the first number is how many separate sounds can be heard together. A continuous sound, such as wind, is always there and follows a level that the game sets. "Struck" means the fading sine waves and puffs of noise that [Things that are struck](guide/05-modes.md) describes.

| Game | Method | Voices |
|---|---|---|
| !Blightward | One wave or noise to a voice, with a pitch sweep, a low-pass sweep and an envelope. The Skiff's engine is filtered noise with a low saw wave | 16, and the engine |
| !Combfell | Struck sounds. The groomer's engine is a stored wave of 22 harmonics, with a harder one mixed in as it pulls. Tracks, blade, comb, wind and skis are filtered noise. The birds are single sine waves that slide. The night tune, twenty bars in D, is for clarinet, strings and small bells | 64, 12 held notes, 24 birds' notes, and ten continuous sounds |
| !Daredown | Fading sine waves and puffs of noise for what is hit. The engine is ten harmonics through three filters. Skids use phase modulation. The crowd is 18 saw waves and noise through three filters | 30, and seven continuous sounds |
| !Driftwing | Struck sounds. The motor is three sine waves and a little noise that beats with the blades. Wind, surf, lines, cloth and distant voices are filtered noise. Gulls are three falling harmonics, and crickets are a sine wave of 4,150 Hz in bursts. The coastguard's words are made by the [voice](#the-voices). The tune is thirty-two bars in D | 56, and nine continuous sounds |
| !DroneDefender | Struck sounds. The propeller is five sine waves and a little noise, and the turbine above it is two sine waves. Rocket, wind and wheels are filtered noise. The nearest raider's pitch changes as it comes and goes. The controller's words are made by the [voice](#the-voices). The tune is sixteen bars in G minor, for strings, horn and drum | 56, and six continuous sounds |
| !Kerbtide | Struck sounds. Wheels, rails, sand, surf and wind are filtered noise, and the wheels rattle over bricks. The crowd is !Daredown's. The tune is thirty-two bars in A, for bass, guitar and drums | 56, and nine continuous sounds |
| !Lamplighter, with its tables Lamplighter, Lightkeeper and Signalman | Fading sine waves and puffs of noise. An organ of five pipes plays a tune on each table. Rolling, surf and wind are filtered noise | 40, five pipes and the continuous sounds |
| !Lamplighter3D | The same sound code as !Lamplighter, compiled into this game | As !Lamplighter |
| !Leewhistle | Struck sounds. Water along the hull, wind and surf are filtered noise, and a sail that flaps is noise in short beats. The coastguard's words are made by the [voice](#the-voices). The tune is sixteen bars of three beats in G, for plucked strings and small bells | 48, and five continuous sounds |
| !Puttlewick | Fading sine waves and puffs of noise. The rolling ball is filtered noise | 28, and the ball |
| !Puttlewick3D | The same sound code as !Puttlewick, compiled into this game | As !Puttlewick |
| !Rimemere | Struck sounds. A blade on ice is noise through two narrow filters, over a breath of wider noise. Stones, broom and wind are filtered noise. The waltz is thirty-two bars in F, for clarinet, strings and small bells, and the run's own steps play it | 64, 12 held notes, and ten continuous sounds |
| !Sandspoke | Struck sounds. Tyres, earth, rails and wind are filtered noise. The freewheel is one short ring to a tooth, eighteen to a turn. The crowd is !Daredown's. The tune is thirty-two bars in E, for bass, guitar and drums | 56, and ten continuous sounds |
| !Shoalglass | Struck sounds. Breath, small waves and the low rumble below the surface are filtered noise. Bubbles, and the crackle of the reef's shrimps, are struck sounds at random times and pitches. The tune is sixteen slow bars in D | 48, and three continuous sounds |
| !Sixpaw | Struck sounds. Runners, brake and wind are filtered noise. A dog's howl or bark is a stored wave whose pitch slides, and an owl's call is a sine wave. The wood of the sledge hums in three sine waves. The tune, twenty bars in G for plucked string and horn, plays for 77 seconds, and then rests for two and a half minutes | 96, 12 held notes, 16 calls, and six continuous sounds |
| !Surftide | Struck sounds. The wave, its lip, the board and spray are filtered noise, and inside the tube the roar has a note to it. The crowd is !Daredown's. The tune is thirty-two quick bars in A minor, for guitar and drums | 56, and nine continuous sounds |
| !Volleytide | Struck sounds for the ball, the net, feet and dives. Surf, wind and sand are filtered noise, and a gull is three falling harmonics. The umpire's whistle is a sine wave with a flutter and a little breath. The crowd is !Daredown's. Its five tunes are played by the [six synths](synths/05-a-band.md#the-band-in-our-games) | 56, and seven continuous sounds |
| !Winterflight | Struck sounds. The wind, the roar close to the snow, the suit's flutter and the sledge's runners are filtered noise, and the wind rises with the speed and dies away after the cliff. Two low notes warn of rock. The geese and the dogs are stored waves whose pitch slides. There are two tunes: a pulse of low strings with a beat for the mountain, and a slow, open one for the valley | 96, and five continuous sounds |
| !WinterGames | Struck sounds, with cowbells and a chapel's bell among them. Wind and the snow under the board, skis or runners are filtered noise. The crowd is !Daredown's, clapping in gloves. The waltz is sixteen bars in D, for small bells and low strings | 40, and eight continuous sounds |

### The voices

The coastguard in !Driftwing and !Leewhistle, and the controller in !DroneDefender, speak. No recording is used. A speech engine, Kanti, makes the words from English text while the game runs, on its own thread, because a slow machine may need a second for a line. The result is then made narrow and a little rough, with a click at each end, as a small radio would play it.

## Games that use the game pane's sound chips

The game pane has two emulated sound chips with three voices each. One plays tunes written in ABC, and the other plays five ready-made effects.

| Game | Tunes | Effects |
|---|---|---|
| !Reefhawk | 8 | All five |
| !Reefhawk3D | The same effects as !Reefhawk. Its music is from the [six synths](synths/05-a-band.md#the-band-in-our-games) | All five |
| !Hivebane | 8 | All five |
| !Hivebane3D | The same effects as !Hivebane. Its music is from the six synths | All five |
| !Tidewind | 11, on the [six synths](synths/05-a-band.md#the-band-in-our-games) | All five. The jump and the spring are the shot at another pitch |
| !Tidewind3D | The same tunes and effects as !Tidewind | All five |
| !Galaxigans | 18: one for each of 14 species, and four others | All five |
| !Galaxigans3D | The same effects as !Galaxigans. Its music is from the six synths, with the creatures' calls over it | All five |
| !Spindrift | 1 | Four: all but the dive |
| !Gemsmith | 11, of which ten are its effects | None. Each effect is a short tune |

!GamePane, in the same folder, is the program that shows pane games. It has no sound code beyond the chips and their player.

## Games in BASIC

These use BASIC's `SOUND` statement, at amplitude -10: !Artillery, !Invaders, !Lander, !Mine, !Pong, !Reversi, !Simon, !Snake and !Sokoban. RISC OS's sound modules, which run inside BASIC's engine, make the notes.

## Games that play recordings

| Game | Recordings |
|---|---|
| !Antiquity | The sounds and music of 0 A.D., by Wildfire Games. !Antiquity mixes them itself |
| !Metropole | The sound files of Micropolis. At most one starts in 120 ms, so that dragging a road does not start dozens |

## Games with no sound

No sound code was found in !Cards, !Chess or !Go.

## Examples and samples

| Example | Sound |
|---|---|
| Breakout, Snake and Mines, in BASIC | `SOUND` |
| Worm (BASIC), Dodge and Fireworks (Mojo), Bat (BCPL) | The game pane's effects |
| Jukebox (Python) | The game pane's tunes and all five effects |
| The other examples in the languages' folders | None was found |

No game was found whose sounds are made by a script when the game is built. Every sound above is either calculated while the game runs or is a recording.
