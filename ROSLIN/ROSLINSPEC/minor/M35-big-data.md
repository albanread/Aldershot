# M35 An application's data, fetched when it is first wanted

Some applications need data that ROSLIN cannot carry: it is somebody else's, or it is too big for the images. !Antiquity is the first: it plays 0 A.D., and 0 A.D.'s art, sounds and maps are 3.6 GB. This chapter specifies `roslin-getdata`, the program that fetches such data for any application, and how !Antiquity uses it.

## 1. Purpose

A newcomer opens the application, is told what is missing and what it costs in time and room, clicks Download, and ends in the application. Nothing is fetched before that click.

The sources are:

| Path | Content |
|---|---|
| `apps/getdata/src/main.rs` | `roslin-getdata`: the command line, and what it prints |
| `apps/getdata/src/recipe.rs` | The recipe: what to fetch and what it must be |
| `apps/getdata/src/fetch.rs` | The transfer, by `roslin-fetch`, and carrying on after a break |
| `apps/getdata/src/unpack.rs` | The check of the archive, the unpacking and the check of each file |
| `apps/getdata/src/place.rs` | The work folder, the room on the disc, and putting the finished folder in place |
| `../Antiquity/crates/antiq-engine/src/broker/data.rs` | !Antiquity: is the data there and whole? |
| `../Antiquity/crates/antiq-engine/src/broker/frontend/data_window.rs` | !Antiquity: the window |
| `!Antiquity/GetData,fff`, `!Antiquity/Licences,fff` | 0 A.D.'s recipe, and the credits that go beside its data |

- The **recipe** is a text file that comes with the application. It names one archive and the files wanted from it.
- The **destination** is the folder the data ends in, such as `Home.0AD`.
- The **work folder** is where everything is until it is finished.

## 2. Context

```mermaid
flowchart LR
    E["the application's engine"] -->|"starts; its input closed means stop"| G[roslin-getdata]
    G -->|"lines: how far, done, error"| E
    G -->|"a cell with the network"| F[roslin-fetch]
    F -->|"HTTPS"| S["the maker's own server"]
    F -->|"the archive's bytes"| G
    G --> W["the work folder, in Home"]
    W -->|"one rename"| D["the destination, in Home"]
```

`roslin-getdata` is MIT OR Apache-2.0 and holds nothing of any application. An engine under another licence, as !Antiquity's is under the GPL, starts it as a separate program. It does no networking itself: [`roslin-fetch`](../key/K17-netd.md#54-roslin-fetch) does, in a cell that sees no Home. It runs as the desktop's user, like the application that starts it, and so writes in Home and nowhere else. It works in the same way in a Home that is encrypted, which is open while the desktop runs.

## 3. Behaviour

### 3.1 The recipe

One word and its value to a line. `#` begins a comment.

| Word | Value |
|---|---|
| `url` | The archive, a `.tar.xz`, at an `https:` address |
| `size`, `sha256` | Its length in bytes and its SHA-256, in our source and not taken from the server |
| `file PATH SIZE SHA256` | A file wanted, by its path in the destination |
| `strip PREFIX` | What comes before those paths in the archive |
| `add NAME` | A file beside the recipe that is copied into the destination, such as the licences |

### 3.2 The command

`roslin-getdata state RECIPE DEST` prints one line, `whole`, `part HAVE TOTAL` or `none`: whether every file is in the destination at its right length, and if not, how much of the archive has been kept from before.

`roslin-getdata get RECIPE DEST [ARCHIVE]` fetches the data. With `ARCHIVE`, a copy of the archive that the user has, nothing is fetched. `roslin-getdata forget RECIPE DEST` deletes what was kept.

`get` prints a line four times a second at most:

| Line | Meaning |
|---|---|
| `checking AT TOTAL` | What is already here is being read |
| `downloading AT TOTAL SPEED LEFT` | Bytes, bytes a second, and seconds left, -1 if not known |
| `waiting SECONDS` | The connection broke. It is tried again in so many seconds |
| `unpacking AT TOTAL` | The files are being written and checked |
| `kept PATH` | Files of the user's that were in the old destination are now in PATH |
| `done` | The destination is whole. Exit status 0 |
| `stopped` | It was told to stop. What was fetched is kept. Exit status 3 |
| `error KIND TEXT` | It failed. The text says what to do. Exit status 1 |

The kinds are `network`, `server`, `check`, `space`, `busy`, `write` and `recipe`.

It stops when its standard input closes. So Cancel, the application's end and a crash of the application are one case.

### 3.3 What it does

