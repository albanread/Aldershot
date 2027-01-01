# M17 The hardware key, the protected Home and the lock screen

This component lets a FIDO2 hardware key guard a ROSLIN machine. With a key enrolled, the user's home partition is a LUKS2 encrypted volume that opens only with the key, its PIN and a touch, or with a recovery code. The screen locks, and opens again only with the key. The [keyring](../glossary.md#k) opens with the same answer that unlocks the screen. A machine with no key enrolled starts, blanks and wakes exactly as a machine without this component.

## 1. Purpose

This document specifies the key's helper, the start-up prompt, the lock screen in wimpd, the desktop application `!HardKey` and the ways a Home is made protected. It covers these sources:

| Source | What it holds |
|---|---|
| `apps/hardkey/hardkey.c` | `roslin-hardkey`, the helper: the only program that talks to the key. Its commands, the `--ui` line protocol, the wizard, the lock screen's helper and the keyring's link |
| `apps/hardkey/hk_fido.c`, `apps/hardkey/hk_fido.h` | What the helper asks of a key, over libfido2: the check of its information, a credential, an assertion with one or two salts, words for each error, base64 |
| `apps/hardkey/hk_luks.c`, `apps/hardkey/hk_luks.h` | The LUKS2 side, over libcryptsetup: format, add, check, remove, open, the recovery code and the recovery key, and encryption in place |
| `apps/hardkey/hk_udev.c`, `apps/hardkey/libudev.h` | The dozen libudev calls libfido2 makes, answered from sysfs, since ROSLIN has no udev |
| `apps/hardkey/hardkeyapp.cpp` | `!HardKey`, the desktop application |
| `apps/unlock/unlock.cpp` | `!Unlock`, the start-up prompt's one task |
| `wimpd/locker.h` | The lock screen's rule, with no clock of its own |
| `init/luks_home.h` | roslin-init's questions about Home: LUKS or not, to be made, marked for encryption; the control shell's host key |
| `tools/build-hardkey-deps.sh`, `tools/hardkey.pin`, `tools/get-hardkey-src.sh` | The pinned libraries and their build |
| `tests/softfido/` | A software FIDO2 key on the kernel's uhid device, for the tests |

