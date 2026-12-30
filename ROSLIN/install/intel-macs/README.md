# ROSLIN on the Intel Macs

ROSLIN runs on three Intel Macs as their own operating system, not in a
virtual machine:

- the 16-inch MacBook Pro (2019);
- the Mac mini (2018);
- the Mac Pro (2013).

The same disc image serves all three. You write it to a fast USB SSD and start
the Mac from that. From there you can either:

- **run ROSLIN from the SSD**, and leave the Mac's own disc, and macOS on it,
  as they are; or
- **install ROSLIN on the Mac's own disc**, with the installer on the SSD's
  desktop. This erases the Mac's disc, macOS included.

Other Macs are not supported. On another Mac the disc may not start, or may
start without its keyboard, screen, network or fans under control.

## Before you begin

**Back up your own files before you install ROSLIN.** Installing erases the whole
of the Mac's internal disc, on any of the three Macs: macOS, or whatever system
is there now, and every file on it.

ROSLIN comes with no warranty, and we are not liable for any damage or loss that
comes from it. In the words of the MIT licence:

> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

![The installer's first step, on the 16-inch MacBook Pro](pictures/install-1-this-mac.jpg)

## Introduction

This book covers:

- which Macs, exactly, and what works on each (chapter 1);
- writing the disc image to a USB SSD, from macOS, Windows or Linux (chapter 2);
- starting the Mac from the SSD, and what happens the first time (chapter 3);
- installing ROSLIN on the Mac's own disc, and what that does to macOS
  (chapter 4);
- the Mac's Wi-Fi firmware, which ROSLIN takes from the Mac's own macOS
  (chapter 5);
- updating, and going back to macOS (chapter 6);
- the control shell, for people who use ssh (chapter 7);
- what to do if something goes wrong (chapter 8).

| Chapter | What it covers |
|---|---|
| [1. The Macs](guide/01-the-macs.md) | The three Macs, part by part: what we have tried, what should work, what does not |
| [2. The disc](guide/02-the-disc.md) | The files of the release, checking them, and writing the image to a USB SSD |
| [3. Starting from the SSD](guide/03-starting.md) | Startup Security on the T2 Macs, choosing the disc, and the first start |
| [4. Installing on the Mac's disc](guide/04-installing.md) | !Install, step by step; keeping macOS; making a backup first |
| [5. Wi-Fi firmware](guide/05-wifi-firmware.md) | Why the Wi-Fi needs Apple's files, and how ROSLIN finds them |
| [6. Updating and going back](guide/06-updating-and-going-back.md) | A later release; macOS again; Startup Security put back |
| [7. The control shell](guide/07-control-shell.md) | Logging in over ssh, with a key of your own |
| [8. If something goes wrong](guide/08-if-something-goes-wrong.md) | A dark screen, no network, a disc that does not start |

---

## In one minute

1. Make a backup of the Mac, if it has anything you want to keep.
2. Write the disc image to a USB SSD of 32 GB or more
   ([chapter 2](guide/02-the-disc.md)).
3. On the MacBook Pro or the mini, in Startup Security Utility, set Secure Boot
   to **No Security** and allow starting from external media
   ([chapter 3](guide/03-starting.md)).
4. Plug in the SSD, hold Option (**Alt** on a PC keyboard) while the Mac starts,
   choose **EFI Boot**, and then choose your Mac in the list.
5. ROSLIN's desktop starts. To install it on the Mac's own disc, open
   !Install in Apps ([chapter 4](guide/04-installing.md)).

---

## Nothing secret comes with the disc

The disc image is the same for everyone. It holds no password, no key and none
of Apple's files:

- **The desktop** starts without logging in.
- **Your keyring** keeps the passwords you choose to remember (Wi-Fi networks,
  web sites, shared discs). It is made the first time you ask it to remember
  one, with a passphrase you choose then.
- **The control shell**, for logging in over the network with ssh, is off, and
  its port shut. It lets nobody in until you give it your own key and turn it
  on, sitting at the Mac ([chapter 7](guide/07-control-shell.md)).
- **The Wi-Fi firmware** of the MacBook Pro and the mini is Apple's. ROSLIN
  takes it from your Mac's own macOS the first time it starts
  ([chapter 5](guide/05-wifi-firmware.md)).

---

## Licences and source

ROSLIN's own programs are under the MIT or Apache-2.0 licence, at your choice.
The parts by others keep their own licences, which are all in the book
*Licences* on this shelf. Among them:

- Linux, under the GPL. For its source, see
  [Licences and source code](https://github.com/albanread/Aldershot#licences-and-source-code)
  on our front page.
- The firmware built into the kernels: AMD's and Intel's graphics firmware,
  Broadcom's for the mini's 1 Gb Ethernet, and the wireless regulatory
  database. All of these are from linux-firmware and wireless-regdb, and may
  be passed on with their licences.
- Broadcom's wl, the driver for the Wi-Fi of the Mac Pro (2013). It is not free
  software. It is a file of its own on the disc,
  `/roslin/lib/modules-apart/wl.ko`, with Broadcom's licence agreement beside it
  as `wl-LICENSE.txt`. By that agreement it is only for use with Broadcom's own
  products, such as the Mac Pro's Wi-Fi card, and ROSLIN loads it only on the
  Mac Pro.
