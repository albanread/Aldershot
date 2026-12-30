# 8. If something goes wrong

| What you see | What to do |
|---|---|
| The Mac starts from its own disc, not the SSD | Shut it down and start again, holding **Option** from the moment you switch on until the discs appear. On a PC keyboard, Option is **Alt**, not the Windows key |
| Holding Option shows no **EFI Boot** | The Mac does not see the SSD. Try another port, and another cable. Use a keyboard on a cable. On the MacBook Pro and the mini, check *Allowed Boot Media* in Startup Security Utility ([chapter 3](03-starting.md)) |
| A crossed-out circle, or *Security settings do not allow this Mac to use an external startup disk* | Startup Security Utility: set *Secure Boot* to **No Security** and allow external media |
| ROSLIN's menu, and then nothing | You may have chosen another Mac's entry. Switch off by holding the power button, start again, and choose your own Mac's |
| A dark screen after the menu | Start again and choose the entry *no GPU driver*. It uses the screen as the Mac's firmware left it. On the MacBook Pro, the Intel GPU's entry is the other one to try |
| !Install says the entry was another Mac's | Restart, hold Option, choose EFI Boot, then your own Mac's entry |
| !Install will not erase the disc, for the Wi-Fi firmware | Choose **Take them from macOS**. If macOS cannot be read, see [section 5.2](05-wifi-firmware.md#52-when-macos-cannot-be-read) |
| No Wi-Fi on the MacBook Pro or the mini | The firmware is not in Home. Make the `ROSLIN-Firmware` stick ([section 5.2](05-wifi-firmware.md#52-when-macos-cannot-be-read)) and restart with it plugged in. Use a cable meanwhile |
| Home is still small on the SSD | The first start could not grow it, and each start tries again. The log on the EFI partition says why (below) |

## 8.1 The logs

ROSLIN writes the kernel's log of the last three starts on the disc's EFI
partition, as `ROSLIN.LOG`, `ROSLIN1.LOG` (the start before) and `ROSLIN2.LOG`.
Lines from ROSLIN itself begin `roslin-init:`, such as those about the Wi-Fi
firmware and Home. Switch the Mac off, plug the SSD into another computer, and
read them there: [chapter 7](07-control-shell.md) section 7.1 says how to
reach the EFI partition from macOS, Windows and Linux. They are the first thing
to look at, and to send with a report.

With the control shell, the same is `ros log`, and `roslin-firmware status` says
which Wi-Fi files Home has.
