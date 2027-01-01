# ROSLIN

**Home** · [Download](#download) · [Machines](ROSLIN/hardware/README.md) · [Applications](ROSLIN/applications/README.md) · [Books](ROSLIN/ROSLINLANG/README.md) · [Documents](ROSLIN/README.md) · [What is new](ROSLIN/whats-new.md) · [Licences](LICENSES/README.md)

**A desktop inspired by RISC OS, for the computers of today.** ROSLIN is Linux, with a window manager that has evolved from RISC OS 5.30's Wimp: it now composes the whole screen from the programs' windows. If you know RISC OS, the system that Acorn made for its ARM computers, you will find your way at once: there is an icon bar, a three-button mouse, and files that you save by dragging them to a folder. Each program runs on its own, so that when one fails, the others carry on.

[![ROSLIN's desktop on a Mac mini: a budget in !Ledger, a drawing in !Trace, and !Driftwing, a game of flying over a bay](ROSLIN/pictures/desktop.jpg)](ROSLIN/applications/README.md)

> [!WARNING]
> **ROSLIN is a pre-release, and you use it at your own risk. Back up your own files first:** installing it can erase a disc. [Read the full notice](LICENSES/README.md#no-warranty-back-up-your-data-first).

**ROSLIN is not RISC OS**, or a version of it. [How ROSLIN works](ROSLIN/about.md) explains the difference.

## What it runs on

We use ROSLIN on our own machine of each kind. Each name links to what works on that machine, part by part. **Download** marks a machine that has a release today.

| Machine | Where ROSLIN runs | How well it works |
| --- | --- | --- |
| [MacBook Air, 15-inch (M4, 2025)](ROSLIN/hardware/macbook-air-m4.md)<br>**[Download](#download)** | on its own disc, beside macOS | **Well:** the screen and graphics, Wi-Fi, sound, trackpad and battery. It does not sleep, so shut it down after use |
| [MacBook Pro, 16-inch (2019)](ROSLIN/hardware/macbook-pro-2019.md)<br>**[Download](#download)** | on its own disc, or from a USB SSD | **Well:** both graphics processors, the screen, Wi-Fi, speakers and trackpad |
| [Mac mini (2018)](ROSLIN/hardware/mac-mini-2018.md)<br>**[Download](#download)** | on its own disc, or from a USB SSD | **Well:** a 4K screen, Ethernet and USB. Its speaker does not work |
| [Mac Pro (2013)](ROSLIN/hardware/README.md#2-what-works)<br>**[Download](#download)** | on its own disc, or from a USB SSD | **Well:** a 4K screen at 30 Hz, sound on HDMI, Ethernet and Wi-Fi. It uses one of the two graphics cards |
| [Raspberry Pi 5](ROSLIN/hardware/raspberry-pi-5.md) (8 GB)<br>**[Download](#download)** | from an SD card | **Early:** the desktop, 3D games, films, Wi-Fi and sound all work |
| [Raspberry Pi 400](ROSLIN/hardware/raspberry-pi-400.md) (4 GB)<br>**[Download](#download)** | from an SD card | **Early:** the desktop, films and sound work. 3D is slower and plainer |

## Download

| Machine | Download | Install |
| --- | --- | --- |
| Any Mac with Apple silicon (M1 or later), in a window on macOS | [ROSLIN-rr38-test2-apple-silicon.dmg](https://github.com/albanread/Aldershot/releases/download/ROSLIN-macos-rr38-test2/ROSLIN-rr38-test2-apple-silicon.dmg), a pre-release, 30 December 2026, 1.5 GB | [The release page](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-macos-rr38-test2). Open the file and drag ROSLIN onto Applications |
| Any Intel Mac with macOS 14 or later, in a window on macOS | [ROSLIN-rr38-test2-intel.dmg](https://github.com/albanread/Aldershot/releases/download/ROSLIN-macos-rr38-test2/ROSLIN-rr38-test2-intel.dmg), a pre-release, 30 December 2026, 1.6 GB | The same |
| MacBook Air with the M4 | [ROSLIN rr38-test2](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-m4-macbook-air-rr38-test2), a pre-release, 30 December 2026, 3.1 GB, with its [checksums](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/SHA256SUMS) | [The guide](ROSLIN/install/m4-macbook-air/README.md). Allow about two hours. If you have rr30, [update it](ROSLIN/install/m4-macbook-air/install-roslin.md#5-updating-and-removing) |
| MacBook Pro 16-inch (2019), Mac mini (2018) and Mac Pro (2013) | [ROSLIN rr38-test2](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-intel-macs-rr38-test2), an early test image, 30 December 2026, 1.6 GB, with its [checksums](https://github.com/albanread/Aldershot/releases/download/ROSLIN-intel-macs-rr38-test2/SHA256SUMS) | [The guide](ROSLIN/install/intel-macs/README.md). It runs from a USB SSD, which writing the image erases. Installing it erases the whole of the Mac's own disc |
| Raspberry Pi 5 and Raspberry Pi 400 | [ROSLIN rr38-test2](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-raspberry-pi-rr38-test2), an early test image, 30 December 2026, 1.4 GB, with its [checksums](https://github.com/albanread/Aldershot/releases/download/ROSLIN-raspberry-pi-rr38-test2/SHA256SUMS) | [For the Pi 5](ROSLIN/hardware/raspberry-pi-5.md#5-putting-roslin-on-an-sd-card), and [for the Pi 400](ROSLIN/hardware/raspberry-pi-400.md#4-putting-roslin-on-an-sd-card). Writing the image erases the whole SD card |

**In a window on macOS** is the easiest way to try ROSLIN. The app needs macOS 14 Sonoma or later, 8 GB of memory and about 6 GB of room, and leaves the Mac's disc as it is. The app is signed, and Apple has checked it.

**On the MacBook Air's own disc**, read the guide first. It says what you need, how to make a backup and how to install Gravity Linux, which starts the Mac. macOS stays on the Mac.

## What it contains

About 150 applications, 21 programming languages, and books about them all. The downloads today are rr38. The pages and the books here also describe what rr40 and rr41 bring. [What is new](ROSLIN/whats-new.md) lists the changes in each release.

<table>
<tr>
<td width="50%"><a href="ROSLIN/applications/scribe.md"><img src="ROSLIN/ROSLINLANG/rosapps/pictures/scribe-01.jpg" alt="!Scribe with a Word document open"></a><br><b>Office:</b> !Scribe opens and saves Word documents</td>
<td width="50%"><a href="ROSLIN/applications/trace.md"><img src="ROSLIN/pictures/trace.jpg" alt="!Trace with an SVG drawing of a building at sunset"></a><br><b>Pictures:</b> !Trace draws, and opens and saves SVG</td>
</tr>
<tr>
<td width="50%"><a href="ROSLIN/applications/stronged.md"><img src="ROSLIN/pictures/stronged.jpg" alt="!StrongED with a BBC BASIC program"></a><br><b>RISC OS:</b> !StrongED, with a BBC BASIC program</td>
<td width="50%"><a href="ROSLIN/games/README.md"><img src="ROSLIN/ROSLINLANG/outdoor-games/pictures/kerbtide-kickflip.jpg" alt="!Kerbtide: a skateboarder in mid-air on the promenade"></a><br><b>Games:</b> !Kerbtide, skateboarding beside a warm bay</td>
</tr>
</table>

[The applications](ROSLIN/applications/README.md) has a page for each one, with a picture, how to start, and advice.

| Group | What there is |
| --- | --- |
| [Office](ROSLIN/applications/README.md#office) | A word processor, a spreadsheet, slides, page layout, diagrams, a calendar, PDF files, electronic books and databases. They open and save the files that other people use, such as Word and Excel |
| [Pictures, sound and film](ROSLIN/applications/README.md#pictures) | Drawing, painting, photographs, textures, animation, music, and a film editor and player |
| [Internet](ROSLIN/applications/README.md#internet) | Two web browsers, mail, maps and weather |
| [Games](ROSLIN/games/README.md) | Thirty-seven, six of them new in rr40 and rr41, each with a picture and advice for players. More than half are in three dimensions, and there are flying games, pinball, crazy golf, a city to run, cards, chess and Go |
| [Languages](ROSLIN/languages/README.md) | BBC BASIC, C and C++, Python, Lua, Pascal, Modula-2, Oberon, Forth, Lisp, Logo, Smalltalk, Erlang and more, most with an editor and all with [a manual](ROSLIN/ROSLINLANG/README.md#2-the-languages) |
| [RISC OS software](ROSLIN/applications/README.md#programs-that-risc-os-users-know) | !Draw, !Paint, !Edit, !StrongED, !PipeDream, !Fireworkz and !NetSurf are here |
| [The system](ROSLIN/about.md) | A firewall that is on from the start, a hardware key for your files and the lock screen, network printing, file sharing and game controllers |

## Read more

| If you want to | Read |
| --- | --- |
| start an application, and use it well | [the applications](ROSLIN/applications/README.md), a page for each |
| know everything that an application does | [the guides to the applications](ROSLIN/ROSLINLANG/rosapps/README.md) |
| choose a game, and play it well | [the games](ROSLIN/games/README.md) |
| learn a language | [ROSLIN's books](ROSLIN/ROSLINLANG/README.md) |
| write a program | [Programming for ROSLIN](ROSLIN/ROSLINLANG/programming/README.md), then [the Programmer's Reference Manual](ROSLIN/manuals/prm/README.md) |
| know how it is built | [How ROSLIN works](ROSLIN/about.md), then [the design](ROSLIN/ROSLINSPEC/README.md) and [its security](ROSLIN/ROSLINSPEC/02-security.md) |
| see every document | [ROSLIN's documents](ROSLIN/README.md) |
| find BOX, the system before ROSLIN | [BOX](BOX/README.md), which is deprecated |

## Report a fault

[Open an issue](https://github.com/albanread/Aldershot/issues/new). Say which machine you have, which release, what you did, and what happened. A picture of the screen helps. Issues are public, so leave out passwords, keys and network names.

This is a personal project. There is no product, no service and no service level agreement.

## Licences and source code

ROSLIN's own code is under the MIT licence or the Apache License 2.0. Code translated from RISC OS keeps RISC OS Open Ltd's Apache License 2.0. Every other part keeps its author's licence. [LICENSES](LICENSES/README.md) lists them, and !Books in ROSLIN has the whole list for that release.

### Source code

- **ROSLIN:** [roslin-source](https://github.com/albanread/roslin-source) has the source that we wrote, and other people's where we have changed it. You can read it, and fork it.
- **Everything that we use unchanged:** [links to its makers](https://github.com/albanread/roslin-source/blob/main/UPSTREAM.md).
- **Linux:** [6.18.54](https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.18.54.tar.xz) for the Intel Macs and QEMU, [Raspberry Pi's 981620d5](https://github.com/raspberrypi/linux/tree/981620d53e4870a68c1ed61a5fbde4ac2eb3e461) for the Raspberry Pi, and [Gravity Linux](https://gravitylinux.org) for the M4 MacBook Air.
- **QEMU**, which runs ROSLIN in a window on a Mac: [qemu-intel-mac](https://github.com/albanread/qemu-intel-mac).
- **Parts from Debian:** [Debian's sources for ROSLIN rr38](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-debian-sources-rr38), one copy for every ROSLIN image.
- **BOX**, the system before ROSLIN: [gpl](gpl/README.md).
