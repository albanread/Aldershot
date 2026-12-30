# Network settings and the Keyring

## Introduction and Overview

!Network is the desktop's network panel, for the cables, the Wi-Fi radio, SMB shares and the time. The Keyring keeps the secrets the network needs, Wi-Fi passphrases and share passwords, and any secret a program asks it to keep, in one encrypted store in Home.

The Keyring has three parts:

| Part | What it is |
|---|---|
| The keeper, `roslin-keyring` (`apps/keyring/keeper.c`) | A separate process, started locked by roslin-init before the desktop. It holds the store's key only while unlocked, locked into memory and never dumped |
| The store | `/home/.roslin/keyring/vault`, mode 0600 in a 0700 folder, with the last copy as `vault.old` |
| The manager, `!Keyring` (`apps/keyring/keyring.cpp`) | The desktop program that creates, unlocks, locks, lists and answers. Only a !Keyring that roslin-init started holds a manager's connection |

A program talks to the keeper with the functions of `apps/keyring/kproto.h`, which holds everything in the header so that the keeper, !Keyring, !Network, roslin-init, roslin-netd and roslin-shares share it without a library. The functions that reach the keeper are compiled on Linux only.

Nobody is asked anything until a secret is to be kept. There is no store until the first "Remember", and no unlock box on a machine without one.

## Technical details

### The store

The store is one file, encrypted and authenticated. Argon2id (t 3, 64 MiB, p 1) turns the passphrase into a key that wraps a random store key, and AES-256-GCM seals the items. The format is BOX's, so a store can be carried between the two systems. An item consists of a service, an account, a label, the programs allowed to use it and the secret. The store holds up to four key slots and 1024 items created by programs.

The key is a passphrase of at least 8 characters, typed once at each start. On a machine whose Home is protected by a hardware key, the store has the key's slot and one sealed to the recovery key instead, and opens with the key's PIN and touch (see the chapter *The hardware key*). Changing the passphrase creates a new store key, rewrites the store and removes `vault.old`, so no file is left that the old passphrase opens.

### States

| State | Meaning |
|---|---|
| `absent` | No keeper answers (seen by clients only) |
| `none` | There is no store |
| `locked` | The store exists; its key is wiped and no item is in memory |
| `unlocked` | The key and the items are in the keeper's memory |

The keeper locks after the lock time with no use (15 minutes by default, 0 to 1440, 0 never), when asked, and at shutdown. On a machine with a hardware key the lock time does not apply, and the keyring locks when the screen locks. Use means a secret given, shown or kept; looking at the list is not use. The time is counted on the machine's own clock since it started, including sleep.

### Who may ask

