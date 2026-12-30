# Messages

## Introduction and Overview

Tasks communicate with Wimp messages, which are blocks of up to 256 bytes that one task sends and `wimpd` delivers as event 17, 18 or 19. ROSLIN keeps RISC OS's messages, their numbers and their layouts, so that programs written for RISC OS and ROSLIN's own programs can exchange data, quit together and answer help. This chapter describes the messages that ROSLIN's own programs send and answer, and where ROSLIN differs. Later chapters describe the messages of particular programs: the Filer, the Task Manager, !Help, TaskWindow, Throwback and the ColourPicker.

A message is sent with `wimp_send_message()` (Wimp_SendMessage) and received from `wimp_poll()`. The chapter *The Wimp protocol* describes how `wimpd` carries it.

## Technical details

### The message block

```
struct wd_message {
    int32_t size;                       /* bytes, header included, multiple of 4, <= 256 */
    int32_t sender, my_ref, your_ref;
    uint32_t action;
    uint8_t data[236];
};
```

| Offset | Field | Meaning |
|---|---|---|
| +0 | `size` | The length in bytes, a multiple of 4, from 20 to 256 |
| +4 | `sender` | The sending task; set by the Wimp |
| +8 | `my_ref` | This message's reference; set by the Wimp |
| +12 | `your_ref` | The reference of the message this answers, or 0 |
| +16 | `action` | The message number |
| +20 | `data` | The message's data |

In this chapter offsets are given from the start of the block, as the PRMs give them, so the first word of data is +20.

### Reasons and references

| Reason | Value | Meaning |
|---|---|---|
| `WR_MESSAGE` | 17 | A message; no answer is expected |
| `WR_MESSAGE_RECORDED` | 18 | A recorded message: it returns to the sender as reason 19 if no task answers it |
| `WR_MESSAGE_ACK` | 19 | An acknowledgement, or a recorded message returned |

A task answers a message by sending one whose `your_ref` is the first one's `my_ref`, or acknowledges it by sending it back with reason 19 and `your_ref` set. Either stops a recorded message from returning. A recorded message that its receiver leaves unread for 3 s, or that the receiver polls past without answering, is passed to the next task of a broadcast, or returns to the sender.

The destination is a task handle, a window handle (whose owner receives the message), -2 with an icon bar icon, an open menu's handle (`WD_MENU_HANDLE` plus its level), or 0 for every task. A broadcast is sent to the tasks in turn, and a recorded broadcast stops at the first task that answers it.

### File names

Messages that carry a file name hold it from +44, ended by a zero byte. A ROSLIN program sends and receives Linux paths. `wimp_poll()` converts the name in DataSaveAck, DataLoad, DataLoadAck, DataOpen and PrintTypeOdd to a Linux path whatever the sender supplied, and the SWI layer converts it to a RISC OS name, such as `HostFS::Home.$.Documents.Note`, for a program written for RISC OS. A program written for ROSLIN therefore does not need to know which kind of program it is talking to.

### Wimp$Scrap

A transfer that cannot be made by memory uses a scrap file. Declaritive uses a separate file for each process, `$TMPDIR/roslin-scrap-PID` (or under `/tmp`), so that two transfers in different tasks do not collide.

## The data transfer protocol

### Saving to another task

```mermaid
sequenceDiagram
    participant S as Sender
    participant W as wimpd
    participant R as Receiver
    S->>W: DataSave
    W->>R: DataSave
    R->>S: DataSaveAck with a path
    S->>S: write the file
    S->>R: DataLoad
    R->>S: DataLoadAck
```

*A save to another task through a file*

1. A save box's icon is dragged to another task's window or icon. When the drag ends, the sender sends Message_DataSave to the window or icon under the pointer, with the estimated size, the file type and a leaf name.
2. The receiver answers with Message_DataSaveAck, giving the path to save to. A receiver that saves the data only for itself gives `<Wimp$Scrap>` and an estimated size of -1.
3. The sender saves the file there and sends Message_DataLoad, recorded.
4. The receiver loads the file and answers with Message_DataLoadAck.

### Saving by memory

```mermaid
sequenceDiagram
    participant S as Sender
    participant W as wimpd
    participant R as Receiver
    S->>R: DataSave
    R->>S: RAMFetch, buffer and length
    S->>W: WD_TRANSFER_BLOCK
    S->>R: RAMTransmit
    R->>W: WD_TRANSFER_TAKE
    Note over R: repeated until a short block
```

