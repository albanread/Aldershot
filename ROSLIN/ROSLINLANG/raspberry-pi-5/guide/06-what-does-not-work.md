# 6. What does not work

This is the state at the end of December 2026, on a Raspberry Pi 5 with 8 GB.

## 6.1 Not working

- **Bluetooth.** The kernel for the Raspberry Pi is built without it.
- **The pins, the camera and the display sockets.** No ROSLIN program uses them.
- **Sleep and hibernation.** Shut the board down when you have finished with it.
- **A disc on the PCI Express socket.** The one we tried never answered, with three
  different power supplies. We have not tried another.
- **All the pictures of 1080p films at 60 a second** in !Reel
  ([section 5.3](05-games-films-and-speed.md#53-films)).

## 6.2 Not tried

- Changing from the cable to the Wi-Fi without restarting. In rr38 and earlier the
  board needs a restart after the cable is pulled out. This is corrected in the versions
  after rr38.
- Two screens together.
- Opening a USB stick on the desktop.
- The power button while ROSLIN is running.
- Whether the clock keeps time without power, which needs a battery on the board's
  battery socket.
- A Raspberry Pi 500, a Compute Module 5, and boards with other amounts of memory.

If you try one of these, we would like to know what happened.

Next: [7. If something goes wrong](07-if-something-goes-wrong.md).
