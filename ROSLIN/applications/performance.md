# !Performance

[Home](../../README.md) · [Download](../../README.md#download) · [Machines](../hardware/README.md) · [Applications](README.md) · [Books](../ROSLINLANG/README.md) · [Documents](../README.md) · [What is new](../whats-new.md) · [Licences](../../LICENSES/README.md)

[All the applications](README.md) › **!Performance**

!Performance answers one question: why is the machine slow, hot or noisy? One window has graphs of the processors, the memory, the discs and the network, with the temperature and the eight busiest programs. It is part of [!CPUMon](cpumon.md), which keeps its small graph on the icon bar.

![!Performance: the processors, memory, discs and network, with the busiest programs below](pictures/performance.jpg)

## How to start

1. Click the !CPUMon icon on the icon bar, or open !Performance from Tools in !Launch.
2. Read the top graph. It is all the processors together, with the newest reading at the right.
3. Look down to **Busiest**. The program at the top is using the most processor time.
4. Click its row, or **Task display**, to open the Task Manager. You can quit a program there.

## What it shows

| Part | What is in it |
| --- | --- |
| Processors | time in programs, and time in the system in a lighter tone; then each processor by itself |
| Heat | the temperature and the fan, where the machine reports them, and the load |
| Memory | what programs use, the cache, and what is free |
| Discs | the room on each, and what is read (darker) and written (orange) |
| Network | what comes in (darker) and goes out (orange) |
| Busiest | eight programs, by processor or by memory |
| Desktop | the work of the window manager |

## The menu

| Entry | What it does |
| --- | --- |
| Show | turns each part on or off |
| History | the last minute, or the last five |
| Busiest by | Processor or Memory |
| Task display | opens the Task Manager |

## Advice

- **Do not worry that the memory looks full.** The lighter part of the bar is a cache. The system gives it back when a program needs it.
- **When the machine is slow and the processors rest, look at Discs and Network.** The program may be waiting for one of them.
- **Read the Heat part when a game slows down after some minutes.** It says when the processor is held back to keep it cool.
- **Compare the load with the number of processors.** The load counts the programs that want one, over the last one, five and fifteen minutes. More programs than processors means a queue.
- **Choose Five minutes before you test something.** Leave the window open and do the work. The graphs still show it when you come back.
- **Hide the parts you do not read.** Your choice is kept for the next time.

## More

- [!CPUMon](cpumon.md) is the icon, with its styles and colours
- [!Services](services.md) lists the programs that work behind the desktop
- [!DiskUsage](diskusage.md) and [!Free](free.md) look at the room on the discs
