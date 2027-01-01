# !Services

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Services**

!Services shows the programs that run without a window: the one that fetches your mail, the one that makes backups, and others. It also has the firewall, which says what other machines may reach on yours, and the switch for logging in from another computer.

![!Services: the services, and the ports of each](pictures/services.jpg)

## How to start

1. Open !Services from the Settings tab of !Launch, and click its icon on the icon bar.
2. Choose a service in the table. Its log is shown below, the newest line last.
3. Use the buttons: Start, Stop, Restart and Run now.

## A backup of Home

1. Name a USB disc `Backup` and put it in.
2. Choose Backup in the table and click Start.

It copies Home, all but the Inbox, at once, and then at 02:00 each day while the disc is there. The column "Last said" shows when it last ran. Run now makes a copy before you do something bold.

## The three panes

| Pane | What it is for |
| --- | --- |
| Services | what runs, how long for, its ports, and its log |
| Firewall | the ports that are open and to whom, a port opened by hand, and what was refused lately |
| Remote shell | logging in from another computer: Turn on... and Turn off, and the keys that may |

MENU on the icon opens each of them.

## Remote shell

It is off at first in the systems that people download. Put your public ssh key in the file `ROSLIN/authorized_keys`, on the disc's EFI partition, from another system, and start the machine again. The key is then listed. Click "Turn on...", and read the question.

## Advice

- **Turn the remote shell on only if you use it.** Whoever holds one of the keys can read every file and change anything. It stays on at every start until you turn it off here.
- **Look at "Recently refused" when another machine cannot reach a program of yours.** If its port is there, open that port by hand.
- **Open ports to the local network, not to anywhere.** That is the first choice in the list, and almost always the right one. Close the port when you have finished.
- **Read the log before you start a service again.** A service marked failed has usually said why in its last lines.
- **Make sure that Backup starts with the machine.** From rr40, Start means from then on, and the window has a tick, Start with the machine. In rr38, start it again after each restart, or type `roslin-services boot Backup on` once in [!TaskWin](taskwin.md).
- **To add one of your own, drop its folder on the window.** It is copied to Home.Services after a question. Do this only with a service whose source you trust.

## More

[Services](../manuals/prm/vol4/06-services.md) in the reference manual describes what a service is. [The backup service](../ROSLINLANG/gleam/riscos/04-the-backup-service.md) has its settings, and [Writing a service](../ROSLINLANG/python3/riscos/06-writing-a-service.md) makes one in Python.
