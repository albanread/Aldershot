# The Raspberry Pi 400

*30 December 2026*

This page shows how the Raspberry Pi 400 is built, which driver ROSLIN uses for
each part of it, and what works. [Supported hardware](README.md) compares it
with the other machines that ROSLIN runs on.

The Pi 400 is a computer inside a keyboard. Ours has 4 GB of memory, and the diagrams
describe it.

**3D graphics on the Pi 4 and Pi 400 are significantly reduced in quality and performance.**
The [Raspberry Pi 5](raspberry-pi-5.md) is the better board for 3D views and games.

---

## 1. Architecture

[![The Raspberry Pi 400: the processor, the graphics, the memory and the sockets, and the links between them](raspberry-pi-400/architecture.svg)](raspberry-pi-400/architecture.svg)

- **The BCM2711** is one chip with the four processor cores, the graphics and
  most of the controllers. The four cores share a 1 MB level 2 cache.
- **Memory** is 4 GB, soldered to the board.
- **USB** is on a separate controller, joined to the BCM2711 by one lane of PCI
  Express. All the USB sockets and the keyboard share that link.
- **Ethernet and the SD card** each have a controller of their own in the
  BCM2711, so they do not share the USB link.
- **Wi-Fi and Bluetooth** are one radio chip. The Wi-Fi is on SDIO, and the
  Bluetooth is on a serial port.
- **There is no fan.**

The number on a link is the most that it can carry in one direction. The
figures are from specifications, and none of them is a measurement.

---

## 2. Parts and drivers

[![A table of the parts of the Raspberry Pi 400, where each is, and the Linux driver that ROSLIN has for it](raspberry-pi-400/parts-and-drivers.svg)](raspberry-pi-400/parts-and-drivers.svg)

The drivers are those of ROSLIN's kernel for the Raspberry Pi. The Pi 400
and the Pi 5 use the same kernel.

- **Graphics.** The processor draws the desktop, and V3D draws the 3D views and games. The
  display controller puts them together on the screen, in layers. The page on the
  [Raspberry Pi 5](raspberry-pi-5.md#31-the-graphics) has a drawing of how this works.
- **Films** in H.264, up to 1920 by 1080, use the decoder on the chip. The processor decodes
  the others.
- **Sound** comes from the screen, through HDMI.
- **Heat.** The highest temperature that we have seen is 44 C.

---

## 3. What works

We test ROSLIN on a Pi 400 with 4 GB of memory, at its normal clock rate. We used all of
these on it, from 25 to 29 December 2026.

| Part | Pi 400 |
| --- | --- |
| Starting | from an SD card or a USB stick |
| Graphics | the desktop, 3D views and games. 3D is significantly reduced in quality and performance |
| Screen | HDMI, at 1920 by 1080 and 60 Hz, on a 4K screen too |
| Sound | through the HDMI 0 socket |
| Ethernet | at 1 Gbit/s |
| Keyboard and mouse | the built-in keyboard, and USB |
| Films | H.264 up to 1920 by 1080, by the decoder on the chip |
| Clock | set from the network at each start |
| Temperature | 44 C is the highest that we have seen |

Bluetooth and the 40-pin header are not supported yet.

---

## 4. Putting ROSLIN on an SD card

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

### 4.1 The card

We use a 32 GB micro SD card. ROSLIN runs from the card, so a slow card makes a slow
machine.

Home, where your files are, is small in the image. ROSLIN makes it larger until it fills
the card at the first start.

### 4.2 Writing it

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

### 4.3 The first start

1. Put the card in the Pi while it is switched off.
2. Connect the screen to the HDMI 0 socket.
3. Connect a mouse and, if you can, an Ethernet cable.
4. Connect the power supply, which should give 3 A at 5 V.

The screen stays blank at first, then shows Linux's messages, and then the
desktop. When we restarted our Pi 400 from its card, it was on the network
again after about 30 seconds.

If the desktop does not appear, switch off and put the card in another
computer. The file `ROSLIN.LOG`, in the partition that the computer can read, is
a record of the start.

---

## 5. The files

We drew the diagrams with !Trammel, ROSLIN's diagram editor, on the 2018 Mac
mini, and exported them from it.

| File | Contents |
| --- | --- |
| [architecture.svg](raspberry-pi-400/architecture.svg) | the first diagram |
| [parts-and-drivers.svg](raspberry-pi-400/parts-and-drivers.svg) | the table |
| [raspberry-pi-400.pdf](raspberry-pi-400/raspberry-pi-400.pdf) | both, for printing |
| [RaspberryPi400,a93](raspberry-pi-400/RaspberryPi400,a93) | the !Trammel document, which can be edited |
