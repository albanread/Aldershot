# The keyring: specification

The keyring keeps the machine's secrets (Wi-Fi passphrases, share
passwords and the like) in an encrypted store, and gives each to the
programs allowed to read it. Its keeper, `roslin-keyring serve`, holds the
store and answers requests on a socket; `!Keyring` is its desktop manager;
`kproto.h` is the client side every program links. This document states
what each shall do, in EARS (section 3.1), one behaviour to a requirement.

It sits under [M03, network settings and the
Keyring](../../../ROSLINSPEC/minor/M03-network-keyring.md), which is the
design and states the requirements at a higher level (M03-Rnn).
docs/KEYRING.md is the longer account. Every
requirement here refines one of M03's, and says which, or covers a
behaviour M03 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the keeper and the `roslin-keyring` command | `apps/keyring/keeper.c` |
| the protocol's client side | `apps/keyring/kproto.h` |
| `!Keyring` | `apps/keyring/keyring.cpp` |

Out of scope: `!Network` (M03's other half), roslin-init's side of the
control socket ([init/spec.md](../../init/spec.md) 5.10), and the hardware
key's helper ([apps/hardkey/spec.md](../hardkey/spec.md)).

## 2. Terms

| term | meaning |
|---|---|
| the store | `<home>/.roslin/keyring/vault`, format `BOXKEYR1` (M03 6.1) |
| the store key | the 32-byte key that encrypts the store's body |
| a slot | a wrapping of the store key: a passphrase's (Argon2id), a key's (HKDF of a hardware key's keyring output) or a sealed one (to the recovery key) |
| a client | a connection's program, named `linux:` and the full path of its executable |
| a manager | a connection with a manager's rights: from process 1, or handed over the control socket |
| user net | a connection from uid 103 (roslin-netd), when the keeper runs as root |
| a key machine | a keeper that roslin-init has given the start's key answer or the link to the lock screen's helper |
| a question | a request for the user to allow a client to read an item |
| a grant | an "Allow once" answer, kept 60 s |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the keeper, a client (`kproto.h`) or `!Keyring`.

### 3.2 Numbers and traces

A requirement is numbered `KR-Rnn`; a number is never reused for a
different requirement. The trace column names the M03 requirement it
refines, or "M03 n.n" for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD 10 | security and privilege: the keyring is one of the few places secrets are kept |
| M17 | on a key machine the keyring opens with the same answer that unlocks the screen |

## 5. Requirements

### 5.1 The keeper's start and end

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R01 | U | The keeper shall make itself undumpable, set `no_new_privs` and lock its memory before it reads any store. | M03-R01 |
| KR-R02 | X | If the memory lock fails, then the keeper shall log a warning and go on. | M03 3.2 |
| KR-R03 | U | The keeper shall set its umask to 077 and make the store's folder with mode 0700. | M03 3.2 |
| KR-R04 | X | If the socket's folder is not a directory owned by the keeper's effective user, or the path cannot be a socket address, then the keeper shall log why and exit with status 1. | M03 3.2 |
| KR-R05 | O | Where the keeper runs as root, it shall give the socket's folder owner 0, group 103 and mode 0710, and the socket group 103 and mode 0660, or modes 0711 and 0666 when the desktop has a user of its own (`$ROSLIN_DESKTOP_UID`); otherwise the folder shall be mode 0700. | M03 3.2 |
| KR-R06 | U | The keeper shall start locked. | M03 3.8 |
| KR-R07 | E | When the keeper receives `SIGTERM`, `SIGINT` or `SIGHUP`, it shall lock the store, remove its socket and log that the keyring is locked. | M03-R15 |
| KR-R08 | E | When the control socket's far end closes, the keeper shall close its end and accept no further manager connections from roslin-init. | M03 3.2 |

### 5.2 Connections and clients

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R10 | U | The keeper shall accept a connection only from uid 0, from its own effective uid and, when it runs as root, from the desktop's user (`$ROSLIN_DESKTOP_UID`) and from uid 103, which it shall mark user net. | M03-R02 |
| KR-R11 | X | If the peer's credentials cannot be read, then the keeper shall close the connection. | M03 3.3 |
| KR-R12 | U | The keeper shall name each client `linux:` and the full path of its executable, and record the executable's device and inode and the process's start time. | M03-R03 |
| KR-R13 | X | If the connected process is being traced or has gone, then the keeper shall refuse the connection. | M03-R04 |
| KR-R14 | U | The keeper shall check before each request, and again before it sends a secret, that the process's executable, device, inode and start time are those it recorded; if not, it shall answer `ERR denied` and close the connection. | M03-R05 |
| KR-R15 | U | The keeper shall give a manager's rights only to a connection from process 1 and to connections handed to it over its control socket. | M03-R06 |
| KR-R16 | U | The keeper shall keep 8 of its 32 connection slots for managers handed over the control socket. | M03-R17 |
| KR-R17 | X | If no slot is free, then the keeper shall close a new connection at once; if no manager slot is free, it shall close a handed descriptor. | M03 3.3 |
| KR-R18 | E | When a connection has been open 5 s without a request, the keeper shall close it, unless it is a kept manager connection or its `GET` is waiting. | M03 3.2 |

### 5.3 Requests

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R20 | U | Each request and each reply shall be one SEQPACKET packet of at most 65536 bytes: a verb and fields separated by tabs, each field %-encoded. | M03-R26, R27 |
| KR-R21 | X | If a field decodes to 4095 bytes or more, then the keeper shall answer `ERR long` and close the connection, unless it is a kept manager connection. | M03 3.4 |
| KR-R22 | U | The keeper shall answer every request other than `GET`, `STATUS`, `SERVICE` (KR-R99), `MANAGE`, `HARDKEYAPP`, `STOWAPP` and `PUT` from a non-manager with `ERR box`. | M03-R07 |
| KR-R23 | U | The keeper shall serve a user net connection only `STATUS`, and `GET` and `PUT` on `wifi:` services, and only from `<bindir>/roslin-netd`; anything else shall get `ERR denied` and the connection closed. | M03-R09 |
| KR-R24 | X | If a `GET` or `PUT` comes from an interpreter, or a manager names an interpreter as its client, then the keeper shall answer `ERR interpreter` and raise no question. | M03-R08 |
| KR-R25 | U | The keeper shall let only `<bindir>/roslin-netd` make `wifi:` items and only `<bindir>/roslin-shares` make `smb:` items. | M03-R10 |
| KR-R99 | U | The keeper shall answer `SERVICE` only for a kind in `service_kinds`, only to `<bindir>/roslin-services` run by root or the keeper's own user, with one end of a socket pair in `SCM_RIGHTS`; 4 such connections at most. | M03-R44 |
| KR-R100 | U | On a service's connection the keeper shall serve only `GET` and `PUT` of services that begin with its kind, without raising a question, and shall hold a `GET` with no time limit while the store is locked. | M03-R44 |
| KR-R26 | U | The keeper shall wipe every buffer that held a field, a secret or a passphrase before it frees or reuses it. | M03-R16 |
| KR-R27 | U | The keeper shall turn control characters and 0x7F in an item's kind, service, account and label into spaces, so that no `LIST` or `PENDING` line can be forged. | M03 6.1 |

### 5.4 Reading a secret

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R30 | U | The keeper shall give a secret to a non-manager only when the client is on the item's allowed list, its connection holds a grant for the item, or a grant for that client and item is less than 60 s old. | M03-R12 |
| KR-R31 | E | When a non-manager may not read an item, the keeper shall raise a question and park the connection, without blocking other requests. | M03 3.5 |
| KR-R32 | E | When the store is locked and a non-manager asks for an item, the keeper shall record the client and service as wanted and park the connection; a manager shall be told `ERR locked`. | M03 3.5 |
| KR-R33 | E | When a parked `GET` has waited 60 s, the keeper shall answer `ERR timeout`, saying "Nobody answered" or "The keyring is locked". | M03-R13 |
| KR-R34 | E | When the user answers `always`, the keeper shall add the client to the item's allowed list and save the store; `once` shall grant the read; any other answer shall deny it. | M03 3.5 |
| KR-R35 | E | When an answer comes and no connection was waiting, the keeper shall keep "once" as a grant for 60 s and a denial for 60 s. | M03 3.5 |
| KR-R36 | U | The keeper shall hold at most 16 questions and 16 grants, dropping the oldest question and replacing the oldest grant when full. | M03 7.3 |
| KR-R37 | U | The keeper shall find an item by service without regard to case and by account exactly; an empty account shall take the first item; `scheme://host/path` shall fall back to `scheme://host`. | M03 5.1 |

### 5.5 Writing a secret

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R40 | X | If a non-manager's `PUT` would replace an item the client may not read, then the keeper shall answer `ERR denied` and change nothing. | M03-R11 |
| KR-R41 | X | If a non-manager's `PUT` names a reserved service of another program, then the keeper shall answer `ERR reserved`. | M03 5.1 |
| KR-R42 | X | If a `PUT` would make a new item when the store holds 1024 or more, then the keeper shall answer `ERR full`. | M03 5.1 |
| KR-R43 | E | When a `PUT` is made, the keeper shall add the client to the item's allowed list. | M03 5.1 |

### 5.6 The store

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R50 | U | The keeper shall wrap the store key in a passphrase slot with a key Argon2id derives from the passphrase (t=3, m=65536 KiB, p=1, a random 16-byte salt) and AES-256-GCM with a random 12-byte nonce. | M03-R18 |
| KR-R51 | U | The keeper shall encrypt the store's body with AES-256-GCM under a new nonce at each save, with the header as additional authenticated data. | M03-R18 |
| KR-R52 | X | If the random source fails while it makes a key, salt or nonce, then the keeper shall make or change nothing and answer `ERR failed`. | M03 7.1 |
| KR-R53 | X | If a passphrase for a new store or a new passphrase has fewer than 8 UTF-8 characters, then the keeper shall answer `ERR short`. | M03-R19 |
| KR-R54 | X | If a store's header does not rebuild byte for byte from its parsed values, its version is not 1 or 2, its slot count is not 1 to 4, or a passphrase slot's costs are outside t 1 to 16, m 8 to 1048576 KiB, p 1 to 4, then the keeper shall answer `ERR damaged` and read no further. | M03-R20 |
| KR-R55 | U | The keeper shall write the store to `vault.new` with mode 0600, `fsync()` it, keep the old store as `vault.old`, rename `vault.new` over `vault` and `fsync()` the folder. | M03-R21 |
| KR-R56 | E | When the passphrase is changed, the keeper shall make a new store key, wrap it again in every passphrase slot, save, and remove `vault.old`. | M03-R22 |
| KR-R57 | X | If a `PASSWD` fails, then the keeper shall put back the old key and slots. | M03 7.1 |
| KR-R58 | E | When a wrong `UNLOCK` is sent to an unlocked store, the keeper shall answer `ERR wrong` and leave the store unlocked. | M03-R23 |
| KR-R59 | U | The keeper shall compare unwrapped keys with `CRYPTO_memcmp()`. | M03 3.6 |
| KR-R60 | E | When a format 1 store is first unlocked, the keeper shall convert its text to UTF-8 and save it as format 2, re-keying a slot that its Latin-1 form opened. | M03-R24 |
| KR-R61 | S | While the store is locked, the keeper shall hold no store key and no item in memory. | M03 3.1 |

### 5.7 Locking

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R70 | E | When the lock time (15 minutes by default, 0 to 1440, 0 never) has passed since the last use, the keeper shall lock the store. | M03-R14 |
| KR-R101 | X | If `TIMEOUT` gives a new lock time while the store is locked, then the keeper shall refuse it and leave the lock time as it was. | M03-R14 |
| KR-R71 | U | The keeper shall count the lock time on `CLOCK_BOOTTIME`, so that time asleep counts, or on `CLOCK_MONOTONIC` where `CLOCK_BOOTTIME` cannot be read. | M03-R14 |
| KR-R72 | U | The keeper shall count as use only a successful `CREATE`, `UNLOCK` or `GET`, a manager's `PUT`, and `REVEAL`; `LIST` shall not count. | M03 3.1 |

### 5.8 Managers and !Keyring

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R80 | E | When a client sends `MANAGE`, the keeper shall write `START` and the mode on its control socket, at most once in 2 s, and answer `OK`. | M03 3.7 |
| KR-R81 | X | If there is no control socket or the send fails, then the keeper shall answer `ERR failed` with "Nobody is here to start !Keyring". | M03 3.7 |
| KR-R82 | U | `!Keyring` shall use a passed connection only if it is a socket above descriptor 2 whose peer is process 1, and shall unset `ROSLIN_KEYRING_FD` once read. | M03-R28 |
| KR-R83 | U | `!Keyring` shall make itself undumpable. | M03 3.7 |
| KR-R84 | U | `!Keyring`'s question box shall make Deny its default and its cancel action, and closing the box shall deny. | M03-R29 |
| KR-R85 | U | `!Keyring` shall empty each field as soon as it is read, and wipe every copy of a passphrase it has read. | M03-R30 |
| KR-R86 | E | When `!Keyring` started with `--unlock` finds the keyring anything but locked, or with `--create` finds it anything but `none`, it shall end at once. | M03 3.7 |
| KR-R87 | X | If `!Keyring` has more than 20 poll errors in a row, then it shall end. | M03 7.2 |

### 5.9 A key machine

| id | pat. | requirement | trace |
|---|---|---|---|
| KR-R90 | S | While it is a key machine, the keeper shall lock the store when the lock screen's helper says `LOCK`, and shall not lock it for idleness. | M03-R38 |
| KR-R91 | U | The keeper shall never open a FIDO device; it shall take every key answer from the hardware key's helper. | M03-R39 |
| KR-R92 | E | When roslin-init gives the start's key answer (`SECRET N B64 L` or `CODE CODE`), the keeper shall open the key slot for keyslot N, or open the sealed slot with the recovery key the helper gives. | M03 3.14 |
| KR-R93 | U | The keeper shall make a key machine's store with a key slot and, when the recovery key is known, a sealed slot, and no passphrase slot. | M03-R40 |
| KR-R94 | U | The keeper shall accept `KEYMOVE`, `ADDKEY`, `KEYS` and `RECOVERY` only from the hardware key's helper. | M03 5.1 |
| KR-R95 | U | The keeper shall check a `KEYMOVE`, `ADDKEY`, `KEYS` or `RECOVERY` request against the helper before it changes the store: a key's secret shall be shown by the helper to be that key's answer before a slot is made from it. | M03-R41 |
| KR-R96 | E | When a passphrase store moves to a key, the keeper shall give it a new store key, a key slot and a sealed slot, and leave no passphrase slot and no `vault.old`. | M03-R42 |
| KR-R97 | E | When a store with a key slot has no sealed slot, the keeper shall say in `STATUS` that it has no recovery. | M03 3.14 |
| KR-R98 | U | The keeper shall wipe a session's key answer and any held recovery code at each lock. | M03 3.14 |

## 6. Interfaces

M03 holds them: the keyring socket's requests and replies (5.1), the
control socket (5.2), the commands (5.3), the `kproto.h` functions (5.4),
the hardware key's link (5.6), the store's format (6.1), the variables
(6.3), the error codes (7.1) and the limits (7.3).

## 7. Verification

M03 8 lists the suites (`krtest`, `roslin-keyring selftest`, `apptest`,
and the boots of `tests/vmtest.py --keyring` and `--hardkey`). They are to
be mapped to these requirements when this specification is reviewed
against `tests/suites.tab`.

No automated test covers these, and each needs one: a traced client
refused (KR-R13); a client whose executable changes between requests
(KR-R14); the 8 kept manager slots under a flood of connections (KR-R16);
`KEYMOVE` and `ADDKEY` sent by a program that is not the helper (KR-R94,
R95); and the lock time across a suspend (KR-R71).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| KR-R94, KR-R95 | `KEYMOVE`, `ADDKEY`, `KEYS` and `RECOVERY` are served to any connection the keeper accepts, before the manager check (`keeper.c`, the request handler), so `ERR box` (KR-R22) is not given for them. Since the keeper accepts uid 0 and the desktop's user, any program of the desktop may send them. `KEYMOVE N B64` on a machine without a key moves an open passphrase store to the secret B64 that the sender chose, with no check (the code's comment says "with no helper to ask"), and removes the passphrase slot. `ADDKEY N B64` on a key machine asks the helper only whether keyslot N holds a key, then replaces that keyslot's slot with one made from B64 (`store_add_key()`). Either way the sender can open the store file offline with its own secret, past the keeper's questions (KR-R30), and the user's passphrase or key no longer opens it. |

## 9. Known limitations

M03 9 lists them. Those that bear on these requirements:

- Every desktop program runs as the same user (user 1000 on an installed
  machine), so the keeper tells clients apart by their executables' paths
  (KR-R12), not by users; a root program can read the store file, though
  not open it without a slot's secret.
- An interpreter is refused (KR-R24), since every program it runs would be
  the same client.
- The keeper has one thread; a parked `GET` does not block it, but each
  request is served to its end before the next.

## 10. Related documents

- [M03](../../../ROSLINSPEC/minor/M03-network-keyring.md): the design.
- docs/KEYRING.md: the account.
- [apps/hardkey/spec.md](../hardkey/spec.md): the hardware key and its link.
- [init/spec.md](../../init/spec.md): roslin-init, which starts the keeper and `!Keyring`.
