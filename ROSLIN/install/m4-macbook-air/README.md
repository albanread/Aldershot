# ROSLIN on the M4 MacBook Air

[Home](../../../README.md) · [Download](../../../README.md#download) · [Machines](../../hardware/README.md) · [Applications](../../applications.md) · [Books](../../ROSLINLANG/README.md) · [Documents](../../README.md) · [What is new](../../whats-new.md) · [Licences](../../../LICENSES/README.md)

ROSLIN runs on the M4 MacBook Air as an ordinary 64-bit system, from the
Mac's own disc. It is not in a virtual machine. macOS stays on the Mac, and
you choose what to start when the Mac is switched on.

![ROSLIN's desktop on an M4 MacBook Air, with the Apps directory and the launcher](images/apps.jpg)

## No warranty: back up your data first

**Back up your own files before you install or use ROSLIN.** Installing it on an
Intel Mac, or writing it to a card or a stick, erases everything on that disc. On
the M4 MacBook Air it goes beside macOS and erases neither macOS nor your files
there, but it changes the disc's partitions, and a mistake in that could lose
everything on the disc.

ROSLIN comes with no warranty, and we are not liable for any damage or loss that
comes from it. In the words of the MIT licence:

> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
> FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
> COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN
> AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
> WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

The Apache License 2.0 says the same in its sections 7 and 8. Each part of ROSLIN
keeps its own licence: [section 6](#6-licences-and-source) says where they are.

## Introduction

ROSLIN is installed on top of Gravity Linux, which provides the parts that
start Linux on an Apple silicon Mac. The work is therefore done in two halves.
First you install Gravity Linux, with its small Sway desktop. Then you install
ROSLIN beside it.

We do nearly all of this from a second computer, over ssh. In these pages we
call it the *installation computer*. It can be another Mac, a Linux machine or
a PC with an ssh client. It is much easier to copy a command from this page
into a window there than to type it on the Air, and you can keep this page open
while the Air restarts.

This page covers:

- what you need (section 1);
- the order of the work (section 2);
- the packages (section 3);
- what works on the Air, and which parts of it ROSLIN does not use (section 4);
- pictures of ROSLIN on the Air (section 5);
- licences and source (section 6).

The instructions are on two pages of their own:

1. [Installing Linux over ssh](install-linux.md)
2. [Installing ROSLIN](install-roslin.md)

---

## 1. What you need

- A MacBook Air with the M4 processor. Ours is the 15-inch model, which Apple
  calls `Mac16,13`. The kernel also has the hardware description of the 13-inch
  model, `Mac16,12`.
- macOS 26.5 or later on it, and system firmware 26.6.2 or later.
- About 120 GB of its disc to give to Linux and ROSLIN. Less will do, as
  [section 2 of the Linux page](install-linux.md#2-deciding-how-much-disc-to-give)
  explains.
- The name and password of an administrator of the Mac.
- An installation computer on the same network.
- The Mac's power supply, connected throughout.
- About two hours, most of which is downloading.

**Make a backup of the Mac first**, with Time Machine or by another method, and
check that you can read it. The installation changes the partitions of the
Mac's disc. Gravity Linux for the M4 is an alpha release, and its authors warn
that a serious mistake could need a full restore from another Mac, which erases
everything on the disc.

---

## 2. The order of the work

| Step | Where you do it | Page |
| --- | --- | --- |
| Turn on Remote Login in macOS, and log in from the installation computer | the Air, then the installation computer | [Linux, 1](install-linux.md#1-logging-in-to-macos-over-ssh) |
| Decide how much disc to give | the installation computer | [Linux, 2](install-linux.md#2-deciding-how-much-disc-to-give) |
| Fetch Gravity's installer | the installation computer | [Linux, 3](install-linux.md#3-fetching-the-installer) |
| Run it, and choose **Sway** | the Air | [Linux, 4](install-linux.md#4-running-the-installer) |
| Finish in Recovery | the Air | [Linux, 5](install-linux.md#5-finishing-in-recovery) |
| Turn on ssh in Linux | the Air, five short commands | [Linux, 6](install-linux.md#6-turning-on-ssh-in-linux) |
| Log in to Linux | the installation computer | [Linux, 7](install-linux.md#7-logging-in-from-the-installation-computer) |
| Fetch and check the packages | the installation computer | [ROSLIN, 1](install-roslin.md#1-fetching-the-packages) |
| Back up the Mac's firmware | the installation computer | [ROSLIN, 2](install-roslin.md#2-backing-up-the-macs-firmware) |
| Install ROSLIN | the installation computer | [ROSLIN, 3](install-roslin.md#3-installing) |
| Start it | either | [ROSLIN, 4](install-roslin.md#4-starting-roslin) |

---

## 3. The packages

The packages are the files of the release
[ROSLIN for the M4 MacBook Air, rr38-test2](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-m4-macbook-air-rr38-test2).

| File | What it is |
| --- | --- |
| [roslin-m4-install](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/roslin-m4-install) | the installer, a shell script which you can read first |
| [system.img.gz](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/system.img.gz) | ROSLIN's system |
| [home.img.gz](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/home.img.gz) | a new Home, with the samples and documents |
| [system-overlay.tar](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/system-overlay.tar) | the graphics libraries for the M4, with the programs that use them |
| [Image](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/Image) | the Linux kernel for the M4 |
| [config](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/config) | the kernel's configuration |
| [roslin.initrd](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/roslin.initrd) | the files the kernel starts with |
| [release.txt](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/release.txt) | what the packages were made from |
| [SHA256SUMS](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/SHA256SUMS) | the checksum of each file |

They need about 4 GB of space on the Air while you install. You need all of
them, in one directory. [Installing ROSLIN](install-roslin.md) gives the
commands that fetch and check them.

The packages contain no firmware from Apple. The installer takes that from your
own Mac.

They also leave out some things that you will see in our pictures or read about
elsewhere, because we may use them ourselves but may not pass them on. These
are Impression Style, Ovation Pro, !Maestro, !Tower, RISC OS's own StrongHelp
manuals, and some sample drawings and pictures by other people. You can install
Ovation Pro for your own use, as [Installing Ovation Pro](ovation-pro.md) explains.

---

<a id="4-what-works-and-what-does-not-yet"></a>

## 4. What works

### 4.1 What we use

We use all of these in ROSLIN on a 15-inch M4 MacBook Air.

| Part | Notes |
| --- | --- |
| Screen | the 2880 by 1800 pixels below the camera, shown as a desktop of 1440 by 900 at double size |
| Graphics processor | draws the desktop, the 3D programs, the games and films, through Gravity's driver |
| Video decoder | plays films in !Browser: H.264, HEVC, VP9 and AV1 |
| Keyboard | the top row is F1 to F12, and gives brightness and volume with **fn** |
| Keyboard light | comes on when you press a key. !Lights sets how bright it is |
| Trackpad | pressing with one, two or three fingers gives SELECT, MENU and ADJUST |
| Screen brightness | set with the keys, or in !Lights |
| Lid | the screen goes dark when the lid is closed |
| Wi-Fi | set up in !Network |
| Speakers | played through a program that keeps them within safe limits |
| Battery and charger | shown on the icon bar |
| Internal disc | shared with macOS and Gravity Linux |
| USB-C ports | we have used a USB Ethernet adaptor and a security key |
| Temperature | ROSLIN slows the processor if the Mac becomes too hot, because the Air has no fan |

### 4.2 What ROSLIN does not use

- **Sleep.** Closing the lid darkens the screen but the Mac stays on, so shut
  it down when you have finished.
- **Touch ID.** Gravity Linux does not support the fingerprint reader. The
  button still works as the power button.
- **The camera and the microphones.** ROSLIN has no support for either.
- **Bluetooth keyboards, mice and headphones.**

A new release is installed from Gravity Linux, with one command. Your Home is
kept.

---

## 5. Pictures

These were all taken on a 15-inch M4 MacBook Air. Click a picture to see it at
full size, with a short description.

### 5.1 The desktop and ROSLIN's applications

| | | |
| --- | --- | --- |
| [![Applications and the launcher](images/apps-small.jpg)](gallery/apps.md)<br>**[Applications and the launcher](gallery/apps.md)**<br>The Apps directory holds the applications in folders by their kind. | [![The System window and the battery](images/system-small.jpg)](gallery/system.md)<br>**[The System window and the battery](gallery/system.md)**<br>The Task Manager's System window lists the running tasks and the memory that each one uses. | [![!Scribe](images/scribe-small.jpg)](gallery/scribe.md)<br>**[!Scribe](gallery/scribe.md)**<br>The word processor, with ROSLIN's own Getting Started guide open. |
| [![!Ledger](images/ledger-small.jpg)](gallery/ledger.md)<br>**[!Ledger](gallery/ledger.md)**<br>The spreadsheet, with a formula being typed in a workbook of household accounts. | [![!Publish](images/publish-small.jpg)](gallery/publish.md)<br>**[!Publish](gallery/publish.md)**<br>The page layout program, with a newsletter in three columns. | [![!Trace](images/trace-small.jpg)](gallery/trace.md)<br>**[!Trace](gallery/trace.md)**<br>The drawing program, with a poster made of gradient fills. |
| [![!Books](images/books-small.jpg)](gallery/books.md)<br>**[!Books](gallery/books.md)**<br>The reader for ROSLIN's manuals. | [![!Purlin](images/purlin-small.jpg)](gallery/purlin.md)<br>**[!Purlin](gallery/purlin.md)**<br>The engineering calculator, working out the moments in a beam over three supports. | [![!Metropole](images/metropole-small.jpg)](gallery/metropole.md)<br>**[!Metropole](gallery/metropole.md)**<br>The city simulation, with a city of 108,640 people. |
| [![!ModelView](images/modelview-small.jpg)](gallery/modelview.md)<br>**[!ModelView](gallery/modelview.md)**<br>A viewer for 3D models, with a lighthouse. | [![Still life](images/stilllife-small.jpg)](gallery/stilllife.md)<br>**[Still life](gallery/stilllife.md)**<br>A sample program in C. | [![Teapot](images/teapot-small.jpg)](gallery/teapot.md)<br>**[Teapot](gallery/teapot.md)**<br>A sample 3D program, drawn by the M4's graphics processor in a window of the desktop. |
| [![Orrery](images/orrery-small.jpg)](gallery/orrery.md)<br>**[Orrery](gallery/orrery.md)**<br>A sample program that shows a brass model of the planets. | [![Reefhawk](images/reefhawk-small.jpg)](gallery/reefhawk.md)<br>**[Reefhawk](gallery/reefhawk.md)**<br>A flying game over coral islands, played with the keyboard or a game controller. | [![!Reel](images/reel-small.jpg)](gallery/reel.md)<br>**[!Reel](gallery/reel.md)**<br>The film player, with one of our own sample films. |
| [![BBC BASIC](images/mandel-small.jpg)](gallery/mandel.md)<br>**[BBC BASIC](gallery/mandel.md)**<br>The Mandelbrot set, calculated and drawn by a BBC BASIC program in a window. | [![!Shoalglass](images/shoalglass-small.jpg)](gallery/shoalglass.md)<br>**[!Shoalglass](gallery/shoalglass.md)**<br>A game of diving on a coral reef with a camera. | [![Drone Defender](images/dronedefender-small.jpg)](gallery/dronedefender.md)<br>**[Drone Defender](gallery/dronedefender.md)**<br>A flying game about defending London against drones. |

### 5.2 RISC OS classics

| | | |
| --- | --- | --- |
| [![Classics together](images/classics-small.jpg)](gallery/classics.md)<br>**[Classics together](gallery/classics.md)**<br>StrongHelp, Draw, Paint and StrongED on one desktop. | [![Draw](images/draw-small.jpg)](gallery/draw.md)<br>**[Draw](gallery/draw.md)**<br>RISC OS's own drawing program, with a file of shapes. | [![Paint](images/paint-small.jpg)](gallery/paint.md)<br>**[Paint](gallery/paint.md)**<br>RISC OS's own sprite editor, showing the sprites in a file. |
| [![StrongED](images/stronged-small.jpg)](gallery/stronged.md)<br>**[StrongED](gallery/stronged.md)**<br>The programmer's editor, with a BBC BASIC program coloured by its BASIC mode. | [![PipeDream](images/pipedream-small.jpg)](gallery/pipedream.md)<br>**[PipeDream](gallery/pipedream.md)**<br>Colton Software's combined word processor and spreadsheet, with a list of its own features. | [![Ovation Pro](images/ovation-small.jpg)](gallery/ovation.md)<br>**[Ovation Pro](gallery/ovation.md)**<br>David Pilling's desktop publisher, with a newsletter in two columns. |
| [![Fireworkz](images/fireworkz-small.jpg)](gallery/fireworkz.md)<br>**[Fireworkz](gallery/fireworkz.md)**<br>Colton Software's word processor and spreadsheet in one, with a report that has a table of figures in its text. | [![NetSurf](images/netsurf-small.jpg)](gallery/netsurf.md)<br>**[NetSurf](gallery/netsurf.md)**<br>The small web browser that many RISC OS users know, showing its welcome page. | [![Impression Style](images/impression-small.jpg)](gallery/impression.md)<br>**[Impression Style](gallery/impression.md)**<br>Impression Style with *First Steps in Programming RISC OS Computers* by Martyn Fox. Our own copy: Impression is not distributed with ROSLIN. |

Impression Style and Ovation Pro are shown running from our own copies. They are
not part of ROSLIN and are not distributed with it. [Installing Ovation
Pro](ovation-pro.md) explains how to download it from its author, for your own
use.

---

## 6. Licences and source

!Books has the licence of every component, in the book *Licences*. ROSLIN's own
code is under the MIT licence or the Apache License 2.0. Code translated from
RISC OS keeps RISC OS Open Ltd's Apache License 2.0.

The release also has the source of the components under the GNU GPL, the GNU
LGPL, the MPL 2.0 and the CDDL:

| File | What it is |
| --- | --- |
| [linux-m4-1ebf7621.tar.gz](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/linux-m4-1ebf7621.tar.gz) | the source of the kernel, from Gravity Linux |
| [roslin-rr38-copyleft-source.tar.gz](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/roslin-rr38-copyleft-source.tar.gz) | the source of the others, with our changes and the kernel's configuration |
| [debian-source-rr38.tar](https://github.com/albanread/Aldershot/releases/download/ROSLIN-m4-macbook-air-rr38-test2/debian-source-rr38.tar) | the source of the packages from Debian that !Browser and the graphics use, among them WebKit, GStreamer, FFmpeg and the codecs, and of BusyBox, which is in roslin.initrd |

You do not need these to install ROSLIN. Packages from Debian are used as
Debian makes them.

Gravity Linux is the work of [its own project](https://gravitylinux.org).
Neither it nor ROSLIN is connected with Apple.
