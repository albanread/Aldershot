# The hardware key: specification

A FIDO2 hardware key guards a ROSLIN machine: Home is a LUKS2 volume that
opens only with the key, its PIN and a touch, or with a recovery code; the
screen locks and opens only with the key; and the keyring opens with the
same answer. This document states what each part shall do, in EARS
(section 3.1), one behaviour to a requirement.

It sits under [M17, the hardware key, the protected Home and the lock
screen](../../../ROSLINSPEC/minor/M17-hardkey.md), which is the design and
states the requirements at a higher level (M17-Rnn).
docs/HARDKEY.md is the longer account of why it
is as it is, stage by stage. Every requirement here refines one of M17's,
and says which, or covers a behaviour M17 describes without a
requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the helper, `roslin-hardkey` | `apps/hardkey/hardkey.c`, `hk_fido.c`, `hk_luks.c`, `hk_udev.c` |
| `!HardKey` | `apps/hardkey/hardkeyapp.cpp` |
| `!Unlock`, the start-up prompt's task | `apps/unlock/unlock.cpp` |
| the lock screen's rule | `wimpd/locker.h`, and its use in `wimpd/wimpd.cpp` |
| Home's questions | `init/luks_home.h`, and their use in `init/machine.c` |

Out of scope: roslin-init's start order as a whole ([init/spec.md](../../init/spec.md)),
the keyring's keeper ([M03](../../../ROSLINSPEC/minor/M03-network-keyring.md)),
the build of the pinned libraries (`tools/build-hardkey-deps.sh`), and the
tests' software key (`tests/softfido/`).

## 2. Terms

M17 section 2 defines the key, a protected Home, a Home to be made, the
credential, the token, the volume salt, the slot passphrase, the recovery
code, the recovery key, the keyring salt and the mark. These are used here
as M17 defines them. In addition:

| term | meaning |
|---|---|
| the helper | `roslin-hardkey`, in whichever of its roles: `open`, `first-start` or `encrypt-home` for the prompt; `lock` for wimpd; `serve` for `!HardKey` and `!Keyring` |
| an answer | a PIN with a touch, or the recovery code |
| enrolled | a key with a keyslot and a `systemd-fido2` token on Home's volume |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the part of section 1 named: the helper, `!HardKey`,
`!Unlock`, wimpd or roslin-init.

### 3.2 Numbers and traces

A requirement is numbered `HK-Rnn`; a number is never reused for a
different requirement. The trace column names the M17 or HLD requirement
it refines, or "M17 n.n" for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R29 | a protected Home is never replaced by memory |
| HLD-R30 | the lock screen only with a protected Home |
| M17-R01 | a machine with no key starts exactly as before |

## 5. Requirements

### 5.1 Without a key

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R01 | U | roslin-init shall treat Home as protected only when its partition's first six bytes are `LUKS` followed by 0xBA 0xBE. | M17 2 |
| HK-R02 | U | roslin-init shall treat Home as to be made only when its partition begins with the line `ROSLIN HOME TO BE MADE`. | M17 2 |
| HK-R03 | E | When Home is neither protected nor to be made, and no mark names it, roslin-init shall mount it, and blank and wake the screen, exactly as on a machine without this component, and shall start no helper and print nothing of it. | M17-R01 |
| HK-R04 | E | When wimpd's helper says `READY 0`, wimpd shall not lock the screen for any cause, and `ros lock` shall say that no hardware key is enrolled. | M17-R09 |

