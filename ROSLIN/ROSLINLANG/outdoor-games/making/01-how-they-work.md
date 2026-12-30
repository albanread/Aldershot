# Four games, one bay and a mountain

*28 December 2026*

*This article is a record of the games up to rr36. What we have seen since then, on the Raspberry Pi 400 and 5 as well, is in [The picture, and slow computers](../play/06-the-picture.md).*

ROSLIN rr34 brought four new 3D games: !WinterGames, !Kerbtide, !Surftide and !Driftwing. ROSLIN runs on computers as different as a Raspberry Pi 400 and an M4 MacBook Air, and the games fit their picture to the computer that they are on. This article explains how we designed them and how they work. It covers:

- the idea of each game
- the scenes, and the code that the games share
- the path of a frame from the game to the screen
- how the board, the wave and the wing move, and how we know that each medal can be won
- the sound
- the views, and how they improve with the power of the computer
- what happens when a game is paused
- what we have not tested

---

## 1. The four games

We wanted games about being outdoors. Each has a place that you would like to be in, and a movement that is pleasant to do before you are any good at it.

**!WinterGames** is a village sports day on a snowy mountain. It has six snowboarding contests on 24 courses. The light changes with the difficulty: a clear morning on the green pistes, an afternoon with a little snow on the blue, a red dusk, and floodlights in falling snow on the black.

**!Kerbtide** is a skatepark beside a warm bay. Tricks are short, and the interest is in joining them. The points of a chain are multiplied by the number of tricks in it, and a fall loses all of it, so you are always deciding whether to stop.

**!Surftide** is a surfing contest off the same beach. The wave is the opponent. You have to read it, and every wave is a little different.

**!Driftwing** has no points at all. You fly slowly over the bay, look for animals and photograph them. We gave it a battery so that a flight has a shape: you go out, and you think about coming home. The battery can also be turned off. If you fly into something the wing crumples, nobody is hurt, and you start again from the beach.

![Tube time at sunset in !Surftide](../pictures/surftide-tube.jpg)

You play as Finn or as Skye in all four. The two move in exactly the same way. The choice is stored once, so you are the same person in every game.

---

## 2. Shared scenes and shared code

There are two places. !WinterGames has the mountain, Larkrigg Horn. The other three games share Sandspur Bay. !Kerbtide has the skatepark, the promenade and the pier. !Surftide is in the water off that beach, and sees the skyline and the bridge from there. !Driftwing extends the same bay to a whole town with islands, about 1,700 buildings and 14,000 trees and other plants.

All of it is calculated. There are no model files, no photographs used as textures and no recordings. A program describes a palm tree, a window or a cloud, and the game makes it when it starts.

The code is shared in the same way as the places. The four games have about 27,000 lines between them, and they start from !Daredown, our earlier stunt car game. It supplied the mathematics, the format of a frame and a painter that needs no graphics processor. The painter for the graphics processor was written for !WinterGames, adapted for !Kerbtide with a sea in place of the snow, and then used by the other two. !Surftide's own addition to it is 68 lines long, because the wave is the only new thing in its picture.

This has a practical benefit. An improvement to the painter, such as steadier windows on distant buildings, reaches several games at once.

---

## 3. The path of a frame

A game is three programs, and a fourth puts the result on the screen.

```mermaid
flowchart TD
  K[Keys, mouse and controller] --> S[The application: its window]
  S --> E[The engine: rules and movement, 60 steps a second]
  E -->|a block: what moves| G[The graphics helper: draws the scene]
  E -->|sound| D[The sound server]
  G -->|a finished frame| P[The presenter: puts the desktop together]
  P --> Q[The screen]
```

**The application** owns the window and the icon, like any other application on the desktop.

**The engine** is the game. Sixty times a second it reads the keys and moves everything one step. If the computer is held up it catches up by at most four steps, so a delay cannot make the game jump far ahead.

**The graphics helper** draws. It has made the same scene as the engine from the same source code, so the engine never sends it a building or a tree. For each frame the engine writes a small block that contains only what has changed: where the viewpoint is, where each moving thing is, and the text on the display. !Surftide's whole wave is eight numbers in that block. The helper turns them into a net of about 12,000 points.

**The presenter** puts the desktop on the screen. It places the helper's frame directly over the game's window, without copying it through the main processor.

We keep the helper separate for safety. If it fails, the engine's own painter takes over on the main processor and the game continues, with fewer dots.

---

## 4. Movement, and the proof that it can be won

