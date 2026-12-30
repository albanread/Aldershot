# netd, its helpers and the mount service: specification

roslin-netd is the one service that owns the Wi-Fi radio. It finds the
wireless interface, runs wpa_supplicant and drives its control socket,
keeps the known networks and the user's choice of radio on or off, joins,
forgets and scans for its clients, and answers them on a line protocol.
Three helpers sit beside it: `roslin-fetch` makes one HTTP fetch for
URL_Fetcher, `roslin-tls` carries one TLS session for AcornSSL, and
`roslin-shares` mounts SMB shares as discs and is the mount service for
removable discs. This document states what each shall do, in EARS
(section 3.1), one behaviour to a requirement.

It sits under [K17, netd and networking](../../ROSLINSPEC/key/K17-netd.md),
which is the design and states the requirements at a higher level
(K17-Rnn), and touches [M03, network settings and the
Keyring](../../ROSLINSPEC/minor/M03-network-keyring.md) where netd and
roslin-shares use the keyring. docs/NETWORK.md is
the longer account. Every requirement here refines one of K17's or M03's,
and says which, or covers a behaviour K17 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| roslin-netd: the Wi-Fi service, its client of wpa_supplicant, the known networks, the socket server and the `--ask` client | `netd/netd.cpp`, but for its firewall part (the section "The firewall's local network" and its calls in `main()`) |
| the netd wire protocol and its helpers, `peer_ok()` among them | `proto/netd_proto.h` |
| `roslin-fetch` | `netd/fetch.c` |
| `roslin-tls` | `netd/tls.c` |
| `roslin-shares`: SMB shares, and the mount service for removable discs | `netd/shares.c` |
| what the mount service decides about a disc before it mounts it | `netd/discs.h` |

libriscos's side of the two helpers' protocols is stated here only as far
as the helper needs it (5.17, 5.18); the SWIs themselves are
[libriscos/spec/swi-system.md](../libriscos/spec/swi-system.md)'s
(LY-R350 to LY-R367 for AcornSSL, and its URL_Fetcher section).

Out of scope, each specified elsewhere:

- the firewall, `netd/fw.c`, and netd's part that keeps the firewall's
  local-network sets current: [services/spec.md](../services/spec.md)
  (SVC-R133, SVC-R134);
- the keyring's keeper and its client header `apps/keyring/kproto.h`:
  [apps/keyring/spec.md](../apps/keyring/spec.md) (KR-R10, KR-R23 and
  KR-R25 state what the keeper allows user net and roslin-shares);
- roslin-init's start of netd and of the mount service, their users,
  capabilities and restarts, and its runs of `roslin-shares mount-all`:
  [init/spec.md](../init/spec.md) (INIT-R86 to INIT-R95, INIT-R129);
- `!Network`, M03's other half;
- the Internet, Resolver, URL_Fetcher, AcornHTTP and AcornSSL SWIs
  (`libriscos/swix_socket.c`, `swix_url.c`, `swix_ssl.c`), the printer
  finder (`libriscos/mdns.c`) and the time Choices
  (`proto/time_choices.h`), which K17 also covers.

## 2. Terms

K17 and the glossary define netd, wpa_supplicant, the Mesa root, the
keyring, the keeper, a cell and a task. This document adds:

| term | meaning |
|---|---|
| netd | `roslin-netd` serving, with `--machine` or `--ctrl` |
| a machine's netd | netd run with `--machine`: it starts wpa_supplicant itself |
| a client | a connection to netd's socket |
| the radio | the wireless interface and the wpa_supplicant that drives it |
| the radio present | `have_radio`: there is an interface, and on a machine a wpa_supplicant that can be started, or with `--ctrl` one that answers |
| the radio on | `radio_on`: the user's choice, kept in the radio file |
| attached | netd holds a connection to wpa_supplicant's control socket that answered `PING` and `ATTACH` |
| DIR | netd's folder of the known-networks, radio and country files (`--dir`) |
| a known network | a line of `DIR/networks`: a network joined with its key |
| a kept key | a known network's key, in the file or in the keyring |
| the scan | the networks of wpa_supplicant's last `SCAN_RESULTS`, merged by name |
| a step | one run of `step()` |
| the join | the join a client asked for, from its start to its end as joined or failed |
| the helper | `roslin-fetch` or `roslin-tls`, as the section says |
| the mount service | `roslin-shares serve` |
| the discs' folder | `$ROSLIN_DISCS_ROOT` when it begins `/`, else `/run/roslin-discs` |
| a removable disc | a disc the kernel marks removable, or one whose sysfs path lies under a USB controller |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is netd, the `--ask` client, a netd client (`netd_proto.h`),
`roslin-fetch`, `roslin-tls`, `roslin-shares` or the mount service.

### 3.2 Numbers and traces

A requirement is numbered `ND-Rnn`; a number is never reused for a
different requirement. The trace column names the K17, M03 or HLD
requirement it refines, or "K17 n.n" for the section that describes the
behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R22 | privileged programs hold only the capabilities they need: netd runs as user net, wpa_supplicant without `CAP_SYS_CHROOT`, the mount service with two capabilities |
| HLD-R23 | code that parses data from the network runs in a cell: `roslin-fetch` with the network, `roslin-tls` without |
| M03-R09, M03-R10 | the keeper serves netd only `wifi:` items, and `smb:` items only roslin-shares |

## 5. Requirements

### 5.1 netd's start

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R01 | U | netd shall make itself not dumpable before it reads its options or any file. | K17-R10 |
| ND-R02 | U | netd shall take its socket's path from `--socket`, else `$ROSLIN_NETD` when it is set and not empty, else `/tmp/roslin-netd.sock`. | K17 5.3 |
| ND-R03 | U | netd shall take DIR from `--dir`, else `$ROSLIN_HOME/.roslin/wifi` when `ROSLIN_HOME` is set and not empty, else `/home/.roslin/wifi`. | K17 5.3 |
| ND-R04 | X | If neither `--machine` nor `--ctrl PATH` is given, then netd shall say so on standard error and exit with status 2. | K17 5.3 |
| ND-R05 | X | If an option is not one netd knows, or lacks its value, then netd shall print its usage and exit with status 2. | K17 5.3 |
| ND-R06 | U | netd shall ignore `SIGPIPE`, and shall end its loop on `SIGTERM` or `SIGINT`. | K17 8.1 |
| ND-R07 | U | netd shall set its umask to 077 before it makes any file or folder. | K17-R11 |
| ND-R08 | E | When it starts, netd shall load the known networks, the radio choice and the country before it listens. | K17 8.1 |
| ND-R09 | X | If the socket's path does not fit a Unix socket address, then netd shall say so and exit with status 2. | K17 10.1 |
| ND-R10 | U | netd shall remove any file at its socket's path, then bind, listen with a backlog of 8, and set the socket's mode to 0600, or to 0666 when the desktop has a user of its own (`$ROSLIN_DESKTOP_UID`). | K17-R03 |
| ND-R11 | X | If netd cannot make, bind or listen on its socket, then it shall log the reason and exit with status 1. | K17 10.1 |
| ND-R12 | E | When it is listening, netd shall log how many networks it knows and whether the radio is wanted on. | K17 8.1 |
| ND-R13 | U | netd shall set close-on-exec on its listening socket, each client, and its connection to wpa_supplicant, so that wpa_supplicant inherits none of them. | K17-R02 |
| ND-R14 | E | When its loop ends, a machine's netd shall stop wpa_supplicant; netd shall then close its connection to wpa_supplicant, remove its socket and exit with status 0. | K17 8.1 |

### 5.2 The loop and the clients

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R20 | U | netd shall be one process with one thread, waiting in `poll()` on its socket and its clients for no more than 10 s at a time. | K17 9 |
| ND-R21 | E | When a connection arrives from root, netd's own user or the desktop's user (`$ROSLIN_DESKTOP_UID`), read with `SO_PEERCRED`, and netd has fewer than 16 clients, netd shall accept it as a client that does not block. | K17-R05 |
| ND-R22 | E | When a connection arrives from any other user, or netd has 16 clients, netd shall accept it and close it at once. | K17-R05 |
| ND-R23 | E | When a client is readable, netd shall read up to 2048 bytes from it and overwrite its read buffer with zeros. | K17-R09 |
| ND-R24 | E | When a client's input holds a whole line, netd shall answer the line, append the answer to the client's output, and overwrite the line with zeros. | K17-R09 |
| ND-R25 | E | When netd has answered a line, it shall make the next step due within 50 ms. | K17 8.1 |
| ND-R26 | U | netd shall write as much of a client's output as the socket takes, and keep the rest for later. | K17 8.1 |
| ND-R27 | X | If a client's input holds more than 4096 bytes without a line end, then netd shall drop the client. | K17-R06 |
| ND-R28 | X | If a client's output holds more than 262144 bytes not yet written, then netd shall drop the client. | K17-R06 |
| ND-R29 | E | When a client's read gives end of file, or a read or write fails other than with `EAGAIN` or `EINTR`, netd shall drop the client. | K17 8.1 |
| ND-R30 | E | When a step is due, netd shall run it, and make the next due 0.2 s later while joining and 1.0 s later otherwise. | K17 8.1 |

