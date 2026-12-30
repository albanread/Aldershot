# 2. Making the card

We publish an early test image, which starts a
Raspberry Pi 5, a Raspberry Pi 400 and probably a Raspberry Pi 4. The page
[Raspberry Pi 5](https://github.com/albanread/Aldershot/blob/main/ROSLIN/hardware/raspberry-pi-5.md)
on Aldershot has the link to it.

## 2.1 What you need

- A Raspberry Pi 5.
- An SD card of 16 GB or more, rated A1 or A2. Much of the time that a start takes
  depends on the card.
- A power supply. Raspberry Pi's own, which supplies 5 A at 5 V, is the best
  choice. Most laptop chargers supply only 3 A at 5 V, which is enough for the
  board, a keyboard and a mouse.
- A fan or Raspberry Pi's Active Cooler.
- A screen with an HDMI socket, and a cable with a micro-HDMI plug.
- A keyboard and a mouse. RISC OS uses three mouse buttons, and the wheel is the
  middle one.

## 2.2 The card's image

The image is packed. Unpack it first, and check it against the SHA-256 that its page gives.
The page has the commands. In the next section, `IMAGE` is the unpacked file's name.

## 2.3 Writing the card

**Writing erases everything on the card.** The simplest way is Raspberry Pi Imager.
Choose *Use custom* for the operating system, and then the image.

On a Mac you can use the Terminal instead. Find the card first, by its size, and never
guess, because the wrong number erases another disc:

```
diskutil list
diskutil unmountDisk /dev/diskN
sudo dd if=IMAGE of=/dev/rdiskN bs=4m
diskutil eject /dev/diskN
```

## 2.4 What is on the card

| Partition | Contents |
|---|---|
| 1 | The kernel, the settings that the boot loader reads, and ROSLIN's log. A Mac or a PC can read it |
| 2 | ROSLIN's system, which is never written to in ordinary use |
| 3 | Home, with your files |

The files `config.txt` and `cmdline5.txt` on the first partition contain the settings.
The second has the kernel's options for the Raspberry Pi 5 alone. You do not need to
change either.

Home is small in the image, and grows to fill the card at the first start.

## 2.5 A USB stick

The same image can be written to a USB stick. Take the SD card out, and put the stick
in one of the blue sockets. The boot loader must be set to try USB. If it is not,
Raspberry Pi Imager can write a card that changes the setting. It is under *Misc
utility images*.

Next: [3. Starting](03-starting.md).
