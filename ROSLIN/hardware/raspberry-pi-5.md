# The Raspberry Pi 5

*30 December 2026*

This page shows how the Raspberry Pi 5 is built, which driver ROSLIN uses for
each part of it, and what works. [Supported hardware](README.md) compares it
with the other machines that ROSLIN runs on.

The diagrams describe the machine that we have, which has 8 GB of memory. Other
Pi 5s differ in their memory.

---

## 1. Architecture

[![The Raspberry Pi 5: the processor, the graphics, the memory, the RP1 chip and the sockets, and the links between them](raspberry-pi-5/architecture.svg)](raspberry-pi-5/architecture.svg)

- **The BCM2712** is one chip with the four processor cores, the graphics, the
  screens and the memory controller. Each core has a level 2 cache of its own,
  and the four share a 2 MB level 3 cache.
- **Memory** is 8 GB, soldered to the board.
- **RP1** is a second chip, designed by Raspberry Pi. It has the USB sockets,
  the Ethernet, the camera and screen connectors and the 40-pin header. It is
  joined to the BCM2712 by four lanes of PCI Express.
- **The PCI Express connector** is one more lane, for an NVMe drive or another
  card on an adapter board.
- **Wi-Fi and Bluetooth** are one radio chip, joined to the BCM2712 and not to
  RP1.

The number on a link is the most that it can carry in one direction. The
figures are from specifications, and none of them is a measurement.

---

## 2. Parts and drivers

[![A table of the parts of the Raspberry Pi 5, where each is, and the Linux driver that ROSLIN has for it](raspberry-pi-5/parts-and-drivers.svg)](raspberry-pi-5/parts-and-drivers.svg)

The drivers are those of ROSLIN's kernel for the Raspberry Pi. The Pi 400
and the Pi 5 use the same kernel.

- **Films.** The board has no decoder for H.264, so the processor does the work.
- **Heat.** The kernel controls the fan. Ours reached 56 C with a 3D game running and
  all four cores busy for five minutes.

---

## 3. What is different about the Pi 5

### 3.1 The graphics

[![The desktop, a film, the scene of a game and the pointer each go through memory to a layer of the display controller, which combines them for the screen](raspberry-pi-5/pictures-to-the-screen.svg)](raspberry-pi-5/pictures-to-the-screen.svg)

Two parts of the BCM2712 make the picture. **V3D** draws in three dimensions. The
**display controller** reads several pictures from memory, called layers, and combines
them as it sends them to the screen. It can also change their size, and convert the
colours of a film.

- **The desktop** is one layer. The processor draws it, and only the parts that change.
- **A 3D game, a 3D view or a film** has another layer, which appears in the place of its
  window. The finished frame is not copied again.
- **The Macs work differently.** On them, the graphics processor combines the pictures of all
  the windows. We tried that on the Pi 5 too. Surftide, a surfing game, then ran at 13 to
  20 frames a second. It runs at 30 with layers.
- **3D games** have a picture of up to 2400 by 1500. In most of them V3D draws the scene with
  three quarters of those dots each way, enlarges it and puts the words on top. Most of the
  games are held at a steady 30 frames a second, and the time is spent on detail.
- **A 4K screen** runs at 3840 by 2160 and 60 Hz. The desktop is 1920 by 1080, shown at
  twice the size, and the games and films use the finer dots. A Pi 400 sends 1920 by 1080
  to the same screen.

### 3.2 The rest

| | Pi 400 | Pi 5 |
| --- | --- | --- |
| Processor | four Cortex-A72 cores at 1.8 GHz | four Cortex-A76 cores at 2.4 GHz |
| 3D graphics | V3D 4.2 | V3D 7.1 |
| H.264 films | a decoder on the chip | the processor |
| USB and Ethernet | on the BCM2711 and a USB chip | on RP1 |
| Start-up firmware | on the card | in a memory on the board |
| Clock chip | none | yes |
| Fan | none | a connector, controlled by the kernel |

### 3.3 Speed

We measured these on our Pi 5 on 29 and 30 December 2026, with a 4K screen.

| | |
| --- | --- |
| Dragging a large window | 58 frames a second |
| Most 3D games: Kerbtide, Driftwing, Surftide and others | 30 frames a second, at 2400 by 1500 |
| 2D games: Gemsmith, Reefhawk and others | 60 frames a second |
| A film in H.264, 1920 by 1080, 24 a second | all the frames |
| The same at 60 a second, in !Reel | 57 to 59 of the 60 |

---

## 4. What works

We used all of these with ROSLIN on our own Pi 5, from 25 to 30 December 2026. On 29
December we opened all 170 applications and looked at each one. We mended the few faults that
we found, and the mends are in this image.

| Part | Pi 5 |
| --- | --- |
| Starting | from an SD card, or from a USB stick in a USB 3 socket |
| Graphics | the desktop, 3D views and games |
| Screen | HDMI, at 3840 by 2160 and 60 Hz |
| Sound | through HDMI |
| Ethernet | at 1 Gbit/s |
| Wi-Fi | with an Ethernet cable and without one. It joins the network again after a restart |
| Keyboard and mouse | on USB |
| Films | H.264 and VP9 |
| Fan | starts at about 50 C |
| Clock | the board's own clock chip |

