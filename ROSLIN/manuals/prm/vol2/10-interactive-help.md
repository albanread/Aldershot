# Interactive help

## Introduction and Overview

Interactive help is RISC OS's protocol by which !Help shows a short text about whatever the pointer is over. !Help asks the task that owns the window, icon or menu under the pointer, with Message_HelpRequest, and the task answers with Message_HelpReply carrying the text. ROSLIN keeps the protocol and its messages, so that a program written for RISC OS answers help as before.

ROSLIN's !Help is a Wimp task, `help`, written with Declaritive (`apps/help/help.cpp`). Declaritive answers help requests for every window declared with `help` texts, so most of ROSLIN's own programs need do nothing more. The Filer, the Task Manager, the icon bar gadgets and StrongHelp answer for themselves.

The desktop's other help is StrongHelp, which shows manuals, with a page about a word such as a `*` command, a SWI or a BBC BASIC keyword. This chapter describes the messages for both.

## Technical details

### How !Help asks

```mermaid
sequenceDiagram
    participant H as Help
    participant W as wimpd
    participant T as Owner
    H->>W: HelpRequest, recorded
    W->>T: HelpRequest
    alt the owner answers
        T->>H: HelpReply
    else nobody answers
        W-->>H: returned, reason 19
    end
```

*A help request*

Ten times a second, unless it is suspended, !Help reads the pointer with `wimp_get_pointer_info()`. If anything about it has changed (position, window, icon or buttons):

1. Over a window's furniture (icon -2 to -14) it shows its own text for the part.
2. Over the desktop's background (window -1) it shows nothing.
3. Otherwise it sends Message_HelpRequest, recorded, to the window's owner, or for the icon bar (window -2) to the icon's owner. An open menu is a window with a menu handle, and its item an icon, and `wimpd` delivers the request to the menu's owner.

Only one request is outstanding at a time. A reply is shown only if its `your_ref` is the latest request's `my_ref`, so a reply that arrives after the pointer has moved is not shown. A request about an icon bar icon that nobody answers produces "This is the *name* icon.", using the owner's task name.

### Icons and the request

!Help cannot know another task's icons, because icons are kept in their task. It sends the icon that `wimp_get_pointer_info()` returns, which is -1 over another task's work area. When the request arrives, the receiving task's libriscos fills in the icon under the pointer before the task sees the message. A task therefore sees the icon number as it would on RISC OS.

### Help texts

A help text may contain GSTrans sequences and !Help's tokens. In GSTrans, `|M` is a new line, `|X` the control character X AND 31, `||` a bar, `<n>` the character with code n, and `<Var>` the value of a system variable. A carriage return or line feed is a new line, and other control characters are discarded.

| Token | Text |
|---|---|
| `\S` | "Click SELECT to " |
| `\A` | "Click ADJUST to " |
| `\R` | "Move the pointer right to " |
| `\T` | "This is the " |
| `\G` | "This option is greyed out because " |
| `\W` | "This window is " |
| `\D` | "Drag SELECT to " |
| `\d` | "Drag ADJUST to " |
| `\w` | "window" |
| `\s` | "SELECT" |
| `\a` | "ADJUST" |
| `\\` | A backslash |

### Help in Declaritive

Declaritive answers Message_HelpRequest from a node's `help` key, from the window's own `help` (for a gap between nodes), from the icon bar icon's `help`, and from each menu item's. A program declares the texts and does nothing at run time. The texts are read from the spec the window was created from.

### Suspending

The icon bar menu of !Help has Suspend and Quit. While suspended, !Help sends no requests and its icon is `lo!help`. Message_HelpEnable sets the state. Bit 0 of its first data word suspends help when set and resumes it when clear. Bit 1, read the settings again, is ignored, because !Help has no settings.

```
help [--closed]
```

!Help's window opens immediately, unless `--closed` is given. !Help is not in the default session. It runs when the session file names it or when a program starts it.

### StrongHelp and the manuals