1. It takes a lock in the work folder, so that two copies never write one archive.
2. If the destination has every file at its right length, it reads them all. If they are right it is done.
3. It compares the room on the disc with what is still to come: the rest of the archive, the unpacked files, and 64 MB over.
4. It reads the part of the archive kept from before, for its SHA-256, and asks the server for the rest from there. A server that sends it all again is taken from the start. A server whose file has another length is refused before anything is written.
5. If the connection breaks, or nothing comes for 30 seconds, it tries again after 2, 5, 10, 20 and 30 seconds. Any progress starts that count again. If the first attempt gets nothing at all, it says so at once. Each attempt begins at the recipe's address, because one that a redirection gave may be good for a short time only.
6. It compares the archive's SHA-256. If it is wrong the archive is deleted, and nothing is unpacked.
7. It unpacks only the files that the recipe names, to the names in the recipe, and compares the length and SHA-256 of each. A name in the archive is only ever compared. It is never used to make a file, so no name can lead out of the folder, and links and devices are passed over.
8. It puts the finished folder in place with one rename. If there is a folder there already, damaged or older, the two change places in one step. The files the recipe names are then deleted from the old one. Anything else in it was the user's, and is kept beside the destination as `NAME-old`.
9. It deletes the archive and the work folder.

The work folder is `.box/GetData/NAME` beside the destination, which the Filer does not show, and which is on the same disc so that the rename is possible. A file `whose` in it has the SHA-256 of the archive that the part belongs to. A part that was begun for another recipe does not count, and is deleted. If the destination is a symbolic link, the folder it leads to is the destination.

### 3.4 !Antiquity

!Antiquity looks for the data where it always has: `$ANTIQ_DATA` (Home's `0AD`), the folder last dragged to it, and a `0AD` above the application. It takes the first that is whole. A copy is whole if each of the two mods has its files loose or in zips whose directories can be read, and `public`'s `mod.json` does not name another version than 0.28 (a point release such as 0.28.1 is taken). The `0AD` a user already has is used as it is: nothing is written to it.

If there is none, the window "Antiquity: the game's data" opens in place of the new game's:

- what is wrong: none was found, or the copy at a named place is not whole, or is of another version;
- that the data is 0 A.D.'s, by Wildfire Games, under CC-BY-SA 3.0, and its scripts under the GPL;
- the server's name, 1.4 GB to download, 5.0 GB of room needed while it is fetched and 3.6 GB after;
- how much is kept from before, if any;
- Download, or Carry on; Cancel; and Delete the part, if there is one;
- that a copy the user has, a folder or the archive itself, can be dragged to the window.

`!Antiquity` starts `/roslin/bin/roslin-getdata` with the recipe beside it, `GetData`. `$ROSLIN_GETDATA` and `$ANTIQ_RECIPE` name others, for tests. On a system without the program, as on BOX, the window has no Download, and only asks for a copy.

While it runs, the window shows a bar, how far, how fast and how long. Cancel stops it and keeps what came. An error is shown in the same window, with Try again. When it is done the window closes, and the new game's opens, or the saved game or replay that was double-clicked is opened.

## 4. Requirements

| ID | Requirement | From |
|---|---|---|
| M35-R01 | Nothing shall be fetched until the user clicks Download. | |
| M35-R02 | The archive and each file of it shall be compared with a SHA-256 from the recipe before the application sees them. | HLD-R23 |
| M35-R03 | The transfer shall be made by `roslin-fetch` in a cell. | HLD-R23 |
| M35-R04 | An address shall be `https:`, a redirection's too. `http:` is taken only from 127.0.0.1. | HLD-R23 |
| M35-R05 | No name in an archive shall be used as the name of a file. | HLD-R23 |
| M35-R06 | The destination shall at every moment be what it was, or whole. | |
| M35-R07 | No file of the user's shall be deleted: only the files that the recipe names. | |
| M35-R08 | What was fetched shall be kept when it stops for any reason but a wrong SHA-256, and carried on from. | |
| M35-R09 | Every error shall say what the user can do. | |
| M35-R10 | If `$ROSLIN_GETDATA_ONLY` is set, no address that does not begin with it shall be asked for. The tests set it to their own server's. | |

## 5. Tests

| Suite | What |
|---|---|
| `getdata` | `roslin-getdata` against the test's own server, with a small made-up archive: a whole download, a break, a stop and carrying on, a server that starts again, a file of another length, a wrong SHA-256, a refusal, no server, too little room, names that lead out, a damaged folder with the user's files in it, two at once |
| `rosapps-antiqdata` | !Antiquity's window with a made-up recipe and archive: no data, Cancel, an error and Try again, a break and Carry on, a whole download, a copy dragged, data already there |

No suite asks for the real address (M35-R10).

## 6. Limits

- One archive to a recipe, in tar and xz.
- The archive is deleted once it is unpacked, so data that is damaged later is fetched again.

## 7. Related documents

- [ROSAPPS](../key/K14-rosapps.md), [netd and networking](../key/K17-netd.md), [shared libraries](M16-shared-libraries.md#317-the-network-helpers)