The component meets the [security requirements](../01-high-level-design.md#35-security) of the high-level design, and adds HLD-R29 and HLD-R30.

## 2. Context

The helper is started by [roslin-init](../key/K12-init.md) in three roles: for the start-up prompt, for each wimpd of a protected Home, and for each `!Keyring` and `!HardKey`. The prompt and the lock box are drawn by [wimpd](../key/K01-wimpd.md). The keyring's [keeper](../glossary.md#k) is specified in [network settings and the Keyring](M03-network-keyring.md).

```mermaid
flowchart LR
    Init["roslin-init"]
    Open["roslin-hardkey open --ui"]
    Unlock["!Unlock on wimpd --unlock"]
    Lock["roslin-hardkey lock"]
    Wimpd["wimpd, the lock box"]
    Keeper["roslin-keyring"]
    Serve["roslin-hardkey serve"]
    App["!HardKey and !Keyring"]
    Key["FIDO2 key"]
    Disc["Home: LUKS2 volume"]
    Init -- "socket pair" --> Open
    Init -- "socket pair" --> Unlock
    Open -- "SAY, ASK, DONE" --> Unlock
    Open --> Key
    Open --> Disc
    Init -- "fd 3 of wimpd" --> Lock
    Lock -- "READY, OK, NO, REMOVED" --> Wimpd
    Lock -- "the link" --> Keeper
    Init -- "fd 4" --> Serve
    Serve -- "lines" --> App
    Lock --> Key
    Serve --> Key
    Serve --> Disc
```

These terms are used throughout the document:

| Term | Meaning |
|---|---|
| Key | A CTAP2 security key with a PIN, user presence (a touch) and the `hmac-secret` extension. No maker or model is named in the code. |
| Protected Home | A home partition whose first six bytes are LUKS's magic, `LUKS` then 0xBA 0xBE (`roslin_luks_home()`). |
| Home to be made | A home partition that starts with the line `ROSLIN HOME TO BE MADE` (`ROSLIN_HOME_TO_BE_MADE`), written by `roslin-install --protected-home`. |
| Credential | A non-resident credential made on the key for the relying party `io.systemd.cryptsetup` (`HK_RP`). |
| Token | A LUKS2 token of type `systemd-fido2`, as systemd-cryptenroll writes it, holding a key's credential, the volume's salt, the relying party, the flags and the key's name (`roslin-name`). |
| Volume salt | One 32-byte salt per volume, shared by every enrolled key. One assertion that allows all the credentials opens the volume with one touch. |
| Slot passphrase | The base64 of a key's 32-byte `hmac-secret` output for the volume salt. It is the passphrase of that key's LUKS keyslot, which uses PBKDF2 at its fewest iterations. |
| Recovery code | 32 characters of `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, 160 bits, shown in eight groups of four. It is the passphrase of keyslot 0, which uses Argon2id. |
| Recovery key | An X25519 key pair made with each recovery code. Its private half is sealed with AES-256-GCM under a key that Argon2id makes from the code. Both halves are kept in a LUKS2 token of type `roslin-recovery`, which names no keyslot. |
| Keyring salt | SHA-256 of `ROSLIN keyring salt` and the volume salt. Every assertion asks the key for both outputs at once. The keyring's output leaves the helper; the volume's never does after the start. |
| Mark | The file `/esp/HARDKEY.ENC`, holding `encrypt-home DEVICE`, which asks the next start to encrypt a plain Home in place. |

## 3. Behaviour

### 3.1 The start of a protected Home

[The disc boot](../key/K12-init.md#82-the-disc-boot) finds the home partition and asks `init/luks_home.h` what it is. A plain Home with no mark is mounted as it always was, and nothing of this component runs or prints. Otherwise:

1. roslin-init moves a clock that starts earlier than the time kept on the EFI partition up to that time (`esp_time_floor()`), so that the prompt and e2fsck run with a plausible date.
2. It does not mount Home. It starts the firewall, the control shell where a key has been let in to it ([the remote shell](../02-security.md)), the network, the keys and lid, network time and the GPU's driver first.
3. The control shell uses the system's host key, `/roslin/ssh/ssh_host_ed25519_key`, when the image made one (`roslin_host_key()`), since Home's copy cannot be read yet.
4. With `roslin.control` and `roslin.testkey=PROGRAM,ARGS`, it starts the tests' software key.
5. It draws the prompt (section 3.2) until Home opens. The helper's verb is `open` for a protected Home, `first-start` for a Home to be made, and `encrypt-home` when the mark names this Home.
6. It mounts `/dev/mapper/roslin-home` on `/home`. A Home that opens but does not mount is checked once with `roslin-e2fsck -f -p` and tried again. If it still does not mount, the machine has no desktop (`roslin_machine_no_desktop()`). A protected Home is never replaced by a tmpfs.
7. It starts Wi-Fi and the rest of the start, as for a plain Home.

`init/machine.c` reads the helper's reason for a refused encryption from `/run/roslin/hardkey-why` and prints `roslin-init: home DEV was not encrypted: WHY It starts as it was`. A refused encryption that changed nothing (helper status 2) starts the plain Home.

### 3.2 The start-up prompt

`luks_prompt_drawn()` in `init/machine.c` runs one round of the prompt:

1. It starts `wimpd --unlock` with the Classic theme. That wimpd refuses `Wimp_StartTask`, starts nothing, and ends when its one task has gone.
2. It makes a socket pair. It starts `!Unlock` with one end as descriptor 3 and `ROSLIN_UNLOCK_FD=3`, and `roslin-hardkey VERB DEV roslin-home --ui --keyring-to 3` on the other end, through musl's loader in `/roslin/lib`.
3. `!Unlock` uses the descriptor only if its peer is process 1. Its box reads "Insert your key, type its PIN, and touch it." and has a PIN field, Recovery code, Power off and Open.
4. The helper's lines are `SAY WORDS`, `ASK pin TEXT` or `ASK code TEXT`, `SHOW CODE`, `ASK copied TEXT` and `DONE STATUS`. `!Unlock` shows the words, passes each answer as a line and wipes its copy. A recovery code may be typed in the PIN's field; the helper knows one by its form. What is typed in the Code field is always sent as a code.
5. Power off ends `!Unlock` with status 3, and roslin-init powers the machine off.
6. When wimpd or `!Unlock` is missing, or with `roslin.unlock=console`, the helper asks on the console.

`roslin-hardkey open` asks again after a wrong PIN, a missed touch or a key that is not enrolled. It never gives up unless `--tries` says so. Before it opens a volume whose LUKS2 record shows an encryption under way, it carries the encryption on to its end.

Once Home is open, the helper writes one line on the `--keyring-to` pipe: `SECRET N B64 L` (the key in keyslot N, its keyring output, the keyslots enrolled) or `CODE CODE` when the recovery code opened Home. roslin-init keeps the line in locked memory until the keeper starts, gives it to the keeper over the control socket and wipes it ([the keyring on a key machine](M03-network-keyring.md#314-the-keyring-on-a-machine-with-a-hardware-key)).

### 3.3 The first start of a Home to be made

`roslin-hardkey first-start DEV NAME` makes a protected Home:

1. It asks for the key, sets its PIN if it has none, and makes the credential with two touches.
2. It offers a second key, or to go on with one (`later`), and says that a second key cannot be enrolled after this.
3. It makes the recovery code and the recovery key, and shows the code with `SHOW` until the answer to `ASK copied`.
4. It makes the LUKS2 volume with the code in keyslot 0 and the key in the next keyslot with its token, opens it as `/dev/mapper/NAME`, and makes an ext4 in it with `/roslin/bin/roslin-mke2fs`.

### 3.3a Home made at install

`roslin-hardkey install-enrol --make-fd FD` enrols the keys for an install that has not yet written the disc. `!Install` starts it at its step 5, and `roslin-install --hardkey` starts it for a scripted install ([system utilities](M25-system-utilities.md#31-installs-steps)):

1. It reports the key plugged in, live (`KEY none`, `KEY found NAME`, `KEY bad WHY`), and waits for `next`.
2. It asks for the PIN, setting one if the key has none, then makes the credential and its secrets with two touches.
3. It offers a second key, or One key only (`later`). The page says that a second key cannot be enrolled once ROSLIN is installed. A key that holds the first key's credential is not taken (`KEY other`).
4. It makes the recovery code, and shows it with `SHOW` until the answer to `ASK copied`.
5. It writes `READY N` on FD and waits, holding the secrets in its own memory.
6. On `make DEV NAME`, it refuses a DEV that does not start with the line of a Home to be made. Otherwise it makes the LUKS2 volume as in section 3.3, with every key enrolled and the recovery key. It checks that each key's keyslot and the code's open, opens the volume as `/dev/mapper/NAME`, and answers `MADE /dev/mapper/NAME` or `FAIL WHY`.
7. On `close NAME`, it closes the volume, answers `CLOSED` and ends.

It ends, wiping what it holds, on `cancel`, when FD reaches its end, or once the volume is closed. `roslin-install` makes the ext4 inside the volume and copies Home to start with into it. If the volume cannot be made or filled, `roslin-install` zeroes Home's first 16 MiB and makes a plain ext4.

### 3.4 Protecting a Home in use

A plain Home is protected from the desktop by `!HardKey`'s Enrol a hardware key, or from the control shell by `ros hardkey encrypt-home [DIR [--make-backup]]`. Both run `roslin-hardkey protect`, which does these steps and refuses in words, with nothing changed, at the first that fails:

1. It checks that the machine runs on the mains where it has a battery, that Home's superblock records no error, and that Home has 64 MiB free.
2. It checks the key, sets its PIN if it has none, and makes the credential with two touches.
3. It makes the recovery code and the recovery key and shows the code until it is copied.
4. With a folder for a copy, it checks a copy of Home there file by file against `ROSLIN-home-backup.sums`, or makes one with `--make-backup`. With no folder it makes no copy.
5. It makes a detached LUKS2 header, `/home/.roslin/hardkey-encrypt.luks`, mode 0600, against a sparse stand-in of Home's size in `/tmp`. The header holds keyslot 0, the key's keyslot and token, and a data offset of 16 MiB. Home's partition is not touched.
6. It writes the mark and asks for a restart.

At the next start the helper `encrypt-home`:

1. reads the header from Home, mounted read-only without replaying its journal;
2. asks once for the PIN and a touch, or the recovery code, and checks the answer against the header without opening anything;
3. runs `roslin-e2fsck -f -p`, makes the file system 32 MiB smaller with `roslin-resize2fs`, sets up the encryption on the partition from the header, which moves the first data, and puts the header at the head of the partition (`hk_luks_encrypt_apply()`);
4. runs the encryption with its progress on the prompt (`hk_luks_encrypt_run()`);
5. opens Home, removes the detached header from it and takes the mark off.

A start that stops before step 3 changes nothing, and Home starts plain. A start cut off after step 3 is a protected Home's at the next start, and `open` carries the encryption on.

### 3.5 The lock screen

`wimpd/locker.h` holds the rule, and `wimpd/wimpd.cpp` gives it the input, the time and the helper's words.

```mermaid
stateDiagram-v2
    [*] --> Inert : no helper, or READY 0
    [*] --> Open : READY 1 or more
    Open --> Dark : the screen blanks for want of input
    Dark --> Open : input within 30 s
    Dark --> Locked : 30 s pass, lock blank on
    Open --> Locked : ros lock, Ctrl-Alt-L, the lid, WD_CTL_LOCK
    Open --> Locked : REMOVED, lock key on
    Locked --> Busy : Return with a PIN
    Busy --> Locked : NO
    Busy --> Open : OK
```

- roslin-init starts `roslin-hardkey lock --home DEV --link 3` for each wimpd of a protected Home, and gives wimpd the other end of a socket pair as descriptor 3, named by `ROSLIN_LOCK_FD`. wimpd takes the name out of its environment. With a plain Home, or for the restart box, wimpd has no helper.
- The helper says `READY N`, the number of keys enrolled. wimpd locks only when N is 1 or more. Otherwise the screen blanks and wakes as it does without this component, and `ros lock` says that no hardware key is enrolled.
- `ros lock`, the Task Manager's Lock the screen and the lid send wimpd `SIGURG`. Ctrl-Alt-L, wimpd's own key, locks too while a key is enrolled. With none it is an ordinary key for the task with the caret. A screen made dark by `ros blank` does not lock by itself.
- While locked, wimpd's scene is the backdrop and one box titled "Locked", with the lines "This machine is locked.", "Insert your key, type its PIN, and touch it." and "(Or type the recovery code.)" and a PIN field. No window, icon bar, menu or pointer of a task is drawn, and no surface is published to the presenter. Every key, click, wheel turn and pointer move goes to the box and is counted. The keys held when it locked are let go in the mirror, and a task's own move of the pointer is refused.
- A printable key adds to the PIN, up to 64 characters. Backspace and Delete take one off, Escape and Ctrl-U clear it. Return sends `unlock PIN` to the helper, wipes wimpd's copy and takes nothing more until the answer.
- The helper allows one try every 2 s. It makes an assertion with the PIN, a touch and a fresh challenge, and checks the `hmac-secret` output against Home's keyslot without opening anything (`hk_luks_check()`). A recovery code is checked against keyslot 0 the same way. A key with 3 tries or fewer left is not asked, and the box says "This key has only 3 tries left. Use the recovery code."
- Only `OK`, after wimpd sent a PIN, unlocks. If the helper goes while the screen is locked, the screen stays locked with "The key's helper has stopped. Restart the machine with its button."
- The helper looks at the FIDO devices once a second and says `REMOVED` when one has gone.
- When the screen locks, wimpd tells the helper `locked`, and the helper tells the keeper `LOCK`. The assertion that unlocks the screen also gives the keeper the keyring's output.

wimpd writes the lock's state to `$ROSLIN_LOCK_STATE` (`/run/roslin/lock`) as `NAME VALUE` lines: `state`, `why`, `keys`, `helper`, `onblank`, `onkey`, `taken`, `busy` and `say`.

### 3.6 !HardKey

`!HardKey` is an application in `Apps`. Its window says whether Home is protected, which keys are enrolled, the key plugged in now (whether it has a PIN, its tries left and the shortest PIN it takes) and whether the keyring has a recovery. Its buttons and its icon bar menu each start a workflow in windows of its own:

| Workflow | Its steps |
|---|---|
| Enrol a hardware key... | 1 What this does, with the time the encryption takes from Home's size at 80 MiB/s, and the checks of section 3.4. 2 Insert your key, live. 3 The PIN: New PIN and Confirm new PIN for a key with none, checked as typed against the larger of the key's `minPINLength` and 6, at most 63; or PIN, with its tries left. 4 Two touches. 5 The recovery code, until "I copied the code", with Print. 6 A copy of Home on a disc in `/run/roslin-discs`, or No copy. 7 Restart now, or Later |
| Change PIN... | Current PIN, New PIN and Confirm new PIN |
| New recovery code... | A key's PIN and touch, or the old code; the new code shown until copied |
| Remove a key... | Which key; the other key's PIN or the recovery code. The last key goes only with the code. It says first that a removed key cannot be replaced, or, for the only key, that just the code will open the machine |

`!HardKey` never talks to the key. Its helper is `roslin-hardkey serve --home DEV|none` on a socket pair: roslin-init's, as `ROSLIN_HARDKEY_FD` (descriptor 4), or one it starts itself. The requests are `info`, `wizard`, `pin-change`, `keys`, `enrol`, `remove N`, `pin` and `code`. Each is answered with `SAY`, `ASK`, `SHOW`, `KEY`, `INFO`, `STEP`, `FAIL` and `DISC` lines and ends with `DONE STATUS`. The wizard's steps are `checks`, `key`, `pin` or `newpin`, `touch1`, `touch2`, `code`, `copy`, `prepare` and `summary`. A failed step is tried again in place. Once a new PIN is set, Back does not pass the PIN step.

After each change, `serve` tells the keeper: `KEYMOVE` after the first enrolment, `ADDKEY` after a further key, `KEYS` after Remove and `RECOVERY` after New recovery code.

Every line `!HardKey` is told goes to the tasks log, except `SHOW`. A PIN goes to the helper as `pin PIN` and is never in a line the helper says.

### 3.7 The helper's commands

| Command | What it does |
|---|---|
| `keys` | Each FIDO device present, and whether it will do |
| `format DEV` | Makes LUKS2 on DEV, destroying its contents: the code in keyslot 0, the key present enrolled |
| `enrol DEV` | Adds a key, after the recovery code or an enrolled key's PIN and touch. Two keys at most |
| `open DEV NAME` | Opens DEV as `/dev/mapper/NAME` |
| `tokens DEV` | The keys enrolled, from the tokens |
| `remove DEV N` | Takes key N's keyslot and token off |
| `pin` | Changes the PIN of the key plugged in. The volume does not change |
| `code DEV` | A new recovery code and recovery key; every older code's keyslot (one no token names) goes |
| `first-start DEV NAME [--mke2fs PATH]` | Section 3.3 |
| `install-enrol --make-fd FD` | Section 3.3a |
| `backup-home HOME DIR`, `verify-backup HOME DIR` | Makes or checks a copy of Home with every file's SHA-256 |
| `protect DEV` | Section 3.4, the desktop's part |
| `encrypt-home DEV NAME` | Section 3.4, the restart's part |
| `serve --home DEV\|none\|auto` | Section 3.6 |
| `lock --home DEV [--link FD]` | Section 3.5 |
| `slot-of DEV` | Which keyslot the line on the input opens, checked without opening (tests) |
| `close NAME` | Closes a volume |

The options are `--input FD`, `--tries N`, `--timeout MS` (a touch's wait, 30000 by default), `--ui`, `--keyring-to FD`, `--code-to FILE` (tests only), `--mark FILE`, `--home-dir DIR`, `--backup DIR`, `--make-backup`, `--no-restart`, `--e2fsck PATH`, `--resize2fs PATH` and `--make-fd FD`. The exit status is 0 when done, 1 when not done (said why) and 2 when used wrongly.

## 4. Requirements

- **M17-R01** A machine whose home partition is not LUKS, is not to be made, and is not named by the mark shall mount Home, blank and wake exactly as a machine without this component, and shall start no helper.
- **M17-R02** roslin-init shall never mount a tmpfs on `/home` in place of a protected Home.
- **M17-R03** roslin-init shall start the network, and the control shell where a key has been let in to it, before it asks for a protected Home's key.
- **M17-R04** Only `roslin-hardkey` shall talk to a key; `!Unlock`, `!HardKey`, `!Keyring`, wimpd and the keeper shall not.
- **M17-R05** The volume's `hmac-secret` output shall never leave the helper except as the passphrase given to libcryptsetup.
- **M17-R06** `!Unlock` shall use its connection only if the connection's peer is process 1.
- **M17-R07** `roslin-hardkey protect` shall change nothing on Home's partition, and shall refuse in words when a check fails.
- **M17-R08** A start that encrypts a Home and stops before the header is put on the partition shall leave Home plain and start it.
- **M17-R09** wimpd shall lock the screen only when its helper has said that at least one key is enrolled.
- **M17-R10** While the screen is locked, wimpd shall draw no window, icon bar, menu or pointer of a task, and shall give no input to any task.
- **M17-R11** wimpd shall unlock the screen only on the helper's `OK` after it has sent the helper a PIN.
- **M17-R12** A screen that is locked when the helper ends shall stay locked.
- **M17-R13** The lock screen's helper shall check a PIN against Home's keyslot without opening the volume, and shall allow at most one try every 2 s.
- **M17-R14** The helper shall not ask a key that has 3 tries or fewer left.
- **M17-R15** wimpd and the helper shall wipe every copy of a PIN once it has been sent.
- **M17-R16** A recovery code shall be shown until the user says it is copied, and shall not be written to any file except with the tests' `--code-to`.
- **M17-R17** Each new recovery code shall replace the volume's recovery key and every older code's keyslot.
- **M17-R18** The tests' hooks `roslin.testkey`, `roslin.testcode` and `roslin.vmhome` shall take effect only with `roslin.control` on the kernel's command line.
- **M17-R19** `roslin-hardkey install-enrol` shall make a volume only on a partition that starts with the line of a Home to be made, and shall write the keys' secrets and the recovery code nowhere but into that volume's keyslots.
- **M17-R20** A Home that `roslin-install` could not make encrypted for an enrolled key shall be left a plain ext4 with no LUKS2 header, and the install shall say so and why.
- **M17-R21** Text that `hk_code_slip` (`apps/hardkey/hk_code.h`) takes for a mistyped recovery code shall be given to no key as a PIN, unless the same text is typed again at once.

## 5. Interfaces

### 5.1 Provided: commands and the control shell

| Command | What it does |
|---|---|
| `roslin-hardkey` | Section 3.7. It is installed in `/roslin/bin` and run through `/roslin/lib/ld-musl-<cpu>.so.1 --library-path /roslin/lib` |
| `ros lock` | Locks the screen when a key is enrolled |
| `ros lock status` | Prints `/run/roslin/lock` |
| `ros hardkey encrypt-home [DIR [--make-backup]]` | Runs `roslin-hardkey protect` on the device mounted on `/home` |
| `!HardKey` | The desktop application, in `Apps` |
| `!Unlock` | The prompt's task, in `/roslin/bin` |

### 5.2 Provided: wimpd

| Interface | What it does |
|---|---|
| `wimpd --unlock` | The prompt's wimpd: one task, no `Wimp_StartTask`, ends when the task has gone |
| `ROSLIN_LOCK_FD` | The lock screen helper's descriptor |
| `ROSLIN_LOCK_STATE`, `--lock-state FILE` | Where the lock's state is written |
| `SIGURG` | Lock now |
| `WD_CTL_LOCK` | A control request, only with `--control`: code 1 locks, 0 asks, and the reply is the lock's state. With a descriptor it gives wimpd a test's stand-in helper, which wimpd refuses when roslin-init gave it the real one or in `--unlock` |
| `lock blank on\|off`, `lock key on\|off` | Lines of the choices file. Both are on by default |

`riscos::ctl::lock()` in `libriscos/ctl.cpp` sends `WD_CTL_LOCK` for the tests.

### 5.3 Provided: the helper's line protocols

| Who | To the helper | From the helper |
|---|---|---|
| `!Unlock` (`--ui`) | an answer, a line | `SAY`, `ASK pin\|code\|copied`, `SHOW`, `DONE` |
| `!HardKey`, `!Keyring` (`serve`) | `info`, `wizard`, `pin-change`, `keys`, `enrol`, `remove N`, `pin`, `code`, then answers such as `pin PIN`, `next`, `retry`, `copied`, `copy DIR`, `restart` | `SAY`, `ASK`, `SHOW`, `KEY`, `INFO`, `STEP`, `FAIL`, `DISC`, `DONE` |
| `!Install`, `roslin-install --hardkey` (`install-enrol`) | `next`, `back`, `cancel`, `retry`, `pin PIN`, `later`, `copied` | `SAY`, `ASK next\|newpin\|pin\|retry\|second\|copied`, `SHOW`, `KEY`, `INFO`, `PINSET`, `STEP`, `FAIL`, `DONE` |
| `roslin-install` (`install-enrol`'s FD) | `make DEV NAME`, `close NAME` | `READY N`, `SAY`, `MADE PATH`, `FAIL WHY`, `CLOSED` |
| wimpd (`lock`) | `unlock PIN`, `locked` | `READY N`, `OK`, `NO`, `SAY`, `REMOVED` |
| The keeper (`lock --link`) | `secret`, `secret PIN`, `code CODE`, `slots`, `reckey` | `SECRET N B64 L`, `CODE CODE`, `NO`, `SAY`, `CODEOK 1\|0`, `SLOTS L`, `RECKEY ...`, `LOCK` |

The keeper's side of the link is specified in [network settings and the Keyring](M03-network-keyring.md#56-provided-the-hardware-keys-link).

### 5.4 Used

| From | What |
|---|---|
| [roslin-init](../key/K12-init.md) | The start order, the prompt, the helpers for wimpd and the keyring, the mark, the keyring hand-off |
| [wimpd](../key/K01-wimpd.md) | The prompt and the lock box |
| [Declaritive](../key/K13-declaritive.md) | The windows of `!Unlock` and `!HardKey` |
| [Printing](../key/K19-printing.md) | `pdriver_print_text()` for the recovery code's Print |
| [netd and networking](../key/K17-netd.md) | The removable discs in `/run/roslin-discs` offered for Home's copy |
| libfido2 1.17.0, libcbor 0.14.0 | CTAP2, static |
| libcryptsetup 2.8.8, libdevmapper (lvm2 2.03.44) | LUKS2, shared, in `/roslin/lib` beside musl 1.2.6's loader |
| json-c 0.19, libuuid (util-linux 2.41.6), OpenSSL 3 | Static |
| e2fsprogs 1.47.4 | `roslin-mke2fs`, `roslin-e2fsck`, `roslin-resize2fs`, static |
| Linux | uhid and hidraw for the key, device-mapper and `dm-crypt`, `BLK_DEV_LOOP` for the tests |

## 6. Configuration and files

| File | What it holds |
|---|---|
| Home's LUKS2 header | Keyslot 0 (the recovery code), one keyslot and one `systemd-fido2` token per key, and one `roslin-recovery` token |
| `/esp/HARDKEY.ENC` | The mark: `encrypt-home DEVICE` |
| `/esp/ROSLIN.TIM` | The last time known right, in seconds since 1970, which roslin-init keeps for a clock that starts wrong |
| `/home/.roslin/hardkey-encrypt.luks` | The detached header between the desktop's part of an encryption and the restart's |
| `DIR/ROSLIN-home-backup`, `DIR/ROSLIN-home-backup.sums` | A copy of Home and every file's SHA-256 |
| `/run/roslin/lock` | The lock's state |
| `/run/roslin/hardkey-why` | Why the last encryption did not go ahead |
| `/run/roslin/unlock.sock` | The prompt's wimpd socket |
| `/roslin/ssh/ssh_host_ed25519_key` | The control shell's host key for a protected Home, made once for each image by `tools/build-image.sh` |

| Kernel command-line word | Meaning |
|---|---|
| `roslin.unlock=console` | Ask for the PIN on the console |
| `roslin.testkey=PROGRAM,ARGS` | With `roslin.control`: start a software key before the prompt |
| `roslin.testcode=PATH` | With `roslin.control` and `roslin.testkey`: write a first start's code to PATH too |
| `roslin.vmhome=DEVICE` | With `roslin.control`: a virtual disc as Home on a virtual-machine boot |

`roslin-install --protected-home` zeroes Home's first 16 MiB and writes the line `ROSLIN HOME TO BE MADE` in place of an ext4. The [build system](../key/K20-build-test.md) builds the libraries with `tools/build-hardkey-deps.sh` from `tools/hardkey.pin`, each file checked against its SHA-256. The image carries `roslin-hardkey`, `roslin-mke2fs`, `roslin-e2fsck`, `roslin-resize2fs` and `!Unlock` in `bin`, the shared libraries and musl's loader in `lib`, and `!HardKey` in `Apps`.

## 7. Errors and limits

### 7.1 Errors

- A key that will not do is named with the reason from `hk_check()`: a U2F key, a key that does not speak CTAP2, no `hmac-secret`, no PIN support, no PIN protocol the helper knows, or no touch.
- Each libfido2 error is given in words by `hk_words()`, with the tries left after a wrong PIN.
- A failed check of `protect` names the check: no mains, a file system with errors recorded, too little room, or a copy that does not match.
- A Home that opens but does not mount, even after a check, leaves the machine with the control shell and no desktop.

### 7.2 Limits

| Limit | Value |
|---|---|
| Keys on a volume | 2 enrolled; 8 tokens read |
| Credential ID | 512 bytes |
| PIN | The larger of the key's `minPINLength` and 6, to 63; the lock box takes 64 |
| Lock grace after a blank | 30 s |
| Lock tries | 1 every 2 s; none when 3 or fewer are left |
| Touch | 30000 ms by default |
| Key removal check | Once a second |
| Room for an encryption | 64 MiB free; the file system made 32 MiB smaller |
| The mark's wait for the EFI partition | 3 s |
| The prompt's wait for its wimpd socket | 15 s |

### 7.3 Security

The threat added is the theft or loss of the machine. A copy of the disc gives the recovery key's public half and its sealed private half, which open nothing without the code. The system partition and the EFI partition stay plain. A person who can write the disc and return it is not answered.

## 8. Verification

| Suite | What it checks |
|---|---|
| `hktest` | On the Mac: softfido through libfido2's I/O hooks, the credential, the assertion with two salts, the words, the code's alphabet, `roslin_luks_home()`, `roslin_cmdline_word()` |
| `stage0-hardkey` | In a box: format, enrol, open, remove, PIN, code, the recovery key, `reckey` on the link, the keyring sealed and recovered |
| `hardkey-nokey` | A machine with no key starts as before, and the host key's choice |
| `locktest` | `locker.h` on made-up times, then wimpd locked by `WD_CTL_LOCK` with a stand-in helper: the picture, no input to tasks, a wrong and a right PIN, the helper gone |
| `apptest` | `!HardKey`'s and `!Keyring`'s windows with a stand-in helper |
| `tests/run-vm.sh arm\|intel --hardkey` | Twelve boots over one virtual disc: no key, a protected Home opened by key and by code, the first start, an encryption in place and its cut-off, the lock screen, the keyring made and opened with the key |
| `tests/run-image.sh hardkey` | The image's hardkey phase |

## 9. Known limitations

- No workflow of `!HardKey` asks for a second key, although the volume and the keyring each hold a second key's slot and `roslin-hardkey enrol` adds one. A second key is enrolled only at an install or at the first start of a Home left to be made. `!Install`'s pages, `!HardKey`'s window and its refusal on a protected Home say so.
- The lock box takes printable ASCII characters only.
- Sleep is not handled: the kernel does not suspend.
- The helper is root and the key's node is root's, so a desktop program reaches the key only through the helper. Where the desktop stays root (`roslin.priv=off`, a system on a USB disc), that is a convention between programs.
- The boot chain, the kernel and the initrd are not measured or signed.

## 10. Related documents

- [The high-level design](../01-high-level-design.md), especially [security and privilege](../01-high-level-design.md#10-security-and-privilege)
- [The glossary](../glossary.md)
- [roslin-init and the machine](../key/K12-init.md)
- [wimpd, the window server](../key/K01-wimpd.md)
- [Network settings and the Keyring](M03-network-keyring.md)
- [netd and networking](../key/K17-netd.md), for removable discs
- [Build, packaging and test system](../key/K20-build-test.md)