- Each end checks the other. A client connects only if the socket's folder is root's (or its own user's), nobody else can list it or write in it, and the listener is that same user. Other users may pass through root's folder to the socket, because the keeper decides whom it serves by the user of the program that connects. The keeper serves root and its own user, and, when it is root, the desktop's user. A keeper that is root also serves user net (103), for `roslin-netd`, but only `STATUS` and `wifi:` items.
- The client is a program's full path, read from `/proc/<pid>/exe`. The keeper notes the file and the process's start time, and checks them again at each request, so a process that has ended, has become another program or is being traced is refused. A connection that asks nothing is closed after five seconds.
- Interpreters are refused every GET and PUT immediately, with code `interpreter`, because every program an interpreter runs would be the same client. An interpreter is any program in the folder of !BASIC, !LuaJIT, !Python3, !Tcl, !Lisp, !Scheme, !Smalltalk, !Forth, !FasterBASIC, !BCPL, !Modula2, !Erlang, !Elixir, !Gleam, !Livebook, !PipeDream or !Code; any program under `/roslin/gl`; and the programs `mojo`, `rosbas`, `runarm26`, `runarm32`, `taskwindow`, `busybox`, `sh`, `ash`, `bash`, `dash`, `lldb`, `lldb-server`, `lldb-dap`, `gdb`, `perl`, `wish` and `tclsh`. A compiled program, and a ROSAPPS application by its own `!RunImage`, is served.
- Only `roslin-netd` may make a `wifi:` item and only `roslin-shares` an `smb:` item. Any program may keep an item of another kind for itself.
- A service whose description says `keyring mail:` has its own connection from the service manager, on which it can get and keep `mail:` items and no others. The keeper makes one only for `roslin-services` (`SERVICE mail:`).
- A program not on an item's list is refused for the moment and its request is held. !Keyring opens with "\<program> asks for the password of \<service> (\<account>)" and Allow once, Always and Deny, with Deny the default. The program waits up to a minute for the answer. Only a manager is answered `asked` immediately, and should try again.

```mermaid
sequenceDiagram
    participant C as Program
    participant K as Keeper
    participant M as Keyring app
    C->>K: GET, not on the list
    K-->>C: ERR asked, or held
    K->>M: a question is pending
    M->>K: ANSWER once, always or deny
    K-->>C: OK and the secret
```

*A program asks for a secret it is not yet allowed*

The keyring reduces the time during which a secret is exposed to a process running as root, but does not eliminate it.

### The socket

The keeper listens on `/run/roslin/keyring/socket` (`KR_SOCKET`), and `$ROSLIN_KEYRING_SOCKET` replaces it when its value starts with `/` and is shorter than 100 bytes. The socket is of the SEQPACKET kind, with one request in one packet and one reply in one packet, each at most `KR_MAX` (65536) bytes. A request is a verb and its fields, with a tab between them. A reply is `OK` and its fields, or `ERR`, a code and a message in words. Each field is %-encoded. A byte below &20, `%` or &7F becomes `%` and two hexadecimal digits, so a tab or a line end in a secret passes through intact. A request has at most 10 fields, each under 4095 bytes when decoded.

### How the network uses it

- **Wi-Fi.** `roslin-netd` keeps a known network's passphrase as the item `wifi:<network>` once a store exists and is unlocked, after reading it back. The passphrases previously kept in `/home/.roslin/wifi/networks` are moved in, and the file is rewritten without them only when every one has been read back unchanged. A join of a known network takes its key from the keyring, and is refused with a message while the keyring is locked.
- **Shares.** `roslin-shares mount ... --keep` stores a share's password, once the mount has succeeded, as `smb://server/share` with the share's user as the account. `--keyring` takes it from there. A service of the form `scheme://host/path` falls back to `scheme://host`. roslin-init runs `roslin-shares mount-all` once the keyring is unlocked and the machine has a default route.
- !Network never reads a password from the store. It tells the services to use the keyring, and they ask for the secret themselves.

### !Network

The main window shows a picture of the route (this machine, the router, the Internet), a row for each network interface with its address or the reason it has none, a Wi-Fi row when netd reports a radio, a Shares row and a Time row. Each row's gear opens its box:

| Box | What it does |
|---|---|
| An interface's | Sets a fixed IPv4 address, netmask and gateway, restoring what it changed if a step fails |
| Wi-Fi | The radio's switch; up to 10 networks, strongest first, with their signal, a padlock and a tick; Join, Forget and Close; and the country, with Change... to choose another. A network that needs a passphrase that is not kept opens the key box, whose field hides what is typed |
| Shares | The known shares, a form for a new one, *Remember the password*, Connect and Disconnect, and the keyring's state with Unlock |
| Time | From the network on or off, the servers, the time zone, and the last setting |

While no time zone has been chosen, roslin-init starts `network --first-zone` with the desktop, which asks for one in a box of its own. After Later it asks once more, at the next start.

`network --set-fixed IF ADDR MASK GW` sets an address with no desktop and prints `set` or the reason.

### Files

| File | Contents |
|---|---|
| `$ROSLIN_HOME/Choices/Shares` | One line for each known share: name, address and an optional user, with each byte up to space, `%` and &7F written as `%XX`. Never a password |
| `$ROSLIN_HOME/Choices/Time` | `network on` or `off`, `servers A,B`, `zone NAME`, `asked N` (see the chapter *Networking*) |
| `/home/.roslin/wifi/networks` | The known networks, and keys only where there is no keyring |
| `/home/.roslin/wifi/country` | The two letters of the country chosen; absent while none is |

## The keeper's requests

### `GET`

**Syntax**

`GET <client> <service> <account>`

**Answer**

`OK <id> <account> <secret>`

**Use**

Anyone. The client field is read only from a manager, which names the program it asks for. The service is matched without regard to case and the account exactly. An empty account takes the first item for the service.

### `PUT`

**Syntax**

`PUT <client> <kind> <service> <account> <label> <secret> [<allow>]`

**Answer**

`OK <id>`

**Use**

Anyone. Creates or replaces the item of that service and account. An empty kind creates a `password` item, and an empty label becomes the service. The client is added to the item's allowed list. A non-manager's PUT returns `ERR locked` on a locked store, `ERR none` with no store, `ERR denied` if it would replace an item the client may not read, `ERR reserved` for another program's service, and `ERR full` past 1024 items.

### `STATUS`

**Syntax**

`STATUS`

**Answer**

`OK <state> <items> <minutes> <questions> <wanted> <client> <service>`, and on a key machine `key <slots> <held> <busy> <words> <recovery>`

**Use**

Anyone. The state is `none`, `locked` or `unlocked`, and the item count is 0 while locked. `wanted` is 1 if a program found the store locked in the last 60 s, and the last two fields name it and the service it wanted.

### `MANAGE`

**Syntax**

`MANAGE [create|unlock]`

**Answer**

`OK`, or `ERR failed` "Nobody is here to start !Keyring"

**Use**

Anyone. Asks for a !Keyring with a manager's connection to be started. The keeper tells roslin-init, which starts it.

### `CREATE`

**Syntax**

`CREATE <pass>`, `UNLOCK <pass>`, `LOCK`, `PASSWD <old> <new>`

**Answer**

`OK`

**Use**

A manager only. A wrong UNLOCK of an unlocked store leaves it unlocked. PASSWD needs a new passphrase of at least 8 characters (`ERR short`).

### `TIMEOUT`

**Syntax**

`TIMEOUT [<minutes>]`

**Answer**

`OK <minutes>`, or `ERR locked` if a time is given and the keyring is locked

**Use**

A manager only. Returns the lock time, 0 to 1440 minutes, which is kept in the store. With an argument, it first sets the lock time, for which the keyring must be unlocked.

### `LIST`

**Syntax**

`LIST`

**Answer**

`OK` and one field of lines `id kind service account label allowed`, with no secrets

**Use**

A manager, unlocked. Not counted as use.

### `DELETE`

**Syntax**

`DELETE <id>`, `REVEAL <id>`, `ALLOW <id> <client>`, `DISALLOW <id> <client>`

**Answer**

`OK`; REVEAL returns `OK <secret>`

**Use**

A manager, unlocked. `ERR notfound` for an unknown item.

### `PENDING`

**Syntax**

`PENDING`, `ANSWER <qid> always|once|deny`

**Answer**

`OK` and lines `qid item client label service`; `OK`

**Use**

A manager, unlocked. Lists the questions waiting, and answers one.

## The calls

### `kr_socket()`

**Prototype**

```
#define KR_SOCKET   "/run/roslin/keyring/socket"
#define KR_UID_NET  103
#define KR_MAX      65536
static inline const char *kr_socket(void);
```

**On exit**

`$ROSLIN_KEYRING_SOCKET` if it is set (starting with `/` and shorter than 100 bytes), else `KR_SOCKET`.

### `kr_connect()`

**Prototype**

```
static inline int kr_connect(void);
```

**On exit**

A connected socket, or -1 with `errno`: `EACCES` if the folder or the keeper's user fails the check, `ENOENT` if the folder is missing, `ENAMETOOLONG` for a path that is too long.

**Use**

Connects after checking that the socket's folder is root's or the caller's own, that nobody else can list it or write in it, and that the keeper is the same user.

### `kr_use()`

**Prototype**

```
static inline void kr_use(int fd);
```

**Use**

Makes `fd` the kept connection that later calls of `kr_call()` use, as a manager's is.

### `kr_call()`

**Prototype**

```
static inline int kr_call(const char *verb, const char *const *fields, int nf,
                          char *reply, size_t max, int timeout_ms);
```

**On exit**

The reply's length, or -1 with `errno` (`E2BIG`, `ETIMEDOUT`, `ECONNRESET` among others).

**Threads**

It uses a static request buffer, so do not call it from two threads at once.

**Use**

Sends one request and waits up to `timeout_ms` for its reply. On a kept connection it drains stale replies first. Secrets pass through the caller's buffers, so wipe them with `kr_wipe()`.

### `kr_ok()`

**Prototype**

```
static inline int kr_ok(const char *reply, int n);
```

**On exit**

Non-zero if the reply is `OK`.

### `kr_field()`

**Prototype**

```
static inline int kr_field(const char *msg, size_t len, int nth, char *out, size_t max);
```

**On exit**

The field's length, or -1 if there is no such field.

**Use**

Copies field `nth`, decoded and truncated to fit `max`. Field 0 is the verb or `OK`. In a GET reply, field 3 is the secret, and in an `ERR` reply, field 1 is the code and field 2 the message. `%00` is never decoded.

### `kr_put()`

**Prototype**

```
static inline size_t kr_put(char *out, size_t at, size_t max, const char *v, size_t n);
```

**On exit**

The new offset, or `max` if the value did not fit.

**Use**

Appends `n` bytes of `v` to `out` at offset `at`, %-encoded.

### `kr_wipe()`

**Prototype**

```
static inline void kr_wipe(void *p, size_t n);
```

**Use**

Wipes a buffer through a volatile pointer, so that the compiler cannot drop the writes.

### `kr_peer()`

**Prototype**

```
static inline int kr_peer(int fd, int *pid);
```

**On exit**

The far end's user id, or -1, and its process id through `pid` if given.

### `kr_ctl_manager()`

**Prototype**

```
static inline int kr_ctl_manager(int ctl);
static inline int kr_ctl_give(int ctl, const char *word, size_t len, int fd);
```

**Use**

For roslin-init. `kr_ctl_manager()` creates a socket pair, sends one end to the keeper over the control socket and returns the other, for a !Keyring it starts. `kr_ctl_give()` sends a word and, if `fd` is not -1, one descriptor.

## Application notes

### Commands

| Command | What it does |
|---|---|
| `roslin-keyring serve <dir> [--ctl <fd>]` | Runs the keeper over the store in `<dir>` |
| `roslin-keyring get <service> [<account>]` | Prints the secret, waiting up to 65 s; exits with 0, 1 on a refusal, or 2 if no keeper answers |
| `roslin-keyring status` | Prints `<state>, <n> items, locks after <t> minutes` |
| `!Keyring`, `!Keyring --create`, `!Keyring --unlock` | The manager |
| `network [--set-fixed IF ADDR MASK GW]` | !Network, or a fixed address with no desktop |

### Error codes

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
| `args` | Wrong number of fields |
| `box` | Only the keyring's manager may do that |
| `failed` | The keyring could not be written |
| `timeout` | Nobody answered |
| `long` | A field is too long |
| `full` | The keyring is full |
| `reserved` | Only the Wi-Fi and shares services keep items of that kind |
| `interpreter` | An interpreter cannot use the keyring: every program it runs would be the same client |
| `keyed` | The keyring opens with your hardware key: it has no passphrase |
| `nokey` | Unlock the screen with your hardware key first: the keyring is made with its answer |
| `nohelper` | The hardware key's helper is not running: restart the machine |
| `busy` | The hardware key is busy: try again in a moment |
| `notcode` | That is not a recovery code: 32 letters and digits, in eight groups of four |
| `nokeymachine` | No hardware key is enrolled on this machine |

### Keeping a secret from a program

```
const char *f[6] = { "", "", "example:service", "me", "Example", secret };
char reply[512];
int n = kr_call("PUT", f, 6, reply, sizeof reply, 5000);
kr_wipe((void *)secret, strlen(secret));
if (n < 0 || !kr_ok(reply, n)) { /* ERR: field 2 is the reason */ }
```

A program that is not a manager leaves the client field empty, because the keeper names the client itself.
