# !Install

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Install**

!Install puts ROSLIN on the internal disc of an Intel Mac. It runs on the desktop of a ROSLIN installer disc, and takes you there in eight steps, a window each. The Macs are the 16-inch MacBook Pro (2019), the Mac mini (2018) and the Mac Pro (2013).

**Everything on the Mac's internal disc is erased: macOS, and every file.** Copy what you want to keep before you begin.

![!Install: the first of eight steps](pictures/install.jpg)

## How to start

1. Write the disc image to a USB SSD, and set the Mac to start from it. [The guide for the Intel Macs](../install/intel-macs/README.md) has both.
2. Start the Mac from the installer disc: hold the Option key, choose the ROSLIN disc, and then the entry for your Mac.
3. Open !Install from the Settings tab of !Launch.
4. Read what it says about this Mac, choose the keyboard, and type in the field to try it. Click Next.

Nothing is written until step 6, where you are asked again.

## The eight steps

| Step | What happens |
| --- | --- |
| 1 This Mac | it checks that this is a Mac it knows, and you choose the keyboard |
| 2 Firmware | it looks for the Wi-Fi's files. "Take them from macOS" copies them if they are missing |
| 3 Software | you tick the applications, languages, games and documents you want |
| 4 The disc | it shows the internal disc, what is on it now and what will be lost |
| 5 Your Home | you choose a plain Home, or one protected by a hardware key |
| 6 Erase | you type ERASE in capitals, and click Install |
| 7 Installing | a bar and a log show how far it has come. Leave the Mac to it |
| 8 Done | you click Power off, take the installer disc out and start the Mac |

## Advice

- **Use ROSLIN from the disc for an evening first.** It is the same desktop. Try the Wi-Fi, the sound and the keyboard before you give it the Mac.
- **Take the Wi-Fi files at step 2, not later.** They come from macOS, which step 7 erases. The Mac Pro needs none. Without them the MacBook Pro and the mini start on a cable only.
- **If FileVault hides macOS, start macOS first.** Copy its folder `/usr/share/firmware/wifi` to a USB stick as a folder named ROSLIN-Firmware. Plug the stick in at step 2 and take the files again.
- **When in doubt at step 3, choose all.** What you leave out can be added only by installing again.
- **Put your hardware key in before step 5.** Home is then encrypted from the beginning. [!HardKey](hardkey.md) can protect Home with one key later, but that takes about three hours for 1 TB.
- **Enrol your second key now, if you have one.** The installer is the only place that does it. Otherwise keep the recovery code safe, for it opens the machine if your one key is lost.
- **Use the mains, and do not unplug the disc at step 7.** It cannot be stopped safely once it has begun. If it does not finish, start from the installer disc and install again.

On a machine that was not started from an installer disc, !Install says so, and does nothing.

## More

- [ROSLIN on the Intel Macs](../install/intel-macs/README.md): the whole guide, from the disc image to going back to macOS
- [The Macs that ROSLIN runs on](../hardware/README.md) says what works on each
- An M4 MacBook Air is installed another way: see [its guide](../install/m4-macbook-air/README.md)
