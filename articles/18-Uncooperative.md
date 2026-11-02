# Uncooperative Tasks

*2 November 2026*

**Note: this is not RISC OS.** BOX is a RISC OS window manager and
application environment running on a Linux kernel. [Is BOX Linux?](5-Linux.md)
says what that means. What this article describes for desktop tasks is
BOX's own, and RISC OS 5.30 does not do it.

## Introduction

RISC OS shares the machine between its desktop programs by cooperation.
Each program runs until it calls `Wimp_Poll`, and then the Window Manager
gives another program its turn. A program that does not call it keeps the
machine. RISC OS has one exception, the programs in task windows, which it
stops by force from its interrupts. Until November 2026 BOX had no such
interrupt, so it could not stop even those.

This article covers:

- how RISC OS shares the machine, and where it uses force;
- why BOX could not do the same;
- the interrupt into user mode that BOX now has, for each kind of code;
- parking: what BOX now does with a desktop program that does not poll;
- ending a parked program;
- what it costs, and what we measured;
- what it does not do;
- the settings and commands.

---

## 1 Cooperation and its one exception

### 1.1 The desktop

A Wimp task calls `Wimp_Poll` to ask for its next event: a click, a key, a
message, a part of a window to redraw, or a null event when there is
nothing. Between two calls of `Wimp_Poll` the task owns the machine. No
other task runs, nothing else draws on the screen, and no other program
changes a file, a system variable, the current font or the graphics
colours. Programs are written to rely on this.

The cost is that a task which computes for a long time without polling
holds every other task up. The pointer still moves, because the kernel
draws it from an interrupt, but nothing answers it. A program that knows it
will be busy shows the hourglass meanwhile. A program that loops for ever
without polling stops the desktop until the machine is reset.

### 1.2 Task windows

A task window runs a command line program, such as BBC BASIC or a
compiler, in a window of the desktop. Such programs were written for the
single-tasking machine and never call `Wimp_Poll`, so RISC OS stops them
by force. It does this in the TaskWindow module:

| Step | What happens |
| --- | --- |
| 1 | TaskWindow claims TickerV, which the kernel calls a hundred times a second from its timer interrupt. |
| 2 | While a task window's program runs, TaskWindow counts the centiseconds of its time slice. |
| 3 | When the slice has run, TaskWindow asks for a CallBack (`OS_SetCallBack`). |
| 4 | The kernel runs the CallBack on its way back to the program in user mode: at the end of a SWI, or at the end of an interrupt. |
| 5 | TaskWindow's CallBack handler calls `Wimp_Poll` on the program's behalf. The other tasks run. |
| 6 | When the task window's turn comes again, the handler returns, and the program goes on from where it was stopped. |

Step 4 is the point. A program in a tight loop makes no SWIs, but it is
interrupted a hundred times a second, and the return from the interrupt
is a place where the kernel can run a CallBack. So a task window's
program is stopped whether it calls the OS or not.

RISC OS does not do this for a desktop task. A desktop task can be part of
the way through a redraw, or can have set the graphics colours or the
current font for what it draws next, and nothing in RISC OS would keep
that for it while another task ran. A task window's program writes only
to its own window, through TaskWindow, so it can be stopped anywhere.

RISC OS 5.30 also lets a task window's program run on until the window has
polled once. Our probes recorded that, and BOX does the same.

---

## 2 Why BOX could not do it

BOX runs each task as a Linux thread, and RISC OS's guarantees as locks
([BOX Design](0-Design.md) has the whole picture):

- **The personality lock.** Any thread that runs module code holds it.
  The task that is running holds it all the time it runs, including while
  its own code computes.
- **Background work.** What RISC OS does from interrupts, BOX does as
  background work: the ticker, events, keys arriving, TickerV. A thread
  that holds the lock runs it at safe points: when the lock is let go, and
  at the end of the outermost SWI.
- **No interrupts into user mode.** A program's code is compiled code, or
  ARM code under the ARM container, or BBC BASIC's interpreter. Nothing
  interrupted it to run background work, so nothing could.