### 5.3 The protocol

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R40 | U | A request and each answer line shall be fields separated by a TAB and ended by a newline. | K17 5.1 |
| ND-R41 | U | A field shall be escaped: each byte below 32, the byte 127 and `%` written as `%` and two upper-case hexadecimal digits. | K17 5.1 |
| ND-R42 | U | Unescaping shall accept the digits in either case, and leave as it is a `%` not followed by two hexadecimal digits. | K17 5.1 |
| ND-R43 | U | Splitting a line shall always give at least one field, which may be empty. | K17 5.2 |
| ND-R44 | E | When netd receives `hello`, with any further fields, it shall answer `ok`, `netd 1`, `scan`, `join`, `forget`, `radio` and `country`. | K17 5.1 |
| ND-R45 | E | When netd receives `status`, with any further fields, it shall answer `ok` and the ten fields of 5.4, and note the time as the last time a client asked. | K17 5.1 |
| ND-R46 | E | When netd receives `scan`, it shall note the time as the last time a client asked and answer `ok`. | K17 5.1 |
| ND-R47 | E | When netd receives `scan` while the radio is on, it is attached and no join is in progress, it shall ask wpa_supplicant for `SCAN` and make the next scan of its own due 15 s later. | K17 5.1 |
| ND-R48 | E | When netd receives `list`, it shall note the time as the last time a client asked, and answer `ok N` followed by N lines `net SSID BARS KIND KNOWN JOINED`. | K17 5.1 |
| ND-R49 | E | When netd receives `join` with two or more fields, it shall start the join of 5.9 with the second field as the network and the third, if any, as the key, and answer `ok` if the join has started or `err` and words otherwise. | K17 5.1 |
| ND-R50 | E | When netd has answered a `join`, it shall overwrite the third field with zeros. | K17-R09 |
| ND-R51 | E | When netd receives `forget` with exactly two fields, it shall forget the network as 5.11 says, and answer `ok` or `err` and words. | K17 5.1 |
| ND-R52 | E | When netd receives `radio on` or `radio off`, in exactly two fields, it shall switch the radio as 5.11 says, and answer `ok` or `err` and words. | K17 5.1 |
| ND-R53 | X | If a request is not one of those above, or has the wrong number of fields, then netd shall answer `err` and "Not a request netd knows". | K17-R07 |
| ND-R54 | U | Every `err` answer shall carry plain words that can be shown to the user, and never a key. | K17 10.1 |

### 5.4 The status and the list

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R60 | U | The `status` answer shall hold, in this order, `radio=`, `state=`, `ssid=`, `bars=`, `addr=`, `via=`, `why=`, `failed=`, `country=` and `seq=`. | K17 5.1 |
| ND-R61 | U | `radio=` shall be `none` while the radio is not present, and otherwise `on` or `off` as the user chose. | K17 5.1 |
| ND-R62 | U | `state=` shall be `joining` while a join is in progress; else `joined` while the radio is present and on and wpa_supplicant is in `COMPLETED`; else `failed` after a join that failed; else `idle`. | K17 8.4 |
| ND-R63 | U | `ssid=` shall be the network being joined while joining, the joined network while joined, and empty otherwise. | K17 5.1 |
| ND-R64 | U | `bars=` and `addr=` shall be the joined network's bars and the radio's IPv4 address while joined, and 0 and empty otherwise. | K17 5.1 |
| ND-R65 | U | `via=` shall be the route of 5.14; `why=` and `failed=` the reason and the network of the last join that failed, empty when none or when cleared. | K17 5.1 |
| ND-R66 | U | `seq=` shall start at 1. | K17 5.1 |
| ND-R67 | U | netd shall raise `seq` at every change to the state, the network, the bars, `radio=`, `addr=`, `via=` or the list that a client could see. | K17-R18 |
| ND-R68 | S | While the radio is off or not present, the list shall be empty. | K17 8.6 |
| ND-R69 | U | Otherwise the list shall give the joined network first, then the scan's networks strongest first, then the known networks that are out of range, each name once. | K17 8.6 |
| ND-R70 | U | A list line's `BARS` shall be 0 for a known network that is out of range, and 1 to 4 by 5.12 for any other. | K17 5.1 |
| ND-R71 | U | A list line's `KIND` shall be `other` for a network the scan marks other, `open` for one the scan marks open, `key` for any other in the scan, and for one not in the scan `open` when it is known with no kept key, else `key`. | K17 5.1 |
| ND-R72 | U | A list line's `KNOWN` shall be `1` for a known network, and `JOINED` `1` for the joined one while no join is in progress; each shall otherwise be `0`. | K17 5.1 |

