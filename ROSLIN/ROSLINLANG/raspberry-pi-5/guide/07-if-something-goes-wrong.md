# 7. If something goes wrong

## 7.1 Starting

| What you see | What to do |
|---|---|
| Nothing on the screen | Check that the screen is on and shows the input that the board is connected to. Try the other HDMI socket. If a disc is fitted to the board, wait seven minutes, or remove it ([section 3.2](03-starting.md#32-if-a-disc-is-fitted)) |
| The boot loader's own page, with a list of what it tried | It found nothing to start. Check that the card is pushed fully in, and write it again if it is |
| A message that the power supply cannot supply 5 A | Press the power button once to continue. Use a 5 A supply if you can |
| The kernel's messages, but no desktop | Wait two minutes, and then try the control shell ([section 4.5](04-everyday-use.md#45-logging-in-from-another-computer)). Otherwise read the log on the card |
| A card made for the Raspberry Pi 400 alone does not start | That card has no files for the Raspberry Pi 5 ([chapter 2](02-making-the-card.md)) |

## 7.2 In use

| What you see | What to do |
|---|---|
| ROSLIN has stopped responding | Try `ros desktop` in the control shell, which starts the desktop again. Work that has not been saved is lost |
| There is no sound | Check the screen's own volume, and then the sound's level in !Battery |
| There is no Wi-Fi | Choose your country in !Network. Use an Ethernet cable meanwhile |
| Wi-Fi will not join a network, and !Network says that it is not answering | The card has rr38 or earlier. Add `brcmfmac.feature_disable=0x200000` to the one line in `cmdline5.txt`, on the card's first partition, and restart ([section 8.7](08-technical-notes.md#87-wi-fi-and-the-cable)) |
| Wi-Fi is joined, but nothing reaches the network after the Ethernet cable is pulled out | The card has rr38 or earlier. Restart the board |
| The board has become slow | It may be hot. Look at the temperature in !Performance, and check that the fan turns |
| A game is slow, and its picture is plain | The graphics are not being used. `ros log tasks` in the control shell shows why |

## 7.3 The logs

`ros log` shows ROSLIN's log in the control shell. A copy, `ROSLIN.LOG`, is on the card's
first partition. If the board does not start, put the card in another computer and read it
there.

Read a log before you send it to anyone, because it can contain the names of your
networks and the serial numbers of your hardware.

Next: [8. Technical notes](08-technical-notes.md).