*A save by memory transfer*

A receiver that can take the data into memory answers Message_DataSave with Message_RAMFetch, recorded, instead of DataSaveAck. The RAMFetch names a buffer and its length. The sender writes up to that many bytes to the buffer, in one part or several, and answers with Message_RAMTransmit, giving the number written. If it filled the buffer, more is to come, so the RAMTransmit is recorded and the receiver asks again with another RAMFetch. A RAMTransmit with fewer bytes than the buffer holds is the last.

If the first RAMFetch returns unanswered, the sender cannot transfer by memory, and the receiver falls back to DataSaveAck and the scrap file. If a later one returns, the transfer has failed.

On ROSLIN the tasks are separate processes, so the buffer is named by a number that libriscos assigns, and the bytes pass through `wimpd`, which allows only the task that was sent the RAMFetch to write to that buffer. A ROSLIN program uses `wimp_ram_fetch()` and `wimp_ram_transmit()`, and the bytes are in the receiver's buffer by the time its poll returns the RAMTransmit. A program written for RISC OS uses Wimp_SendMessage and Wimp_TransferBlock with its own addresses, as on RISC OS.

### Loading a file

A file dragged from a Filer viewer to a task's window or icon arrives as Message_DataLoad, recorded. The receiver loads it and answers with Message_DataLoadAck. A double click on a file in a viewer is broadcast as Message_DataOpen, recorded. A task that loads files of that type answers with DataLoadAck and loads it. If no task answers, the Filer runs the file by its type.

### The clipboard

Declaritive runs the RISC OS clipboard protocol for every Declaritive window:

1. A task that takes the clipboard broadcasts Message_ClaimEntity with flag bit 2 (the clipboard). Every other task that held the clipboard releases it.
2. A task that wants to paste broadcasts Message_DataRequest, recorded, naming the window to paste into and the file types it accepts.
3. The holder answers as for a save: Message_DataSave with the data's type, then Message_DataLoad of the file it wrote.
4. If the DataRequest returns unanswered, there is nothing to paste.

A task that has taken the clipboard also broadcasts `RO_MSG_CLIPBOARD_OFFER`, which lists the types it can give. !Clipboard, which starts with the desktop, answers by asking for a copy, so that what was copied can still be pasted after the program that copied it has ended. A program that does not use Declaritive has the same protocol from the `ro_clip_` calls of `libriscos/riscos_clip.h`.

## The messages

### `Message_Quit` (&0)

**Message block**

No data.

**Use**

Tells a task to end. It is broadcast at the end of a shutdown, or sent to one task when the Task Manager's Quit is chosen for it. A task receives it whatever its message list says. A task should end without asking, because it has already had the chance to object with Message_PreQuit.

**Related messages**

Message_PreQuit

### `Message_DataSave` (&1)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The destination window |
| +24 | The destination icon |
| +28, +32 | The destination's x and y |
| +36 | The estimated size in bytes |
| +40 | The file type |
| +44 | The proposed leaf name |

**Use**

The first message of a save to another task. Declaritive passes another task's save to one of its windows on to the program as a drop event carrying the data.

**Related messages**

Message_DataSaveAck, Message_RAMFetch

### `Message_DataSaveAck` (&2)

**Message block**

As Message_DataSave, with the estimated size -1 if the file is not safe (a scrap file), and at +44 the full path to save to.

**Use**

The receiver's answer to Message_DataSave. The Filer answers a save to a viewer or disc icon with the path in that directory, adding a `,xxx` suffix where the name does not give the type.

**Related messages**

Message_DataSave, Message_DataLoad

### `Message_DataLoad` (&3)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The destination window |
| +24 | The destination icon |
| +28, +32 | The destination's x and y |
| +36 | The file's size |
| +40 | The file type |
| +44 | The file's path |

**Use**

Asks the receiver to load a file. Sent recorded, after a save or for a file dragged from the Filer.

**Related messages**

Message_DataLoadAck

### `Message_DataLoadAck` (&4)

**Message block**

As Message_DataLoad.

**Use**

The receiver has loaded the file. It also claims a Message_DataOpen.