### 5.5 Keys

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R80 | U | netd shall write no key to a log line, an answer, the status or a file other than `DIR/networks`. | K17-R08 |
| ND-R81 | U | netd shall give a key to wpa_supplicant only in `SET_NETWORK ID psk`. | K17 12 |
| ND-R82 | U | netd shall overwrite with zeros every copy of a key it makes (the client's input, a request line and its fields, a key typed, read from the file or fetched from the keyring, a command that carries it, and the text of `DIR/networks`) once it has used it, and before it frees the memory. | K17-R09 |
| ND-R83 | E | When a join ends, as joined or failed, or is ended by a forget, a radio switch or an attach, netd shall overwrite the join's key with zeros. | K17-R09 |
| ND-R84 | U | netd's log shall never name a network; it shall count networks, and name only the kind of key a join uses. | K17 10.1 |

### 5.6 The known networks and the radio files

(The country's file is in 5.27.)

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R90 | U | netd shall make DIR with mode 0700, and each missing folder above it with mode 0755, and set DIR's mode to 0700 each time it writes a file there. | K17-R11 |
| ND-R91 | U | `DIR/networks` shall hold one escaped line for each known network, newest first: `net SSID KEY`, or `net SSID`, an empty field and `keyring` when the key is in the keyring. | K17 5.13 |
| ND-R92 | U | An empty key with no `keyring` field shall mean an open network. | K17 7.1 |
| ND-R93 | U | `DIR/radio` shall hold `on` or `off` and a newline. | K17 5.13 |
| ND-R94 | U | netd shall write each file as `NAME.new`, made with mode 0600, write it whole, call `fsync()` and rename it over `NAME`. | K17-R11 |
| ND-R95 | X | If a write, the `fsync()` or the rename fails, then netd shall remove `NAME.new` and report the failure. | K17-R11 |
| ND-R96 | U | On reading `DIR/networks`, netd shall take a line only when it has at least three fields, the first is `net` and the name is not empty, and shall ignore a later line of a name it already has. | K17 8.1 |
| ND-R97 | X | If `DIR/networks` exists and cannot be read, then netd shall log that the known networks could not be read. | K17 8.1 |
| ND-R98 | U | netd shall take the radio as wanted off only when `DIR/radio`'s first line begins `off`, and as wanted on otherwise, a missing file included. | K17-R17 |
| ND-R99 | X | If `DIR/networks` cannot be written, then netd shall log that the known networks could not be written, with the reason. | K17 10.1 |

### 5.7 The keyring

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R100 | U | netd shall ask the keeper for `STATUS` every 10 s, waiting at most 1.5 s, and take its state as empty (no keeper), `none`, `locked` or `unlocked`. | K17 8.3 |
| ND-R101 | E | When the keyring's state differs from the last one read, netd shall log the new state. | K17 8.3 |
| ND-R102 | U | netd shall never make a store: it shall store keys only while the keyring is `unlocked`. | K17 8.3 |
| ND-R103 | U | netd shall store a key as the item whose service is `wifi:SSID`, of kind `password`, with an empty account and the description "a Wi-Fi network's passphrase", waiting at most 5 s. | K17 8.3, M03-R10 |
| ND-R104 | U | netd shall count a key as stored only when a `GET` of the item, waiting at most 5 s, gives back the same key. | K17-R16 |
| ND-R105 | S | While the keyring is unlocked and some known network's key is in the file, netd shall store each such key at the next `STATUS`. | K17 8.3 |
| ND-R106 | E | When every key in the file has been stored, netd shall mark each of those networks as kept in the keyring, overwrite their keys in memory with zeros, write the file, and log how many it moved. | K17-R16 |
| ND-R107 | X | If any key in the file cannot be stored, then netd shall log the failure and leave every key in the file. | K17-R16 |
| ND-R108 | E | When the keyring becomes unlocked and some known network's key is in it, netd shall give all the known networks to wpa_supplicant, if the radio is present and on and no join is in progress. | K17 8.3 |
| ND-R109 | U | netd shall fetch a key from the keyring with a `GET` of `wifi:SSID`, waiting at most 2 s when it gives all the known networks or ends a failed join, and at most 5 s otherwise. | K17 9 |

### 5.8 Following wpa_supplicant

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R110 | U | netd shall send each control command as one datagram and wait for its answer, at most 2 s unless this document says otherwise. | K17 7.1 |
| ND-R111 | U | A datagram that begins with `<` and arrives while netd waits for an answer shall be kept as an event for the next step. | K17 7.1 |
| ND-R112 | X | If a command cannot be sent, its answer does not come in time, or a receive fails, then netd shall close the connection, so that it attaches again. | K17 7.1 |
| ND-R113 | S | While not attached, netd shall try to attach at most every 0.5 s, but not while a machine's radio is off. | K17 8.2 |
| ND-R114 | U | On Linux netd shall bind its own end of the control socket to the abstract name `roslin-netd-PID-N`, a new N for each attempt. | K17 8.2 |
| ND-R115 | U | netd shall count an attach as made only when wpa_supplicant answers `PONG` to `PING` within 1 s and `OK` to `ATTACH`. | K17 8.2 |
| ND-R116 | X | If an attach with `--ctrl` fails while the radio is present, then netd shall mark the radio not present and raise `seq`. | K17 8.2 |
| ND-R117 | E | When netd attaches, it shall log that wpa_supplicant answers, mark the radio present, clear the current state, end a join in progress as idle, give all the known networks, and raise `seq`. | K17 8.2 |
| ND-R118 | U | At each step netd shall read the waiting events without blocking, in pieces of up to 4 KiB. | K17 7.1 |
| ND-R119 | E | When an event holds `CTRL-EVENT-SCAN-RESULTS`, netd shall read the scan's results in that step. | K17 8.2 |
| ND-R120 | U | At each step netd shall ask for `STATUS` and take `wpa_state`, `ssid` (unescaped from wpa_supplicant's form) and `id`. | K17 8.2 |
| ND-R121 | U | netd shall count itself on a network only in the `COMPLETED` state, and then ask `SIGNAL_POLL` for its `RSSI`; otherwise the network is none and the level -100 dBm. | K17 8.2 |
| ND-R122 | E | When the state, the network or, while on a network, the bars differ from the last step's, netd shall raise `seq`. | K17-R18 |
| ND-R123 | U | netd shall read the scan's results when they are new or more than 5 s have passed since it last read them. | K17 8.2 |
| ND-R124 | S | While the radio is on, no join is in progress and a client has asked for `status`, `scan` or `list` in the last 30 s, netd shall ask for `SCAN` every 15 s. | K17 8.2 |
| ND-R125 | U | To give all the known networks, netd shall remove every network from wpa_supplicant and, unless the radio is off, give each known network, newest first, with a priority counting down from the number of known networks, and enable it. | K17 8.3 |
| ND-R126 | X | If a known network's key is in the keyring and cannot be fetched, then netd shall leave that network out when it gives them all. | K17 8.3 |
| ND-R127 | E | When it has given all the known networks, netd shall log how many it gave, and ask wpa_supplicant to `RECONNECT` and to `SCAN`. | K17 8.3 |

### 5.9 Starting a join

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R130 | X | If the radio is not present, then netd shall refuse a join with "There is no Wi-Fi in this machine". | K17 8.4 |
| ND-R131 | X | If the radio is off, then netd shall refuse a join with "Wi-Fi is turned off". | K17 8.4 |
| ND-R132 | X | If the name is empty or longer than 32 bytes, then netd shall refuse the join with "That name cannot be a network's". | K17 8.4 |
| ND-R133 | X | If the scan shows the network as `other`, then netd shall refuse the join with "That network wants a kind of sign-in we do not have". | K17-R14 |
| ND-R134 | U | The join's key shall be the key typed, or when none is typed the known network's kept key, fetched from the keyring when it is there. | K17 8.4 |
| ND-R135 | X | If no key is typed and the known network's key is in a keyring that gives nothing, then netd shall refuse with "Its passphrase is in the keyring, which is locked: unlock it, or type the passphrase". | K17 8.4 |
| ND-R136 | X | If there is no key and the scan shows the network as not open, then netd shall refuse with "That network needs a passphrase". | K17 8.4 |
| ND-R137 | X | If a key is neither 64 hexadecimal digits nor 8 to 63 bytes with no byte below 32 and no 127, then netd shall refuse it with "A passphrase has at least 8 characters", "A passphrase has at most 63 characters" or "A passphrase cannot hold that character", before it sends anything to wpa_supplicant. | K17-R13 |
| ND-R138 | U | netd shall give a network with an empty key as open only when it is to be open: a key expected and not to hand shall be refused with "That network's passphrase is not to hand". | K17 8.4 |
| ND-R139 | U | To give a network, netd shall remove any entry it gave before for that name, `ADD_NETWORK`, and set `ssid` as `P"..."` with wpa_supplicant's escapes, `scan_ssid 1` and the priority. | K17 8.4 |
| ND-R140 | U | For an open network netd shall set `key_mgmt NONE`. | K17 8.4 |
| ND-R141 | U | For a network with a key netd shall set `key_mgmt` from the scan: `SAE` when it offers SAE alone, `WPA-PSK WPA-PSK-SHA256 SAE` when it offers both, and `WPA-PSK WPA-PSK-SHA256` when it offers PSK alone or is not in the scan. | K17 8.4 |
| ND-R142 | U | For a network with SAE netd shall set `ieee80211w` to 2 when it offers SAE alone and 1 when it also offers PSK. | K17 8.4 |
| ND-R143 | U | netd shall give a 64-digit key unquoted and any other key as a quoted passphrase. | K17 8.4 |
| ND-R144 | X | If wpa_supplicant does not take a step of giving the network, then netd shall remove the new entry and refuse with "Wi-Fi is not answering", "That name cannot be a network's", "Wi-Fi did not take that network" or "That passphrase is not one a network can have". | K17 8.4 |
| ND-R145 | X | If wpa_supplicant does not take `SELECT_NETWORK`, then netd shall remove the network and refuse with "Wi-Fi did not take that network". | K17 8.4 |
| ND-R146 | E | When a join has started, netd shall enter the joining phase, set its end to the join timeout from now, set its counts of not-found and refused events to 0, clear `why=` and `failed=`, and raise `seq`. | K17 8.4 |
| ND-R147 | U | The join timeout shall be 30 s, unless `--join-timeout` sets it. | K17-R15 |
| ND-R148 | E | When a join has started, netd shall log only whether its key is none, typed now or kept. | K17 8.4 |
| ND-R403 | E | When a join that is not refused by ND-R130 to ND-R137 is asked for while another is in progress, netd shall first end the earlier one as idle, remove its network as it was tried and raise `seq`; and when that network is known and not the one now asked for, give it back as ND-R162 says. | K17 8.4 |
| ND-R404 | E | When wpa_supplicant has taken `SELECT_NETWORK`, netd shall discard the events that came before its answer, but for `CTRL-EVENT-SCAN-RESULTS`, so that they do not end the new join. | K17 8.4 |

### 5.10 The end of a join

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R150 | E | When wpa_supplicant is in `COMPLETED` on the join's network id, netd shall end the join as joined. | K17-R12 |
| ND-R151 | U | netd shall add a network to the known networks only when a join of it ends as joined. | K17-R12 |
| ND-R152 | E | When a join ends as joined, netd shall put the network first among the known networks, in place of any earlier entry of that name, and write the file. | K17 8.4 |
| ND-R153 | E | When a join with a key ends as joined while the keyring is unlocked, netd shall store the key, and keep only the marker `keyring` in the file when the key came back the same. | K17 8.4 |
| ND-R154 | E | When a join ends as joined, netd shall enable every network it has given, return to idle, raise `seq`, and log how many networks it knows. | K17 8.4 |
| ND-R155 | S | While joining, netd shall act on the events below only, and on `CTRL-EVENT-SSID-TEMP-DISABLED` only when its `id=` is the join's or it has none. | K17 8.2 |
| ND-R156 | E | When `CTRL-EVENT-SSID-TEMP-DISABLED` arrives for the join's network, netd shall end the join as failed with `wrong-key` when its reason is `WRONG_KEY`, and `refused` otherwise. | K17 8.4 |
| ND-R157 | E | When an event says "pre-shared key may be incorrect", netd shall end the join as failed with `wrong-key`. | K17 8.4 |
| ND-R158 | E | When the third `CTRL-EVENT-NETWORK-NOT-FOUND` of the join arrives, netd shall end it as failed with `not-found`. | K17 8.4 |
| ND-R159 | E | When the third `CTRL-EVENT-ASSOC-REJECT` or `CTRL-EVENT-AUTH-REJECT` of the join arrives, netd shall end it as failed with `refused`. | K17 8.4 |
| ND-R160 | E | When the join timeout passes, whether or not wpa_supplicant answers, netd shall end the join as failed with `not-found` after a not-found event and `timeout` otherwise. | K17-R15 |
| ND-R161 | E | When a join ends as failed, netd shall record the reason and the network for `why=` and `failed=`, remove the network as it was tried, and log the reason. | K17 8.4 |
| ND-R162 | E | When a join of a known network ends as failed, netd shall give it back with its kept key and priority 0, unless that key is in the keyring and cannot be fetched. | K17 8.4 |
| ND-R163 | E | When a join ends as failed, netd shall enable every network it has given, ask wpa_supplicant to `REASSOCIATE`, enter the failed phase and raise `seq`. | K17 8.4 |

### 5.11 Forgetting a network and switching the radio

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R170 | X | If the network to forget is not known, then netd shall refuse with "That network is not one we know". | K17 8.5 |
| ND-R171 | E | When it forgets a network, netd shall remove it from the known networks and write the file. | K17 8.5 |
| ND-R172 | X | If the file cannot be written on a forget, then netd shall answer "The known networks could not be written", and the network shall stay known. | K17 8.5 |
| ND-R173 | E | When it has forgotten a network, netd shall end a join of it, remove it from wpa_supplicant, clear `why=`, `failed=` and a failed phase, raise `seq` and log how many it knows. | K17 8.5 |
| ND-R174 | U | A forget shall leave the network's keyring item as it is. | K17 8.5 |
| ND-R175 | E | When the radio is switched to the choice it already has, netd shall answer `ok` and do nothing. | K17 8.5 |
| ND-R176 | X | If the radio file cannot be written, then netd shall answer "The choice could not be kept", and shall leave the radio and the choice it reports as they were. | K17-R17 |
| ND-R177 | E | When the radio is switched and the file written, netd shall end any join, clear `why=` and `failed=`, and raise `seq`. | K17 8.5 |
| ND-R178 | E | When a machine's radio is switched off, netd shall stop wpa_supplicant and take the interface down. | K17 8.5 |
| ND-R179 | E | When a machine's radio is switched on, netd shall let wpa_supplicant be started at once, with the restart delay reset. | K17 8.5 |
| ND-R180 | E | When the radio is switched on while netd is attached, netd shall give all the known networks. | K17 8.5 |
| ND-R181 | E | When the radio is switched off while netd is attached, netd shall remove every network from wpa_supplicant and ask it to `DISCONNECT`. | K17 8.5 |
| ND-R182 | E | When the radio is switched off, netd shall clear the scan and the current state. | K17 8.5 |

### 5.12 The scan

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R190 | U | netd shall read `SCAN_RESULTS` skipping its first line and any last line without a newline, and take from each line the level (the third field), the flags (the fourth) and the name (the rest, unescaped from wpa_supplicant's form). | K17 8.6 |
| ND-R191 | U | netd shall leave out a line with fewer than five fields, and a network whose name is empty or all zero bytes. | K17 8.6 |
| ND-R192 | U | A network shall be `sae` when its flags hold `SAE`, `psk` when they hold `PSK`, open when they hold none of `WPA`, `RSN`, `WEP` and `OWE`, and `other` when it is none of open, `sae` and `psk`. | K17 8.6 |
| ND-R193 | U | netd shall merge the lines of one name into one entry with the strongest level and the union of `sae` and `psk`, and sort the entries stably, strongest first. | K17 8.6 |
| ND-R194 | U | A level shall give 4 bars at -60 dBm or more, 3 at -70 dBm or more, 2 at -80 dBm or more, and 1 below that. | K17 8.6 |
| ND-R195 | X | If `SCAN_RESULTS` gets no answer, then netd shall keep the scan it had. | K17 8.6 |

### 5.13 Supervising wpa_supplicant

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R200 | O | Where netd runs with `--machine`, at each step it shall reap a wpa_supplicant that has ended, log how it ended, close the connection, and make its next start due after the smaller of 60 s and `2 << min(starts, 5)` seconds. | K17-R19 |
| ND-R201 | O | Where netd runs with `--machine` and has no interface, or its interface has gone, netd shall take the alphabetically first entry of `/sys/class/net` that has a `wireless` entry, log its name and raise `seq`. | K17 8.7 |
| ND-R202 | X | If a machine has no wireless interface, then netd shall log so once, until one appears, and mark the radio not present. | K17 8.7 |
| ND-R203 | O | Where netd runs with `--machine`, it shall start wpa_supplicant only while the radio is wanted on, none runs and the restart delay has passed. | K17 8.7 |
| ND-R204 | X | If `ROOT/usr/sbin/wpa_supplicant` is not executable, or the root cannot be made ready, then netd shall log the reason once, mark the radio not present, and try again 30 s later. | K17 8.7 |
| ND-R205 | U | To make the root ready, netd shall bind `/dev` and `/sys` recursively, and `/proc` and `/run`, into it only where nothing is mounted there yet. | K17 8.7 |
| ND-R206 | U | netd shall make `/run/roslin` (0755), `/run/roslin/wifi` (0700) and `/run/roslin/wifi/ctrl` (0700) when they are missing. | K17 8.7 |
| ND-R207 | U | netd shall write `/run/roslin/wifi/wpa.conf` with mode 0600, holding only `ctrl_interface=/run/roslin/wifi/ctrl`, `update_config=0` and `p2p_disabled=1`. | K17 12 |
| ND-R208 | E | Before it starts wpa_supplicant, netd shall clear the soft block of every WLAN radio with an rfkill event, bring the interface up, and remove any control socket left at `/run/roslin/wifi/ctrl/IFACE`. | K17 8.7 |
| ND-R209 | U | wpa_supplicant's process shall start a new session, have `/dev/null` as its standard streams, change its root to the Mesa root and its folder to `/`, set `no_new_privs`, and lower `CAP_SYS_CHROOT` from its ambient set, before it runs `/usr/sbin/wpa_supplicant -i IFACE -c /run/roslin/wifi/wpa.conf` with only `PATH` in its environment. | K17-R02, HLD-R22 |
| ND-R210 | X | If the change of root fails, then the process shall exit with 126; if the program cannot be run, with 127. | K17 8.7 |
| ND-R211 | E | When it has started wpa_supplicant, netd shall count the start, take `/run/roslin/wifi/ctrl/IFACE` as the control path, and log the start. | K17 8.7 |
| ND-R212 | U | To stop wpa_supplicant, netd shall send `SIGTERM`, wait up to 3 s for it to end, then send `SIGKILL` and reap it, and send no signal once it has been reaped. | K17 8.7 |
| ND-R213 | U | netd shall set no address. | K17 8.8 |

### 5.14 The route and the address

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R220 | U | netd shall read the routes from `--routes` when given, else on Linux from `/proc/net/route`. | K17 8.8 |
| ND-R221 | U | Among the routes whose destination is 0 and whose flags hold `RTF_UP` and `RTF_GATEWAY`, netd shall take the one with the lowest metric. | K17 8.8 |
| ND-R222 | U | netd shall report `wifi` when that route's interface is the radio's, `wired` for any other, and `none` when there is no such route or no routes can be read. | K17 8.8 |
| ND-R223 | U | netd shall give the radio interface's IPv4 address from `getifaddrs()`, or none. | K17 8.8 |

### 5.15 The log

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R230 | U | A log line shall be at most 400 bytes. | K17 10.1 |
| ND-R231 | O | Where netd runs with `--machine`, it shall write each log line in one write as `<6>roslin-netd: ...`, to `/dev/kmsg` when it can open it and to descriptor 2 otherwise. | K17 10.1 |
| ND-R232 | U | Otherwise netd shall write each log line to standard error as `roslin-netd: ...`. | K17 10.1 |

### 5.16 The clients' side and `--ask`

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R240 | U | A netd client shall check, with `netd::peer_ok()`, that the program listening on netd's socket runs as root, as user net (103) or as the client's own effective user, before it sends anything. | K17-R04, M03-R35 |
| ND-R241 | X | If the peer's credentials cannot be read, then `peer_ok()` shall answer false. | K17-R04 |
| ND-R242 | E | When `roslin-netd --ask [--names] WORD...` runs, it shall send the words as one request to the netd at its socket's path and print each answer line's fields with two spaces between them. | K17 5.3 |
| ND-R243 | X | If no netd listens, or the listener fails `peer_ok()`, then `--ask` shall say so on standard error, send nothing, and exit with status 1. | K17-R04 |
| ND-R244 | U | `--ask` shall read one answer line, or for `list` the first line and the N lines it counts, waiting up to 3 s for each read. | K17 5.3 |
| ND-R245 | U | Unless `--names` is given, `--ask` shall print a network's name (a `net` line's second field, and the values of `ssid=` and `failed=`) only as "(a name of N bytes)". | K17-R20 |
| ND-R246 | U | `--ask` shall print every field with each control character replaced by `?`. | K17-R20 |
| ND-R247 | U | `--ask` shall exit with status 0 when the answer begins `ok`, 1 otherwise, and 2 when no request word is given. | K17 5.3 |

### 5.17 roslin-fetch

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R250 | U | libriscos shall run `roslin-fetch` as `PROG METHOD - UA`, in a cell that has the network and only descriptors 0, 1 and 2, so that the URL is never an argument. | K17-R23, K17-R24, HLD-R23 |
| ND-R251 | X | If fewer than two arguments are given, then `roslin-fetch` shall print its usage and exit with status 2. | K17 5.4 |
| ND-R252 | E | When the URL argument is `-`, `roslin-fetch` shall take the URL from the first line of standard input, without its line end. | K17-R24 |
| ND-R253 | X | If there is no first line, or its first 8191 bytes hold no newline, then `roslin-fetch` shall say so on standard error and exit with status 3. | K17 5.4 |
| ND-R254 | U | `roslin-fetch` shall allow only the `http` and `https` protocols, for the URL and for any redirect. | K17-R25 |
| ND-R255 | U | `roslin-fetch` shall not follow a redirect, so that the program sees the redirect's status and headers. | K17 5.4 |
| ND-R256 | U | `roslin-fetch` shall send its third argument as the `User-Agent` when it is given and not empty, and `ROSLIN URL_Fetcher` otherwise. | K17 5.4 |
| ND-R256a | O | Where a fourth argument is given and not empty, `roslin-fetch` shall ask for the bytes from that number on with a `Range` header, and shall exit with status 2 if it is not a number of at most 18 digits. | K17 5.4, M35 |
| ND-R257 | U | `roslin-fetch` shall allow 30 s to connect, set no limit on the whole transfer, and give up on a transfer slower than 1 byte a second for 120 s. | K17 13 |
| ND-R258 | U | `roslin-fetch` shall check certificates against `$ROSLIN_CA_BUNDLE`, else NetSurf's bundle when it is readable, else curl's own. | K17 11 |
| ND-R259 | U | `roslin-fetch` shall ask for no body for `HEAD`, make a `GET` for `GET`, and give curl any other method but `POST` and `PUT` by its name. | K17 5.4 |
| ND-R260 | E | When the method is `POST` or `PUT`, `roslin-fetch` shall read the rest of standard input whole into memory before it sends anything, and send it as the body. | K17 5.4 |
| ND-R261 | X | If there is no memory for all of the data, then `roslin-fetch` shall send nothing, say so and exit with status 2. | K17 5.4 |
| ND-R262 | U | `roslin-fetch` shall write to standard output the status line and the headers as the server sent them, the blank line after them, and the body. | K17 5.4 |
| ND-R405 | E | When the server sends an interim response, a status from 100 to 199 other than 101, `roslin-fetch` shall write nothing of it. | K17 5.4 |
| ND-R263 | X | If a write to standard output fails, then `roslin-fetch` shall stop the transfer. | K17 5.4 |
| ND-R264 | X | If the fetch fails, then `roslin-fetch` shall write curl's words for the failure on standard error and exit with curl's code; it shall exit with 0 on success. | K17 10.3 |

### 5.18 roslin-tls

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R270 | U | libriscos shall run `roslin-tls` in a cell with no network, with the control socket (`SOCK_SEQPACKET`) as descriptor 3, its own standard error as 2, and the exceptions file, or `/dev/null`, open for reading as 4. | K17-R26, HLD-R23 |
| ND-R271 | U | Each control message shall be at most 1023 bytes, with TAB-separated fields. | K17 5.5 |
| ND-R272 | E | When it starts, `roslin-tls` shall receive one message `GO HOST PROMPT` on descriptor 3 with exactly two descriptors by `SCM_RIGHTS`: the connected network socket and its end of the plaintext pair. | K17-R26 |
| ND-R273 | X | If the first message is not `GO`, or it does not bring two descriptors, then `roslin-tls` shall send `ERR 1 The session was not handed over` and exit with 1. | K17 8.12 |
| ND-R274 | U | `roslin-tls` shall take a host of `-` as no host. | K17 5.5 |
| ND-R275 | X | If the host holds a byte of 32 or below or 127, then `roslin-tls` shall send `ERR 1 The host name is not a name` and exit with 1. | K17 8.12 |
| ND-R276 | U | `roslin-tls` shall make both sockets blocking for the handshake. | K17 8.12 |
| ND-R277 | U | `roslin-tls` shall refuse a TLS version below 1.2. | K17-R27 |
| ND-R278 | U | `roslin-tls` shall load the CA file from `$ROSLIN_CA_BUNDLE`, else NetSurf's bundle when it is readable, else OpenSSL's default places. | K17 8.12 |
| ND-R279 | O | Where a host is given, `roslin-tls` shall send it as the SNI name and check the certificate's names or addresses against it. | K17 8.12 |
| ND-R280 | U | `roslin-tls` shall run the handshake with verification deferred, and judge the result itself once the handshake is done. | K17 8.12 |
| ND-R281 | X | If the handshake fails, then `roslin-tls` shall send `ERR 1 Handshake error (REASON)` and exit with 1. | K17 8.12 |
| ND-R282 | X | If the server sends no certificate, then `roslin-tls` shall send `ERR 2 The server sent no certificate` and exit with 1. | K17 8.12 |
| ND-R283 | U | `roslin-tls` shall treat a certificate as failing verification when the chain or the name check fails, and when no host was given. | K17-R29 |
| ND-R284 | E | When a certificate fails verification, `roslin-tls` shall accept it if a host was given and a line of descriptor 4, read from its start, equals `HOST SHA256HEX` ignoring case. | K17-R28 |
| ND-R285 | X | If a failing certificate is not in the exceptions file and the prompt flag is 0, then `roslin-tls` shall send `ERR 2 The certificate could not be verified (REASON)` and exit with 1. | K17-R28 |
| ND-R286 | E | When a failing certificate is not in the exceptions file and the prompt flag is not 0, `roslin-tls` shall send `CERT VERIFYCODE SUBJECT SHA256HEX REASON`, with each control character of the subject replaced by a space, and wait for the answer. | K17 5.5 |
| ND-R287 | X | If the answer is neither `ACCEPT once` nor `ACCEPT always`, the control socket ended included, then `roslin-tls` shall send `ERR 2 The certificate was refused (REASON)` and exit with 1. | K17-R28 |
| ND-R288 | U | `roslin-tls` shall never write the exceptions file. | K17-R30 |
| ND-R289 | E | When the session is ready, `roslin-tls` shall make the network socket non-blocking and send `OK`. | K17 8.12 |
| ND-R290 | U | `roslin-tls` shall relay through a 16 KiB buffer, reading what OpenSSL already holds before it waits. | K17 8.12 |
| ND-R291 | E | When the server ends, or a read from it fails, `roslin-tls` shall shut the plaintext socket for writing and end the session. | K17 8.12 |
| ND-R292 | E | When OpenSSL cannot write yet, `roslin-tls` shall wait up to 1 s for the network and call `SSL_write()` again with the same bytes. | K17 8.12 |
| ND-R293 | E | When the program ends its side, `roslin-tls` shall send `close_notify`, and carry the server's data to the program until the program has closed its end too. | K17 8.12 |
| ND-R294 | U | `roslin-tls` shall exit with 1 if the session never became ready, and 0 after a session. | K17 10.3 |
| ND-R295 | O | Where `$ROSLIN_TLS_TRACE` is set, `roslin-tls` shall write trace lines to standard error. | K17 11 |

### 5.19 roslin-shares: mounting a share

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R300 | X | If the disc name is not 1 to 15 characters from `A`-`Z`, `a`-`z`, `0`-`9`, `_` and `-`, or is `.` or `..`, then `roslin-shares` shall refuse it. | K17-R34 |
| ND-R301 | X | If the share is not `//HOST/SHARE` with a host of 1 to 255 bytes and a share that is not empty, then `roslin-shares` shall refuse it as "not //SERVER/SHARE". | K17 8.13 |
| ND-R302 | X | If the host ends in `:PORT` and PORT is not a whole number from 1 to 65535, then `roslin-shares` shall refuse it; with no port the port shall be 445. | K17 8.13 |
| ND-R303 | X | If the host cannot be resolved to an IPv4 address, then `roslin-shares` shall refuse it with "there is no server called HOST". | K17 8.13 |
| ND-R304 | U | `roslin-shares` shall take a password only from the first line of standard input or from the keyring, never from its arguments. | K17-R31, M03-R31 |
| ND-R305 | O | Where `--keyring` is given with a user, `roslin-shares` shall ask the keyring for the item whose service is `smb:` and the share as written, with the user as the account, waiting up to 70 s. | K17 8.13 |
| ND-R306 | X | If the keyring gives no password, then `roslin-shares` shall refuse with "the keyring has no password for it" and the keeper's words. | K17 8.13 |
| ND-R307 | E | When a user is given without `--keyring` and standard input is not a terminal, `roslin-shares` shall read the password as one line, with standard input unbuffered. | K17 8.13 |
| ND-R308 | X | If the password line holds more than 510 bytes before its line end, then `roslin-shares` shall refuse with "the password is too long", and shall never mount with part of a password. | K17 8.13 |
| ND-R309 | U | With no user, `roslin-shares` shall mount the share as a guest and read no password. | K17 8.13 |
| ND-R310 | X | If the user, the host or the share holds a comma, then `roslin-shares` shall refuse with "a comma in it cannot be given". | K17-R32 |
| ND-R311 | U | `roslin-shares` shall write each comma of a password twice in the option string. | K17-R32 |
| ND-R312 | U | `roslin-shares` shall make `/run/roslin-shares` and `/run/roslin-shares/NAME` with mode 0755. | K17 8.13 |
| ND-R313 | U | `roslin-shares` shall mount with type `cifs` and `MS_NOSUID` and `MS_NODEV`. | K17-R33 |
| ND-R314 | U | The options shall give the share, the address, the port, the version, `uid=0`, `gid=0`, `file_mode=0666`, `dir_mode=0777` and `noperm`, then the user and password, or `guest`. | K17 8.13 |
| ND-R315 | U | `roslin-shares` shall try SMB 3.0 and then 2.1, and try 2.1 only when 3.0 fails with `EOPNOTSUPP`, `EINVAL` or `EIO`. | K17 8.13 |
| ND-R316 | X | If the option string does not fit in 2600 bytes, then `roslin-shares` shall remove the folder and refuse with "the names are too long". | K17 8.13 |
| ND-R317 | E | When the mount succeeds with `--keep` and a user, `roslin-shares` shall store the password in the keyring under the same service and account, waiting up to 5 s. | K17 8.13 |
| ND-R318 | X | If the keyring does not store the password, then `roslin-shares` shall say so on standard error and leave the share mounted and the exit status 0. | K17 8.13 |
| ND-R319 | E | When the mount succeeds, `roslin-shares` shall print `NAME //HOST/SHARE`. | K17 5.6 |
| ND-R320 | X | If the mount fails, then `roslin-shares` shall remove the folder and give the reason of K17 10.3 for the error. | K17 10.3 |
| ND-R321 | U | `roslin-shares` shall overwrite with zeros every buffer that held the password, and the option strings, before it returns, on every path. | K17 12 |

### 5.20 roslin-shares: unmounting, listing and mounting all

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R330 | X | If the name given to `umount` is not a disc name, then `roslin-shares` shall refuse it. | K17-R34 |
| ND-R331 | E | When `umount NAME` is given, `roslin-shares` shall unmount `/run/roslin-shares/NAME`. | K17 5.6 |
| ND-R332 | E | When that unmount fails as busy, `roslin-shares` shall ask the service manager to release `Share.NAME` and, if it stopped a service, try again every 0.5 s for up to 12 s. | K17 8.13 |
| ND-R333 | E | When the share cannot be unmounted so, `roslin-shares` shall detach it with `MNT_DETACH`. | K17 8.13 |
| ND-R334 | E | When the share has been unmounted or detached, `roslin-shares` shall remove its folder and exit with 0. | K17 8.13 |
| ND-R335 | U | `roslin-shares` shall run the service manager only as `/roslin/bin/roslin-services release WHAT`, never a program its caller names. | K17 8.13 |
| ND-R336 | E | When `list` is given, `roslin-shares` shall print `NAME //SERVER/SHARE` for each `cifs` or `smb3` mount under `/run/roslin-shares`, read from `/proc/mounts`. | K17 5.6 |
| ND-R337 | E | When `mount-all` is given, `roslin-shares` shall read `$ROSLIN_HOME/Choices/Shares` (`/home` when unset), take each line `NAME UNC [USER]`, and decode `%XX` in each field. | K17 8.13 |
| ND-R338 | U | `mount-all` shall skip a share whose folder is already a mount, and mount each other with its password from the keyring, or as a guest when it names no user. | K17 8.13 |
| ND-R339 | U | `mount-all` shall exit with 0 when every mount worked or there is no file, and 1 when any failed. | K17 5.6 |

### 5.21 The mount service: its socket

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R340 | U | The mount service shall listen on `$ROSLIN_MOUNT_SOCK` when it begins `/`, else `/run/roslin/mount/sock`, a socket of mode 0660, made with no moment at which it has any other mode. | K17 5.13 |
| ND-R341 | U | The mount service shall answer only root and the desktop's user (`$ROSLIN_DESKTOP_UID`, or 1000 when it is not set), checked by `SO_PEERCRED` before it reads anything. | K17-R40 |
| ND-R342 | X | If another user connects, then the mount service shall answer `error only the desktop may ask the mount service` and close the connection. | K17-R40 |
| ND-R343 | U | The mount service shall read one line from a connection, one byte at a time and at most 4095 bytes, waiting at most 2 s for each read, so that it takes nothing after the line. | K17 8.16 |
| ND-R344 | X | If no whole line arrives, or the line holds a zero byte, then the mount service shall answer `error the request was not one line`. | K17 8.16 |
| ND-R345 | U | The mount service shall take `disc DEVICE`, `eject NAME`, `discs`, `list`, `unshare NAME` and the `share` request of ND-R407, each with exactly its words, and refuse any other line with an `error` line naming them. | K17 8.16 |
| ND-R346 | U | Each answer shall be its lines and a last line `ok` or `ok ...`, or one line `error WORDS`, and the connection shall then be closed. | K17 8.16 |
| ND-R347 | U | The mount service shall make no mount option, flag or type of a disc from what a caller sends, and of a share only the options of ND-R314. | K17-R40 |
| ND-R348 | O | Where the mount service runs, `roslin-shares disc`, `eject` and `discs` shall send their request to it and copy its answer, its error to standard error, waiting up to 30 s. | K17 5.6 |
| ND-R349 | O | Where no mount service answers, `roslin-shares disc`, `eject` and `discs` shall act themselves. | K17 5.6 |
| ND-R406 | O | Where it does not run as root, `roslin-shares mount` and `umount` shall check the name, and for `mount` the form of the share and the port, then send `share` or `unshare` to the mount service, waiting up to 120 s for the first and 60 s for the second; and if none answers, fail with "the mount service is not running". | K17 5.6 |
| ND-R407 | U | A `share` request shall be the word `share` and four fields, the disc's name, the share, the user and the password, each after a space and `=`, with every space, `%` and control character in it written `%XX`; the mount service shall refuse any other form with "the request was not a share's". | K17 8.16 |
| ND-R408 | U | The mount service shall mount or unmount a share, as 5.19 and 5.20 say, in a child process that gives the answer and ends, and with four at work refuse another with "four shares are being connected already". | K17 8.16 |
| ND-R409 | E | When it has passed a `share` request on or refused it, the mount service shall overwrite the line with zeros. | K17 12 |

### 5.22 The mount service: which discs

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R350 | U | `disc_check()` shall take DEVICE with or without `/dev/`, and accept only a name of 1 to 31 lower-case letters, digits and `_`. | K17 8.16 |
| ND-R351 | X | If the kernel has no such block device, or it has size 0, then `disc_check()` shall refuse it with "there is no such disc" or "there is nothing in the drive". | K17 8.16 |
| ND-R352 | X | If DEVICE is a whole disc that has partitions, then `disc_check()` shall refuse it with "the disc has partitions: name one of them". | K17 8.16 |
| ND-R353 | U | `disc_check()` shall accept only a partition, or a whole disc with no partition table, of a removable disc. | K17-R37 |
| ND-R354 | U | A loop device shall count as removable only where `ROSLIN_DISCS_LOOP` names a folder that holds its backing file. | K17 8.16 |
| ND-R355 | X | If any partition of the disc is mounted outside the discs' folder or is used for swap, then `disc_check()` shall refuse it as "the machine's own disc". | K17-R37 |
| ND-R356 | X | If any partition of the disc has holders, such as the device mapper or RAID, then `disc_check()` shall refuse it with "the machine is using that disc". | K17-R37 |
| ND-R357 | X | If DEVICE itself is mounted in the discs' folder, then `disc_check()` shall refuse it with "it is mounted already". | K17 8.16 |
| ND-R358 | E | When it mounts a device, the mount service shall open `/dev/NAME` without following a link and check that it is a block device of the number sysfs gives. | K17 8.16 |
| ND-R359 | U | `netd/discs.h` shall only read: sysfs, the mount and swap lists, and the partition's first sectors. | K17 2 |

### 5.23 The mount service: the file system and the name

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R360 | U | `disc_probe()` shall read the file system from the partition itself, and accept only ext2, ext3 and ext4 (as `ext4`), FAT12, FAT16 and FAT32 (as `vfat`) and exFAT (as `exfat`). | K17-R38 |
| ND-R361 | X | If the partition holds none of those, NTFS included, then `disc_probe()` shall refuse it with "the disc holds no file system ROSLIN reads (FAT, exFAT or ext4)". | K17-R38 |
| ND-R362 | U | `disc_probe()` shall take an ext file system's label from its superblock, an exFAT label from its root directory's label entry, and a FAT label from the root directory's label entry, else from the boot sector, with `NO NAME` meaning none. | K17 8.16 |
| ND-R363 | U | `disc_probe()` shall read at most 64 KiB of a root directory, and replace each byte of a label outside 32 to 126 with `_`. | K17 8.16 |
| ND-R364 | U | `disc_name()` shall keep letters, digits and `-` from the label, make any other character `_`, write a run of `_` as one, drop `_` at either end, and keep at most 15 characters. | K17 8.16 |
| ND-R365 | U | With no label, or nothing left of it, the name shall be `Disc`. | K17 8.16 |
| ND-R366 | E | When a name is taken, the mount service shall try `NAME2`, `NAME3` and so on to `NAME99`, each cut so that it is at most 15 characters. | K17 8.16 |
| ND-R367 | X | If no name up to the 99th is free, then the mount service shall refuse with "there are too many discs of that name". | K17 8.16 |

### 5.24 The mount service: mounting a disc

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R370 | X | If the discs' folder is not a folder owned by root, a link included, then the mount service shall refuse with "the discs' folder is not the service's". | K17 8.16 |
| ND-R371 | U | The mount service shall make each mount point itself with `mkdir()`, mode 0700, and never mount on a folder that was there. | K17-R39 |
| ND-R372 | U | The mount service shall mount every disc with `MS_NOSUID` and `MS_NODEV`. | K17-R38 |
| ND-R373 | U | The options shall be `uid=1000,gid=1000,umask=077,utf8` for FAT, `uid=1000,gid=1000,umask=077` for exFAT, and none for ext4. | K17 8.16 |
| ND-R374 | E | When a FAT mount fails with `EINVAL`, the mount service shall try again without `utf8`. | K17 8.16 |
| ND-R375 | E | When a mount fails with `EROFS` or `EACCES`, the mount service shall try again read-only. | K17 8.16 |
| ND-R376 | X | If the mount fails, then the mount service shall remove the folder and say why, "this machine's kernel cannot read TYPE discs" for `ENODEV`. | K17 8.16 |
| ND-R377 | E | When a disc is mounted, the mount service shall answer `ok NAME DEVICE`. | K17 5.6 |
| ND-R378 | E | When `discs` is asked, the mount service shall give `NAME DEVICE TYPE` for each disc of its types mounted directly in the discs' folder. | K17 5.6 |

### 5.25 The mount service: watching and ejecting

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R380 | U | The mount service shall look at `/sys/class/block` once a second. | K17 8.16 |
| ND-R381 | U | The mount service shall treat a device as the same one while its name, its number and its disc's `diskseq` are. | K17 8.16 |
| ND-R382 | E | When a device of size above 0 appears, the mount service shall try it once, at the look after the one that found it, with every check of 5.22 to 5.24. | K17 8.16 |
| ND-R383 | E | When a mounted disc's device has gone or become empty, the mount service shall ask the service manager to release `Disc.NAME`, detach the disc, remove its folder, and log so. | K17 8.16 |
| ND-R384 | X | If the name given to `eject` is not a disc name, or no disc of that name is mounted, then the mount service shall refuse it. | K17 8.16 |
| ND-R385 | E | When `eject NAME` is asked, the mount service shall ask the service manager to release `Disc.NAME`, write the files out with `syncfs()`, and unmount the disc without following a link. | K17 8.16 |
| ND-R386 | E | When the unmount fails as busy after a service was stopped, the mount service shall try again every 0.5 s for up to 12 s. | K17 8.16 |
| ND-R387 | X | If the disc is still busy, then the mount service shall not detach it, and answer "files on the disc are open: close them and eject it again". | K17-R41 |
| ND-R388 | E | When a disc has been ejected, the mount service shall remove its folder and not mount that device again until it has gone. | K17 8.16 |
| ND-R389 | U | The mount service shall keep the devices it has seen in a table that holds every block device the kernel lists. | K17 8.16 |

### 5.26 roslin-shares' commands

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R390 | U | `roslin-shares` shall take `mount NAME UNC [USER] [--keep\|--keyring]`, `mount-all`, `umount NAME`, `list`, `disc DEVICE`, `eject NAME`, `discs` and `serve`. | K17 5.6 |
| ND-R391 | U | `roslin-shares` shall take the words that begin `--` from the end of a `mount` command's arguments as its options, and the word after the share, if any, as the user. | K17 5.6 |
| ND-R392 | X | If a `disc` or `eject` argument is longer than 200 bytes or holds a space or a newline, then `roslin-shares` shall refuse it. | K17 5.6 |
| ND-R393 | U | `roslin-shares` shall exit with 0 on success, 1 with one line of words on standard error on failure, and 2 with its usage for a command it does not know. | K17 5.6 |

### 5.27 The country of the radio's rules

`proto/countries.h` is the table of countries: each one's two letters and
its name, those of wireless-regdb's `regulatory.db`.

| id | pat. | requirement | trace |
|---|---|---|---|
| ND-R394 | U | `DIR/country` shall hold the two letters of the country chosen and a newline, and shall not be there while none is chosen. | K17 5.13 |
| ND-R395 | X | If `DIR/country`'s first line is not the letters of a country in the table, then netd shall take none as chosen. | K17-R42 |
| ND-R396 | E | When netd receives `country CC`, in either case, or `country` and an empty field, it shall keep the choice, tell wpa_supplicant, raise `seq` and answer `ok`. | K17-R42 |
| ND-R397 | X | If the letters are not a country's in the table, then netd shall refuse with "That country is not one we know", and change nothing. | K17-R42 |
| ND-R398 | X | If the choice cannot be written or removed, then netd shall refuse with "The choice could not be kept", and change nothing. | K17 8.5 |
| ND-R399 | E | When netd attaches and a country is chosen, it shall send `SET country CC` before it gives any network. | K17-R42 |
| ND-R400 | S | While no country is chosen, netd shall send `SET country 00`, the whole world's rules, at an attach on a Raspberry Pi (`--machine`, and `/proc/device-tree/compatible` begins `raspberrypi,`) or with `--world-rules`, before it gives any network; and shall send no country on any other machine. | K17-R43 |
| ND-R401 | E | When a country is chosen while netd is attached, it shall send `SET country CC`, and `SET country 00` when the choice is taken back; and, with the radio on and no join in progress, ask for a `SCAN`. | K17 8.5 |
| ND-R402 | U | `country=` in the `status` answer shall be the letters of the country chosen, and empty while none is. | K17 5.1 |

## 6. Interfaces

K17 holds them: the netd socket protocol (5.1), the C++ helpers of
`proto/netd_proto.h` (5.2), netd's command line (5.3), `roslin-fetch`'s
(5.4), the `roslin-tls` control protocol (5.5), `roslin-shares`' commands
(5.6), and the files and mount points (5.13). The configuration is K17 11:
of it this document uses `ROSLIN_NETD`, `ROSLIN_HOME`, netd's options,
`ROSLIN_KEYRING_SOCKET`, `ROSLIN_CA_BUNDLE`, `ROSLIN_TLS_TRACE`,
`ROSLIN_MOUNT_SOCK`, `ROSLIN_DISCS_ROOT` and `ROSLIN_DISCS_LOOP`. The
keeper's requests are [apps/keyring/spec.md](../apps/keyring/spec.md)'s;
wpa_supplicant's control commands are K17 6's.

## 7. Verification

The suites are rows of `tests/suites.tab` (K17 14).

| suite | requirements |
|---|---|
| `nettest` (`tests/nettest.cpp`, netd with `--ctrl` against a made-up wpa_supplicant) | ND-R44, ND-R45, ND-R49, ND-R53, ND-R60 to ND-R72 (in part), ND-R80, ND-R81, ND-R84, ND-R90, ND-R94, ND-R98, ND-R103 to ND-R108, ND-R117, ND-R125, ND-R130 to ND-R137, ND-R141 to ND-R143, ND-R150 to ND-R158, ND-R161, ND-R162, ND-R170 to ND-R182, ND-R190 to ND-R194, ND-R220 to ND-R222, ND-R240, ND-R394 to ND-R402 |
| `nettest`, its machine part (as root in a box, netd as user net started by roslin-init's own code) | ND-R240 (another user's listener refused), and the keeper's rules for user net |
| `discs` (`tests/disctest.c`) | ND-R350 to ND-R357, ND-R360 to ND-R366, ND-R373; in a box, ND-R340 to ND-R345, ND-R371, ND-R372, ND-R382, ND-R383, ND-R385, ND-R387 |
| `urltest` (`tests/urltest.c`) | ND-R250, ND-R252, ND-R259, ND-R260, ND-R262, ND-R264 |
| `ssltest` (`tests/ssltest.c` with `tests/nstlsd.c`) | ND-R270, ND-R272, ND-R279, ND-R284 to ND-R287, ND-R289 to ND-R291 |
| `tests/run-vm.sh arm --shares` (`tests/sharestest.cpp`) | ND-R304, ND-R305, ND-R307, ND-R313, ND-R315, ND-R319, ND-R320, ND-R331, ND-R336, ND-R338 |
| `tests/run-desktest.sh` (`tests/desktest.c`, on a running machine or image) | ND-R341 and ND-R406 (in part) |
| `apptest` against the made-up netd of `tests/fakenetd.cpp` | the protocol from the client's side (ND-R40 to ND-R43, ND-R240) |

Tests we want:

- a join while wpa_supplicant stops answering, with `--ctrl`, ended as
  failed at the timeout (ND-R160);
- `seq` raised when a new scan brings a new network, and when the radio
  becomes not present (ND-R67);
- a radio file that cannot be written: the answer, and the status
  unchanged (ND-R176);
- a search of netd's memory after a join, a refused join and a forget for
  the key's bytes (ND-R82), as nettest searches its log and answers now;
- a client that sends 4097 bytes without a line end, one that never reads
  its answers, and a seventeenth client (ND-R22, ND-R27, ND-R28);
- wpa_supplicant's restarts and their delays on a machine (ND-R200), and
  its process's root, `no_new_privs` and ambient set (ND-R209);
- `--ask` with a name holding an escape sequence, with and without
  `--names` (ND-R245, ND-R246);
- `roslin-fetch` asked for `file:`, `ftp:` and a redirect to `file:`
  (ND-R254), and given an over-long URL line (ND-R253);
- `roslin-tls` handed one descriptor, or none (ND-R273), and a host with a
  space (ND-R275); a server offering TLS 1.1 only (ND-R277);
- `roslin-shares mount` with a comma in each of user, host and share, a
  comma in the password, and a port with letters after it (ND-R302,
  ND-R310, ND-R311);
- a share mounted and unmounted through the mount service, a malformed
  `share` line, and a fifth share while four are at work (ND-R406 to
  ND-R408);
- a second join while one is in progress, and an old wrong-key event
  before the answer to `SELECT_NETWORK` (ND-R403, ND-R404);
- `roslin-fetch` given a `100 Continue` before the response (ND-R405);
- `umount` of a busy share with and without a service writing it
  (ND-R332, ND-R333).

## 8. Where the code does not yet keep a requirement

Each entry was checked by reading the code at the lines given. Whether
the bytes left in freed memory survive (ND-R82) depends on the allocator
and needs a run to confirm; that the code does not overwrite them does
not.

| requirement | what the code does |
|---|---|
| ND-R82 | Several copies of a key are freed or left without being overwritten. `do_join()` copies the typed or kept key into a local `key` (`netd.cpp`:707) and returns on every path, refused or started, without wiping it (709 to 751). `give()` builds the `SET_NETWORK ID psk "KEY"` command as a temporary string (582) that is freed as it is. `joined_now()` copies the key into `nk` (759), empties it with `clear()`, which does not overwrite (762), and inserts a copy, leaving `nk` to be freed with the key in it (763). `save_known()` builds the whole file's text, every key in it, in `t` (516) and frees it. `load_known()` reads each line into `line[1024]`, `l` and the fields `v` (452 to 457) and wipes none. In the main loop `c.in.erase(0, e + 1)` (1589) moves the rest of the input down but leaves the old bytes, the key among them, beyond the string's new end; a client dropped with half a line (1596, 1605) frees `c.in` as it is. `netd::fields()` makes a copy of each field with `substr()` and `unescape()` grows a new string (`netd_proto.h`:109, 124), neither wiped. Medium: K17-R09 is broken in each of these places, and a key read from a core file is ruled out only by ND-R01. |
| ND-R160 | A join is ended by its timeout only after a `STATUS` that wpa_supplicant answered (`netd.cpp`:1280, 1303 to 1306). While netd is not attached, `step()` returns before that (1240 to 1247). With `--ctrl` and a wpa_supplicant that has stopped, the status says `state=joining` for as long as it stays stopped; on a machine, until wpa_supplicant has been started again (4 to 60 s), when the attach ends the join as idle, not failed (1253), with no `why=`. Low to medium. |
| ND-R67 | `seq` is not raised when the scan changes the list (`read_scan()`, `netd.cpp`:616), when a machine's radio becomes not present or present again (1184, 1192, 1197, `stop_supplicant()` 1148), when the radio choice changes in memory and the file write fails (811 to 812), or when `addr=` or `via=` changes (computed afresh in `status_line()`, 1356 to 1357). A client that redraws only on a new `seq` misses networks coming into range. Low. |
| ND-R176 | `do_radio()` sets `radio_on` before it writes the file (`netd.cpp`:811) and returns at once when the write fails (812). The status then reports the new choice while nothing was done: a machine's wpa_supplicant keeps running with `radio=off`, or none is started with `radio=on`. Low. |
| ND-R321 | `mount_share()` refuses a comma in the user, host or share (`shares.c`:241) after it has written the password into `epass` (235), and returns without wiping it. The process ends at once. Low. |
| ND-R273 | `roslin-tls` copies two descriptors from any `SCM_RIGHTS` header whatever its `cmsg_len` (`tls.c`:119 to 120). A `GO` that brings one descriptor gives `fds[1]` from the four bytes after it, which are not set, so the check at 122 may pass with a descriptor number that is not the plaintext socket. Only libriscos sends `GO`, always with two. Low. |
| ND-R302 | The port is read with `atoi()` (`shares.c`:215), so `//srv:445x/s` is taken as port 445 and `//srv:x/s` is refused only because `atoi()` gives 0. Separately, the share is copied into `share[256]` with `snprintf()` (208): a longer share is cut short in the `unc=` option, while the source string (262) carries it whole. Low. |
| ND-R144 | `give()` does not check the answers to `scan_ssid`, `priority`, `key_mgmt` for a network with a key, or `ieee80211w` (`netd.cpp`:568, 569, 575, 578). A refused `key_mgmt` leaves wpa_supplicant's default, and the join then fails as `wrong-key` or `timeout` instead of being refused. Low. |
| ND-R389 | The table of devices seen holds 128 (`shares.c`:630, 660). With more block devices of size above 0, a later one gets no entry, and a disc mounted from it is taken as gone at the next look and detached (685, 693). Low: it needs more than 128 such devices; needs a run to confirm on a real system. |
| ND-R204 | `prepare_root()` returns false when `/run` cannot be bound (`netd.cpp`:1116 to 1119) or `wpa.conf` cannot be written (1126 to 1130), and `machine_step()` then logs "no wpa_supplicant in ROOT" (1194 to 1195) whatever the reason. Low. |

## 9. Known limitations

K17 15 lists them. Those that bear on these requirements:

- netd has one thread and waits on wpa_supplicant (2 s a request) and on
  the keeper (up to 5 s), so a slow one delays every client (ND-R20).
- A network that hides its name is left out of the list and can be joined
  only if it is already known (ND-R191).
- The merge of one name's transmitters unites only `sae` and `psk`: the
  entry keeps the open and `other` marks of the first line read, so a
  name carried by a WEP and a WPA2 transmitter may be listed as `other`
  (ND-R193).
- WPA3 is configured from the scan; a network not in the scan is given
  WPA2 only (ND-R141). The list holds what one `SCAN_RESULTS` datagram
  holds.
- `roslin-fetch` takes a URL as an argument too when it is not `-`; only
  libriscos's use of `-` keeps the URL out of the process list (ND-R250).
- libcurl in `roslin-fetch` honours the proxy variables of the
  environment it is given.
- A blocking `roslin-tls` handshake has no timeout of its own, and an
  `SSL_write()` that keeps wanting to write retries for as long as it
  does (ND-R292).
- `roslin-shares` uses SMB 3.0 and 2.1, IPv4 and the first address of a
  name only; unknown `--` words after a `mount` are ignored (ND-R391).
- The mount service serves one connection at a time, but for the mounting
  and unmounting of shares, which children do (ND-R408). A desktop client
  that sends its line slowly holds it, the once-a-second look included
  (ND-R343).

## 10. Related documents

- [K17](../../ROSLINSPEC/key/K17-netd.md): the design.
- [M03](../../ROSLINSPEC/minor/M03-network-keyring.md): network settings and the Keyring.
- docs/NETWORK.md: the account of Wi-Fi and shares.
- [apps/keyring/spec.md](../apps/keyring/spec.md): the keeper, which serves netd and roslin-shares.
- [services/spec.md](../services/spec.md): the firewall and the service manager's `release`.
- [init/spec.md](../init/spec.md): roslin-init, which starts netd and the mount service.
- [libriscos/spec/swi-system.md](../libriscos/spec/swi-system.md): the AcornSSL and URL_Fetcher SWIs that run the helpers.
- [M16, shared libraries](../../ROSLINSPEC/minor/M16-shared-libraries.md): cells.
