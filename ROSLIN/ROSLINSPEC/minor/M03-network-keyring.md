# M03 Network settings and the Keyring

This component is two desktop programs and the service behind one of them. Both programs are [application directories](../glossary.md#a), whose names start with `!`. `!Network` is the control panel that shows how the machine reaches the network and lets the user set a fixed address, join a Wi-Fi network, connect file shares and set the clock's time servers. The keyring keeps the user's passwords. It is made of a service process, the [keeper](../glossary.md#k) `roslin-keyring`, which holds an encrypted store of secrets, and a desktop program, `!Keyring`, which makes, unlocks and locks the store and answers the keeper's questions. On a machine whose Home is protected by a hardware key, the store opens with the key and locks with the screen, as [the hardware key](M17-hardkey.md) specifies.

## 1. Purpose

This document specifies the three programs and the protocol that joins the keyring to its clients. It covers these sources:

| Source | What it holds |
|---|---|
| `apps/network/network.cpp` | `!Network`: interface discovery, the Wi-Fi client of [netd](../glossary.md#n), the Shares and Time boxes, the keyring state probe, the painters, the window descriptions and `--set-fixed` |
| `apps/keyring/keeper.c` | `roslin-keyring`: the store's cryptography and file format, the slot kinds, the items, the interpreter check, the hardware key's link, the self-test and the server loop |
| `apps/keyring/kproto.h` | The keyring protocol, as a header with no library: encoding, field parsing, wiping, peer checks, connection and calls |
| `apps/keyring/keyring.cpp` | `!Keyring`, the keyring's desktop manager |
| `apps/network/!Sprites,ff9`, `apps/keyring/!Sprites,ff9` | The two applications' [sprites](../glossary.md#s) |
| `proto/time_choices.h` | The `Choices/Time` file: the 43 time zones, reading and writing |

The keyring serves every program that keeps a secret. Its main clients are roslin-netd, which keeps Wi-Fi passphrases, and roslin-shares, which keeps the passwords of SMB shares. Both are specified in [netd and networking](../key/K17-netd.md).

The component meets part of the [security requirements](../01-high-level-design.md#35-security) of the high-level design. The keeper serves user net (uid 103), under which roslin-netd runs, so that roslin-netd can run as a user other than root (HLD-R22).

## 2. Context

The keeper runs as a service of [roslin-init](../key/K12-init.md). roslin-init starts it before the window server and holds the other end of its control socket. If the keeper ends, roslin-init starts it again at once, up to five times in a minute, and after that once a minute. Each new keeper gets a new control socket. The two desktop programs are [Wimp](../glossary.md#w) [tasks](../glossary.md#t) of [wimpd](../glossary.md#w), the window server, that describe their windows in JSON through [Declaritive](../key/K13-declaritive.md).

```mermaid
flowchart LR
    Init["roslin-init, process 1"]
    Keeper["roslin-keyring serve"]
    Vault["vault file"]
    KR["!Keyring"]
    Net["!Network"]
    Netd["roslin-netd"]
    Shares["roslin-shares"]
    Kernel["Linux network stack"]
    Wimpd["wimpd"]
    Init -- "--ctl socket pair" --> Keeper
    Init -- "starts with a manager fd" --> KR
    Keeper --> Vault
    KR -- "manager requests" --> Keeper
    Net -- "STATUS" --> Keeper
    Netd -- "wifi: GET and PUT" --> Keeper
    Shares -- "smb: GET and PUT" --> Keeper
    Net -- "netd line protocol" --> Netd
    Net -- "runs, password on stdin" --> Shares
    Net -- "starts with --create or --unlock" --> KR
    Net -- "ioctls" --> Kernel
    Net --> Wimpd
    KR --> Wimpd
```

These terms are used throughout the document:

| Term | Meaning |
|---|---|
| Store | The encrypted file `vault` in the keyring's folder. `vault.new` is the file being written and `vault.old` the previous version. |
| Store key | A random 32-byte AES-256 key that encrypts the body of the store. The cipher is AES-256-GCM, which both encrypts and authenticates, so any change to the encrypted bytes is detected. |
| Slot | An entry in the store's header that wraps (encrypts) the store key. A store has between 1 and 4 slots, of three kinds. A passphrase slot, `SLOT_PASS` (1), wraps it under a key derived from the passphrase by Argon2id, a password-hashing function that costs a set amount of time and memory. A key slot, `SLOT_KEY` (2), wraps it under HKDF-SHA256 of a hardware key's keyring output. A sealed slot, `SLOT_SEALED` (4), seals it to the recovery key's public half. |
| Key machine | A keeper that has been given the start's key answer or the link to the hardware key's helper. Its store has key and sealed slots and no passphrase. |
| Item | One kept secret, with its kind, service, account, label and allowed list. |
| Service | The name an item is looked up by, such as `wifi:HomeNet` or `smb://nas/music`. |
| Client name | `linux:` followed by the full path of the client's executable, read from `/proc/<pid>/exe`, with control characters, 0x7F and commas changed to `?`. It is `linux:pid<N>` if the path cannot be read. The keeper holds it in a 256-byte buffer, so a longer name is cut to 255 bytes. |
| Allowed list | An item's comma-separated client names, up to 1024 bytes, that may read the item without a question. |
| Manager | A connection that may send every request. Process 1 is a manager, with the client name `riscos:CLI`. A socket handed to the keeper over its control socket is a manager, with the client name `manager`. |
| Question | A record that a client not on an item's allowed list asked for it. `!Keyring` shows it to the user. |
| Grant | A one-time permission from an "Allow once" answer that no waiting connection took. It lasts 60 s. |
| Interpreter | A client whose path has a folder named `!BASIC`, `!LuaJIT`, `!Python3`, `!Tcl`, `!Lisp`, `!Scheme`, `!Smalltalk`, `!Forth`, `!FasterBASIC`, `!BCPL`, `!Modula2`, `!Erlang`, `!Elixir`, `!Gleam`, `!Livebook`, `!PipeDream` or `!Code` (in any case); or whose leaf name is `mojo`, `rosbas`, `runarm26`, `runarm32`, `taskwindow`, `perl`, `wish`, `tclsh`, a shell's (`busybox`, `sh`, `ash`, `bash`, `dash`) or a debugger's (`lldb`, `lldb-server`, `lldb-dap`, `gdb`); or that is in the glibc root, `/roslin/gl`. Every program an interpreter runs would have the same client name, so the keeper serves none of them. |
| Reserved service | A service whose name starts with `wifi:`, which only roslin-netd may make, or with `smb:`, which only roslin-shares may make. The prefix is matched in any case. |
| User net | uid 103 (`KR_UID_NET`), under which roslin-netd runs. |
| SEQPACKET socket | A Unix-domain socket of type `SOCK_SEQPACKET`. It keeps the boundaries of each message, so one `send()` arrives as one whole packet. Every keyring socket is of this type. |

## 3. Behaviour

### 3.1 The keyring's states

The keyring is in one of four states. Clients see `absent` when no keeper answers. The keeper reports the other three in its `STATUS` reply.

```mermaid
stateDiagram-v2
    [*] --> none : no vault file
    [*] --> locked : vault file exists
    none --> unlocked : CREATE
    locked --> unlocked : UNLOCK, right passphrase
    unlocked --> locked : LOCK
    unlocked --> locked : lock time passes with no use
    unlocked --> unlocked : UNLOCK, wrong passphrase
    locked --> [*] : SIGTERM, SIGINT or SIGHUP
    unlocked --> [*] : signal#58; locks, then ends
```

- In the `locked` state the store key is zeroed and no item is in memory.
- In the `unlocked` state the store key and the items are in the keeper's memory.
- The lock time counts from `last_use`, a second count on `CLOCK_BOOTTIME`, so that time spent asleep counts. If `CLOCK_BOOTTIME` cannot be read, the keeper uses `CLOCK_MONOTONIC`. `last_use` is set by a successful `CREATE`, a successful `UNLOCK`, a successful `GET`, a manager's `PUT` and `REVEAL`.
- A lock time of 0 means that the store never locks by itself.
- A store in format 1 is converted to format 2 at its first successful unlock.

### 3.2 The keeper's start-up

`roslin-keyring serve <dir> [--ctl <fd>]` runs the keeper. It takes these steps:

1. It makes itself undumpable with `prctl(PR_SET_DUMPABLE, 0)`, sets `PR_SET_NO_NEW_PRIVS`, and locks its memory with `mlockall(MCL_CURRENT|MCL_FUTURE)`. If the memory lock fails it logs a warning and goes on.
2. It sets the umask to 077 and makes the store's folder with mode 0700.
3. It ignores `SIGPIPE`. `SIGTERM`, `SIGINT` and `SIGHUP` ask it to stop.
4. It records the folder of its own executable as `bindir`. It recognises roslin-netd and roslin-shares as the programs of those names in that folder.
5. It makes the socket's folder with mode 0700. If the socket's path has no folder or does not fit in a socket address, the keeper logs that the path "cannot be the socket" and exits with status 1. The folder must be a directory owned by the keeper's effective user, or the keeper logs that it "is not a folder of the keeper's own" and exits with status 1. If the keeper runs as root, the folder is given owner 0, group 103 and mode 0710, or 0711 when `ROSLIN_DESKTOP_UID` names a desktop's user other than root. Otherwise its mode is 0700.
6. It removes any old socket, binds and listens with a backlog of 16. If binding or listening fails, it logs `cannot listen` and exits with status 1. If it runs as root, it gives the socket group 103 and mode 0660, or 0666 when the desktop is a user of its own: who is served is decided by the peer's user. If that fails, it logs a warning and goes on.
7. It logs `keeping <path> (there)` or `keeping <path> (not made yet)`.
8. It enters its loop. Each pass polls the listening socket, the control socket and every connection for up to 1000 ms. On each pass it locks the store if the lock time has passed, drops questions 60 s old, retries every waiting `GET`, and answers a waiting `GET` that is 60 s old with `ERR timeout`. It closes every connection that has been open for 5 s without sending a request, unless the connection is a kept manager connection or its `GET` is waiting.
9. When asked to stop, it locks the store, removes the socket and logs `stopped; the keyring is locked`.

If the control socket's far end closes, the keeper closes its end. It then accepts no further manager connections from roslin-init.

### 3.3 Accepting a connection and naming its client

1. The keeper accepts the connection into a free slot from 8 to 31. Slots 0 to 7 are kept for managers. If no slot is free, the connection is closed at once.
2. It reads the peer's credentials with `SO_PEERCRED`, and closes the connection if it cannot read them. It accepts uid 0 and its own effective uid. When it runs as root it also accepts the desktop's user (`ROSLIN_DESKTOP_UID`), as it accepts root, and uid 103, marking that connection as user net.
3. It names the client from `/proc/<pid>/exe`. It records the executable's device and inode numbers and the process's start time (field 22 of `/proc/<pid>/stat`). It refuses the connection if the process is being traced (`TracerPid` is not 0) or has gone.
4. A connection from process 1 becomes a manager with the client name `riscos:CLI`.

### 3.4 Handling a request

1. Unless the connection is a kept manager connection, `peer_same()` checks that the process's executable name, device and inode, and start time still match those recorded. If they do not, the reply is `ERR denied` with the message for `changed`, and the connection is closed.
2. The keeper parses the verb, cut to 31 bytes, and up to 10 fields. Fields after the tenth are ignored. A field that decodes to 4095 bytes or more gives `ERR long`, and the connection is closed unless it is a kept manager connection.
3. A user net connection may send only `STATUS`, or `GET` and `PUT` on a `wifi:` service, and only from `<bindir>/roslin-netd`. Anything else gives `ERR denied` and closes the connection.
   A service's connection, which `SERVICE` made, may send only `GET` and `PUT` of its own kind. Anything else gives `ERR denied`, and the connection stays open. Its `GET` is not asked of the user, and waits without limit while the store is locked.
4. A `GET` or `PUT` from an interpreter gives `ERR interpreter`, and no question is raised. For a manager the check applies to the client the manager names.
5. A non-manager may send only `GET`, `STATUS`, `MANAGE` and `PUT`. Any other verb gives `ERR box`. A `GET` with fewer than 3 fields, or a `PUT` with fewer than 6, gives `ERR args`.
6. After replying, the keeper closes the connection unless it is a kept manager connection or its `GET` is waiting. It wipes the field buffers.

### 3.5 Reading a secret with approval

```mermaid
sequenceDiagram
    participant C as Client program
    participant K as Keeper
    participant M as !Keyring
    participant U as User
    C->>K: GET service account
    K->>K: find item, check allowed list and grants
    K->>K: not allowed: raise a question
    M->>K: PENDING, on each tick
    K-->>M: qid, item, client, label, service
    M->>U: question box
    U->>M: Deny, Allow once or Always
    M->>K: ANSWER qid choice
    K-->>C: OK id account secret, or ERR denied
```

1. If there is no store, the reply is `ERR none`.
2. If the store is locked, the keeper records the client and service as wanted, with the time. A manager is told `ERR locked`. Any other client waits.
3. The keeper finds the item. A missing item gives `ERR notfound`.
4. The client may read the item if it is on the item's allowed list, if its connection holds a grant for the item, or if `take_grant()` finds a grant for that client and item less than 60 s old.
5. Otherwise `ask()` makes or finds a question. If the user has already denied that question, the reply is `ERR denied` and the question is dropped. A manager is told `ERR asked`. Any other client waits.
6. `!Keyring` reads the questions with `PENDING` on its tick and shows the question box. The user's answer goes back with `ANSWER`.
7. `ANSWER always` adds the client to the allowed list and saves the store. `ANSWER once` grants the read. Any other answer denies it. Every connection of that client that waits on the item is answered at once. An `ANSWER` that names no known question, or has fewer than 2 fields, gives `ERR notfound`.
8. If no connection was waiting, "once" becomes a grant for 60 s, and a denial is kept for 60 s so that the next `GET` is refused at once.
9. Before it sends a secret, the keeper checks `peer_same()` again. It replies `OK <id> <account> <secret>` and sets `last_use`.

A waiting `GET` does not block the keeper. The connection is parked and retried on each pass of the loop. After 60 s the keeper replies `ERR timeout`, with the message "Nobody answered" if the store is unlocked, or "The keyring is locked" if it is not.

### 3.6 Making and unlocking the store

`CREATE <pass>`:

1. It refuses with `exists` if a store exists, and with `short` if the passphrase has fewer than 8 UTF-8 characters.
2. It makes a random 32-byte store key and a store of version 2.
3. It makes one passphrase slot. Argon2id derives the wrapping key from the passphrase with t=3 passes, m=65536 KiB and p=1 lane, using a random 16-byte salt. AES-256-GCM wraps the store key with a random 12-byte nonce.
4. It saves the store and leaves it unlocked.

`UNLOCK <pass>` on a locked store:

1. If no store exists, the reply is `none`. Otherwise `read_file()` checks the magic, a version of 1 or 2, a slot count of 1 to 4, a file long enough for the header, a nonce and a tag, each slot's costs, and that the header rebuilt from its parsed values equals the file's bytes. A file that fails a check gives `damaged`.
2. It tries each passphrase slot. For a format 1 store whose passphrase can be written in Latin-1 and differs in that form, it also tries the Latin-1 bytes. If no slot opens, the reply is `wrong`.
3. It decrypts the body with the store key, using the header as additional authenticated data. A failure gives `damaged`.
4. It parses the body's lines. If the store was in format 1, it converts every text and secret to UTF-8, re-keys the slot if the Latin-1 form opened it, and saves.
5. A successful `UNLOCK` sets `last_use` and clears the record of the program that wanted the keyring unlocked.

`UNLOCK` on a store that is already unlocked checks the passphrase with `pass_is_right()`, which compares the unwrapped key with `CRYPTO_memcmp()`. The store stays unlocked whether the passphrase is right or wrong.

`save()` writes the store safely:

1. It takes a new body nonce and seals the body with the header as additional authenticated data.
2. It writes `vault.new` with mode 0600 and calls `fsync()`.
3. If a store exists, it removes `vault.old`, then links `vault` to `vault.old`. If the link cannot be made, it renames `vault` to `vault.old`.
4. It renames `vault.new` to `vault` and calls `fsync()` on the folder.

### 3.7 Starting !Keyring as a manager

Only roslin-init can give `!Keyring` a manager's connection. Any program that wants `!Keyring` runs it, and `!Keyring` asks the keeper to have roslin-init start a proper copy.

```mermaid
sequenceDiagram
    participant P as Some program
    participant A as !Keyring, first copy
    participant K as Keeper
    participant I as roslin-init
    participant B as !Keyring, manager
    P->>A: run with --create or --unlock
    A->>K: MANAGE mode
    K-->>A: OK
    K->>I: START mode, on --ctl
    I->>K: MANAGER and one end of a new socket pair
    I->>B: start with the other end as fd 3
    B->>K: manager requests
```

1. A program, such as `!Network`, runs `!Keyring/!RunImage` with `--create` or `--unlock`. A double-click on `!Keyring` in `Apps` runs it with no option.
2. That copy of `!Keyring` finds no valid `ROSLIN_KEYRING_FD`. It sends `MANAGE <mode>` with a 3000 ms timeout and ends if the reply is `OK`. If the reply is not `OK`, it goes on as an ordinary client.
3. The keeper writes `START\t<mode>` on its control socket and replies `OK`. It sends at most one in any 2 s. A `MANAGE` inside that window also gets `OK`, but nothing is sent. If there is no control socket, or the send fails, the reply is `ERR failed` with the message "Nobody is here to start !Keyring".
4. roslin-init's keyring thread waits on the control socket in polls of 300 ms. It reads the line and, if `Apps/!Keyring/!RunImage` or else `bin/!Keyring/!RunImage` exists, calls `kr_ctl_manager()`. That sends the word `MANAGER` and one end of a new SEQPACKET socket pair to the keeper with `SCM_RIGHTS`. The keeper keeps that end in a free one of its 8 manager slots. If no manager slot is free, the keeper closes the descriptor.
5. roslin-init starts `!Keyring` with the other end as descriptor 3 and `ROSLIN_KEYRING_FD=3`, and a connection to a `roslin-hardkey serve` as descriptor 4 and `ROSLIN_HARDKEY_FD=4`, which `!Keyring` closes at once.
6. The new `!Keyring` makes itself undumpable with `prctl(PR_SET_DUMPABLE, 0)`. It checks that the descriptor is above 2 and is a socket whose peer is process 1. It marks the descriptor close-on-exec, uses it as its connection with `kr_use()`, and unsets the variable. A socket whose peer is not process 1 is closed with the warning `$ROSLIN_KEYRING_FD is not roslin-init's connection: not used`.
7. With `--create` or `--unlock` it waits up to 10 s (40 times 250 ms) while the keeper does not answer. It then ends at once if `--unlock` finds the keyring anything but locked, or if `--create` finds it anything but `none`, which includes a store already there and a keeper that never answered.

`!Keyring` has four windows, all described in JSON:

| Window id | What it holds |
|---|---|
| `keyring` | The main window, with a tick of 200 centiseconds. It states the keyring's state, lists each item as its service, its account and the clients allowed to use it, with `linux:` removed, and has a "Lock" or an "Unlock..." button, or "Make the keyring" when there is none, and "Hardware keys...", which starts `!HardKey`. It is opened only when no option is given. |
| `create` | Two passphrase fields, "Cancel" and "Make". Two passphrases that differ show "The two are not the same. Type them again." |
| `unlock` | One passphrase field, "Not now" and "Unlock" |
| `ask` | The question, "Deny", "Allow once" and "Always" |

On each tick, unless the question box is open, `!Keyring` sends `PENDING` and shows the first question as "\<program\> asks for the password of \<service\> (\<label\>).", with `linux:` removed from the program's name. Unless it was started with an option, it also rebuilds the main window from the keeper's state. Started with `--create` or `--unlock`, it ends when that box is done. Otherwise it ends when its main window is closed. Each field is emptied as soon as it is read.

### 3.8 Unlocking at the desktop's start

1. roslin-init starts the keeper before wimpd. The keeper starts locked.
2. Each time roslin-init starts wimpd for the desktop, and not for the restart box, it waits up to 5 s for wimpd's socket. It then looks for `<keyring folder>/vault` and `!Keyring`, in `Apps` and then in `bin`. If both exist, it prints `roslin-init: the keyring is locked: !Keyring asks for its passphrase` and sets its flag `kr_want_unlock`.
3. The keyring thread starts `!Keyring --unlock` with a manager's connection. If the store is not locked, as when the start's key answer has opened it, that `!Keyring` ends at once. Otherwise its box reads "Unlock the keyring to connect your shares and Wi-Fi."
4. "Unlock" sends `UNLOCK`. A wrong passphrase shows "That is not its passphrase." and the box stays open. "Not now" closes the box, and the program ends.
5. roslin-init polls `STATUS` every 3 s. When it sees `unlocked` and `/proc/net/route` has a default route, it runs `bin/roslin-shares mount-all` once for that unlock. Any state other than `unlocked` lets the next unlock run it again.

### 3.9 !Network's main window

The main window has the id `network`, a width of 1100 and a tick of 200 centiseconds. It holds:

- A route picture, 764 by 88, that shows this machine, the router and the Internet, joined by two links. The first link is green when a hardware interface or the Wi-Fi row is connected. The second is green when a connected interface has a default gateway, or the joined Wi-Fi network has a way out. Otherwise each link is grey.
- One row for each hardware interface, which is an interface for which `/sys/class/net/<if>/device` exists. The rows are titled Ethernet, Wi-Fi, "Ethernet 2" and so on. Each row shows the address or the reason there is none, a lamp and a gear.
- A Wi-Fi row when roslin-netd answers and reports a radio. The radio's own interface then has no row of its own.
- A Shares row and a Time row.
- A fold that lists the interfaces the system made and the name servers from `/etc/resolv.conf`.

The message "This machine has no network hardware." appears when there are no rows. A row's lamp is on, busy, off or fault.

On each tick `!Network` asks netd for its status and reads the interfaces again. It builds a signature string, called the shape, from the parts of the window: whether Wi-Fi is shown, and each interface's name, real flag, connected flag and title. If the shape has changed, it rebuilds the whole window and keeps the fold open or closed as it was. Otherwise it sets the rows' texts and lamps in place, and changes the Wi-Fi row only when its text, icon or lamp has changed.

Closing the main window ends the program.

### 3.10 Setting a fixed address

1. The gear of an interface row fills the address, netmask and gateway from the interface and opens the `netset` dialogue. The netmask field holds `255.255.255.0` until an interface with a netmask fills it.
2. "Set" calls `set_fixed()`. It parses the three values. The gateway may be empty.
3. It saves the interface's address, netmask and flags.
4. It sets the address (`SIOCSIFADDR`), the netmask (`SIOCSIFNETMASK`), brings the interface up (`SIOCSIFFLAGS` with `IFF_UP`), and adds a default route through the gateway (`SIOCADDRT`). A route that exists already (`EEXIST`) is accepted.
5. If a step after the first change fails, it puts back what it changed. It turns the interface off again if it was off and was turned on. It then puts back the address, or 0.0.0.0 if there was none, and the netmask if there was one.
6. On success the dialogue closes. On failure it shows "Not set: " followed by the reason.

`network --set-fixed IF ADDR MASK GW` does the same with no desktop. It prints `set` or the reason, and exits with status 0 or 1.

### 3.11 Joining a Wi-Fi network

```mermaid
stateDiagram-v2
    [*] --> List : Wi-Fi gear#58; scan, then list
    List --> List : open or known network#58; join sent at once
    List --> KeyBox : network needs a passphrase
    KeyBox --> List : Cancel
    KeyBox --> Joining : Join with a passphrase
    Joining --> List : asked network joined#58; key box closes
    Joining --> KeyBox : failed#58; reason and Try again
    Joining --> KeyBox : Wi-Fi is not answering
```

1. The Wi-Fi gear sends `scan`, then `hello`, `status` and `list`, and opens the Wi-Fi box. The box shows up to 10 networks, strongest first, each as a row 720 by 72. Further networks are summed up as "and N more, weaker".
2. Choosing a row by a click, by "Join" or by Return acts on the network. A network already joined is left as it is. A sign-in network ("other") cannot be joined, and the state line says it "wants a kind of sign-in we do not have." A network with no bars "is out of range." An open or known network is joined at once with an empty key.
3. Otherwise the key box opens. Its "Remember the key in the keyring" box is ticked when the keyring is locked or unlocked, and the user may change it only when there is no keyring.
4. If the user asks to keep the key and there is no keyring, `!Network` starts `!Keyring --create` and says "Make the keyring, then Join again."
5. An empty passphrase shows "Type the passphrase first." Otherwise it sends `join <ssid> <key>`, wipes its copy and both fields, and shows "Joining...". If netd refuses the join at once, the box shows netd's reason with a full stop.
6. On each tick (the key box and the Wi-Fi box ask for one every 50 centiseconds), a join of the asked network closes the box. A failure shows the reason followed by ". Try again." A netd that does not answer shows "Wi-Fi is not answering."

The Wi-Fi box has these controls:

- An "On" switch, present only when netd reports that it serves `radio`. Changing it sends `radio on` or `radio off`.
- A "Forget" button, present only when the network under the cursor is known and netd serves `forget`. It sends `forget <ssid>`, and netd drops the network and its passphrase.
- A "Country:" line and its "Change..." button, present only when netd serves `country`. The button opens the country box, a list of "Not chosen" and the countries of `proto/countries.h` by name. "Set", Return or a double click sends `country` and the two letters, or an empty field for "Not chosen". A refusal is shown in the box.
- A "Close" button, which is the box's cancel action. Closing the Wi-Fi box also closes the key box and the country box.
- A "Join" button, which is the box's default action. It is present only when the network under the cursor is not joined, is not a sign-in network, has at least one bar, netd serves `join` and the radio is on.

A refusal from netd for `radio` or `forget` is shown on the box's state line with a full stop added.

The key box has two passphrase fields in the same place, of which one is hidden at any time. The field `key` hides what is typed and the field `keyplain` shows it. The eye button moves the typed text from the field in use to the other, swaps which one is hidden, changes its picture between shut and open, and wipes its own copy of the text.

In the Wi-Fi box, Return (13) joins, Escape (27) closes, Delete (0x7F) forgets, and the arrow keys 0x18E and 0x18F move down and up. The cursor stops at the first and last rows shown. Other keys go to `wimp_process_key()`. A key that reaches no window of `!Network` goes to the Wi-Fi box only while that box is open and the key box is not. While the country box is open these keys are its own: Return sets, Escape cancels, and the up and down arrows move along its list.

### 3.12 Connecting a share

1. The Shares gear opens the Shares box. "Remember the password" is ticked when the keyring is unlocked. A line shows the keyring's state, and an "Unlock..." button appears when it is locked. That button starts `!Keyring --unlock`. The box lists the known shares from `Choices/Shares` and marks those connected.
2. "Connect" with the box ticked and no keyring starts `!Keyring --create` and says "Make the keyring, then Connect again."
3. Otherwise `!Network` reads the fields and empties the password field at once. When the name is known in `Choices/Shares`, it fills in the address and the user from there wherever the form leaves them empty. An empty name or address shows "Give the disc a name and the share's address."
4. It runs `roslin-shares mount NAME UNC [USER]`, and adds `--keep` only when the box is ticked, a user is named and the keyring is unlocked. The program is `$ROSLIN_SHARES_HELPER` if that is set, else `/roslin/bin/roslin-shares` if it can be run, else `roslin-shares` found on `PATH`. `!Network` writes the password and a line end to the helper's standard input, then wipes its copy.
5. On exit status 0 it updates `Choices/Shares` and says "\<name\> is connected: its disc is on the icon bar." The [Filer](../key/K18-filer.md) shows the disc. Otherwise it shows the helper's message.
6. "Disconnect" runs `roslin-shares umount NAME`. On success it says "\<name\> is let go." Run by the desktop's user, roslin-shares cannot mount or unmount: it reads the password, asks the mount service (`share`, `unshare` on `/run/roslin/mount/sock`) to do it, and itself keeps the password in the keyring.

### 3.13 Setting the time

The Time row shows the clock and the status that roslin-init writes to `/run/roslin-time`: the lines "Last set:", "Correction:" and "Next ask:", and the line "Network time is ...". The Time box lets the user turn network time on or off, list the time servers and choose one of 43 time zones. The list has UTC first and the rest by name, and opens with the chosen zone in view. "Set" removes the spaces from the servers and keeps the old zone if the chosen one is not in the table. It writes `Choices/Time` through `rl_time_write()`, which writes `Time.new` and renames it over `Time`.

Where no time zone has been chosen (no `zone` line), the row says so and the clock shows UTC. roslin-init then starts `!Network --first-zone` with the desktop of a disc boot, other than the installer's stick. Its one box asks for the zone and chooses none for the person. "Later" is counted by the `asked` line: the box asks once more at the next start, and then never.

### 3.14 The keyring on a machine with a hardware key

A keeper becomes a key machine's when roslin-init gives it, over the control socket, the start's key answer or the link to the lock screen's helper ([the hardware key](M17-hardkey.md#35-the-lock-screen)). The keeper never talks to the key. It asks the helper on the link.

- **Slots.** A key slot's wrapping key is HKDF-SHA256 of the key's keyring output, with the salt SHA-256 of `ROSLIN keyring` and the slot's 16-byte salt, and no info. The slot's `t` field holds the key's LUKS keyslot. A sealed slot seals the store key to the recovery key: a fresh X25519 pair for each seal, the shared secret through HKDF-SHA256 with the salt SHA-256 of `ROSLIN keyring recovery`, the seal's public half and the recovery key's, then AES-256-GCM. The seal's public half is kept in the slot's `t`, `m`, `p`, salt and the first 4 bytes of its nonce. The file's format is unchanged.
- **Opening.** At the start, `SECRET N B64 L` opens the key slot for keyslot N. `CODE CODE` opens the sealed slot: the keeper asks the helper for the recovery key (`reckey`), opens its private half with Argon2id of the code, and with it the seal. A code that comes before the recovery key is known is held until it is, and wiped at the next lock.
- **Locking.** The idle lock is off. On the helper's `LOCK`, the keeper locks, wipes the session's key answer and asks for the next unlock's (`secret`). The PIN and touch that unlock the screen give it, and the keyring opens with the same assertion.
- **!Keyring's Unlock** sends `KEYUNLOCK PIN`. The keeper passes the PIN to the helper (`secret PIN`); the box says "Touch your key now." and closes when STATUS shows the keyring open, or shows why not. A recovery code typed in the PIN's field opens the sealed slot.
- **Make.** `CREATE` on a key machine needs no passphrase and no code. When the keeper holds the session's key answer, the store is made at once with the key slot and, when the recovery key is known, a sealed slot, and the box says "The keyring is made, locked by your hardware key." Otherwise the box asks for the key's PIN and a touch.
- **The move.** A passphrase store that is open when a key is first enrolled moves to the key at once, on `KEYMOVE`. One that is locked then moves at the first start with the key: `!Keyring` asks for the passphrase one last time. Either way the store gets a new store key, a key slot and a sealed slot, with no passphrase slot and no `vault.old`.
- **Changes from `!HardKey`.** `KEYMOVE N B64 PUB` follows the first enrolment, `ADDKEY` a further key, `KEYS` a removal (the key's slot goes) and `RECOVERY N B64` a new recovery code, after which the keeper asks for the new recovery key and seals the store to it in place of the old seal. The keeper checks the last three against the helper first. `KEYMOVE` comes before there is a helper to ask: the keeper takes it only while the store is open and has no key slot.
- **No recovery.** A store with a key slot and no sealed slot has no recovery. STATUS says so, and `!Keyring`'s window says "It has no recovery yet: if your key is lost its passwords are lost. Make a new recovery code in !HardKey."

## 4. Requirements

### 4.1 The keeper

- **M03-R01** The keeper shall make itself undumpable, set `no_new_privs`, and lock its memory before it reads any store.
- **M03-R02** The keeper shall accept connections only from uid 0, from its own effective uid, and, when it runs as root, from uid 103 and from the desktop's user named by `ROSLIN_DESKTOP_UID`.
- **M03-R03** The keeper shall name each client by the full path of the client's executable, prefixed with `linux:`.
- **M03-R04** The keeper shall refuse a connection whose process is being traced.
- **M03-R05** The keeper shall check before each request, and again before it sends a secret, that the connected process's executable and start time are those it recorded when the connection was accepted.
- **M03-R06** The keeper shall give a manager's rights only to process 1 and to connections handed to it over its control socket.
- **M03-R07** The keeper shall answer every request other than `GET`, `STATUS`, `SERVICE`, `MANAGE`, `HARDKEYAPP`, `PUT`, `RECOVERY`, `KEYS`, `ADDKEY` and `KEYMOVE` from a non-manager with `ERR box`.
- **M03-R08** The keeper shall refuse every `GET` and `PUT` for an interpreter with `ERR interpreter` and raise no question.
- **M03-R09** The keeper shall serve a user net connection only `STATUS`, and `GET` and `PUT` on `wifi:` services, and only from `<bindir>/roslin-netd`.
- **M03-R10** The keeper shall let only `<bindir>/roslin-netd` make `wifi:` items and only `<bindir>/roslin-shares` make `smb:` items.
- **M03-R11** The keeper shall never let a non-manager's `PUT` replace an item that the client is not allowed to read.
- **M03-R12** The keeper shall give a secret to a non-manager only when the client is on the item's allowed list or the user has allowed the request.
- **M03-R13** The keeper shall answer a waiting `GET` with `ERR timeout` 60 s after it arrived if it has not been answered before.
- **M03-R44** The keeper shall give a service a connection only at the request of `<bindir>/roslin-services`, and shall serve on it only `GET` and `PUT` of items whose service begins with the one kind it was made for.
- **M03-R14** The keeper shall lock the store when the lock time has passed since `last_use`, counted on `CLOCK_BOOTTIME`.
- **M03-R15** The keeper shall lock the store and remove its socket when it receives `SIGTERM`, `SIGINT` or `SIGHUP`.
- **M03-R16** The keeper shall wipe every buffer that has held a secret or a passphrase before it frees or reuses it.
- **M03-R17** The keeper shall keep 8 of its connection slots for managers handed to it over the control socket, so that other connections cannot crowd them out.

### 4.2 The store

- **M03-R18** The store shall wrap its store key with a key derived by Argon2id from the passphrase, and encrypt its body with AES-256-GCM using the header as additional authenticated data.
- **M03-R19** The keeper shall refuse to make a store whose passphrase has fewer than 8 UTF-8 characters.
- **M03-R20** The keeper shall refuse to read a store whose header does not rebuild byte for byte from its parsed values, or whose slot costs lie outside the read limits.
- **M03-R21** The keeper shall write the store to `vault.new` and rename it over `vault`, so that a failed write leaves the previous store whole.
- **M03-R22** A change of passphrase shall leave no `vault.old` that the old passphrase can open.
- **M03-R23** A wrong `UNLOCK` sent to an unlocked store shall leave the store unlocked.
- **M03-R24** The keeper shall convert a format 1 store to format 2 at its first successful unlock.

### 4.3 The protocol

- **M03-R25** A client shall connect to the keeper only if the socket's folder is owned by root or by the client's own user, is closed to other users or matches the user net pattern, and the keeper's uid equals the folder's owner.
- **M03-R26** Each request and each reply shall be one SEQPACKET packet of at most 65536 bytes.
- **M03-R27** Every field shall be %-encoded, so that control characters, `%` and 0x7F pass through whole.

### 4.4 !Keyring

- **M03-R28** `!Keyring` shall use a passed connection only if it is a socket whose peer is process 1.
- **M03-R29** The question box shall make Deny both its default and its cancel action, and closing the box shall deny.
- **M03-R30** `!Keyring` shall wipe every copy of a passphrase it has read.

### 4.5 !Network

- **M03-R31** `!Network` shall pass a Wi-Fi passphrase only in a `join` request to netd and a share password only on roslin-shares' standard input, never as a program argument.
- **M03-R32** `!Network` shall never write a password to `Choices/Shares`.
- **M03-R33** `!Network` shall pass `--keep` to roslin-shares only when a user is named and the keyring is unlocked.
- **M03-R34** `set_fixed()` shall put back the interface's address, netmask and flags when any of its steps fails.
- **M03-R35** `!Network` shall talk to netd only if netd's peer uid is 0, 103 or the caller's own.
- **M03-R36** The Wi-Fi box shall show its "Join" button only for a network that is not joined, is not a sign-in network, and has at least one bar, and only while netd serves `join` and the radio is on.
- **M03-R37** The key box's eye button shall move the typed passphrase between the hidden and the shown field and wipe `!Network`'s own copy of it.

### 4.6 The keyring on a key machine

- **M03-R38** On a key machine the keeper shall lock the store when the lock screen's helper says `LOCK`, and shall not lock it for idleness.
- **M03-R39** The keeper shall never open a FIDO device; it shall obtain every key answer from the hardware key's helper.
- **M03-R40** The keeper shall make a key machine's store with no passphrase slot, and shall not ask for the recovery code to make it.
- **M03-R41** The keeper shall check an `ADDKEY`, `KEYS` or `RECOVERY` request against the helper before it changes the store.
- **M03-R42** The move of a passphrase store to a key shall leave no `vault.old` that the passphrase can open.
- **M03-R43** roslin-init shall give the keeper the start's key answer only over the control socket, and shall wipe its own copy once it has been sent.

## 5. Interfaces

### 5.1 Provided: the keyring socket

The keeper listens on `/run/roslin/keyring/socket` (`KR_SOCKET`). `$ROSLIN_KEYRING_SOCKET` replaces the path when it starts with `/` and is shorter than 100 bytes. The socket is of the SEQPACKET kind.

A request is a verb and its fields, separated by tabs. A reply is `OK` and its fields, or `ERR`, a code and a message in words. Each field is %-encoded: a byte below 0x20, `%` or 0x7F becomes `%` and two hexadecimal digits.

| Request | Who | Reply |
|---|---|---|
| `GET <client> <service> <account>` | Anyone | `OK <id> <account> <secret>`. The client field is read only from a manager, which names the program it asks for. |
| `PUT <client> <kind> <service> <account> <label> <secret> [<allow>]` | Anyone | `OK <id>`. A manager names the client and may add a comma-separated allow list. |
| `STATUS` | Anyone | `OK <state> <items> <minutes> <questions> <wanted> <client> <service>`, and on a key machine `key <slots> <held> <busy> <words> <recovery>` |
| `MANAGE [create\|unlock]` | Anyone | `OK`, or `ERR failed` "Nobody is here to start !Keyring" when there is no control socket or the send fails. Any other mode is sent as empty. |
| `HARDKEYAPP` | Anyone | `OK`, or `ERR failed` "Nobody is here to start !HardKey". roslin-init starts `!HardKey` with a helper that runs as root. |
| `SERVICE <kind>` | `roslin-services` beside the keeper | `OK`, with one end of a socket pair in `SCM_RIGHTS`: a connection that stays open and takes `GET` and `PUT` for items of that kind alone, with no question asked. `mail:` is the one kind |
| `CREATE <pass>` | Manager | `OK`. On a key machine the field is the key's PIN and the reply `OK made`, or `OK asked` when the outcome comes by `STATUS`. |
| `UNLOCK <pass> [<pin>]` | Manager | `OK`. The PIN is for the move to the key. |
| `KEYUNLOCK <pin>` | Manager, key machine | `OK asked`, and the outcome comes by `STATUS`; `OK` alone when the store is open at once. A recovery code may take the PIN's place. |
| `KEYMOVE <n> <b64> [<pub>]`, `ADDKEY <n> <b64>`, `KEYS`, `RECOVERY [<n> <b64>]` | A program of root's: the hardware key's helper, `roslin-hardkey serve` | `OK` |
| `LOCK` | Manager | `OK` |
| `PASSWD <old> <new>` | Manager | `OK` |
| `TIMEOUT [<minutes>]` | Manager | `OK <minutes>`, the lock time after the request. While the store is locked, a request with no minutes is served and one with minutes gives `ERR locked`. |
| `LIST` | Manager, unlocked | `OK` and one field of lines `id kind service account label allowed`, tab-separated, with no secrets |
| `DELETE <id>` | Manager, unlocked | `OK` |
| `REVEAL <id>` | Manager, unlocked | `OK <secret>` |
| `ALLOW <id> <client>`, `DISALLOW <id> <client>` | Manager, unlocked | `OK` |
| `PENDING` | Manager, unlocked | `OK` and lines `qid item client label service` for the questions not yet answered |
| `ANSWER <qid> <always\|once\|deny>` | Manager, unlocked | `OK` |

These rules apply to the requests:

- In the `STATUS` reply, the state is `none`, `locked` or `unlocked`. On a key machine the further fields are the word `key`; the slots, a letter each (`k` a key's, `s` sealed, `p` a passphrase's, `r` an older recovery code's, `1` a kind 1 slot while locked); 1 if the keeper holds the session's key answer; 1 while a key action that `!Keyring` began is under way; what that action says now; and 1 if the store has a sealed slot. The item count is 0 while the store is locked. The "wanted" field is 1 if a program found the store locked in the last 60 s and it is still locked. The last two fields name that program and the service it wanted.
- `GET` looks up the service without regard to case and the account exactly. An empty account takes the first item for the service. A service of the form `scheme://host/path` falls back to `scheme://host`.
- `PUT` with an empty kind makes a `password` item. An empty label is replaced by the service. An empty service gives `ERR args`. The client is added to the item's allowed list.
- `PUT` replaces the item with the same service, compared without regard to case, and exactly the same account, an empty account included.
- A non-manager's `PUT` on a locked store gives `ERR locked`, or `ERR none` if there is no store. It gives `ERR denied` if it would replace an item that the client may not read, and `ERR reserved` for a reserved service of another program. A `PUT` that would make a new item gives `ERR full` when the store holds 1024 items or more.
- `TIMEOUT` clamps its value to 0 to 1440 minutes, where 0 means never, and saves it in the store.
- `PASSWD` needs a new passphrase of at least 8 UTF-8 characters, or it gives `ERR short`. On a locked store it first unlocks with the old passphrase. On an unlocked store a wrong old passphrase gives `ERR wrong` and the store stays unlocked. When every slot is a passphrase slot, it makes a new store key, wraps it again in every passphrase slot, saves, and removes `vault.old`.
- `DELETE`, `REVEAL`, `ALLOW` and `DISALLOW` give `ERR notfound` for an unknown item number.
- `LIST` does not count as use of the keyring.

### 5.2 Provided: the control socket

`--ctl <fd>` names one end of a SEQPACKET socket pair whose other end roslin-init holds.

| Direction | Message | Meaning |
|---|---|---|
| roslin-init to keeper | `MANAGER`, with one descriptor in `SCM_RIGHTS` | Keep this descriptor as a manager connection with the client name `manager` |
| Keeper to roslin-init | `START\t<mode>` | Start `!Keyring` with a manager connection. The mode is `create`, `unlock` or empty. |
| Keeper to roslin-init | `APP\thardkey` | Start `!HardKey` with a helper that runs as root |
| roslin-init to keeper | `SECRET N B64 L` or `CODE CODE`, with no descriptor | The start's key answer. It makes the keeper a key machine's |
| roslin-init to keeper | `HARDKEY`, with one descriptor in `SCM_RIGHTS` | The link to the lock screen's helper. roslin-init keeps a copy and sends it again to a keeper started again |

### 5.3 Provided: commands

| Command | What it does |
|---|---|
| `roslin-keyring serve <dir> [--ctl <fd>]` | Runs the keeper over the store in `<dir>` |
| `roslin-keyring get <service> [<account>]` | Prints the secret on standard output. It waits up to 65 s. It exits with 0 on success, 1 on a refusal with the message on standard error, and 2 if no keeper answers. |
| `roslin-keyring status` | Prints `<state>, <n> items, locks after <t> minutes`. It waits up to 5000 ms, and exits with 2 if no keeper answers. |
| `roslin-keyring selftest <dir>` | Runs the store's checks with no keeper. It is the only command that works off Linux. |
| `!Keyring [--create\|--unlock]` | The desktop manager. It is installed as `/roslin/Apps/!Keyring/!RunImage`. |
| `network [--netd SOCKET] [--time-status FILE] [--shares-helper PROGRAM] [--keyring-state FILE]` | `!Network`. The options are for tests. |
| `network --first-zone` | Asks for the time zone if none is chosen, and ends with the answer |
| `network --set-fixed IF ADDR MASK GW` | Sets a fixed IPv4 address with no desktop. An empty gateway means none. |

Bad arguments to `roslin-keyring` print the syntax and exit with status 2.

### 5.4 Provided: the `kproto.h` functions

| Function | Purpose |
|---|---|
| `kr_socket()` | The socket's path |
| `kr_put(out, at, max, v, n)` | Appends a %-encoded field and returns the new offset, or `max` if it did not fit |
| `kr_field(msg, len, nth, out, max)` | Copies field `nth`, decoded and cut to fit `max`, and returns its length, or -1 if there is no such field. Field 0 is the verb or `OK`. It never decodes `%00`. |
| `kr_wipe(p, n)` | Wipes a buffer through a volatile pointer, so that the compiler cannot drop the writes |
| `kr_peer(fd, &pid)` | Returns the peer's uid, or -1, from `SO_PEERCRED`, and stores the peer's process id through `pid` if it is given |
| `kr_connect()` | Connects after checking the folder and the keeper's uid. A failed check gives `EACCES`, a missing folder `ENOENT`, and a path too long `ENAMETOOLONG`. `connect()`'s own errors pass through. |
| `kr_use(fd)` | Makes `fd` the kept connection that later calls use |
| `kr_call(verb, fields, nf, reply, max, timeout_ms)` | Sends one request and waits for its reply. It fails with `E2BIG`, `ETIMEDOUT` or `ECONNRESET`, among others. |
| `kr_ctl_manager(ctl)` | Makes a socket pair, sends one end over the control socket, and returns the other |
| `kr_ctl_give(ctl, word, len, fd)` | Sends a word and, if `fd` is not -1, one descriptor over the control socket |
| `kr_ok(reply, n)` | Tells whether a reply is `OK` |

In a `GET` reply, `kr_field()` index 3 is the secret. In an `ERR` reply, index 1 is the code and index 2 the message. `kr_call()` uses a static request buffer and must not be called from two threads at once. On a kept connection it drains stale replies before it sends.

### 5.5 Used

| From | What |
|---|---|
| [Declaritive](../key/K13-declaritive.md) | Window creation, update, polling, field access and painters. The event kinds tick, click, submit, close, change, key, quit and "not ours". The widgets window, form, stack, row, card, picture, heading, text, input, checkbox, switch, list box, fold, lamp, icon button, button and spacer. |
| [The Wimp client](../key/K03-libriscos-wimp.md) | `wimp_start_task()`, `wimp_process_key()`, `wimp_set_caret_position()` and the paint primitives |
| [The OS layer](../key/K04-libriscos-os.md) | `ro_icon_sprites()`, which loads an application's `!Sprites` and `!SpritesV` |
| [The look](../key/K10-gfx-look.md) | The icon sprites and the gear painter |
| [netd and networking](../key/K17-netd.md) | roslin-netd's line protocol (`proto/netd_proto.h`): `hello`, `status`, `scan`, `list`, `join`, `forget`, `radio`, `country`. roslin-shares' `mount`, `umount`, `list` and `mount-all`. |
| [roslin-init](../key/K12-init.md) | Starting and restarting the keeper, the control socket, starting `!Keyring`, `/run/roslin-time`, and `mount-all` after an unlock |
| [The Filer](../key/K18-filer.md) | Showing mounted shares as discs on the icon bar |
| OpenSSL 3 libcrypto | Argon2id through `EVP_KDF`, `EVP_aes_256_gcm()`, `RAND_bytes()`, `OPENSSL_cleanse()`, `CRYPTO_memcmp()` |
| `rosgd/alphabet.h` | Counting UTF-8 characters and converting Latin-1 text |
| Linux | `SO_PEERCRED`, `SCM_RIGHTS`, `accept4()`, `prctl()`, `mlockall()`, `CLOCK_BOOTTIME`, `/proc`, `getifaddrs()`, `/sys/class/net`, `/proc/net/route`, `/etc/resolv.conf`, `/proc/mounts`, and the interface ioctls |

### 5.6 Provided: the hardware key's link

The link is a SEQPACKET socket pair between the keeper and `roslin-hardkey lock`. Each packet is a verb and %-encoded fields, as on the keyring socket.

| Direction | Packet | Meaning |
|---|---|---|
| Keeper to helper | `secret` | Give the keyring output of the next assertion the helper makes itself |
| Keeper to helper | `secret PIN` | Make an assertion now with this PIN and a touch |
| Keeper to helper | `code CODE` | Is CODE this Home's recovery code? |
| Keeper to helper | `slots` | Which LUKS keyslots hold a key |
| Keeper to helper | `reckey` | The volume's recovery key |
| Helper to keeper | `SECRET N B64 L` | The key in keyslot N answered; its keyring output; the keyslots enrolled |
| Helper to keeper | `CODE CODE` | The screen was unlocked with the recovery code |
| Helper to keeper | `NO WORDS`, `SAY WORDS` | No answer, and why; what the user is asked meanwhile |
| Helper to keeper | `CODEOK 1\|0`, `SLOTS L` | The answers to `code` and `slots` |
| Helper to keeper | `RECKEY PUB SALT T,M,P NONCE PRIV` | The recovery key, or `RECKEY` alone when the volume has none |
| Helper to keeper | `LOCK` | The screen has locked |

## 6. Configuration and files

### 6.1 The store file

The store lives at `<home>/.roslin/keyring/vault`, with mode 0600 in a folder of mode 0700. `<home>` is `$ROSLIN_HOME`, or roslin-init's own home folder if that is unset. Its format is called `BOXKEYR1` and is shared with BOX.

| Part | Size | Contents |
|---|---|---|
| Magic | 8 bytes | `BOXKEYR1` |
| Version | 4 bytes, little-endian | 2 is written. 1 and 2 are read. |
| Slot count | 4 bytes | 1 to 4 |
| Each slot | 92 bytes | kind, t, m, p (4 bytes each), salt (16), nonce (12), wrapped key and tag (32 + 16) |
| Body nonce | 12 bytes | Random for each save |
| Body | variable | AES-256-GCM ciphertext |
| Tag | 16 bytes | The body's GCM tag |

The header is at most `16 + 4 * 92` bytes. The slot wrap uses no additional authenticated data. On reading, a passphrase slot must have t from 1 to 16, m from 8 to 1048576 KiB and p from 1 to 4. A store with passphrase slots alone is written byte for byte as before, and BOX's keeper, which skips a kind it does not know, reads a key machine's store and opens nothing in it.

The plain body is text. It starts with `#timeout\t<minutes>` and `#next\t<id>`. A key machine's store may also have `#recovery`, which names an older recovery code's kind 1 slot by its salt, and `#recoverykey`, which names the recovery key the store is sealed to. Each further line is one item of 9 tab-separated %-encoded fields: id, kind, service, account, label, allowed, made, changed and secret. The times are seconds since 1970.

Each text field of an item has a fixed buffer. The buffer holds the terminating zero, so the longest text is one byte less.

| Item field | Buffer in bytes |
|---|---|
| kind | 16 |
| service | 512 |
| account | 256 |
| label | 256 |
| allowed | 1024 |

The keeper turns control characters and 0x7F in the kind, service, account and label into spaces, so that a `LIST` or `PENDING` line cannot be forged.

### 6.2 !Network's files

| File | Contents |
|---|---|
| `$ROSLIN_HOME/Choices/Shares` | One line for each known share: name, address and an optional user, separated by spaces. Bytes up to and including space, `%` and 0x7F are written as `%XX`. It is written to `Shares.new` and renamed. roslin-shares reads the same format. |
| `$ROSLIN_HOME/Choices/Time` | The lines `network on` or `network off`, `servers A,B` with spaces removed (only when servers are given), `zone NAME` (only when a zone is chosen) and `asked N`, how often "Later" was the answer. With no file, network time is on and the zone is `UTC`. A zone that is not one of the 43 is ignored. |
| `/run/roslin-time` | The time status that roslin-init writes and `!Network` reads |

### 6.3 Variables and options

| Variable | Meaning |
|---|---|
| `ROSLIN_KEYRING_SOCKET` | The keeper's socket path |
| `ROSLIN_KEYRING_FD` | The manager descriptor (3) that roslin-init gives `!Keyring`. It is unset once read. |
| `ROSLIN_HOME` | The base of `.roslin/keyring` for roslin-init, and of `Choices` for `!Network`. `!Network` uses `.` if it is unset. |
| `ROSLIN_NETD`, `--netd` | netd's socket. The default is `/tmp/roslin-netd.sock`. |
| `ROSLIN_TIME_STATUS`, `--time-status` | The time status file. The default is `/run/roslin-time`. |
| `ROSLIN_SHARES_HELPER`, `--shares-helper` | A program to run in place of roslin-shares. It is also asked `list` in place of reading `/proc/mounts`. |
| `ROSLIN_KEYRING_STATE`, `--keyring-state` | A file whose first word replaces the keyring's state in `!Network` |
| `NETWORK_DIR` | Where `!Network` finds its `!Sprites`. The default is the folder of the program itself. |
| `PATH` | `!Network` finds `!Keyring` in the `Apps` beside its first entry, or in that entry itself. The default is `/roslin/bin`. |

The lock time is kept in the store body. It is 15 minutes by default.

### 6.4 Build and installation

The [build system](../key/K20-build-test.md) builds `!Network` and `!Keyring` as ordinary programs and makes their application directories. It builds `roslin-keyring` as a static musl program linked with libcrypto from NetSurf's sysroot. On the Mac host it uses Homebrew's `openssl@3`. Every program that includes `kproto.h` is rebuilt when the header changes. In the machine's image, `sys/bin` holds `roslin-keyring`, and `sys/Apps` holds `!Keyring` and `!Network`.

## 7. Errors and limits

### 7.1 The keyring's error codes

| Code | Message |
|---|---|
| `locked` | The keyring is locked |
| `none` | There is no keyring yet |
| `notfound` | Nothing in the keyring for that |
| `denied` | Not allowed to use that |
| `asked` | Waiting for permission: answer in !Keyring |
| `wrong` | Wrong passphrase |
| `exists` | There is a keyring already |
| `short` | A passphrase needs 8 characters or more |
| `damaged` | The keyring cannot be read: it has been altered or damaged |
| `args` | Wrong number of fields. An unknown verb gives "Unknown request". |
| `box` | Only the keyring's manager may do that |
| `failed` | The keyring could not be written |
| `timeout` | Nobody answered |
| `long` | A field is too long |
| `full` | The keyring is full |
| `reserved` | Only the Wi-Fi and shares services keep items of that kind |
| `interpreter` | An interpreter cannot use the keyring: every program it runs would be the same client |
| `pin` | Type your key's PIN, then touch the key |
| `nohelper` | The hardware key's helper is not running: restart the machine |
| `busy` | The hardware key is busy: try again in a moment |
| `nokeymachine` | No hardware key is enrolled on this machine |

The message "The program that connected is not the one asking" is sent with the code `denied`.

A failed save during a format conversion leaves the store unlocked, and the store is converted again at the next unlock. A failed `PASSWD` puts back the old key and slots.

### 7.2 Errors in the desktop programs

- `!Keyring` treats a missing reply to `STATUS` as the state `absent`. Its main window then says "The keyring's keeper is not running." A `CREATE` or `UNLOCK` with no reply shows "The keyring's keeper did not answer." in its box.
- A refused `CREATE` shows the keeper's message in the box. A refused `UNLOCK` shows "That is not its passphrase." for `wrong`, and the keeper's message for any other code. The box stays open in both cases.
- `!Keyring` ends after more than 20 poll errors in a row, which happen when wimpd has gone.
- `!Network` shows "Wi-Fi is not answering" when netd fails, or netd's own reason with a full stop added. A refusal with no reason reads "It was not done".
- `!Network` shows roslin-shares' output with its `roslin-shares: ` prefix and trailing line ends removed, and capitalised. After a failed mount it also ends the message with a full stop. If the helper cannot be started, the message is "roslin-shares is not on this machine".
- `set_fixed()` reports "no socket", a value that "is not four numbers", or a failed step ("the address", "the netmask", "turning it on", "the gateway") with the system's reason. Off Linux it reports "addresses are set only on Linux".
- A failed write of `Choices/Time` shows "The Choices could not be written."

### 7.3 Limits

| Limit | Value |
|---|---|
| Request or reply | 65536 bytes |
| Fields in a request | 10, each under 4095 bytes once decoded |
| Verb | 31 bytes |
| Client name | 255 bytes |
| Connections | 32, of which 8 are kept for managers |
| Idle connection | Closed after 5 s |
| Questions held | 16. When the table is full, the oldest question is dropped. |
| Grants held | 16. When the table is full, the oldest grant is replaced. |
| Wait for a `GET`, life of a grant or a denial | 60 s |
| Items made by non-managers | 1024 |
| Lock time | 15 minutes by default, 0 to 1440 |
| Argon2id costs written | t=3, m=65536 KiB, p=1 |
| Slots | 4 |
| Passphrase | At least 8 UTF-8 characters |
| `START` messages | At most one in 2 s |
| `!Keyring`'s wait for the keeper | 10 s |
| `!Keyring`'s field buffer | 8192 bytes |
| netd reply | 2 s in all, no silence longer than 1.5 s, at most 262144 bytes, at most 4096 networks |
| Wi-Fi box rows | 10 |
| `Choices/Shares` line | 800 bytes: name 63, address 511, user 127 |

| Caller | Request | Timeout |
|---|---|---|
| `!Keyring` | `CREATE`, `UNLOCK` | 30000 ms |
| `!Keyring` | `STATUS`, `LIST`, `ANSWER`, `LOCK`, `MANAGE` | 3000 ms |
| `!Keyring` | `PENDING` | 2000 ms |
| `!Network` | `STATUS` | 1500 ms |
| roslin-init | `STATUS`, every 3 s | 2000 ms |
| roslin-shares | `GET` | 70000 ms |
| roslin-shares, roslin-netd | `PUT` | 5000 ms |
| roslin-netd | `GET` | 5000 ms by default, 2000 ms in some joins |
| roslin-netd | `STATUS` | 1500 ms |
| `roslin-keyring get` | `GET` | 65000 ms |
| `roslin-keyring status` | `STATUS` | 5000 ms |

### 7.4 Concurrency

The keeper has one thread. Its loop serves one request at a time. A waiting `GET` is a parked connection, and anything else that connection sends while it waits is wiped and ignored. In roslin-init, one thread owns the control socket and another runs the `mount-all` poll. `!Network` and `!Keyring` are single-threaded tasks driven by Declaritive's poll and their ticks. Their calls to netd and the keeper have bounded timeouts.

## 8. Verification

| Suite | What it checks |
|---|---|
| `roslin-keyring selftest` | `none` from an unlock with no store; making a store; the `short` and `exists` errors; a secret holding a tab, a line end and `%`; that locking wipes; a wrong passphrase; case-insensitive lookup; the fall-back from `smb://nas/music` to `smb://nas`; replacement by `PUT`; `PASSWD`; labels stripped of control characters; items with no account; `DELETE`; that an altered body or header is refused; no clear text in `vault.old`; the format 1 conversion with the pound sign; and the interpreter check |
| `krtest` (`tests/krtest.cpp`) | The self-test; `roslin-keyring status` exiting with 2 when no keeper runs; then a served keeper with the test as manager and copies of itself as clients: `CREATE` refused on the socket file; put and get; a refusal and a question under the client's full path; reserved services; a refusal after `exec` on a held connection; interpreters refused with no question; a ROSAPPS `!RunImage` served; `MANAGE` giving `START\tcreate`; a manager served past 40 idle connections, which are then closed; a locked store's bytes hold no secret; wrong and right unlocks; `PASSWD`; the socket removed on `SIGTERM`; and `!Keyring` refusing a socket pair not made by process 1 |
| `apptest` (`tests/apptest.cpp`) | `!Network`'s Wi-Fi row and box against `tests/fakenetd`, its keys, the passphrase eye, forgetting, the radio switch, and the keep box with `--keyring-state` set to `none` or `unlocked`; the Shares box against a fake roslin-shares, with the password only on standard input and the `Choices/Shares` content; the Time box writing `Choices/Time`, and `--first-zone`'s box |
| `nettest` (`tests/nettest.cpp`) | roslin-netd as user net with a root keeper: the socket folder's mode 0710 and the socket's mode 0660 with group 103; Wi-Fi keys moved into the keyring; a rejoin from the keyring; a refusal while the keyring is locked |
| `stage0-hardkey`, `run-vm.sh arm\|intel --hardkey` | The key machine's keyring with the real helper: `reckey` on the link, Make asking nothing, the store sealed, the recovery code recovering it, the lock and the unlock with the screen |
| `run-vm.sh arm --keyring` (`tests/vmtest.py`) | Two boots over one home: the first makes the store with `!Keyring --create` and keeps a share; the second unlocks with `!Keyring --unlock` and mounts the share from the keyring |

The suites are named in `tests/suites.tab`. The [build and test specification](../key/K20-build-test.md) describes how they run.

## 9. Known limitations

- `!Keyring`'s window lists the items and offers only "Lock", "Unlock...", "Make the keyring" and "Hardware keys...". It has no icon on the [icon bar](../glossary.md#i) and no controls for `DELETE`, `REVEAL`, `PASSWD`, `TIMEOUT`, `ALLOW` or `DISALLOW`, although the keeper serves them all. The design note `docs/KEYRING.md` describes a fuller window than the program has.
- Only managers are told `asked` or `locked` at once. Every other client waits for up to 60 s.
- `last_use` is not set by a non-manager's `PUT`, nor by `DELETE`, `ALLOW`, `PASSWD` or `TIMEOUT`. The lock time can therefore pass while roslin-shares or roslin-netd store secrets.
- roslin-init sends no `LOCK` at shutdown. The keyring is locked by the keeper's signal handler.
- There is no TPM slot. A key slot needs the hardware key's helper, which runs only on a machine whose Home is protected.
- Interpreters are recognised by the names of their folders and programs. An interpreter copied outside those folders under another name is served under its own path.
- The keeper cannot tell apart two processes that hold one connection. An `exec` on a held connection is caught only by the executable check in `peer_same()`.
- `MANAGE` requests inside the 2 s window get `OK` but start nothing.
- `LIST` stops at the first line that does not fit in 64 KiB, and `!Keyring` shows at most 8192 bytes of it.
- The threat model guards against mistakes and against programs that are not root. The desktop's programs are not root, so they cannot read the keeper's memory; where the desktop stays root (`roslin.priv=off`, a system on a USB disc) they could while the keyring is unlocked.
- `set_fixed()` works only on Linux and as root. It sets IPv4 only, and the setting does not survive a restart. There is no choice between DHCP and a fixed address.
- `!Network` waits for roslin-shares with no timeout, so a mount that hangs freezes the panel.
- The Wi-Fi row appears only when roslin-netd answers. With no netd, a radio is shown as a plain interface row.
- On a machine with no keeper, such as a Mac host build, the keyring's state is `absent` and `!Network` shows "Keyring: not on this machine".

## 10. Related documents

- [The high-level design](../01-high-level-design.md), especially [who runs as whom](../01-high-level-design.md#102-who-runs-as-whom) and [what a program may run](../01-high-level-design.md#104-what-a-program-may-run)
- [The glossary](../glossary.md)
- [roslin-init and the machine](../key/K12-init.md), which starts the keeper and `!Keyring`
- [The hardware key, the protected Home and the lock screen](M17-hardkey.md)
- [netd and networking](../key/K17-netd.md), which specifies roslin-netd and roslin-shares
- [Declaritive: declared windows](../key/K13-declaritive.md)
- [libriscos: the Wimp client library](../key/K03-libriscos-wimp.md)
- [libriscos: the OS layer](../key/K04-libriscos-os.md)
- [Graphics: the look, themes, sprites, fonts and vector icons](../key/K10-gfx-look.md)
- [The Filer and Filer_Action](../key/K18-filer.md)
- [Build, packaging and test system](../key/K20-build-test.md)
- [Appearance and Display](M02-appearance-display.md), a sibling control panel
- [Task Manager, Free, Pinboard and the Hourglass](M01-desktop-tasks.md)