### `Message_DataOpen` (&5)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The viewer's window |
| +24 | -1 |
| +28, +32 | The screen position of the object's centre |
| +36 | 0 |
| +40 | The file type |
| +44 | The file's path |

**Use**

Broadcast, recorded, by the Filer for a double click on a file or application. A task that loads files of that type answers with Message_DataLoadAck and loads the file. With Shift held, the type is &FFF, so that an editor loads the file as text, unless an application has set `Alias$@EditType_XXX` for the type.

**Related messages**

Message_DataLoadAck

### `Message_RAMFetch` (&6)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The buffer |
| +24 | Its length in bytes |

**Use**

Asks the sender of a DataSave or a RAMTransmit to put data in the buffer. On ROSLIN the buffer word is a number that libriscos assigns for a ROSLIN task, or the program's own address for a program written for RISC OS. `wimpd` grants the task that receives it, and no other, the right to write to it. A buffer may be at most 16 MB.

**Related messages**

Message_RAMTransmit

### `Message_RAMTransmit` (&7)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The buffer, from the RAMFetch |
| +24 | The number of bytes written |

**Use**

The sender's answer to Message_RAMFetch. Recorded if the buffer was filled.

### `Message_PreQuit` (&8)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags: bit 0 set means only this task is to quit; clear means the desktop is shutting down |

**Use**

Sent, recorded, by the Task Manager before a shutdown (broadcast) or before quitting one task. A task with unsaved data objects by acknowledging the message, and asks what to do with the data. `unsaved_ask()` does both (see the chapter *The Wimp calls*). If it then wants the shutdown to continue, it calls `wimp_answer_shutdown()`, which broadcasts `MSG_SHUTDOWN_GO_ON`, or `MSG_SHUTDOWN_STOPPED` if the user chose Cancel (see the chapter *Desktop tasks*). `unsaved_ask()` does this too. A program written for RISC OS presses Ctrl-Shift-F12 (&1FC) with Wimp_ProcessKey instead, which the Task Manager takes as a hot key. A task that does not object ignores the message.

**Related messages**

Message_Quit, Message_Shutdown

### `Message_Shutdown` (&E)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags, 0 |

**Use**

Broadcast before a TaskManager_Shutdown whose flags have bit 3 set.

### `Message_ClaimEntity` (&F)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags: bit 2 the clipboard |

**Use**

Broadcast by a task that takes the clipboard. Other tasks that held it release it.

### `Message_DataRequest` (&10)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The window to paste into |
| +24 | The icon |
| +28, +32 | The position |
| +36 | Flags: bit 2 the clipboard |
| +40 | The file types accepted, ended by -1 |

**Use**

Broadcast, recorded, to paste. The holder of the clipboard answers with Message_DataSave.

### `Message_HelpRequest` (&502)

**Message block**

| Offset | Contents |
|---|---|
| +20, +24 | The pointer's x and y |
| +28 | The buttons |
| +32 | The window |
| +36 | The icon |

**Use**

Sent, recorded, by !Help to the window or icon bar icon under the pointer. The data is `wimp_get_pointer_info()`'s block. Because icons are the task's own, the receiving task's libriscos fills in the icon under the pointer for one of its own windows. See the chapter *Interactive help*.

**Related messages**

Message_HelpReply

### `Message_HelpReply` (&503)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The help text, ended by a zero byte |

**Use**

The answer to Message_HelpRequest; `your_ref` is the request's `my_ref`.

### `Message_HelpEnable` (&504)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags: bit 0 disable help, bit 1 read the settings again |

### `Message_MenuWarning` (&400C0)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The submenu |
| +24, +28 | Where to open it |
| +32 | The selections leading to it, ended by -1 |

**Use**

Sent by `wimpd` when the pointer reaches the arrow of an item whose flags ask for a warning. The task opens the submenu with `wimp_create_sub_menu()` or `wimp_create_sub_window()`. In a C task, `wimp_menu_warning_sub()` returns the submenu's block, whereas a program written for RISC OS finds its own block's address at +20.

### `Message_ModeChange` (&400C1)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The screen's new width in OS units |
| +24 | Its new height |

**Use**

Broadcast by `wimpd` after the screen's mode has changed. RISC OS's message has no data. The size is specific to ROSLIN, and a program written for RISC OS ignores it. libriscos accepts the size only from sender 0.

