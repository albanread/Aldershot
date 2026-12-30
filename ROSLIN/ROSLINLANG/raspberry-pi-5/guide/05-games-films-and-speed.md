# 5. Games, films and speed

We opened all 170 applications on our Raspberry Pi 5 on 29 December 2026 and looked at
each one. All of them opened and drew properly. This chapter has the figures that we
measured on that day and the next, on a 4K screen. They are for the version of ROSLIN that this book
comes with, and rr37 was slower in several places.

## 5.1 The desktop

A desktop with nothing moving takes almost none of the processor's time. A large window
follows the pointer at about 58 frames a second, for a twentieth of one core.

## 5.2 Games

![Four games on a Raspberry Pi 5: skating in Kerbtide, a paramotor in Driftwing, the frozen lake of Rimemere, and the huskies of Sixpaw](../pictures/games.jpg)

Most of the 3D games run at a steady 30 frames a second on this board. They could run
faster with a plainer picture, but we prefer the detail. The size is the one that the
game is drawn at, before it is fitted to its window.

| Game | Frames a second | Drawn at |
|---|---|---|
| !Kerbtide, !Surftide, !Driftwing, !Leewhistle | 30 | 2400 x 1500 |
| !WinterGames, !Rimemere, !Sixpaw, !Combfell | 30 | 2400 x 1500 |
| !Daredown, !Sandspoke, !Hivebane3D, !DroneDefender | 30 | 2400 x 1500 |
| !Shoalglass, under the water | 30 | 2112 x 1320 |
| !Puttlewick3D, !Reefhawk3D | 30 | 2112 x 1320 |
| !Lamplighter3D | 60 | 1653 x 1033 |

These run at 60, or very nearly: !Hivebane, !Reefhawk, !Tidewind, !Spindrift, !Gemsmith,
!Galaxigans, !Blightward and !Lamplighter. !Puttlewick runs at 30.

A game that finds a scene too heavy draws it a little smaller for a while, and keeps its
speed.

## 5.3 Films

The Raspberry Pi 5 has no decoder for H.264, so its processor does this work. The
graphics then fit the film to the window without using the processor.

| Film | In | Shown |
|---|---|---|
| H.264, 1920 x 1080, 24 a second | !Reel and !Movies | all |
| H.264, 1920 x 1080, 60 a second | !Reel | 57 to 59 of the 60 |
| H.264, 640 x 360, 60 a second | !Reel | all |
| H.264 and VP9, 1920 x 1080, 24 a second | !Browser | all |
| H.264, 1920 x 1080, 60 a second | !Browser | all, very nearly |

Films from cameras and telephones are often 60 a second. They can be watched, but one or
two pictures are left out in most seconds.

## 5.4 The browser

!Browser uses the graphics for pages in 3D (WebGL 2), and our test page ran at 60 frames a
second. We tested films and 3D in it with pages of our own, and not with public sites.

Next: [6. What does not work](06-what-does-not-work.md).