### 5.2 The start of a protected Home

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R10 | U | roslin-init shall start the firewall, the control shell, the network, the keys and lid, network time and the GPU's driver before it asks for a protected Home's answer. | M17-R03 |
| HK-R11 | U | roslin-init shall move a clock that starts earlier than `/esp/ROSLIN.TIM` up to that time before it starts the prompt. | M17 3.1 |
| HK-R12 | E | When Home is protected, the control shell shall use the system's host key, `/roslin/ssh/ssh_host_ed25519_key`, where the image made one. | M17 3.1 |
| HK-R13 | U | roslin-init shall run the helper as `open` for a protected Home, `first-start` for a Home to be made, and `encrypt-home` when the mark names this Home. | M17 3.1 |
| HK-R14 | S | While Home is not open, roslin-init shall keep the prompt up and shall not mount `/home`. | M17 3.1 |
| HK-R15 | U | roslin-init shall never mount a tmpfs on `/home` in place of a protected Home. | M17-R02, HLD-R29 |
| HK-R16 | X | If Home opens but does not mount, then roslin-init shall start no desktop and leave the control shell. | M17 3.1 |
| HK-R17 | E | When the helper refuses an encryption with status 2 (nothing changed), roslin-init shall print why from `/run/roslin/hardkey-why` and start the plain Home. | M17 3.1 |
| HK-R18 | E | When Home is open, the helper shall write one line on `--keyring-to`: `SECRET N B64 L` after a key, or `CODE CODE` after the recovery code. | M17 3.2 |
| HK-R19 | U | roslin-init shall keep that line in locked memory until the keeper starts, give it to the first keeper, and then wipe it. | M17 3.2 |

### 5.3 The prompt

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R20 | U | roslin-init shall draw the prompt with a `wimpd --unlock` and `!Unlock` as its one task, on a socket pair with the helper. | M17 3.2 |
| HK-R21 | U | A `wimpd --unlock` shall refuse `Wimp_StartTask`, start nothing, and end when its one task has gone. | M17 5.2 |
| HK-R22 | U | `!Unlock` shall use its descriptor only if it is a socket whose peer is process 1; otherwise it shall say it was not started by roslin-init and exit with status 2. | M17-R06 |
| HK-R23 | U | `!Unlock` shall make itself not dumpable, and shall wipe each answer once it has passed it on. | M17-R15 |
| HK-R24 | E | When the user chooses Power off, `!Unlock` shall exit with status 3, and roslin-init shall power the machine off. | M17 3.2 |
| HK-R25 | O | Where `roslin.unlock=console` is given, or wimpd or `!Unlock` is missing, the helper shall ask on the console. | M17 3.2 |
| HK-R26 | E | When an answer is wrong, a touch is missed or the key is not enrolled, `open` shall say why and ask again, without limit unless `--tries` sets one. | M17 3.2 |
| HK-R27 | U | The helper shall know a recovery code typed in the PIN's field by its form. | M17 3.2 |
| HK-R28 | E | When the volume's LUKS2 record shows an encryption under way, `open` shall carry the encryption on to its end before it opens the volume. | M17 3.2 |

### 5.4 The helper and its secrets

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R30 | U | Only the helper shall talk to a key; `!Unlock`, `!HardKey`, `!Keyring`, wimpd and the keeper shall not. | M17-R04 |
| HK-R31 | U | The volume's `hmac-secret` output shall never leave the helper, except as the passphrase given to libcryptsetup. | M17-R05 |
| HK-R32 | U | The helper shall ask every assertion for both outputs at once, the volume's and the keyring's, with one touch. | M17 2 |
| HK-R33 | U | The helper shall wipe every PIN, recovery code, `hmac-secret` output and passphrase it holds as soon as it has used it, with a wipe the compiler cannot remove. | M17-R15 |
| HK-R34 | X | If a key is a U2F key, does not speak CTAP2, has no `hmac-secret`, no PIN support, no PIN protocol the helper knows, or no touch, then the helper shall refuse it and say which. | M17 7.1 |
| HK-R35 | U | The helper shall give each libfido2 error in words, with the tries left after a wrong PIN. | M17 7.1 |
| HK-R36 | U | The helper shall exit with 0 when done, 1 when not done (having said why), and 2 when used wrongly. | M17 3.7 |
| HK-R37 | U | The helper shall enrol at most two keys on a volume. | M17 7.2 |