### `Message_TaskInitialise` (&400C2)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The current active object, 0 |
| +24 | The memory size, 0 |
| +28 | The task's name |

**Use**

Broadcast as a task starts, with the new task as its sender.

### `Message_TaskCloseDown` (&400C3)

**Message block**

No data.

**Use**

Broadcast as a task ends, with the ending task as its sender.

### `Message_MenusDeleted` (&400C9)

**Message block**

| Offset | Contents |
|---|---|
| +20 | 0 |

**Use**

Sent by `wimpd` to the menu's owner when the menus close without a choice: a click outside, Escape, SELECT on a shaded item, a mode change, or another task's menu. RISC OS supplies the menu's address, but ROSLIN supplies 0.

### `Message_WimpThemeChanged` (&53D00)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The theme's name, 64 bytes |

**Use**

Specific to ROSLIN. Broadcast by `wimpd` when the theme or the look changes. libriscos loads the look again when it comes from sender 0, and Declaritive lays its windows out again. A program that measures text should measure it again.

### `MSG_TASKMANAGER_SHUTDOWN` (&53D40)

**Message block**

| Offset | Contents |
|---|---|
| +20 | TaskManager_Shutdown's flags |

**Use**

Specific to ROSLIN. `taskmanager_shutdown()` sends it to !TaskManager, which runs the shutdown.

### `MSG_TASKMANAGER_OPEN` (&53D41)

**Message block**

No data.

**Use**

Specific to ROSLIN. Sent by `wimpd`, from task 0, to the task named "Task Manager" when Ctrl-Alt-Escape is pressed. The Task Manager opens its task display.

### `MSG_LANGUAGE_CHANGED` (&53D45)

**Message block**

No data.

**Use**

Specific to ROSLIN. Broadcast by !Language when the spelling and grammar setting or the user's own words have changed. libriscos gives it to the checker of `libriscos/riscos_lang.h`.

### `RO_MSG_CLIPBOARD_OFFER` (&53D70)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags: `RO_CLIP_SECRET` (1), `RO_CLIP_TRANSIENT` (2) or `RO_CLIP_RESTORED` (4) |
| +24 | The number of types, at most 40 |
| +28 | The types, a word each, then the name of the program that offers them |

**Use**

Specific to ROSLIN. Broadcast after Message_ClaimEntity by a task that has taken the clipboard. A secret offer, such as a password, is not copied or shown by !Clipboard. A transient one is not kept in its history. A restored one is an earlier item, offered again by !Clipboard. `ro_clip_read_offer()` reads the message.

**Related messages**

Message_ClaimEntity, Message_DataRequest

### `RO_MSG_CLIPBOARD_QUERY` (&53D71)

**Message block**

From +20, a string ended by a zero.

**Use**

Specific to ROSLIN. Sent to !Clipboard to ask about its history, or to change it. Items are numbered from 1.

| String | Action |
|---|---|
| `state` | Gives the number of items, their size, the holder's name and the state of !Clipboard's windows |
| `item N` | Describes item N: pinned or not, flags, source, types, time and its line in the window |
| `restore N` | Puts item N on the clipboard again |
| `pin N`, `unpin N` | Pins item N, or lets it go |
| `delete N` | Deletes item N |
| `clear` | Deletes every item that is not pinned |
| `clear all` | Deletes every item, and gives up the clipboard if !Clipboard holds it |

**Related messages**

RO_MSG_CLIPBOARD_REPLY

### `RO_MSG_CLIPBOARD_REPLY` (&53D72)

**Message block**

From +20, strings, each ended by a zero.

**Use**

Specific to ROSLIN. !Clipboard's answer to RO_MSG_CLIPBOARD_QUERY. An action done gives `ok`, and a failure a string that starts `error`.

**Related messages**

RO_MSG_CLIPBOARD_QUERY

### `RO_MSG_CLIPBOARD_SHOW` (&53D73)

**Use**

Specific to ROSLIN. Asks !Clipboard to open its history window. `wimpd` sends it for Ctrl-Shift-V.

### `Message_PrintFile` (&80140)

**Use**

Broadcast, recorded, by !Printers in answer to Message_PrintSave or a DataSave to its icon. Another program may take the job by answering with Message_WillPrint, or with a DataLoad of a file it has made.

**Related messages**

Message_PrintSave, Message_WillPrint

