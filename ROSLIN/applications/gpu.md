# !GPU

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!GPU**

!GPU chooses which graphics processor ROSLIN starts on. It is for the 16-inch MacBook Pro (2019), which has two, an AMD Radeon and an Intel one. It is on the Mac Pro (2013) too, which has one kind of card and two ways to show the desktop on it.

## How to start

1. Save your work. The change needs a restart.
2. Open !GPU from the Settings tab of !Launch. It says which graphics processor you are running on now, which ones it found, and which one ROSLIN starts on by default.
3. Choose the other one.
4. Choose "This time only" to try it, or "Always".
5. Click Restart.

Each program that is running may object first, as at any shutdown, if you have work that is not saved. Cancel closes the window and changes nothing.

## Which to choose on the MacBook Pro

| Choice | When |
| --- | --- |
| Intel | for writing, reading and the web. ROSLIN switches the Radeon off, and the Mac stays cooler |
| Radeon | for 3D games and scenes, on the mains |

## Advice

- **Take "This time only" first.** If you do not like the result, restart, and the Mac is back on the one it had. Nothing needs to be undone.
- **Open !GPU again after the restart.** It names the graphics processor in use. That is the way to be sure.
- **On battery, use Intel.** The Radeon draws more, and [!Battery](battery.md) will show it in the time left.
- **On the Mac Pro, keep the entry with the GPU presenter.** Games and moving pictures are drawn by the card there. The other entry has the desktop drawn by the processor, and is worth trying if the picture is wrong.

## More

[The page on the 2019 MacBook Pro](../hardware/macbook-pro-2019.md) has a diagram of its two graphics processors. [!Performance](performance.md) and [!SysInfo](sysinfo.md) tell you more about a running machine.
