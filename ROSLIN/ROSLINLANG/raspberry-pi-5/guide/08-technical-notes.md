# 8. Technical notes

This chapter describes how ROSLIN differs on a Raspberry Pi 5 from a Raspberry Pi 400 and
from the Macs. Most of it is about the graphics. You do not need it to use the board.

## 8.1 The two boards

One card starts a Raspberry Pi 5 and a Raspberry Pi 400. The kernel, the system and the
applications are the same files. The boot loader of each board reads its own section of
`config.txt`, and the kernel is given that board's device tree.

[Section 1.1](01-the-board.md#11-how-it-is-built) has a drawing of the Raspberry Pi 5.
This is the Raspberry Pi 400, which has no RP1:

![The parts of a Raspberry Pi 400 and how they are joined: the BCM2711, its memory and sockets, and the USB controller](../pictures/architecture-pi400.png)

We made the drawings in this book with !Trammel.

| | Raspberry Pi 400 | Raspberry Pi 5 |
|---|---|---|
| Processor | BCM2711: four Cortex-A72 cores at 1.8 GHz | BCM2712: four Cortex-A76 cores at 2.4 GHz |
| 3D graphics | VideoCore VI, V3D 4.2 | VideoCore VII, V3D 7.1 |
| H.264 decoder | Yes, up to 1920 x 1080 | None. The processor does the work |
| HEVC decoder | Yes, not used by ROSLIN | Yes, not used by ROSLIN |
| Largest picture sent to a screen | 3840 x 2160 at 30 Hz, as our card sets it up | 3840 x 2160 at 60 Hz |
| Desktop on a 4K screen | 1920 x 1080, sent as it is, at 60 Hz | 1920 x 1080 at twice the size, sent as 3840 x 2160 at 60 Hz |
| USB and Ethernet | On the processor, and on a USB chip | On the RP1 chip |
| Start-up firmware | `start4.elf`, on the card | In a memory on the board |
| Clock | None. It starts from the time kept on the card, and the network corrects it | Yes |
| Fan | None | A socket for one, which the kernel controls |

## 8.2 How a picture reaches the screen

![The desktop, a film, a game's scene and the pointer go through memory to a layer each of the display controller, which combines them for the screen](../pictures/graphics.png)

Two separate parts of the BCM2712 are used:

- **V3D** draws in three dimensions. Linux treats it as a graphics card without a screen.
- **The display controller** reads pictures from memory and combines them into the one
  that is sent to the screen. The kernel calls each picture a plane, and this book calls it
  a layer. The controller can enlarge or reduce a layer, and convert the colours of a
  film, as it reads it. Linux treats it as a second graphics card, with a screen and
  without 3D.

The desktop itself is one layer, and the processor draws it. ROSLIN copies only the parts
that change, so a desktop with nothing moving needs almost no work.

A 3D game, a 3D view or a film has another layer. The controller has 17 layers above the
desktop. A window that is partly covered by others can need several of them. The game
draws into a buffer, and ROSLIN tells the display controller to show that buffer in the
place of the window. **The frame is never copied.** While such a layer is in use, the
pointer has one of its own above it.

Before it uses a layer, ROSLIN asks the controller whether it can show that combination.
If it cannot, the program reads its frames back and draws them in its window. It does
the same in these cases, because each of them works on the finished desktop:

- the night light is on, or the desktop has fewer colours;
- the magnifier is in use;
- the screen is being recorded.

The game then runs more slowly, but nothing is missing.

### The Macs do it differently

On the Macs that run ROSLIN directly, a program called the presenter uses the graphics
processor to combine the backdrop and the picture of every window, and shows the result.
The presenter also works on a Raspberry Pi 5, and we tried both ways on 29 December 2026:

| | With the presenter | With layers |
|---|---|---|
| !Surftide | 13 to 20 frames a second | 30 |
| !Gemsmith | 28 frames a second | 60 |
| Time from the game to the screen | 40 to 66 ms | about 33 ms |

With the presenter each frame goes through V3D a second time. That is little work for a
Mac's graphics and a great deal for these. ROSLIN therefore uses layers on a Raspberry
Pi. The presenter is still on the card. To try it, add `roslin.present=on` to the one line
in `cmdline5.txt`.

## 8.3 The memory for pictures

The display controller reads a picture with its rows in order. On a Raspberry Pi 400 the
picture must also be in one unbroken piece of memory. The controller of a Raspberry Pi 5
can read one that is in several pieces, but ROSLIN uses one piece on both boards. Most
graphics processors, including V3D, prefer to keep a picture in small squares.

On a Raspberry Pi, ROSLIN's drawing programs ask the kernel for a buffer in the form that
the display controller reads, and V3D draws straight into it. The card sets 256 MB aside
for such buffers, with `cma-256` in `config.txt`. A program has three or four of them: one
is on the screen, and the others are being drawn or are waiting.

## 8.4 The speed of the 3D games

V3D is much slower than the graphics of any of the Macs. A Raspberry Pi therefore has
rules of its own, and ROSLIN recognises it by the name of its graphics.

- **Most of the 3D games run at a steady 30 frames a second.** The screen shows 60, so
  each frame stays for two. A game that could draw 45 would show some frames for one and
  others for two, and would look uneven. The 33 ms for each frame are spent on detail.
- **The scene has a size of its own.** Most games draw it with three quarters of the
  picture's dots each way. V3D then enlarges it and puts the words on top, so the words
  stay sharper than the scene. If the picture itself has fewer dots than its window has on
  the screen, the display controller enlarges the whole of it.
- **The game measures its own frames.** If they are late, most games first leave out some
  of the detail, and then draw fewer dots. On a Mac the dots return when there is time to
  spare. On a Raspberry Pi most games keep the smaller size, because a picture that
  changes size repeatedly is worse than one that is a little less sharp.
- **!Shoalglass keeps two sizes**, one above the water and one below. The view from the
  boat takes about twice as long to draw, because the clear water is drawn over the whole
  reef.
- **Shadows** near the player are, in most games, made from a map with half as many dots
  each way as on a Mac, or fewer.
- **Crawling edges.** A small picture makes thin lines crawl as the view moves. On a
  Raspberry Pi most games look at the scene from a very slightly different place for each
  frame and combine the results, which removes most of this.

The settings were chosen on a Raspberry Pi 400, and in nearly every game the Raspberry Pi 5
uses the same ones. Its graphics are quicker, so most games keep the size and the detail
that they start with, where a Raspberry Pi 400 has to give some up. !Lamplighter3D is not
held at 30, and runs at 60.
[Section 5.2](05-games-films-and-speed.md#52-games) has the figures.

### Measuring the graphics

If you write a program that draws with OpenGL ES on this board, do not time it with timer
queries. With this driver, each query ends the drawing of the frame at that point, and the
rest is drawn in a second pass. In our presenter this halved the frame rate. ROSLIN's 3D
games use the kernel's fences instead, which record when a frame was finished.

## 8.5 Films

The Raspberry Pi 400 has a decoder for H.264, which ROSLIN uses. The Raspberry Pi 5 does
not, so its processor decodes H.264, VP9 and the other kinds of film.

1. !Reel and !Movies have two decoders for the processor: the one in the libav library,
   and our own. They try them on the first second of the film, and choose the one that is
   quick enough. All four cores are used.
2. The decoded picture stays in the film's own form, with the brightness and the colours
   in separate parts. The display controller converts the colours and fits the picture to
   the window. V3D is not used.

A film of 1920 x 1080 at 24 a second takes about one core with libav, and nearly two with
our own decoder.

On a Raspberry Pi 400, !Browser refuses VP9, so that a site sends H.264 for the decoder.
On a Raspberry Pi 5 it accepts both, because the processor decodes either.

## 8.6 The kernel and the processor

- **The kernel** is built from Raspberry Pi's version of Linux 6.18, because its support
  for the RP1 is the most complete. We make two small changes to it. All the drivers are
  built in, and there are no modules.
- **Pages of memory** are 4 KB. Raspberry Pi's own system uses 16 KB on this board. ROSLIN
  uses 4 KB because one card starts both boards and the programs are built for it.
- **The speed of the processor** is chosen by the kernel, between 1.5 and 2.4 GHz. While
  you type or move the pointer, ROSLIN holds it at 1.6 GHz or more. While a game or a film
  is running at more than about 27 frames a second, it asks for the full speed.
- **Heat.** ROSLIN lowers the greatest speed to keep the processor at 80 °C or less. The
  kernel controls the fan.
- **A disc that does not answer** delayed the standard kernel for 126 seconds on our
  board. Ours waits for at most 5, and asks the disc once more later. The boot loader has a delay
  of its own before that, which ROSLIN cannot change ([section
  3.2](03-starting.md#32-if-a-disc-is-fitted)).

## 8.7 Wi-Fi and the cable

Wi-Fi did not work when we first tried it on this board. We found two faults on
30 December 2026.

**The radio's driver.** After looking for networks, the program that joins them asks how
noisy each channel is. This driver finds out by listening to every channel in turn, which
took 3.7 seconds, and the program could do nothing else meanwhile. ROSLIN's network
service waits for 2 seconds. It decided that the program had failed, connected to it
again, and removed the network that was being joined. The word
`brcmfmac.feature_disable=0x200000` in `cmdline.txt` and `cmdline5.txt` turns this
measurement off. It is mostly of use to an access point, which has to choose a channel.

**The cable.** A computer with a cable and a radio has two routes to the network, and the
cable's is preferred. When a cable is pulled out, Linux keeps its route unless it is told
otherwise. Everything was then sent to an empty socket, although the Wi-Fi was joined, and
the board had to be restarted. ROSLIN now tells the kernel to pass over the route of a
cable that is not connected. This fault was in ROSLIN on every machine, and not only on
the Raspberry Pi.

**The start.** If you have a keyring, ROSLIN can keep the passphrase in it, and then joins
the network only when you have opened the keyring. Ours was opened 22 seconds after the
kernel started, and the network was ready at 27 seconds. Without a keyring, the
passphrase is in a file on the card, which is not encrypted, and ROSLIN does not have to
wait.