### `Message_WillPrint` (&80141)

**Use**

Answers Message_PrintFile: the sender will print the file itself.

### `Message_PrintSave` (&80142)

**Use**

Sent by a program to !Printers to print a document, with the same block as Message_DataSave. If no other program takes the job, !Printers sends Message_PrintTypeOdd, then Message_DataSaveAck with a scratch file's name, and prints the file the program writes.

### `Message_PrintInit` (&80143)

**Use**

Broadcast by !Printers as it starts. Another printer manager that receives it quits.

### `Message_PrintError` (&80144)

**Use**

Answers a PrintSave when the default printer cannot be found.

### `Message_PrintTypeOdd` (&80145)

**Message block**

As Message_DataLoad, with the file's path at +44.

**Use**

Sent by !Printers to offer a file of a type it does not print itself. The program that knows the type answers with Message_PrintTypeKnown and prints it. If no program answers, !Printers runs `@PrintType_XXX`, where XXX is the type.

### `Message_PrintTypeKnown` (&80146)

**Use**

Answers Message_PrintTypeOdd.

### `Message_SetPrinter` (&80147)

**Use**

Broadcast by !Printers when the default printer or the paper changes.

### `Message_OLEFileChanged` (&80E1E)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags: 1 the contents changed, 0 the name changed |
| +24 | The session's handle |
| +28 | The file's name |

**Use**

Acorn OLE. Sent by the server whenever it saves the part, and the client then reads its file back.

### `Message_OLEOpenSession` (&80E21)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The server's name, 16 bytes |
| +36 | The client's window |
| +40, +44 | x and y |
| +48 | The format: 0 a new session's file, 1 the same offer again, 2 bring the session's window forward |
| +52 | The session's handle |
| +56 | The file type |
| +60 | The file's name |

**Use**

Broadcast by a client that wants part of its document edited in another program. If no program answers, the client starts the one that `OLEServer$Type_XXX` names (`-N Name -R command`) and offers the part again. The ROSAPPS programs are clients and servers.

### `Message_OLEOpenSessionAck` (&80E22)

**Use**

The server's answer to Message_OLEOpenSession, with the same block. The server then opens the file.

### `Message_OLECloseSession` (&80E23)

**Message block**

| Offset | Contents |
|---|---|
| +20 | 0 |
| +24 | The session's handle |

**Use**

Sent by either side when it has finished with the session.

## Application notes

### Shutting down

```mermaid
sequenceDiagram
    participant M as Task Manager
    participant T as Tasks
    participant W as wimpd
    M->>T: PreQuit, recorded
    alt a task objects
        T->>M: acknowledges
        T->>M: later Ctrl-Shift-F12
    else none objects
        T-->>M: PreQuit returns
    end
    M->>T: Quit, recorded
    M->>W: WD_SHUTDOWN
```

*A shutdown*

The Task Manager shuts the desktop down as RISC OS's does:

1. If the flags have bit 3 set, Message_Shutdown is broadcast first.
2. Unless the flags have bit 1 set, Message_PreQuit is broadcast as a recorded message. A task that objects acknowledges it, and the shutdown stops there. When that task is ready it broadcasts `MSG_SHUTDOWN_GO_ON`, or presses Ctrl-Shift-F12, and the PreQuit is broadcast again. If the user chose Cancel, it broadcasts `MSG_SHUTDOWN_STOPPED` and the shutdown is given up.
3. When the PreQuit returns unacknowledged, no task has objected, and Message_Quit is broadcast as a recorded message.
4. When the Quit returns, every task has received it. The Task Manager tells `wimpd`, which ends with the exit status the flags give (see the chapter *wimpd*).

A task that holds unsaved data must answer Message_PreQuit, and must end on Message_Quit.

### Answering a message in C

```
case WR_MESSAGE_RECORDED:
    if (ev.e.u.message.action == 8)                /* Message_PreQuit */
        unsaved_ask(&quit, &ev.e.u.message);       /* riscos_unsaved.h: left alone if all is saved */
    break;
```

### Traps

- A RAMFetch buffer must stay valid until the RAMTransmit or the returned RAMFetch arrives.
- File names over about 210 bytes do not fit a message. The Filer refuses to pass such a path to an application.
- Messages from sender 0 come from `wimpd`. libriscos trusts the theme and mode change messages only from sender 0.