`!StrongHlp` shows StrongHelp manuals, files of type &3D6. `!Manuals`, in the system's `Apps` directory, contains the manuals. Its `!Boot`, which the Filer runs, sets `Helpdata$Dir` to its `Root`. ROSLIN's own manuals are generated when ROSLIN is built: StarCmds from libriscos's command table, SWIs from its SWI tables, and BASICKeys checked against the interpreter's keyword table. RISC OS 5.30's own thirteen manuals are included unchanged. A SWI's page in ROSLIN's SWIs manual states whether ROSLIN answers it and links to RISC OS's page.

A program asks StrongHelp for a word with Help_Word. StrongED does so for F1, with the mode's HelpPath. If StrongHelp is not running, the message returns, and the sender may start StrongHelp with `Run <StrongHelp$Dir>.!Run -lookup path word`, using `StrongHelp$BootDir` if StrongHelp has not yet run.

In a manual a word is found by these rules in turn, without regard to case: an entry of that name; a redirection `word>target`; a directory whose name starts the word (`OS_File` is `File` in `OS_`); a letter directory such as `[a-f]`. The characters `! [ ] \ < > . $ % & ? # :` in a word are written `!x` and two hex digits, so `CHR$` is `CHR!x24`.

## The messages

### `Message_HelpRequest` (&502)

**Message block**

| Offset | Contents |
|---|---|
| +20, +24 | The pointer's x and y |
| +28 | The buttons |
| +32 | The window handle; -2 for the icon bar; a menu handle for a menu |
| +36 | The icon handle |

**Use**

Sent, recorded, by !Help to the owner of what is under the pointer. The block is 40 bytes. The owner answers with Message_HelpReply. For a menu, the owner finds the item with `wimp_get_menu_state()` with flags 1.

**Related messages**

Message_HelpReply

### `Message_HelpReply` (&503)

**Message block**

| Offset | Contents |
|---|---|
| +20 | The help text, terminated by a zero byte or the end of the message |

**Use**

The answer to Message_HelpRequest, with `your_ref` the request's `my_ref`. The text may contain GSTrans sequences and !Help's tokens. Declaritive's replies contain at most 235 characters.

### `Message_HelpEnable` (&504)

**Message block**

| Offset | Contents |
|---|---|
| +20 | Flags: bit 0 set suspends help, clear resumes; bit 1 read the settings again |

**Use**

Turns !Help off and on.

### `Help_Word` (&43B00)

**Message block**

| Offset | Contents |
|---|---|
| +20 | `Help_Word path word`, or `Help_Search path word`, terminated by a control character |

**Use**

StrongHelp's message. Asks StrongHelp to show the page for `word`, looking in the manuals `path` names in order (a comma-separated list; a trailing comma means every other manual too). StrongHelp acknowledges a message from another task, so the sender knows it is running. `Help_Search` opens StrongHelp's Search window instead.

**Related messages**

Help_NotFound

### `Help_NotFound` (&43B01)

**Use**

Sent, recorded, by StrongHelp to the sender of a Help_Word whose word it did not find. If that returns, StrongHelp reports "No help found on" the word.

## Application notes

### Answering help in C

```
case WR_MESSAGE_RECORDED:
    if (ev.e.u.message.action == MSG_HELP_REQUEST) {
        wimp_message r = ev.e.u.message;
        int32_t icon;
        memcpy(&icon, r.data + 16, 4);              /* +36 */
        const char *text = icon == 0 ? "\\Sstart." : "\\TExample \\w.";
        snprintf((char *)r.data, sizeof r.data, "%s", text);
        r.size = (int32_t)((20 + strlen(text) + 1 + 3) & ~3u);
        r.your_ref = r.my_ref;
        r.action = MSG_HELP_REPLY;
        wimp_send_message(WR_MESSAGE, &r, r.sender, 0);
    }
    break;
```

### Traps

- Answer only with Message_HelpReply, because a request that is only acknowledged leaves !Help with no text and no fallback.
- Keep texts short. A message has 236 bytes of data.
- A program written with Declaritive gives each node a `help` key and need not handle the message at all.