The engine calculates in fixed steps, and in a way that gives exactly the same result on Intel and Arm processors. It uses its own sine and cosine rather than the system's, because two systems can differ in the last digit. The same key presses therefore always produce the same ride.

We use this in two ways. The best run that you see beside you in the slalom is not a recording of positions. It is your own key presses, ridden again. And our tests can play a whole event and compare the result with the one that we expect, on both kinds of processor.

The tests also include a robot for each of the three sports. It rides with the same controls as a player, and it has a skill between 0 and 100 that makes its hands late and its choices poor. At its best the robot wins gold in every event that has medals, so we know that each can be won. The robot does not prove that a mark is fair for a person.

**The snowboard** runs on its edge and keeps its speed if you lean gently. If you ask for more than the edge can hold, it slides.

**The skateboard** straightens by itself in the air towards the nearest direction in which it can land. That makes tricks possible with a few keys, and still leaves the timing to you.

**The surfboard** is pushed by the wave under it. One function describes the shape of the water, and both the board and the picture ask it. The wave that you see is therefore the wave that you ride.

**The wing** wants to fly straight. With no key held it glides about eight metres forwards for each metre down. It slows and swings when you brake, and it rises over warm sand and roofs.

Three rivals set the marks in the sports, and in most events you ride against their results rather than against them. !Surftide's judges use a rule from real contests: there are five of them, and the highest and the lowest mark do not count.

---

## 5. Sound

Every sound is calculated while you play. The scrape of a board's edge is filtered noise that depends on the edge and the speed. In !Driftwing you hear waves, gulls and voices only when you are near them, and hardly at all from high up. We made the motor quieter than the sea.

Each game has its own tune. !WinterGames has a waltz of 16 bars, and the others have 32 bars each. M turns off the music and keeps the other sounds, and the choice applies to all our games. [Game sound synthesis](../../game-sound/README.md), another book, explains how the sounds are made.

---

## 6. The views, and the power of the computer

A picture that is right for one computer is too heavy for another, or wastes what a third can do. We did not want a page of settings that a player has to understand. So a game starts with a good picture, measures how long its frames take, and changes the picture until they arrive in time.

### 6.1 What a frame costs

The screen shows a new picture 60 times a second, so there are 16.7 milliseconds for each. The presenter needs some of that time to put the desktop together. We call a frame late if it takes more than 13.5 milliseconds.

In rr34 the helper did one thing at a time: it prepared a frame, waited while the graphics processor drew it, and only then began the next. From rr36 it can prepare the next frame while this one is being drawn. Each part then has nearly the whole 16.7 milliseconds to itself, and a frame is late only if the graphics processor alone takes more than 14.5. The price is that a key shows its effect one picture later. So a game does this only when its frames come late, and it does it before it gives up any part of the picture. A Raspberry Pi has no memory to spare for it.

A frame's cost has two main parts:

- **How many things are drawn.** Everything in the scene is made of triangles.
- **How many dots are drawn.** A sharp laptop screen has two or more dots across for each pixel of the desktop. We call this number the **density**. At density 2 there are four times as many dots as at density 1, which is how an ordinary screen shows the window.

### 6.2 Deciding

The helper counts late frames, and does not use the average time. An average can look slow only because the graphics processor has lowered its own speed to save power, and in that case a poorer picture gains nothing.

It takes a step down if a fifth of 90 frames are late. If things are much worse it decides sooner, after 24 frames or even 8. It then gives something up, and starts to count again. A game usually settles in its first few seconds. From rr36 it takes back what it gave up after ten seconds in which every frame was easy.

This is from rr34's log for !Driftwing on the 2019 MacBook Pro, on its Intel graphics. We have shortened the lines:

```text
the presenter shows the frames: 3 buffers of 2560x1600
  for a page of 1200x750
14.4 ms a frame, 22 of 24 late: 1.78 dots to one of the page's
  from now
2134x1334 for a page of 1200x750, from 2560x1600
```

The game began with every dot that the screen has in that window, which is a density of 2.13. Of the first 24 frames 22 were late. The game stepped down to 1.78, and then ran at 59 frames a second. The player sees a slightly softer picture after the first half second.

### 6.3 What is given up, and in what order

What the eye misses least goes first.

```mermaid
flowchart TD
  A[Full picture, at the screen's own density] --> B[Fine details of near things]
  B --> C[Small things far away, and half the edge smoothing]
  C --> D[Density, down to 1]
  D --> E[On a Raspberry Pi: part of the scene's dots]
  E --> F[Light picture: fewer trees and people, smaller area of near shadows]
```