### 5.5 Recovery codes

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R40 | U | A recovery code shall be 32 characters of `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (160 bits) from the system's random source, shown in eight groups of four. | M17 2 |
| HK-R41 | U | The helper shall show a new recovery code until the user says it is copied. | M17-R16 |
| HK-R42 | U | The helper shall not write a recovery code to any file, except to the file `--code-to` names. | M17-R16 |
| HK-R43 | U | roslin-init shall pass `--code-to` only with `roslin.control` and `roslin.testkey` on the kernel's command line. | M17-R16, R18 |
| HK-R44 | E | When a new recovery code is made, the helper shall make a new recovery key with it and remove the old recovery key and every older code's keyslot (one that no token names). | M17-R17 |
| HK-R45 | X | If the random source fails, then the helper shall make no recovery code, volume salt or recovery key, and shall stop with an error, changing nothing. | M17 2 |

### 5.6 The first start of a Home to be made

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R50 | E | When `first-start` runs, the helper shall ask for the key, set its PIN if it has none, and make the credential with two touches. | M17 3.3 |
| HK-R51 | E | When the credential is made, the helper shall offer a second key or to go on with one, and say that a second cannot be enrolled after this. | M17 3.3 |
| HK-R52 | E | When the code is copied, the helper shall make the LUKS2 volume with the code in keyslot 0 and the key in the next keyslot with its token, open it, and make an ext4 in it. | M17 3.3 |

### 5.7 Protecting a Home in use

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R60 | U | `protect` shall change nothing on Home's partition. | M17-R07 |
| HK-R61 | X | If the machine has a battery and is not on the mains, Home's superblock records an error, or Home has less than 64 MiB free, then `protect` shall refuse, saying which, with nothing changed. | M17-R07 |
| HK-R62 | O | Where a folder for a copy is given, `protect` shall check a copy of Home there against `ROSLIN-home-backup.sums`, or make one with `--make-backup`, and refuse if the copy does not match. | M17 3.4 |
| HK-R63 | E | When its checks pass, `protect` shall write a detached LUKS2 header, `/home/.roslin/hardkey-encrypt.luks` of mode 0600, holding keyslot 0, the key's keyslot and token and a data offset of 16 MiB, then write the mark and ask for a restart. | M17 3.4 |
| HK-R64 | E | When the mark names this Home at a start, `encrypt-home` shall read the header from Home mounted read-only without replaying its journal, and check one answer against it without opening anything. | M17 3.4 |
| HK-R65 | E | When the answer is right, `encrypt-home` shall check the file system, make it 32 MiB smaller, set up the encryption from the header, put the header at the head of the partition, run the encryption with its progress on the prompt, then open Home, remove the detached header and take the mark off. | M17 3.4 |
| HK-R66 | X | If a start that encrypts a Home stops before the header is put on the partition, then the next start shall find Home plain and start it. | M17-R08 |
| HK-R67 | X | If a start is cut off after the header is on the partition, then the next start shall find a protected Home and carry the encryption on (HK-R28). | M17 3.4 |

### 5.8 The lock screen: when it locks

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R70 | U | roslin-init shall give wimpd a lock helper only when Home is protected, and never for the restart box. | K12-R38, HLD-R30 |
| HK-R71 | U | wimpd shall lock the screen only when its helper has said `READY N` with N of 1 or more. | M17-R09 |
| HK-R72 | E | When `ros lock`, the Task Manager's *Lock the screen* or the lid sends `SIGURG`, when a `WD_CTL_LOCK` with code 1 arrives, or when Ctrl-Alt-L is pressed and a key is enrolled, wimpd shall lock the screen. | M17 3.5 |
| HK-R73 | O | Where "lock blank" is on, when the screen went dark for want of input and 30 s pass with no input, wimpd shall lock the screen. | M17 3.5 |
| HK-R74 | E | When input arrives within those 30 s, wimpd shall light the screen without locking it. | M17 3.5 |
| HK-R75 | U | A screen made dark by `ros blank` shall not lock by itself. | M17 3.5 |
| HK-R76 | O | Where "lock key" is on, when the helper says `REMOVED`, wimpd shall lock the screen. | M17 3.5 |
| HK-R77 | U | The helper shall look at the FIDO devices once a second and say `REMOVED` when one has gone and a key is enrolled. | M17 3.5 |
| HK-R78 | E | When the screen locks, wimpd shall tell the helper `locked`, and the helper shall tell the keeper `LOCK`. | M17 3.5 |
| HK-R79 | U | wimpd shall measure the 30 s on a clock that does not go back. | `locker.h` |

### 5.9 The lock screen: while it is locked

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R80 | S | While the screen is locked, wimpd shall draw only the backdrop and the lock box: no window, icon bar, menu or pointer of a task, and shall publish no surface to the presenter. | M17-R10 |
| HK-R81 | S | While the screen is locked, wimpd shall give no key, click, wheel turn or pointer move to any task, and shall refuse a task's own move of the pointer. | M17-R10 |
| HK-R82 | E | When the screen locks, wimpd shall let go in the mirror every key held. | M17 3.5 |
| HK-R83 | S | While locked, wimpd shall add a printable key to the PIN up to 64 characters, take one off for Backspace or Delete, clear it for Escape or Ctrl-U, and ignore every other key. | M17 3.5 |
| HK-R84 | E | When Return is pressed with a PIN typed, wimpd shall send `unlock PIN` to the helper, wipe every copy it made of the PIN, and take no more keys until the helper answers. | M17-R15 |
| HK-R85 | U | wimpd shall unlock the screen only on the helper's `OK` after it has sent the helper a PIN. | M17-R11 |
| HK-R86 | X | If the helper ends while the screen is locked, then wimpd shall keep the screen locked and say "The key's helper has stopped. Restart the machine with its button." | M17-R12 |
| HK-R87 | U | wimpd shall write the lock's state to `$ROSLIN_LOCK_STATE` as `NAME VALUE` lines, and never the PIN. | M17 3.5 |
| HK-R88 | X | If `WD_CTL_LOCK` brings a stand-in helper when roslin-init gave wimpd the real one, or in `--unlock`, then wimpd shall refuse it. | M17 5.2 |

### 5.10 The lock screen's helper

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R90 | U | The lock helper shall allow at most one try every 2 s, measured on the monotonic clock. | M17-R13 |
| HK-R91 | U | The lock helper shall check a key's answer against Home's keyslot, and a recovery code against keyslot 0, without opening the volume. | M17-R13 |
| HK-R92 | X | If a key has 3 tries or fewer left, then the lock helper shall not ask it, and shall say "This key has only N tries left. Use the recovery code." | M17-R14 |
| HK-R93 | U | The lock helper shall make each assertion with the PIN, a touch and a fresh challenge. | M17 3.5 |
| HK-R94 | E | When a try is right, the lock helper shall answer `OK` and, if the keeper asked, give the keeper the keyring's output from the same assertion. | M17 3.5 |
| HK-R95 | E | When a try is wrong, the lock helper shall answer `NO` and say why. | M17 3.5 |
| HK-R96 | U | The lock helper shall wipe each line it reads once it has acted on it. | M17-R15 |

### 5.11 !HardKey and `serve`

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R100 | U | `!HardKey` shall never talk to a key; it shall ask `roslin-hardkey serve`, roslin-init's on `ROSLIN_HARDKEY_FD` or one it starts. | M17-R04 |
| HK-R101 | U | `!HardKey`'s window shall say whether Home is protected, which keys are enrolled, the key plugged in now (whether it has a PIN, its tries left, its shortest PIN) and whether the keyring has a recovery. | M17 3.6 |
| HK-R102 | U | `!HardKey` shall check a new PIN as it is typed against the larger of the key's `minPINLength` and 6, and at most 63 characters. | M17 3.6 |
| HK-R103 | E | When a step of a workflow fails, `!HardKey` shall offer it again in place. | M17 3.6 |
| HK-R104 | E | When a new PIN has been set, `!HardKey`'s Back shall not return past the PIN step. | M17 3.6 |
| HK-R105 | X | If Remove a key would remove the last key, then `serve` shall do it only after the recovery code. | M17 3.6 |
| HK-R109 | E | When Remove a key is opened, `!HardKey` shall say that a removed key cannot be replaced until ROSLIN is installed, and for the only key that just the recovery code will then open the machine. | M17 3.6 |
| HK-R106 | E | When `serve` has made a change, it shall tell the keeper: `KEYMOVE` after the first enrolment, `ADDKEY` after a further key, `KEYS` after a removal, `RECOVERY` after a new code. | M17 3.6 |
| HK-R107 | U | `!HardKey` shall log every line it is told to the tasks log, except `SHOW` lines. | M17 3.6 |
| HK-R108 | U | `!HardKey` shall send a PIN to the helper as `pin PIN`, and the helper shall never put a PIN in a line it says. | M17 3.6 |

### 5.12 The tests' hooks

| id | pat. | requirement | trace |
|---|---|---|---|
| HK-R110 | U | roslin-init shall obey `roslin.testkey`, `roslin.testcode` and `roslin.vmhome` only with `roslin.control` on the kernel's command line. | M17-R18 |

## 6. Interfaces

M17 holds them: the helper's commands and options (3.7), the control
shell's commands and wimpd's (5.1, 5.2), the line protocols (5.3), what
the component uses (5.4), its files and command-line words (6), and its
limits (7.2).

## 7. Verification

The suites of M17 8, mapped to these requirements:

| suite | requirements |
|---|---|
| `hktest` | HK-R01, R27, R34, R35, R40 |
| `stage0-hardkey` | HK-R18, R26, R30, R33, R37, R44, R91, R94 |
| `hardkey-nokey` | HK-R03, R04, R12 |
| `locktest` | HK-R71 to R76, R79 to R86, R88 |
| `apptest` | HK-R100, R101, R102, R109 (the Mac) |
| `tests/run-vm.sh arm\|intel --hardkey` | HK-R10, R13 to R19, R28, R50 to R52, R60, R63 to R67, R70, R78, R110 |
| `tests/run-image.sh hardkey` | the image's carrying of the helper and its libraries |

No automated test covers these, and each needs one: the 2 s between
tries (HK-R90) and the low-tries refusal (R92), which need a software key
that counts its tries; `!Unlock`'s peer check (R22); the refusals of
`protect` on battery, on a file system with errors and with too little
room (R61); `REMOVED` and the lock it causes (R76, R77); and that no PIN
is left in wimpd's memory after a try (R84).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| HK-R45 | `hk_code_new()` (`hk_luks.c`) and the six places in `hardkey.c` that make a new salt call `RAND_bytes()` without testing its result. If it fails, the code or salt is made from whatever the stack held. (The recovery key's own salt and nonce are tested.) |
| HK-R84 | wimpd builds the line as `"unlock " + locker.pin + "\n"` (`wimpd/wimpd.cpp`, the lock box's Return) and wipes the final string and `locker.pin`. The temporary that the first `+` makes is not wiped: for a short PIN it is a small string on the stack, and for a long one it is a heap buffer that may be freed when the second `+` grows it. Either way a copy of the PIN may stay in wimpd's memory. The line should be built in one buffer that is wiped. |

## 9. Known limitations

M17 9 lists them. Those that bear on these requirements:

- Where the desktop runs as root (with `roslin.desktop=root`, say, or in
  the installer from a USB disc), HK-R30 (only the helper talks to the
  key) is kept by the programs, not enforced by the system. Where it is
  user 1000, as on an installed machine, the key's node is root's alone.
- No workflow of `!HardKey` adds a second key, although the helper can
  (`enrol`), and HK-R37 allows two. A second key is enrolled only when
  ROSLIN is installed, or at the first start of a Home left to be made;
  the windows say so.
- The lock box takes printable ASCII only (HK-R83).
- The boot chain, kernel and initrd are neither measured nor signed: a
  person who can write the disc and give it back is not answered.

## 10. Related documents

- [M17](../../../ROSLINSPEC/minor/M17-hardkey.md): the design.
- docs/HARDKEY.md: the account, the stages and what each proved.
- [init/spec.md](../../init/spec.md): roslin-init.
- [M03, network settings and the Keyring](../../../ROSLINSPEC/minor/M03-network-keyring.md): the keeper's side of the link.
- [K01, wimpd](../../../ROSLINSPEC/key/K01-wimpd.md).
