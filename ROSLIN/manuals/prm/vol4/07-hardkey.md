# The hardware key

## Introduction and Overview

A FIDO2 hardware key can guard a ROSLIN machine. With a key enrolled, Home is a LUKS2 encrypted volume that opens only with the key, its PIN and a touch, or with a recovery code. The screen locks, and opens again only with the key. The keyring opens with the same answer that unlocks the screen. A machine with no key enrolled starts, blanks and wakes exactly as a machine without any of this.

| Part | What it is |
|---|---|
| `roslin-hardkey` (`apps/hardkey`) | The helper: the only program that talks to the key, over libfido2, and to the volume, over libcryptsetup |
| `!Unlock` (`apps/unlock`) | The start-up prompt's one task, on a `wimpd` started with `--unlock` |
| The lock screen | A rule in `wimpd` (`wimpd/locker.h`), with the helper beside it |
| `!HardKey` (`apps/hardkey/hardkeyapp.cpp`) | The desktop application, which enrols a key, changes the PIN, makes a new recovery code and removes a key |

No program but the helper talks to the key. The others exchange lines with the helper, and the helper's lines never contain a PIN.

## Technical details

### Terms

| Term | Meaning |
|---|---|
| Key | A CTAP2 security key with a PIN, a touch and the `hmac-secret` extension |
| Protected Home | A home partition whose first six bytes are LUKS's magic |
| Credential | A credential made on the key for the relying party `io.systemd.cryptsetup`, recorded in a LUKS2 token of type `systemd-fido2` as systemd-cryptenroll writes it |
| Recovery code | 32 characters of `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, 160 bits, shown in eight groups of four; the passphrase of keyslot 0 |
| Recovery key | A key pair made with each recovery code, its private half sealed under the code, kept in a LUKS2 token of type `roslin-recovery` |

Every assertion asks the key for two outputs at once: one for the volume, which never leaves the helper after the start except as the passphrase given to libcryptsetup, and one for the keyring.

### The start of a protected Home

```mermaid
sequenceDiagram
    participant I as roslin-init
    participant U as Unlock task
    participant H as roslin-hardkey
    I->>U: start on wimpd --unlock
    I->>H: open DEV, --ui
    H->>U: SAY and ASK pin
    U->>H: the PIN
    H->>H: touch, open the volume
    H->>U: DONE 0
    H->>I: keyring line
    I->>I: mount Home
```

*Opening a protected Home*

roslin-init does not mount a protected Home immediately. It starts the firewall, the control shell and the network first, then draws the prompt, which is a `wimpd --unlock` whose one task is !Unlock, with the helper on the other end of a socket pair. !Unlock's box reads "Insert your key, type its PIN, and touch it." with a PIN field, Recovery code, Power off and Open. A recovery code may be typed in the PIN's field. The helper asks again after a wrong PIN, a missed touch or a key that is not enrolled. Once Home is open, the helper gives roslin-init the keyring's answer, which roslin-init passes to the keyring's keeper. roslin-init then mounts Home. A protected Home is never replaced by an empty one.

`roslin.unlock=console` on the kernel command line asks on the console instead.

### Protecting a Home

A plain Home is protected from !HardKey's Enrol a hardware key, or from the control shell by `ros hardkey encrypt-home [DIR [--make-backup]]`. Both run `roslin-hardkey protect`, which refuses with a message, changing nothing, at the first check that fails: the machine must be on the mains where it has a battery, Home's file system must record no error, and Home must have 64 MiB free. It creates the credential with two touches, creates the recovery code and shows it until it is copied, checks or makes a copy of Home if a folder is given, creates a detached LUKS2 header in Home, writes the mark `/esp/HARDKEY.ENC` and asks for a restart. At the next start the helper checks the answer against the header, makes the file system 32 MiB smaller, and encrypts Home in place with its progress on the prompt. A start that stops before the header is written to the partition leaves Home plain, and one interrupted after that continues the encryption at the next start.

### The lock screen

```mermaid
flowchart TD
    O(Open)
    D(Dark)
    L(Locked)
    B(Busy)
    O -->|blanks| D
    D -->|input in 30 s| O
    D -->|30 s pass| L
    O -->|ros lock, lid, key out| L
    L -->|Return with a PIN| B
    B -->|NO| L
    B -->|OK| O