Read the chart from the top. Each box below the first is something that a game gives up if frames are still late. This is the order in !WinterGames, !Kerbtide and !Surftide. !Driftwing gives up density before the distance, because from the air the distance is most of what you see. It also keeps its edge smoothing longer, because thin railings and roof edges shimmer as you fly over them.

These are the parts of the picture, and what each step does to them:

| Part | Full picture | Light picture | Raspberry Pi 4 |
|---|---|---|---|
| Density | the screen's own, or what there is time for | the same rule. When the game chooses the light picture by itself, the density is already 1 | 1 for the text, 0.5 for the scene |
| Smoothing of edges | 4 samples for each dot, or 2 at a high density | 2 | none |
| Trees and people in the distance | all | half of them, beyond 130 metres | half of them |
| Shape of a model | the finest of three, by its size on the screen | simpler ones sooner | simpler ones sooner |
| Detailed shadows near you | up to 30 metres away, or 48 on the mountain | up to 24 metres, or 36 | the same area, with harder edges and half the resolution |
| Water | three layers of ripples, shadows, the sky's reflection | the same | two layers of ripples, and no shadows on it |
| Falling snow | all of it | about a fifth of the flakes | about a fifth |

In all the games the water reflects the sky and the path of the sun. It does not reflect boats or buildings, because that would need the scene to be drawn a second time.

!Driftwing has its own rule for distance, because it can see the whole town. It divides the bay into squares of 320 metres. In the full picture separate small things are drawn up to 430 metres away and the simple town up to 1,300 metres. In the light picture small things end at 110 metres and the simple town at 500. Beyond that there are plain shapes in the haze. We measured both from 200 places over the bay. The full picture draws 184,000 triangles on average and the light one 142,000.

In rr36 !Driftwing also has waves when you fly low, gusts that cross the water, and the wakes of the six nearest boats. The light picture and the Raspberry Pi leave these out. The wind itself is the same everywhere, and one rule makes both the patch that you see on the water and the push that you feel.

The animals, the rules and the marks are the same in every picture. A slower computer shows less, but it does not play a different game.

### 6.4 One frame at five steps

These pictures are the same moment of !Kerbtide, drawn five times. We made them on one Mac with the games' own painter, set to each step in turn. The last one uses the settings that the painter selects on a Raspberry Pi 4. It is not a photograph of a Pi's screen.

![The same moment of !Kerbtide at each step](../pictures/steps-kerbtide.jpg)

The light picture is close to the full one, except at the edges. The largest difference is the density. In !WinterGames the forest shows more, because the shape of each pine changes as well:

![Pines in !WinterGames at each step](../pictures/steps-winter.jpg)

This is the number of triangles that the painter sent to the graphics processor for the same frames, and for one of !Surftide:

![Triangles in one frame at each step](../pictures/triangles.png)

!Surftide draws the fewest. Its cost is in the dots of the water: on Intel graphics the wave alone takes about half of the frame's time.

### 6.5 More detail when there is time

In rr34 the games could only take things away from a fixed picture. A fast computer had time left over and nothing to spend it on. The next release, rr36, adds a second, much finer version of the models that are near you: the straps of a helmet, the seams of a shirt, window frames, separate branches on the pines, toes on a surfer's feet. !Kerbtide has 97 of these models, with 665,000 triangles.

A detailed model replaces the plain one when it is large enough on the screen, and it fades in, so that you do not see it change. The games start with a short reach for the details and extend it while almost no frames are late. If frames begin to come late, the details are the first thing to go. They come back when there is time again.

Your own rider keeps the detailed version all the time, since that is what you look at most. It costs about 0.2 milliseconds. The light picture and the Raspberry Pi do not use the detailed models.

These are the times that we measured on 27 December 2026 while the robot played, before and after the change, in a window of 1200 by 750:

| Game | Mac mini 2018 | MacBook Pro 2019, Intel graphics | MacBook Pro 2019, Radeon graphics |
|---|---|---|---|
| !WinterGames | 6.9 to 7.6 ms | 12.3 to 12.6 ms | 5.7 to 6.4 ms |
| !Kerbtide | 5.9 to 7.3 ms | 10.8 to 11.6 ms | 5.1 to 5.6 ms |
| !Surftide | 6.9 to 7.1 ms | 11.5 to 11.3 ms | 6.7 to 6.7 ms |
| !Driftwing, afternoon | 10.6 to 11.4 ms | 12.0 to 12.4 ms | 6.6 to 7.8 ms |

The mini drew at density 1 in these runs, and the MacBook Pro at between 1.5 and 2.1. That is why the mini's times are the shorter ones on similar graphics. On the Radeon the details of !Kerbtide add half a millisecond, and the frame is still ready in a third of the time that there is.