So a program in a tight loop reached no safe point at all. TaskWindow's
TickerV was never called, its slice was never counted, and its CallBack
never ran. A task window's program that did not call the OS held the
desktop exactly as an uncooperative desktop task holds RISC OS. The
difference was written into our TaskWindow test suite as a known failure,
the probe `preempt`, until November.

---

## 3 An interrupt into user mode

### 3.1 One way out

The fix is to make a running program take the outermost SWI's way out
when there is work for it, without making a SWI. The way out runs the
background work that is queued, then the transient callbacks, then the
CallBack handler, and gives the program back its registers as they were.
That is what the return from an interrupt does on RISC OS, and TaskWindow
then works as it does there.

Each kind of code reaches the way out differently.

| Code | How it is stopped |
| --- | --- |
| BBC BASIC | At each loop's back-edge (NEXT, UNTIL and ENDWHILE going round again, and a GOTO backwards) when work is queued. This was added in October for GraphTask. |
| ARM code | The ARM container runs the program in bursts of about half a million instructions, and between them it takes the way out when work is queued. |
| C and Mojo programs | By a signal, described below. |

### 3.2 Compiled programs

A program compiled for BOX runs directly on the processor, so it has to be
interrupted from outside. The ticker thread is the watchdog. When a whole
tick passes in which no outermost SWI has ended, while the thread holding
the lock is in its program's own code, the watchdog sends that thread a
signal.

The signal handler checks that it really has stopped the program's own
code. The code must be below 4 GB, where only programs live; it must not be
in a SWI; and it must be the program itself rather than a handler the
program installed. If anything else was stopped, the handler does nothing
and the program goes on.

If the program was stopped, the handler keeps its registers and sends the
thread to a short landing routine on the runtime's own stack. The landing
saves the floating point and vector registers, takes the way out, and
loads them again. Then it signals its own thread a second time, and that
signal's return puts back every other register, the flags, the stack and
the program counter at once. The program goes on exactly as it was. The
landing is written twice, for x86-64 and for AArch64.

### 3.3 What it does

With this in place, task windows are pre-empted as they are on RISC OS
5.30. A BBC BASIC program, a C program and an ARM program, each computing
for seconds in a task window without a SWI, now let the window's parent
run while they work, and their results come out exact. The probe
`preempt` passes, and new probes do the same for C and ARM programs.

---

## 4 Parking a task that does not poll

### 4.1 What parking is

With an interrupt into user mode, BOX can go further than RISC OS, and do
for desktop tasks what TaskWindow does for task windows. We call it
parking.

A desktop task that has not called `Wimp_Poll` for half a second is
parked the next time it reaches the way out. Its thread stops running the
program and runs the Window Manager's own search for the next event
instead, as `Wimp_Poll` would, and hands each event to the task it is for.
Those tasks run. The parked task gets turns as tasks get null events,
whether or not it asked for null events, and when its turn comes, or when
no other task wants anything, it goes back to its program where it
stopped.

The effect is that a program which computes without polling no longer
stops the desktop. Windows can be opened, menus used, other programs run.
The program that is computing goes on computing, more slowly while others
have work to do, and at full speed when they do not.

### 4.2 The parked task's windows

Every window in BOX has a picture of its own, its backing, which the
compositor puts on the screen ([The Compositing Wimp](8-Compositing.md)).
So a parked task's windows stay on the screen, drawn as they were when it
stopped, while other windows are moved and redrawn around them.

### 4.3 What waits for it

A parked task cannot take events, so they wait for its next poll.

| Event | What happens while the task is parked |
| --- | --- |
| A redraw of one of its windows | Kept, and asked for when it polls. Other windows are not held up. |
| Messages, mouse clicks, keys | Held in order, up to eight, and given to it first at its next poll. |
| A recorded message | Not held. It is returned to its sender at once, as unanswered, as it would be by a task that did not reply. |
| Null events, its poll word | Not looked at. |