Bluetooth, the camera and screen connectors and the 40-pin header are not supported yet.

---

## 5. Putting ROSLIN on an SD card

**This is an early image for testing.** It is not a finished release. Expect faults, keep
copies of files that matter to you, and do not use it for work that you cannot lose.

**Back up your own files first.** Writing the image erases the whole card.

ROSLIN comes with no warranty, and we are not liable for any damage or loss that comes
from it. In the words of the MIT licence: THE SOFTWARE IS PROVIDED "AS IS", WITHOUT
WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

The same image is for the Raspberry Pi 5 and the Pi 400.

The image has the start-up files for the Raspberry Pi 4 as well, and you are free to try it
there.

| The image | |
| --- | --- |
| Name | `roslin-rr38-test2-raspberry-pi.img.xz` |
| Size | 1.4 GB, and 7.8 GB when expanded |
| SHA-256 checksum | `b3072e8d69d0922e12521e518b3d2d923290257ff2c392b3482f4c47aa56f912` |
| Download | [ROSLIN-raspberry-pi-rr38-test2](https://github.com/albanread/Aldershot/releases/tag/ROSLIN-raspberry-pi-rr38-test2) |

- The checksums are beside it, in `SHA256SUMS`. The source code is listed under
  [Licences and source code](../../README.md#licences-and-source-code).
- The image is made for other people to use. It has no login keys, passwords
  or Wi-Fi networks of ours in it.
- Logging in from another computer is off, and the firewall is on. To log in, put your public
  ssh key in the file `ROSLIN/authorized_keys`, in the partition of the card that a Mac or a PC
  can read. Then start the Pi and turn on **Remote shell** in !Services.
- Impression and Ovation Pro are not in it.

We started the image before this one, rr38-test1, from one SD card on our Raspberry Pi 5 and
then on our Pi 400, on 30 December 2026, and it worked on both. We have not started this
image, rr38-test2, on a Raspberry Pi yet. It is the same ROSLIN with a new version of the game
Drone Defender, a new mark on some aircraft in Reefhawk, and small mends to the start-up, the
installer and the books.

### 5.1 The card

We use a 32 GB micro SD card. ROSLIN runs from the card, so a slow card makes a slow
machine.

Home, where your files are, is small in the image. ROSLIN makes it larger until it fills
the card at the first start.

### 5.2 Writing it

We write the card from the Terminal on a Mac. The image is compressed, so expand it first with
`xz`, which [Homebrew](https://brew.sh) has (`brew install xz`). Go to the folder that has the
image, expand it, and then find the card:

```sh
cd ~/Downloads
xz -dk roslin-rr38-test2-raspberry-pi.img.xz
diskutil list
```

Look for the disc that has the size of your card, and that is not in the list
when the card is out. In the commands below, put its number in place of `N`.
**`dd` erases whichever disc you
name**, so check the number again before you press Return.

```sh
diskutil unmountDisk /dev/diskN
sudo dd if=roslin-rr38-test2-raspberry-pi.img of=/dev/rdiskN bs=4m
diskutil eject /dev/diskN
```

### 5.3 The first start

1. Put the card in the Pi while it is switched off. For a USB stick, take any SD
   card out and use one of the blue USB 3 sockets.
2. Start without an NVMe drive connected.
3. Connect the screen to an HDMI socket. We use HDMI 1, the one farther
   from the USB-C power socket.
4. Connect a USB keyboard and mouse and, if you can, an Ethernet cable.
5. Connect the power supply. Raspberry Pi recommend one that gives 5 A at 5 V.
   Ours has started from a USB stick on a 3 A supply.

The screen shows Linux's messages and then the desktop.

If the desktop does not appear, switch off and put the card or stick in another
computer. The file `ROSLIN.LOG`, in the partition that the computer can read, is
a record of the start.

### 5.4 Joining a Wi-Fi network

1. Open !Network and click the gear beside **Wi-Fi**. Beside **Country**, click
   **Change...**, choose the country that you are in and click **Set**. Each country has its own rules for radio.
   Until you choose, ROSLIN uses only what is allowed everywhere, and may not
   find some networks.
2. Choose your network from the list, type its passphrase and click **Join**.

ROSLIN joins the network again at later starts. If you tick **Remember the key in the
keyring**, it does so when you have opened the keyring. Otherwise the passphrase is kept
on the card without encryption.

---

## 6. The files

We drew the diagrams with !Trammel, ROSLIN's diagram editor, on the 2018 Mac
mini, and exported them from it.

| File | Contents |
| --- | --- |
| [architecture.svg](raspberry-pi-5/architecture.svg) | the first diagram |
| [pictures-to-the-screen.svg](raspberry-pi-5/pictures-to-the-screen.svg) | the way of a picture to the screen |
| [parts-and-drivers.svg](raspberry-pi-5/parts-and-drivers.svg) | the table |
| [raspberry-pi-5.pdf](raspberry-pi-5/raspberry-pi-5.pdf) | all three, for printing |
| [RaspberryPi5,a93](raspberry-pi-5/RaspberryPi5,a93) | the !Trammel document, which can be edited |
