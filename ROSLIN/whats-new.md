# What is new in ROSLIN, rr32 to rr38

[Home](../README.md) · [Download](../README.md#download) · [Machines](hardware/README.md) · [Applications](applications.md) · [Books](ROSLINLANG/README.md) · [Documents](README.md) · **What is new** · [Licences](../LICENSES/README.md)

*30 December 2026*

These are ROSLIN's own release notes, the newest release first. ROSLIN shows them in
Home as `ReleaseNotes`.

The packages for [the M4 MacBook Air](install/m4-macbook-air/README.md) are those of
rr30, and the early test image for the
[Raspberry Pi 5 and Pi 400](hardware/raspberry-pi-5.md) is rr38. What was made for rr35
came out in rr36.

---

## rr38

- !Ledger helps you to write formulas. Type = and a few letters, and choose the function from a list; drag over cells, or use the arrow keys, to put in a range. Each range has a colour, in the formula and round its cells, and you can drag its outline to change it. The help shows what goes in each part of a function, a mistake is explained where it is, often with a button to mend it, and F1 opens the function in a new chapter of the book, which has all of the 514. You can also write in the cell itself: double-click it.
- !DroneDefender, in Apps' Games, is new. It is 2035, and drones come in over the North Sea towards London. Launch your interceptor on its rockets, find the raiders with the radar and a controller who speaks to you, shoot them down, and land on a parachute to refuel. Some raids have a fighter escort that shoots back, and some of those have missiles: you have chaff, and a hard roll. There are ten watches, from two slow targets in the morning to a long night. In the last two, raiders are launched from boats without crews and from containers on a cargo ship: find it by the bearings of its launches, and stop the launchers until the Navy comes. Help has a book about it.
- !Driftwing and !Leewhistle: the coastguard speaks. Fly, sail or paddle towards the ships' channel, and after the horn you hear on the radio that it is a restricted shipping lane, and to turn away. The voice is made by the computer as you play.
- On a Raspberry Pi 400 the 3D games are drawn at a steady 30 frames a second, with their detail. Thin lines, wires and ropes have smooth edges, and no longer crawl. A few games need several seconds after they start before they run smoothly.
- A game has all the processor's speed soon after the machine is started. Until now a machine that had just been switched on could hold a game below it.
- !Purlin has ten more calculations, 198 in all.
- Help has a new book, ROSLIN on macOS: how ROSLIN runs in a window on a Mac, what our QEMU adds, and how that differs from ROSLIN running on the machine itself.
- ROSLIN in a window on a Mac: what the system in the window may ask of the Mac is limited more strictly.
- !Shoalglass, in Apps' Games, is new: a coral reef in the bay of !Kerbtide and !Driftwing, in 3D. Step off a dive boat, look down at the reef with a snorkel or swim about it with a tank, and take pictures of 35 real kinds of fish, corals and other animals for your album. There are no points and no clock, and nothing can hurt you.
- ROSLIN runs on a Raspberry Pi 5. The 3D games are drawn at a steady 30 frames a second with their detail, films are drawn by the graphics processor, and Wi-Fi and sound work. Help has a book about it, with what does not work yet.
- With a cable and Wi-Fi both joined, you can pull out the cable and the network goes on over Wi-Fi. It stopped until the machine was started again.
- A file's name may have "^" in the middle of it, as on RISC OS: it means the directory that holds what comes before it.

---

## rr37

- !Rimemere, in Apps' Games, is new: the frozen lake below the village of !WinterGames, in 3D. There is long blade racing, a waltz among lanterns, curling against the village, a hat that blows about in the wind, and skis and snowballs round the shore. Each has three rounds, and it keeps your medals. You can also skate where you like, with six things to find.
- !Combfell, in Apps' Games, is new: drive a snow groomer at night on the slopes above the same village, and see who comes down in the morning. There are six jobs, from the nursery slope to the half-pipe, each to be done before the sun is up, or with no clock at all.
- !Sixpaw, in Apps' Games, is new: six huskies and a sledge on the trails of the same valley, in 3D. There are six deliveries, three timed trails, and free travel with seven sights to find and a map. The dogs run, and you call them, brake, lean and give each of them a hand when they rest.
- !WinterGames has two more contests. In the sledge run Finn and Skye ride together, down to the village square. In the ski jump there are four hills, with two jumps on each. The village has roads, a square and a path along the lake.
- !Driftwing and !Leewhistle: below the long bridge you see the sea and the under side of the bridge. The picture was of the road on top.

---

## rr36

This release holds what was made for rr35, which was not released by itself, and the newest work on the games.

- !Leewhistle, in Apps' Games, is new: a small sailing boat, or a kayak, in the warm bay, in 3D. There is a chart with nine places to reach, jetties to tie up at, a pier and a bridge to pass under, and animals to meet. The wind that you see on the water is the wind in your sail. There are no races and no medals.
- !Driftwing: waves come in when you fly low over the water, gusts of wind run over it, and the wind is felt in the flying: slow into it, fast with it. Boats leave wakes, there and in !Leewhistle.
- !Surftide: small waves run over the sea around the big one that you ride.
- The bay is busier in !Driftwing and !Leewhistle: more kinds of boat, with more varied people aboard, and large ships in a channel beyond the islands. The coastguard asks a small boat or a wing to turn about there. The bridge is raised and shut to traffic.
- The 3D games are sharper on the Macs. While the graphics processor draws one picture, the game gets the next one ready, so there is time for more dots. When a game has given up sharpness to keep up, it gets it back later.
- !Driftwing, !Kerbtide, !Surftide and !WinterGames draw what is near you in more detail: the riders, trees, houses, animals and more. A game leaves the details out by itself where the machine is too slow for them, and always keeps those of the rider you play.
- !Sandspoke, in Apps' Games, is new: BMX behind the skatepark of the warm bay, in 3D. There are six events, each in three rounds: dirt jumps, a pump track, a race for four, the plaza, the big ramp and follow the leader. There is a free ride as well, with ten things to try. It keeps your medals.
- !Books has a new book on those four games: a guide for players, and an article on how the games work and draw.
- !Purlin has ten more calculations, 188 in all. Among them: how hard a swing pulls at its branch, how long until a car stops, the strongest beam from a round log, and whether the large pack is really cheaper.
- In !Driftwing, !Kerbtide and !Surftide a sea wall now stands below the road over the bay.
- In !Kerbtide the kiosks, bins, benches, signs, railings and boats are solid. You could skate through them. Free skating starts on the open promenade, and one gate of the slalom's third round has moved away from a kiosk.
- !Kerbtide could stop when you dropped in at the very end of a ramp's wall. It is mended.
- BBC BASIC: a program can print, by "printer:" and the PDriver SWIs, as on RISC OS. The page is a picture, so its words cannot be searched for in the PDF.
- BBC BASIC: SYS now has the SWIs of TaskManager, DragASprite, TaskWindow and Squash, and DDEUtils's throwback. They were "not known".
- Applications started at the same moment no longer take each other's directory from Obey$Dir, which could stop one from finding its files.
- RISC OS's own !SparkFS and !Omni say that ROSLIN cannot add a filing system, and end. They ran on without an end.
- RISC OS applications that look for their files with a small BASIC program, ResFind, start. !Periodic and !PrintPDF are two of them.
- The files in SWILogs, which list what a program asked for and ROSLIN lacks, have the day and the release of each line. Each RISC OS program has a file of its own name.
- !Paint, !Draw, !DylanIDE, !LispIDE, !Forth, !Scheme, !Lem, !Lisp and !Smalltalk keep a copy of work that you have not saved. If one of them stops, or the machine does, it offers you the work when you next start it.
- !Smalltalk asks before Quit, and before the desktop shuts down, if the text in a Workspace or an App editor is not saved. It ended without a word.
- RISC OS applications can sort a list by an order of their own, compare words in the UK's order, and ask which screen modes there are and how much memory.
- The desktop's first column is no longer black: the backdrop reaches the screen's edge.
- The clock and the clipboard keep their places on the icon bar from one start to the next.
- In the Filer's menus the tick moves when you choose with ADJUST, which keeps the menu open.
- !Draw's title shows a drawing's RISC OS name, not its Linux path.
- !Scribe's spelling check goes round the whole document, from the caret to the end and on from the top, and the page shows the last change before the check says that it is complete.
- Files saved by !Scribe, !Ledger, !Present and !Publish name ROSLIN's program as their maker. No person's name goes into a file unless you give one.
- ROSLIN asks for your time zone when it starts, if none has been chosen. Later asks once more, at the next start. There are 43 places to choose from, up from 18, in !Network too.
- MacBook Air (M4): a film in a web page no longer makes the heat guard slow the processor again and again. The limit is still 80 C.
- !Kerbtide, !Surftide, !Sandspoke and !Driftwing: the pictures of Finn and Skye at the title have the detailed faces, and the faces are smoother.

---

## rr34

- !WinterGames, in Apps' Games, is new: snowboarding on one snowy mountain, in 3D. There are six contests, among them the slalom, the big air and the half-pipe, each on four pistes from green to black. It keeps your medals.
- !Hivebane3D, in Apps' Games, is new: Hivebane's caves as a lit scene in three dimensions. The stages, the bosses and the scores are Hivebane's. It keeps its own best scores.
- !Kerbtide, in Apps' Games, is new: skateboarding beside a warm bay, in 3D. There are six events, each in three rounds, and free skating under four skies.
- !Surftide, in Apps' Games, is new: a surfing contest in the same bay. There are four events, with judges and three rivals, and free surfing.
- !Driftwing, in Apps' Games, is new: a gentle flight over the bay, with an electric motor on your back and about twenty minutes to a charge. There are thirty things to find, many of them animals: take their pictures for your scrapbook. Fly into something and the wing crumples, but you are unhurt and start again.
- In !Kerbtide, !Surftide, !WinterGames and !Driftwing you play as Finn or as Skye.
- M turns the music off, and on again, in every game that has any. The other sounds stay. It is one choice for all the games.
- !PDF has a bar of picture buttons: open, save a copy, print, the pages, the size of the page, turn and find. You can type a page's number or a size, fit the page to the window, and print. In a narrow window the bar has fewer buttons, and the menu has them all.
- !PDF finds words in PDFs that Chrome made. It said that they were not in the document.
- !Purlin has ten more calculations, 178 in all. Among them are how long a steel column stands in a fire, how near the edge of a bank you may build, whether a wall of stones in baskets holds, how far a bridge holds back a river, how soon lorries wear out a road, and how many spare parts to keep. Columns are now two categories in the list.
- !Browser: on the M4 Macs a film in AV1 no longer jumps back to older pictures after its quality changes.
- !Browser tells web pages the time zone you chose in !Network, and that there is a mouse.
- !Browser: the menu over a page has App, with the program's own menu, and Debug, with WebKit's Web Inspector.
- !Reel decodes films on the graphics chip where that is quick enough, as !Movies does, so the processor has less to do.
- Where a 4K monitor is run at 1920 x 1080, 3D programs draw only the dots that are shown.
- A paused 3D game no longer keeps the graphics processor busy.
- On Intel Macs the graphics processor is kept quick while a 3D game or view is drawing, so fewer pictures come late.
- 3D games and films no longer show stray white marks now and then.

---

## rr33

- !Reefhawk3D, in Apps' Games, is new: Reefhawk's air war over the coral islands as a 3D scene. The stages and the scores are Reefhawk's. It keeps its own best scores.
- !Purlin has seventy more calculations, 168 in all. Ground and slopes, walls, surveying and roads are categories of their own.
- Two books are new in !Books. Game sound synthesis shows how our games make their sounds, with their own code and pictures of what it makes. ROSLIN on the M4 MacBook Air says what works there, and how to install, update and remove ROSLIN.
- The close icon of a game ends the game again. The window went, but its program kept running, and a click on the icon bar started another.
- !Canvas: a picture whose name has a space in it is saved under that name. It could go to a file with another name, and count as saved. An export no longer counts as a save.
- !Folio: Delete takes the thing you selected, never another that lies over it. Underline and Strike out can have a colour, and a picture you turn keeps its shape.
- !Present: Copy gives other programs the words and a picture, and Paste takes both. Drag over a table to select its cells, then merge, copy, cut or clear them. Saved text keeps its own styles.
- A film in !Reel keeps its picture when you change the screen's mode. It went white, and stayed white, if the new mode was too small for its window.
- In !Daredown, !Puttlewick3D and !Lamplighter3D the S key offers only the sizes that fit the screen, and the keys work after it.
- !Network asks for your country where a radio's rules depend on it.
- The API pages in !Books say rightly in which release each call came. From rr25 to rr32 they named an earlier one.

---

## rr32

- !Puttlewick3D, in Apps' Games, is new: Puttlewick's two courses as you would see them if you stood there. The holes and the way a ball rolls are the same. Draw back and let go to play; drag with ADJUST to look round, and V changes the view. It keeps its own best rounds.
- !Lamplighter3D, in Apps' Games, is new: Lamplighter's three pinball tables as you would see them if you stood there, with steel ramps, a polished ball, and lamps that light what is round them. The tables play and score the same. V changes the view: from the front, behind the ball, or from above. It keeps its own best scores.
- !Purlin has ten more calculations, 98 in all. Among them are a hole cut through a beam, two bars laced into a column, a suspension bridge with a stiff deck, the width of cracks in concrete, a bank of clay that may slip, water under a gate held partly open, a pond for a storm, and whether to rent or buy.
- ROSLIN on a Mac, in ROSLIN.app or our QEMU, uses the Mac's graphics processor. 3D moves at 60 pictures a second where it moved at 4 to 40, and uses far less of the Mac's processor.
- There too, films in H.264 and HEVC are decoded by the Mac's video hardware.
- There too, the desktop is as large as the window: drag the window's edge, or choose full screen. A size you choose in !Display stays.
- Dylan checks every declared type. A slot declared false-or(`<integer>`), or with any other type that is not a class, and a typed define variable or define constant, took a wrong value without a word. Now it is a `<type-error>`, also for a slot's default.
- If your Home cannot be opened when the machine starts, ROSLIN now checks and repairs it, and tries again. If that fails, or its disc is not there, a box says so before the desktop starts, and you choose: restart, power off, or carry on with an empty Home in memory. Before, the empty one was used without a word, and work saved in it was lost.
- If one of ROSLIN's own editors or language IDEs is stopped by a fault or a power cut, it offers you the work you had not saved when you next start it. This is so in !Trammel, !FlickBook, !Snazzy, !Diorama, !Draft, !NZap, !Glazier, !BASIC's editor, !CppIDE, !BeefIDE, !ModulaIDE, !LogoIDE, !WimpBASIC, !BCPL, !Dylan, !FasterBASIC, !Modula2, !Oberon and !Pascal. Your own file is not changed until you save.
- The ROSAPPS applications (!Scribe, !Ledger, !Canvas, !Publish, !Code and the rest) do the same: work you had not saved is offered back, at once or when you next start them.
- !Code no longer makes a second file when you save again after Save As.
- !Glazier no longer stops answering when you drag something in a grid onto something else, for the two to change places. It happened now and then, and what was not saved was lost.
- On a Raspberry Pi 5 the processor now speeds up when there is work to do. ROSLIN held it at its slowest.