### 4.4 When a task is parked

A task is parked only when nothing of its own is part done:

- it has polled once since `Wimp_Initialise`, so that a program's start,
  and a task window's first slice, are its own;
- no redraw or update of its windows is open;
- its output goes to the screen, not to a sprite;
- interrupts are on;
- no parent is waiting in `Wimp_StartTask` for its first poll;
- it is not the single-tasking program, nor a task window's program,
  which TaskWindow already slices.

A task can be parked at the end of any SWI it makes, as well as at the
points in section 3. So a program that calls the OS but does not poll,
copying a large file for example, is parked too. Once it is given its
turn back it runs for at least ten milliseconds before it can be parked
again. Without that, a task parked at the end of one SWI was parked again
at the end of the next, and the Filer, reading a large directory while
another program computed, slowed to a crawl.

### 4.5 What is kept for it

On RISC OS a program can rely on nobody else changing the graphics
colours or the current font between its polls. A parked program's
graphics state (the VDU context: colours, windows, origin, the cursor and
the rest) is kept when it is parked and put back when it goes on. It is
not put back if another program changed the screen mode meanwhile. The
Font Manager's current font and font colours are kept and put back too.

Other shared state, such as system variables and files, is not kept. A
program that relies on nobody changing those while it computes could be
surprised; we have not found one yet.

---

## 5 Ending a parked task

A program that loops for ever cannot be stopped on RISC OS without a
reset. On BOX, if it is parked, the Task Manager can end it. Its Quit
sends the task `Message_Quit`, which a program that does not poll can
never read, so when that message is sent to a parked task BOX gives the
task its turn at once and closes it down, as its exit handler would.

Its program does not run again. Its own exit handler does not run, and
anything it had open stays open, as when a program is killed. Two cases
are left alone:

- **The desktop's shutdown.** It sends `Message_Quit` to every task at
  once, and a parked task then waits like any other, so a program parked
  part way through saving a file is not cut short.
- **ARM programs.** Ending one would mean leaving the ARM container's
  engine part way through its work. An ARM program that is parked goes on
  until it polls.

---

## 6 What it costs

We measured on an Apple silicon Mac Studio, in BOX under QEMU, and checked
on a 2019 Intel Mac Pro.

| Measurement | Result |
| --- | --- |
| A C program computing for about a second without a SWI | 1.08 s with pre-emption, 1.08 s without |
| A BBC BASIC desktop task computing without polling | 9.4 s parked, 9.5 s without parking |
| Two such tasks at once | 21 s for both |
| Commands over SSH while a desktop task computed | answered in 0.2 to 0.5 s; without parking they wait until it finishes |
| Signals sent to stop compiled programs, and those that stopped one | 329 sent, 329 landed, over the probes on Intel |
| BOX's self-test | unchanged: 3 known failures on each processor |

---

## 7 What it does not do

- **It does not make anything faster.** All task threads share one
  processor core, so a long calculation gets its turns and the desktop
  stays usable, but the calculation itself takes as long as before. A
  calculation that should use the other cores belongs in the Worker
  module.
- **A parked task's window cannot be moved** until the task polls. A drag
  asks the window's owner to open the window in its new place, and that
  request waits with the others.
- **The Task Manager does not show a task as parked.** `*WimpStats` does.
- **Shared state is only partly kept** (section 4.5).

---

## 8 Settings and commands

| Setting or command | Effect |
| --- | --- |
| `rosgd.preempt=off` on the kernel command line | No watchdog: compiled programs are not stopped by signals. |
| `rosgd.preempt=trace` | Each way out is reported on the console. |
| `rosgd.park=off` | No parking. |
| `rosgd.park=<cs>` | Park a task that has not polled for this many centiseconds (50 by default). |
| `*PreemptStats` | The signals sent and those that stopped a program, the ways out taken, and why a signal did nothing. |
| `*WimpStats` | Each task's null events, redraws and parks, and which tasks are parked now. |