### 6.6 From a Raspberry Pi to an M4

| Computer | What it shows | What we measured in rr34 or shortly before |
|---|---|---|
| Raspberry Pi 400, 4 GB | the light picture, with the scene at density 0.5 and the text at density 1 | !WinterGames: 57 to 60 frames a second on four of the courses that we timed, 43 to 56 on Home by the Church, and 36 to 44 on When the Horn Wakes, at night in thick snow |
| Mac mini 2018, Intel UHD 630, 4K screen | the full picture, at density 1.2 to 1.6 | !WinterGames and !Kerbtide missed about 1 step in 100. !Surftide missed 2 to 8 in 100, and see section 6.7 |
| MacBook Pro 2019, Intel UHD 630 | the full picture, at density 1.4 to 2.1 | !Surftide missed at most 16 steps of 3,058 |
| The same, with its Radeon Pro 5300M | the full picture, at the screen's own density of 2.13 | the graphics processor was 13 to 23 per cent busy in our eight 3D games of that time |
| MacBook Air, M4 | the full picture, at the screen's own density of 2 | !Surftide: 4.5 ms a frame, and none late in two rounds. !WinterGames: 60 frames a second |

On the Raspberry Pi the first version of !WinterGames ran at 30 frames a second. Three quarters of the dots each way took 20 milliseconds, which is more than one refresh of the screen, so every picture waited for the second. At half the dots each way, with smaller shadow maps and models no finer than those dots can show, most courses reach 60. The Pi also needs the presenter to show the helper's frames directly, and it needs its graphics processor. With the main processor alone it draws 6 or 7 frames a second.

The number of dots is not the only thing that matters. A frame of !WinterGames once consisted of hundreds of separate drawing commands, and that alone made it slow on Intel graphics. The painter now joins those that lie next to each other in memory.

### 6.7 The graphics processor's own speed

!Surftide on the mini puzzled us. One picture in ten was missing, and drawing fewer dots did not help. The cause was the graphics processor. An Intel chip lowers its speed as soon as a frame leaves it a little time to spare, and then the next heavy frame is late. With fewer dots it only lowered its speed further.

ROSLIN's presenter now keeps a lower limit on that speed while a program is drawing at least 40 new frames a second. The limit is 92 per cent of the maximum, rounded down to a step of 50 MHz. That is 1,100 MHz on the mini, whose graphics can fall to 350 MHz without it.

| The mini's limit | Steps of !Surftide without a picture, in 100 | Power of the whole chip |
|---|---|---|
| none (350 MHz) | 10 | 12.1 W |
| 1,000 MHz | 5.3 | 13.5 W |
| 1,050 MHz | 2.4 | 14.3 W |
| 1,100 MHz | 1.0 | 15.2 W |
| 1,150 MHz | 1.0 | 15.9 W |

These are short runs of 510 steps. Over 3,000 steps, with the heaviest scenes included, the limit reduced the missing pictures from about 10 in 100 to about 6. The game also kept its density of 1.64, where it had come down to 1.39 without the limit.

The limit has a cost, which is about three watts. It is therefore not used when a laptop runs from its battery, and it is removed if the chip is hotter than 85 degrees. It applies only to Intel graphics. The Raspberry Pi, the Radeon and the M4 look after their own speed.

---

## 7. Pausing

A paused game should cost nothing. When you press P, or click in another window, the engine stops sending frames as soon as nothing in the picture is changing. We measured !Kerbtide on the mini: 59 frames a second in play, and none while paused. About a second later the presenter removes its limit, and the graphics processor falls back to 350 MHz.

---

## 8. What we have not tested

- Only !WinterGames has run on a Raspberry Pi. The other three select the same light picture there, but we have not seen them on one. In !Driftwing the photographs for the scrapbook are drawn by the main processor beside the game, and that is the first thing to check on a Pi. None of the four has been tried on a Raspberry Pi 5.
- Nobody has yet played these games with a real controller. We have tested the code with made-up button presses.
- On the M4 Air we have timed !WinterGames and !Surftide in play. For !Driftwing we have timed only single frames there, and !Kerbtide not at all.
- The marks have been proved possible by a robot. Whether they are pleasant for people is something that players will tell us.

---

## 9. In short

The engine and the helper make the same scene from the same source, so almost nothing has to be sent for each frame. The game counts late frames instead of looking at the average. It gives parts of the picture up in a fixed order. Because of these three rules we can add more detailed models for fast computers without making frames late on the others.