```

*The lock screen*

roslin-init starts `roslin-hardkey lock` for each `wimpd` of a protected Home and gives `wimpd` its end of a socket pair as `ROSLIN_LOCK_FD`. The helper sends `READY N`, the number of keys enrolled, and `wimpd` locks only when N is 1 or more.

| What locks | When |
|---|---|
| The blanker | 30 s after the screen went dark for lack of input, if it is still dark and `lock blank` is on |
| `ros lock`, the lid, the Task Manager's Lock the screen, Ctrl-Alt-L | Immediately (roslin-init and the Task Manager send `wimpd` SIGURG) |
| The key taken out | When the helper sends `REMOVED` and `lock key` is on |

While locked, `wimpd` composes only the backdrop and a box titled "Locked" with a PIN field. No window, icon bar, menu or task's pointer is drawn, no task's surface is published, and every key, click and move is sent to the box. A task's move of the pointer is refused. Return sends the PIN to the helper and wipes `wimpd`'s copy. The helper allows one try every 2 s, and checks the key's answer against Home's keyslot without opening anything. A key with 3 tries or fewer left is not asked, and the box says to use the recovery code. Only the helper's `OK` unlocks. If the helper exits while the screen is locked, the screen stays locked.

`lock blank on|off` and `lock key on|off` are lines of !Appearance's choices file, and both are on by default. `wimpd` writes the lock's state to `$ROSLIN_LOCK_STATE` (`/run/roslin/lock`) as `NAME VALUE` lines: `state`, `why`, `keys`, `helper`, `onblank`, `onkey`, `taken`, `busy` and `say`. The Task Manager reads its line `keys` to shade Lock the screen when no key is enrolled.

### !HardKey

!HardKey's window shows whether Home is protected, which keys are enrolled, the key plugged in now, and whether the keyring has a recovery. Its workflows:

| Workflow | Steps |
|---|---|
| Enrol a hardware key... | What it does and how long it takes; insert the key; the PIN (set one for a key with none, at least the larger of the key's minimum and 6, at most 63); two touches; the recovery code until it is copied, with Print; a copy of Home, or none; restart now or later. Refused on a protected Home: a second key is enrolled only when ROSLIN is installed |
| Change PIN... | The current PIN and the new |
| New recovery code... | A key's PIN and touch, or the old code; the new code shown until copied |
| Remove a key... | Which key; the other key's PIN, or the recovery code. The last key can be removed only with the code. It says first that a removed key cannot be replaced until ROSLIN is installed again |

!HardKey talks to `roslin-hardkey serve` on a socket pair that roslin-init gives it as `ROSLIN_HARDKEY_FD`. The key's device is root's alone, so a !HardKey started without that socket asks the keyring's keeper to have roslin-init start it again with one (`HARDKEYAPP`). If the keeper cannot, or if the desktop runs as root, !HardKey starts the helper itself.

### Files

| File | What it holds |
|---|---|
| Home's LUKS2 header | Keyslot 0 (the recovery code), a keyslot and token for each key (two at most), and the recovery token |
| `/esp/HARDKEY.ENC` | The mark: `encrypt-home DEVICE` |
| `/home/.roslin/hardkey-encrypt.luks` | The detached header between the two parts of an encryption |
| `/run/roslin/lock` | The lock's state |
| `/run/roslin/hardkey-why` | Why the last encryption did not go ahead |

## The helper's lines

### `SAY`

**Syntax**

`SAY WORDS`

**Use**

Sent by the helper to !Unlock, !HardKey, !Keyring or `wimpd`, with words to show.

### `ASK`

**Syntax**

`ASK pin TEXT`, `ASK code TEXT`, `ASK copied TEXT`

**Answer**

A line giving the PIN, the code, or that the code is copied.

**Use**

Sent by the helper to !Unlock (`--ui`) and !HardKey. The task wipes its copy of an answer once it has sent it.

### `SHOW`

**Syntax**

`SHOW CODE`

**Use**

Gives a recovery code to show until `ASK copied` is answered. It is never written to a file.

### `DONE`

**Syntax**

`DONE STATUS`

**Use**

Marks the end of a command: 0 done, 1 not done (the reason was given), 2 used wrongly.

### `READY`

**Syntax**

`READY N`

**Use**

Sent by the lock helper to `wimpd` to say that N keys are enrolled. `wimpd` locks only when N is 1 or more.

### `unlock`

**Syntax**

`unlock PIN`, `locked`

**Answer**

`OK`, `NO`, or `SAY` and words

**Use**

Sent by `wimpd` to the lock helper, either to check a PIN or a recovery code, or to report that the screen has locked, which the helper passes to the keyring's keeper as `LOCK`.

### `REMOVED`

**Syntax**

`REMOVED`

**Use**

Sent by the lock helper to `wimpd` when a key has been removed. The helper checks once a second.

### `info`

**Syntax**

`info`, `wizard`, `pin-change`, `keys`, `enrol`, `remove N`, `pin`, `code`

**Answer**

`SAY`, `ASK`, `SHOW`, `KEY`, `INFO`, `STEP`, `FAIL` and `DISC` lines, then `DONE STATUS`

**Use**

!HardKey's and !Keyring's requests to `roslin-hardkey serve`. Answers within a request are lines such as `pin PIN`, `next`, `retry`, `copied`, `copy DIR` and `restart`. The wizard's steps are `checks`, `key`, `pin` or `newpin`, `touch1`, `touch2`, `code`, `copy`, `prepare` and `summary`.

## Application notes

### The helper's commands

| Command | What it does |
|---|---|
| `keys` | Each FIDO device present, and whether it is suitable |
| `format DEV` | Creates a LUKS2 volume on DEV, destroying its contents |
| `enrol DEV` | Adds a key, after the recovery code or an enrolled key's PIN and touch. Two keys at most |
| `open DEV NAME` | Opens DEV as `/dev/mapper/NAME` |
| `tokens DEV` | The keys enrolled |
| `remove DEV N` | Removes key N |
| `pin` | Changes the PIN of the key plugged in |
| `code DEV` | Makes a new recovery code and recovery key; older codes' keyslots are removed |
| `protect DEV`, `encrypt-home DEV NAME` | The two parts of protecting a Home in use |
| `serve --home DEV`, or `none` or `auto` | !HardKey's helper |
| `lock --home DEV [--link FD]` | The lock screen's helper |
| `close NAME` | Closes a volume |

The helper waits 30000 ms for a touch by default (`--timeout MS`). The exit status is 0 when done, 1 when not done and 2 when used wrongly.

### The control shell

| Command | What it does |
|---|---|
| `ros lock` | Locks the screen when a key is enrolled; otherwise reports that none is |
| `ros lock status` | Prints `/run/roslin/lock` |
| `ros hardkey encrypt-home [DIR [--make-backup]]` | Protects the Home in use |

### Limits

- Two keys on a volume.
- The lock box takes printable ASCII characters only, up to 64.
- The kernel does not suspend, so sleep is not handled.
- The desktop runs as a user of its own and the key's device is root's alone, so a desktop program cannot talk to the key. If the desktop is made to run as root (`roslin.desktop=root` on the kernel command line), only convention keeps other programs from it.
- The system and EFI partitions stay plain, and the boot chain is not measured or signed.
