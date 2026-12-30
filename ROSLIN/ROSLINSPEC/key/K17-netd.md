# K17 netd and networking

This component puts ROSLIN's machine, its desktop and the programs written for RISC OS on the network. Its centre is [netd](../glossary.md#n), `roslin-netd`, the single service that owns the Wi-Fi radio and the known networks. Three small helper programs sit beside it: `roslin-fetch` makes one HTTP fetch, `roslin-tls` carries one TLS session, and `roslin-shares` mounts SMB shares as discs. Inside libriscos, the component answers the [SWIs](../glossary.md#s) of RISC OS's Internet, Resolver, URL_Fetcher, AcornHTTP and AcornSSL modules over Linux sockets and those helpers. It also provides a printer finder that uses mDNS, and the file format of the machine's time Choices. Choices are RISC OS's name for a user's settings files, kept under `$ROSLIN_HOME/Choices`.

## 1. Purpose

On RISC OS, networking is done by modules loaded into the operating system. ROSLIN has no shared modules (see [Module](../glossary.md#m)), so the work is divided between Linux, a few small services and the SWI layer inside each program. The component exists so that:

- the user can turn the Wi-Fi radio on and off, see the networks in range, join one, forget one and choose the country whose radio rules hold, from the desktop or from the [control shell](../glossary.md#c).
- a Wi-Fi key or a share's password is held safely, and moves into the keyring when one exists.
- a program written for RISC OS can use sockets, resolve names, fetch URLs and make TLS connections with its RISC OS calls unchanged.
- no RISC OS program links curl, OpenSSL or an SMB library, and the code that parses data from the network runs with the least privilege that it needs.
- the [Filer](../glossary.md#f) can show SMB shares as discs, and the printing system can find network printers.

## 2. Scope and context

The component covers these files:

| File | Contents |
|---|---|
| `netd/netd.cpp` | `roslin-netd`: the Wi-Fi service, its control client for wpa_supplicant, the known networks, the socket server and the `--ask` client |
| `proto/netd_proto.h` | The netd wire protocol and its C++ helpers, in namespace `netd` |
| `proto/countries.h` | The countries whose radio rules the kernel knows, by code and name |
| `netd/fetch.c` | `roslin-fetch`: one libcurl fetch |
| `netd/tls.c` | `roslin-tls`: the OpenSSL client for one AcornSSL session |
| `netd/shares.c` | `roslin-shares`: mounting, unmounting and listing SMB shares, and the mount service for shares and removable discs |
| `netd/discs.h` | What the mount service decides about a removable disc before it mounts it. It only reads |
| `libriscos/swix_socket.c` | The Internet module's `Socket_*` SWIs and the Resolver's SWIs |
| `libriscos/swix_url.c` | URL_Fetcher's SWIs, and AcornHTTP's on the same handlers |
| `libriscos/swix_ssl.c` | AcornSSL's SWIs |
| `libriscos/mdns.c`, `libriscos/mdns.h` | The printer search by DNS-SD over mDNS |
| `libriscos/mdnsfind.c` | `roslin-printers`: the search as a program, which runs in a cell |
| `libriscos/mdnscell.c` | `mdns_find_printers()`: starts `roslin-printers` and checks its list |
| `proto/time_choices.h` | The time Choices file, its zones, and `rl_zone_follow()` |

The SWI numbers are bound to their handlers in the SWI table in `libriscos/swix.c`, which the [SWI layer specification](K05-swi-layer.md) describes. The starting of netd, the DHCP client and the SNTP client belong to [roslin-init](K12-init.md). `roslin-fw`, whose source `netd/fw.c` is in the same folder, belongs to [services and the firewall](K21-services.md). The panel that the user sees, `!Network`, and the keyring belong to [Network settings and the Keyring](../minor/M03-network-keyring.md).

The diagram shows the component's parts and their neighbours.

```mermaid
flowchart LR
    NW["!Network panel"] -- "netd protocol" --> NETD["roslin-netd"]
    ROS["control shell: ros wifi"] -- "--ask" --> NETD
    NETD -- "control socket" --> WPA["wpa_supplicant in the Mesa root"]
    NETD -- "wifi: items" --> KR["keyring keeper"]
    INIT["roslin-init"] -- "starts, restarts" --> NETD
    INIT -- "mount-all" --> SH["roslin-shares"]
    NW -- "mount, umount" --> SH
    NETD -- "roslin-fw local" --> FW["firewall sets"]
    SH -- "cifs mount" --> K["Linux kernel"]
    PROG["RISC OS program"] -- "SWIs" --> LR["libriscos socket, URL, SSL"]
    LR -- "cell with network" --> F["roslin-fetch"]
    LR -- "cell without network" --> T["roslin-tls"]
    LR -- "sockets" --> K
    PR["printing system"] -- "mdns_find_printers()" --> MD["roslin-printers in a cell: mdns.c"]
```

## 3. Responsibilities

The component has these responsibilities:

1. netd owns the Wi-Fi radio. It finds the wireless interface, releases the radio's soft block, brings the link up, and runs and supervises wpa_supplicant on a machine. For tests it attaches to an existing control socket instead.
2. netd keeps the known networks, newest first, and the user's choice of radio on or off, on disc. It moves keys into the keyring once a keyring exists and is unlocked.
3. netd joins, forgets and scans networks for its clients. It classifies each network by its kind of security and its signal, and reports its state, the reason for a failure, the radio's address and the route that reaches the Internet.
4. netd never writes a key to a log, an answer or the status. It wipes keys in memory and refuses core dumps.
5. netd serves its line protocol on a Unix stream socket, and provides the `--ask` command-line client that the control shell's `ros wifi` uses.
6. libriscos provides the Internet module's `Socket_*` SWIs and the Resolver's SWIs over Linux sockets, with RISC OS's structure layouts and BSD error numbers.
7. libriscos provides URL_Fetcher's SWIs, and AcornHTTP's on the same handlers, by running `roslin-fetch` in a [cell](../glossary.md#c) for each fetch.
8. libriscos provides AcornSSL's SWIs, as AcornSSL 1.09, by running `roslin-tls` in a cell with no network for each session. It asks the user about a certificate that fails the check, and keeps the certificate exceptions file.
9. `roslin-shares` mounts, unmounts and lists SMB shares, with the password taken from standard input or from the keyring and never from the command line.
10. `roslin-printers` (`libriscos/mdns.c`), in a cell, finds driverless IPP printers for the [printing system](K19-printing.md).
11. `proto/time_choices.h` defines the time Choices file and its 43 named zones, and lets every program's local time follow a change of zone.
12. netd keeps the country that the user chose and gives it to wpa_supplicant, so that the kernel uses that country's radio rules.
13. While the firewall is on, netd has the firewall's local network made again whenever the machine's own networks change.

## 4. Requirements

The requirements trace to the high-level requirements in [the high-level design](../01-high-level-design.md#3-design-requirements).

### 4.1 netd

- **K17-R01** On a machine, netd shall run as user net (uid 103) with only `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_SYS_CHROOT` (HLD-R22).
- **K17-R02** netd shall run wpa_supplicant chrooted in the [Mesa root](../glossary.md#m), with `no_new_privs` set and `CAP_SYS_CHROOT` removed from its ambient capabilities (HLD-R22).
- **K17-R03** netd shall serve only root, its own user and the desktop's user. Its socket shall have mode 0600, or 0666 when the desktop has a user of its own, whom netd then tells by `SO_PEERCRED`.
- **K17-R04** A netd client shall check, with `netd::peer_ok()`, that the program listening on netd's socket runs as root, as user net or as the client's own user before it sends a request.
- **K17-R05** netd shall serve at most 16 clients at once, and shall close any further connection at once.
- **K17-R06** netd shall drop a client that sends more than 4096 bytes without a line end, or that leaves more than 262144 bytes of answers unread.
- **K17-R07** netd shall answer a request that it does not know, or that has the wrong number of fields, with `err` and the words "Not a request netd knows".
- **K17-R08** No key shall appear in a netd log line, answer, status line or `--ask` output.
- **K17-R09** netd shall overwrite with zeros each buffer and line that held a key once it has used it.
- **K17-R10** netd shall not be dumpable.
- **K17-R11** netd shall write its known-networks and radio files with mode 0600, in a folder of mode 0700, by writing a new file, calling `fsync()` and renaming it over the old one.
- **K17-R12** netd shall add a network to the known networks only after a join with its key has reached wpa_supplicant's `COMPLETED` state.
- **K17-R13** netd shall refuse a key that is neither 64 hexadecimal digits nor 8 to 63 bytes without a control character, before it gives anything to wpa_supplicant.
- **K17-R14** netd shall refuse to join a network whose kind is `other`.
- **K17-R15** netd shall end a join as failed after the join timeout, which is 30 s unless `--join-timeout` sets it.
- **K17-R16** netd shall remove a key from its file only after the keyring has stored the key and given back an identical copy, and only when every key in the file has been stored in this way.
- **K17-R17** netd shall keep the user's radio choice across restarts of netd and of the machine.
- **K17-R18** netd shall raise the status's `seq` number at every change to the state, the network, the signal bars or the list that a client could see.
- **K17-R19** On a machine, netd shall restart wpa_supplicant when it ends, after 4, 8, 16 and 32 s for the first restarts and 60 s after that.
- **K17-R42** netd shall accept only a country of `proto/countries.h`, shall keep it across restarts, and shall give it to wpa_supplicant before any network.
- **K17-R43** On a Raspberry Pi, netd shall ask for the rules of the whole world while no country is chosen.
- **K17-R44** netd shall run `roslin-fw local` only while the firewall is on, and only when the set of the machine's own networks differs from that of the last run that worked.
- **K17-R20** The `--ask` client shall print a network's name only as its length unless `--names` is given, and shall print no control character.

### 4.2 The SWIs and helpers

- **K17-R21** A socket number given to a RISC OS program shall be a Linux descriptor below 256.
- **K17-R22** An error from a socket SWI shall carry the BSD error number of the failure as its RISC OS error number.
- **K17-R23** Each URL fetch shall run `roslin-fetch` in a cell that has the network and only the descriptors 0, 1 and 2 handed to it (HLD-R23).
- **K17-R24** `roslin-fetch` shall receive its URL on standard input, never as an argument.
- **K17-R25** `roslin-fetch` shall accept only the `http` and `https` protocols, including on a redirect.
- **K17-R26** Each AcornSSL session shall run `roslin-tls` in a cell with no network, handed the connected socket by `SCM_RIGHTS` (HLD-R23).
- **K17-R27** `roslin-tls` shall refuse a TLS version below 1.2.
- **K17-R28** A certificate that fails verification shall be accepted only when its host and SHA-256 fingerprint both match a line of the exceptions file, or when the user clicks OK in the question, whose default is Cancel.
- **K17-R29** A program that is not a [task](../glossary.md#t) shall have every certificate that fails verification refused.
- **K17-R30** Only libriscos, and not `roslin-tls`, shall write the certificate exceptions file.
- **K17-R31** `roslin-shares` shall take a password only from the first line of standard input or from the keyring.
- **K17-R32** `roslin-shares` shall refuse a user, server or share name that holds a comma, and shall double each comma in a password, so that the kernel's option string cannot be extended.
- **K17-R33** `roslin-shares` shall mount every share with `MS_NOSUID` and `MS_NODEV`.
- **K17-R34** `roslin-shares` shall accept only disc names of 1 to 15 characters from `A`-`Z`, `a`-`z`, `0`-`9`, `_` and `-`.
- **K17-R35** `mdns_find_printers()` shall use no global state, so that any thread may call it. mDNS answers shall be read only by `roslin-printers`, in a cell with the network and no files, and the caller shall take from its list only what [section 8.14](#814-finding-printers-by-mdns) allows.
- **K17-R36** `rl_zone_follow()` shall look at the time Choices file at most once a second.
- **K17-R37** The mount service shall mount only a partition of a disc that the kernel marks removable or that is on USB, and never one of a disc any of whose partitions is in use by the machine.
- **K17-R38** The mount service shall mount only ext2, ext3, ext4, FAT and exFAT file systems, as it reads them from the partition, and always with `nosuid` and `nodev`.
- **K17-R39** The mount service shall make each mount point itself and shall never mount on a folder that was there.
- **K17-R40** The mount service shall take requests only from root and the desktop's user, and shall make no mount option from what a caller sends.
- **K17-R41** The mount service shall not detach a disc that still has files open on it.
- **K17-R45** The mount service shall mount and unmount each share in a child process, at most four at once, so that a server that does not answer holds up no other request.

## 5. Interfaces provided

### 5.1 The netd socket protocol

netd listens on a Unix stream socket. Its path is `$ROSLIN_NETD`, or `/tmp/roslin-netd.sock` when that variable is unset or empty. The socket has a listen backlog of 8, and the mode that K17-R03 gives. netd closes the connection of any other user at once.

A request is one line. Its fields are separated by a TAB. Each field is escaped: a byte below 32, the byte 127 and `%` are written as `%` and two upper-case hexadecimal digits. Unescaping accepts either case, and leaves a malformed `%` as it is. A network's name may therefore hold any bytes. Every answer line ends in a newline.

| Request | Fields | Answer |
|---|---|---|
| `hello` | any | `ok`, `netd 1`, `scan`, `join`, `forget`, `radio`, `country`: seven fields |
| `status` | any | `ok` and ten `KEY=VALUE` fields, in the order of the table below |
| `scan` | any | `ok`. netd asks wpa_supplicant for a scan if the radio is on, attached and not joining |
| `list` | any | `ok N`, then N lines `net SSID BARS KIND KNOWN JOINED` |
| `join SSID [KEY]` | 2 or more | `ok` if the join has started, else `err` and words |
| `forget SSID` | exactly 2 | `ok`, or `err` and words |
| `radio on` or `radio off` | exactly 2 | `ok`, or `err` and words |
| `country CC` | exactly 2, the second empty for none | `ok`, or `err` and words |

The fields of the `status` answer are:

| Field | Values | Meaning |
|---|---|---|
| `radio=` | `none`, `off`, `on` | `none` when there is no interface or no wpa_supplicant that answers |
| `state=` | `idle`, `joining`, `joined`, `failed` | Derived from the join phase and wpa_supplicant's state, as [the join lifecycle](#84-the-join-lifecycle) describes |
| `ssid=` | a name | The network being joined while joining, the joined network when joined, else empty |
| `bars=` | 0 to 4 | The signal of the joined network, else 0 |
| `addr=` | an IPv4 address | The radio's address, given only when joined |
| `via=` | `wired`, `wifi`, `none` | The interface of the default route with the lowest metric |
| `why=` | `wrong-key`, `refused`, `not-found`, `timeout` | Why the last join failed |
| `failed=` | a name | The network whose join failed |
| `country=` | two letters, or empty | The country chosen |
| `seq=` | a number | A counter that rises at every change a client could see. It starts at 1 |

In a `list` line, `BARS` is 0 for a known network that is out of range. `KIND` is `open`, `key` (WPA2-PSK, WPA3-SAE or both) or `other` (a kind of sign-in netd cannot do, such as 802.1X, WEP or OWE). `KNOWN` and `JOINED` are `1` or `0`.

### 5.2 The netd helpers in C++

`proto/netd_proto.h` is a header-only API in namespace `netd`. `!Network`, the tests and netd itself include it.

| Name | What it does |
|---|---|
| `uid_net` | The uid of user net, 103 |
| `peer_ok(fd)` | True when the peer's `SO_PEERCRED` uid is 0, 103 or the caller's own effective uid. Off Linux it is always true |
| `socket_path()` | `$ROSLIN_NETD`, else `/tmp/roslin-netd.sock` |
| `escape()`, `unescape()` | The field escaping of [the protocol](#51-the-netd-socket-protocol) |
| `fields(line)` | Splits a line into unescaped fields |
| `line(fields)` | Joins escaped fields with TABs and adds `\n` |
| `value(fields, key)` | The value of a `KEY=VALUE` field |
| `shown(ssid)` | A copy with each control character replaced by `?` |

### 5.3 The roslin-netd command line

`roslin-netd` runs as a service in one of two ways:

- `roslin-netd --machine [--root DIR]` owns the radio and runs wpa_supplicant itself. `--root` names the Mesa root, `/roslin/gl` by default.
- `roslin-netd --ctrl PATH` attaches to the wpa_supplicant control socket at `PATH`. The tests use this form.

Both forms accept these options:

| Option | Meaning | Default |
|---|---|---|
| `--socket PATH` | netd's own socket | `$ROSLIN_NETD`, else `/tmp/roslin-netd.sock` |
| `--dir DIR` | The folder of the known-networks and radio files | `$ROSLIN_HOME/.roslin/wifi`, else `/home/.roslin/wifi` |
| `--iface NAME` | The wireless interface | On a machine, the first one found. Otherwise none, and `via=` never reports `wifi` |
| `--join-timeout S` | Seconds before a join fails | 30 |
| `--routes FILE` | A file read in place of `/proc/net/route` | `/proc/net/route` |
| `--world-rules` | Asks for the whole world's radio rules while no country is chosen | On only on a Raspberry Pi |
| `--firewall` | Keeps the firewall's local network without `--machine`, for tests | On only with `--machine` |

`roslin-netd --ask [--names] WORD...` sends one request to the running netd and prints the answer's fields with two spaces between them. Its exit status is 0 when the answer begins with `ok`, 1 otherwise, and 2 when no request is given. Without either form, or with an unknown option, netd prints its usage and exits with status 2.

### 5.4 roslin-fetch

`roslin-fetch METHOD URL [USER-AGENT [FROM]]` makes one fetch with libcurl.

- `METHOD` is `GET`, `HEAD`, `POST`, `PUT`, `DELETE` or `OPTIONS`. `HEAD` asks for no body. Any `METHOD` word other than `GET`, `HEAD`, `POST` and `PUT` is given to curl as the request's method by name.
- A `URL` of `-` means that the URL is the first line of standard input. The line may hold at most 8191 bytes, its newline included, and must end in a newline. The rest of standard input is the data of a `POST` or `PUT`, which the helper reads whole into memory before it sends anything.
- A `URL` other than `-` is taken from the argument itself.
- `USER-AGENT` is sent as the `User-Agent` header. When it is missing or empty, the helper sends `ROSLIN URL_Fetcher`.
- `FROM` is a number of bytes. The helper asks for what comes after them, with a `Range` header, to carry on a transfer that broke. The server may still send all of it: the status, 206 or 200, tells which. [`roslin-getdata`](../minor/M35-big-data.md) uses it. A `FROM` that is not a number of at most 18 digits is a bad argument.
- Standard output carries the status line and the headers as the server sent them, a blank line, and the body. This is the form that AcornHTTP gives. Redirects are not followed.
- The exit status is 0 on success, curl's `CURLcode` on a failed fetch with `curl_easy_strerror()`'s words on standard error, 3 for a missing or over-long URL line, and 2 for bad arguments or no memory.

### 5.5 The roslin-tls control protocol

`roslin-tls` speaks to libriscos in `SOCK_SEQPACKET` messages on descriptor 3. Each message is at most 1023 bytes, with TAB-separated fields.

| Direction | Message | Meaning |
|---|---|---|
| libriscos to helper | `GO HOST PROMPT`, with two descriptors by `SCM_RIGHTS` | Start: the connected network socket and the helper's end of the plaintext socket pair. `HOST` is `-` when no host name was set |
| helper to libriscos | `OK` | The session is ready for data |
| helper to libriscos | `ERR N WORDS` | The session failed: `N` is 1 for a handshake error and 2 for a refused certificate. The helper then exits |
| helper to libriscos | `CERT VERIFYCODE SUBJECT SHA256HEX REASON` | A question about a certificate that failed verification |
| libriscos to helper | `ACCEPT once`, `ACCEPT always`, or anything else | The answer. Anything else, such as `DENY`, refuses |

Descriptor 4 is the exceptions file, opened read-only, or `/dev/null` when the file cannot be opened.

### 5.6 roslin-shares

`roslin-shares` has these commands. Only root may mount, so when the desktop's user runs it, it asks the mount service to mount or unmount:

| Command | What it does |
|---|---|
| `mount NAME //SERVER[:PORT]/SHARE [USER] [--keep\|--keyring]` | Mounts one share as disc `NAME`. The password is the first line of standard input, or the keyring item with `--keyring`. `--keep` stores the password in the keyring after a mount succeeds. On success it prints `NAME //HOST/SHARE` |
| `mount-all` | Mounts each share listed in `$ROSLIN_HOME/Choices/Shares` that is not yet mounted, with its password from the keyring |
| `umount NAME` | Unmounts the disc and removes its folder |
| `list` | Prints `NAME //SERVER/SHARE` for each `cifs` or `smb3` mount under `/run/roslin-shares`, read from `/proc/mounts` |
| `disc DEVICE` | Mounts the removable disc DEVICE (`sdb1` or `/dev/sdb1`) at `/run/roslin-discs/NAME` and prints `NAME DEVICE` |
| `eject NAME` | Lets the removable disc NAME go |
| `discs` | Prints `NAME DEVICE TYPE` for each removable disc mounted |
| `serve` | Runs as the mount service ([section 8.16](#816-removable-discs)) |

`disc`, `eject` and `discs` send their request to the mount service when it runs, and act themselves, as root, when it does not. `mount` and `umount` act themselves as root, and otherwise send `share` or `unshare` to the mount service and wait at most 120 s or 60 s.

The exit status is 0 on success, 1 with one line of words on standard error on failure, and 2 for an unknown command.

### 5.7 The Internet module's SWIs

The handlers are in `libriscos/swix_socket.c`.

| SWI | Number | SWI | Number |
|---|---|---|---|
| Socket_Creat | &41200 | Socket_Getpeername | &4120E |
| Socket_Bind | &41201 | Socket_Getsockname | &4120F |
| Socket_Listen | &41202 | Socket_Close | &41210 |
| Socket_Accept | &41203 | Socket_Select | &41211 |
| Socket_Connect | &41204 | Socket_Ioctl | &41212 |
| Socket_Recv | &41205 | Socket_Read | &41213 |
| Socket_Recvfrom | &41206 | Socket_Write | &41214 |
| Socket_Recvmsg | &41207 | Socket_Stat | &41215 |
| Socket_Send | &41208 | Socket_Readv | &41216 |
| Socket_Sendto | &41209 | Socket_Writev | &41217 |
| Socket_Sendmsg | &4120A | Socket_Gettsize | &41218 |
| Socket_Shutdown | &4120B | Socket_Sysctl | &4121A |
| Socket_Setsockopt | &4120C | Socket_Accept_1 | &4121B |
| Socket_Getsockopt | &4120D | Socket_Recvfrom_1 | &4121C |
| | | Socket_Recvmsg_1 | &4121D |
| | | Socket_Sendmsg_1 | &4121E |
| | | Socket_Getpeername_1 | &4121F |
| | | Socket_Getsockname_1 | &41220 |

The `_1` forms give addresses in the old form with a 16-bit family. [The socket conventions](#89-the-socket-conventions) describe the translation.

### 5.8 The Resolver's SWIs

Resolver_GetHostByName (&46000) takes a host name in R1, and Resolver_GetHost (&46001) takes it in R0. A name that is not readable memory gives `HOST_NOT_FOUND`. Resolver_GetHost makes the lookup at once, so its first answer is final. On return R0 is 0 and R1 points to a static `hostent` with 32-bit pointers, or R0 is 1 (`HOST_NOT_FOUND`) when the name is unknown. The lookup is IPv4 only and returns at most 8 addresses, without duplicates.

### 5.9 URL_Fetcher's and AcornHTTP's SWIs

| SWI | Number | Notes |
|---|---|---|
| URL_Register | &83E00 | Returns a session handle in R1 |
| URL_GetURL | &83E01 | Starts a fetch |
| URL_Status | &83E02 | Returns the status bits in R0, the response code in R2 and the bytes received so far in R3 |
| URL_ReadData | &83E03 | Copies received data |
| URL_SetProxy | &83E04 | Accepted, and has no effect |
| URL_Stop | &83E05 | Ends the fetch |
| URL_Deregister | &83E06 | Frees the session |
| HTTP_GetData | &83F80 | The same handler as URL_GetURL |
| HTTP_Status | &83F81 | The same handler as URL_Status |
| HTTP_ReadData | &83F82 | The same handler as URL_ReadData |
| HTTP_Stop | &83F83 | The same handler as URL_Stop |

AcornHTTP's SWIs therefore take URL_Fetcher's session handles.

### 5.10 AcornSSL's SWIs

| SWI | Number | SWI | Number |
|---|---|---|---|
| AcornSSL_Creat | &50F80 | AcornSSL_CreateSession | &50F88 |
| AcornSSL_Ioctl | &50F81 | AcornSSL_Getpeername | &50F89 |
| AcornSSL_Connect | &50F82 | AcornSSL_Getsockname | &50F8A |
| AcornSSL_Shutdown | &50F83 | AcornSSL_Setsockopt | &50F8B |
| AcornSSL_Close | &50F84 | AcornSSL_Stat | &50F8C |
| AcornSSL_Getsockopt | &50F85 | AcornSSL_Version | &50F8D |
| AcornSSL_Write | &50F86 | AcornSSL_Read | &50F8E |
| AcornSSL_Recv | &50F87 | AcornSSL_Send | &50F8F |

AcornSSL_Version returns 109. Two socket options at level &FFFF are AcornSSL's own: `SO_ACORNSSL_HOSTNAME` (&11E0) sets the server's host name, and `SO_ACORNSSL_PROMPTTIME` (&11E1) sets whether the user may be asked about a certificate. A value of 0 refuses without asking.

### 5.11 The printer finder

`unsigned mdns_find_printers(struct mdns_printer *out, unsigned max, unsigned ms)` searches the local network and fills at most `max` entries. It listens for `ms` milliseconds in its first round, and for `ms/2+1` milliseconds in each of up to two further rounds. It returns the number of printers found: none, with a line in the log, if the finder cannot be started or gives no list by `2 * ms + 2000` milliseconds. The [printing system](K19-printing.md) calls it with `MDNS_MAX` (32) entries and 1500 ms.

### 5.12 The time Choices

The file `$ROSLIN_HOME/Choices/Time` holds these lines:

| Line | Meaning | Default |
|---|---|---|
| `network on` or `network off` | Whether the clock is set from the network | `on` |
| `servers NAME[,NAME]` | The time servers to use | The servers of DHCP option 42, else `pool.ntp.org` |
| `zone NAME` | One of the 43 zones of `RL_ZONES` | `UTC` |
| `asked N` | How often the desktop has asked for the zone and been told Later, while there is no `zone` line | `0` |

The header provides six functions:

- `rl_time_read(path, &c)` fills `c` with the defaults, then reads the file. It returns 1 if the file exists and 0 otherwise. It ignores a `zone` line whose name is not in `RL_ZONES`.
- `rl_time_write(path, &c)` writes `PATH.new` and renames it over the file. It leaves out the `servers` line when `servers` is empty. It writes the `zone` line only when a zone has been chosen, and otherwise `asked` when it is not 0. It returns 0, or -1 on failure.
- `rl_zone_tz(name)` returns the POSIX `TZ` string of a zone, or a null pointer for a name that is not in `RL_ZONES`.
- `rl_zone_chosen(home)` returns the zone that the user has chosen, or a null pointer when there is none.
- `rl_zone_file(path, tz)` writes a zone file (RFC 9636) for a `TZ` string, for a program that knows zones only by name. The web engine's cell is given one.
- `rl_zone_follow()` sets `TZ` and calls `tzset()` when the file's modification time has changed. It does nothing when `ROSLIN_HOME` is unset.

`RL_TIME_STATUS` names `/run/roslin-time`, the status of the time client that roslin-init writes.

### 5.13 Files and mount points

| Path | Contents |
|---|---|
| `DIR/networks` | One escaped line for each known network, newest first: `net SSID KEY`, or `net SSID` followed by an empty key field and `keyring` |
| `DIR/radio` | `on` or `off`, and a newline |
| `DIR/country` | The country's two letters and a newline. Absent while none is chosen |
| `/run/roslin-shares/NAME` | A mounted SMB share, which [the Filer](K18-filer.md) shows as a disc |
| `/run/roslin-discs/NAME` | A mounted removable disc, which the Filer shows as a disc. `/run/roslin-discs` is root's, mode 0755, and each mount point in it is made with mode 0700 |
| `/run/roslin/mount/sock` | The mount service's socket, mode 0660, in a folder of root's with the group desk (113) and the setgid bit |
| `$ROSLIN_HOME/Choices/Shares` | One line for each share: `NAME UNC [USER]`, with a space inside a field written `%20`. It never holds a password. `!Network` writes it |
| `$ROSLIN_HOME/Choices/WWW/AcornSSL/CertExcept` | One line for each accepted certificate: `HOST SHA256HEX` |

## 6. Interfaces required

| From | What is used |
|---|---|
| Linux | Unix stream, datagram and sequenced-packet sockets; `SO_PEERCRED`; `SCM_RIGHTS`; abstract socket names; `/proc/net/route`; `/proc/self/mounts` and `/proc/mounts`; `/sys/class/net/*/wireless`; `/dev/rfkill`; `SIOCGIFFLAGS` and `SIOCSIFFLAGS`; `getifaddrs()`; `mount(2)` for bind and `cifs` mounts; `umount2()` with `MNT_DETACH`; `chroot()`; `prctl()` for `PR_SET_DUMPABLE`, `PR_SET_NO_NEW_PRIVS` and `PR_CAP_AMBIENT`; `/dev/kmsg`; `getaddrinfo()` |
| wpa_supplicant, from Debian, in the Mesa root | The control commands `PING`, `ATTACH`, `ADD_NETWORK`, `SET_NETWORK`, `ENABLE_NETWORK`, `SELECT_NETWORK`, `REMOVE_NETWORK`, `RECONNECT`, `REASSOCIATE`, `DISCONNECT`, `SCAN`, `SCAN_RESULTS`, `STATUS`, `SIGNAL_POLL` and `SET country`, and its event lines |
| libcurl, OpenSSL and zlib | Static libraries from the NetSurf engine's build, for `roslin-fetch` and `roslin-tls`, and NetSurf's CA bundle `/roslin/Apps/!NetSurf/Resources/ca-bundle.txt` |
| The kernel's `cifs` client | SMB 3.0 and 2.1, for `roslin-shares` |
| [The keyring](../minor/M03-network-keyring.md) | The [keeper](../glossary.md#k) and its client header `apps/keyring/kproto.h`: `kr_call()`, `kr_ok()`, `kr_field()`, `kr_wipe()`, and the requests `STATUS`, `GET` and `PUT` |
| [roslin-init](K12-init.md) | Starting netd as user net, preparing its folders and the Mesa root's mounts, restarting it, running DHCP and SNTP, and running `roslin-shares mount-all` after each unlock of the keyring |
| [Services and the firewall](K21-services.md) | `roslin-fw local` and the status file `/run/roslin/firewall`, for the firewall's local network, and `roslin-services release`, before a share or disc is let go |
| [The SWI layer](K05-swi-layer.md) | The SWI table, `swix_fail()`, `_kernel_oserror`, and the [32-bit-clean process](../glossary.md#t) in which 32-bit pointers in `hostent`, `msghdr` and `iovec` blocks are valid |
| [Shared libraries](../minor/M16-shared-libraries.md) | `riscos_cell_helper()` and `riscos_cell_why()`, which start a helper in a cell with chosen descriptors |
| [The Wimp client](K03-libriscos-wimp.md) | `wimp_is_task()` and `wimp_report_error()`, for the certificate question |

Programs for classic ARM that run under [runarm32](../minor/M14-runarm32.md) reach the same SWI handlers through the same table.

## 7. Data structures

### 7.1 netd

| Structure | Fields and meaning |
|---|---|
| `Sup` (`netd/netd.cpp`) | The connection to wpa_supplicant: `fd` (-1 when detached), the socket file used off Linux, and a queue of event datagrams, which begin with `<`. `request(cmd, reply, ms)` waits 2000 ms by default, keeps the events that arrive meanwhile, and shuts the connection on any timeout or error. It receives into a 64 KiB buffer. `drain()` reads events in 4 KiB pieces without blocking |
| `Known` | `ssid`, `key` and `kr`. `kr` true means that the key is in the keyring and `key` is empty. An empty key with `kr` false means an open network |
| `Seen` | One scan entry after the merge: `ssid`, `level` in dBm (-100 by default), and the flags `psk`, `sae`, `other` and `open` |
| `Client` | `fd`, the partial input line `in`, and the pending output `out` |
| `Row` | One line of the `list` answer: `ssid`, `bars`, `kind`, `known` and `joined` |

netd's state is held in globals in `netd/netd.cpp`. The main ones are:

- `known`, newest first, and `seen`, strongest first;
- `ids`, a map from a network's name to wpa_supplicant's network id;
- `radio_on`, the user's choice, and `have_radio`, whether a radio answers;
- `country`, the two letters chosen, or empty;
- `phase`, one of `IDLE`, `JOINING` and `FAILED`, with `join_ssid`, `join_key`, `join_id`, `join_end`, the counters `not_found` and `rejects`, `why` and `failed_ssid`;
- `cur_state`, `cur_ssid`, `cur_id` and `cur_level`, copied from wpa_supplicant's status;
- `seq`, which starts at 1;
- on a machine, `sup_pid`, `next_spawn` and `spawns`, which control the restarts of wpa_supplicant.

### 7.2 libriscos

| Structure | Fields and meaning |
|---|---|
| `struct sess` (`libriscos/swix_url.c`) | One URL session: whether it is used, the helper's pid, the output, error and input descriptors, the request and how much of it is sent, the received buffer and its length and capacity, a flag that says the request could not all be sent, the total already read by the program, the end-of-file flag, the exit code, the response code, a reason of up to 256 bytes, and the status bits. There are 32, in a static array |
| `struct ssess` (`libriscos/swix_ssl.c`) | One AcornSSL session: whether it is used, the network socket, whether the socket was adopted, the plaintext and control descriptors, the state, the helper's pid, the non-blocking flag, the prompt flag (1 by default), the error kind, the host (256 bytes) and the reason (300 bytes). There are 32, in a static array |
| `hent` (`libriscos/swix_socket.c`) | The static RISC OS `hostent`, whose pointers are 32-bit words, with room for 8 addresses and a 256-byte name. Each call overwrites it |
| `async_fds` | A 256-bit map of the sockets on which `FIOASYNC` is set. It is remembered and not otherwise used |
| `struct mdns_printer` (`libriscos/mdns.h`) | `name[64]`, `uri[256]`, `model[64]` and `location[64]` |
| mDNS search state (`libriscos/mdns.c`) | Up to 32 heard service instances, each with its target host, port, whether it is secure, and its TXT values `rp`, `ty` and `note`, and up to 32 host names with their IPv4 addresses. It is allocated for each call |
| `rl_time_choices` (`proto/time_choices.h`) | `network`, `servers[256]`, `zone[32]`, `chosen` and `asked` |

The 43 zones of `RL_ZONES` are UTC, London, Dublin, Lisbon, Paris, Berlin, Athens, Moscow, Dubai, India, China, Tokyo, Sydney, Auckland, New York, Chicago, Denver, Los Angeles, Helsinki, Istanbul, Lagos, Johannesburg, Nairobi, Riyadh, Pakistan, Bangladesh, Bangkok, Singapore, Hong Kong, Perth, Seoul, Brisbane, Adelaide, St John's, Halifax, Toronto, Phoenix, Anchorage, Honolulu, Mexico City, Bogota, Sao Paulo and Buenos Aires. Each has a POSIX `TZ` string.

## 8. Behaviour

### 8.1 netd's start and main loop

1. netd makes itself not dumpable, takes its socket path and folder from the environment, and reads its options. It needs `--machine` or `--ctrl`, and otherwise exits with status 2.
2. It ignores `SIGPIPE`, and lets `SIGTERM` and `SIGINT` end the loop. It sets the umask to 077, makes its folder, and loads the known networks, the radio choice and the country. The radio is wanted on when the file does not say otherwise.
3. It removes any old socket, binds and listens, sets the socket's mode, and logs how many networks it knows and whether the radio is wanted on.
4. The loop polls the listening socket and its clients. It waits until the next step is due, and never more than 10 s.
5. Every 10 s it asks the keeper for the keyring's state. When the keyring is unlocked it moves keys into it, as [keys and the keyring](#83-keys-and-the-keyring) describes.
6. It accepts a new client if it is one that K17-R03 lets in and there are fewer than 16, and closes it otherwise.
7. It reads up to 2048 bytes from each readable client and wipes its read buffer. It answers each complete line, wipes the line, and brings the next step forward to 50 ms ahead. It writes as much of each client's answers as the socket takes.
8. When the next step is due it runs `step()`. The step after that is due in 0.2 s while joining and in 1.0 s otherwise.
9. When the loop ends, a machine's netd stops wpa_supplicant. netd then shuts its control connection and removes its socket.

### 8.2 Following wpa_supplicant

`step()` keeps netd's view of wpa_supplicant current.

1. On a machine, it first runs `machine_step()`, which [supervising wpa_supplicant](#87-supervising-wpa_supplicant) describes.
2. When netd is not attached, it tries at most every 0.5 s to attach. It binds its own end of the datagram socket, connects to the control socket, and expects `PONG` to a `PING` within 1 s and `OK` to `ATTACH`. On a machine whose radio is off it does not try. On Linux its own end has the abstract name `roslin-netd-PID-N`, because wpa_supplicant runs under another root. With `--ctrl`, a failed attach marks the radio absent and raises `seq`.
3. When it attaches, netd marks the radio present, clears the current state, ends a join that was in progress as idle, gives the country if one is chosen or the whole world's rules are asked for, gives all the known networks to wpa_supplicant and raises `seq`.
4. It reads the waiting events. A scan-results event marks new results as ready. While joining, the events end the join as [the join lifecycle](#84-the-join-lifecycle) describes.
5. It asks for `STATUS` and reads `wpa_state`, `ssid` and `id`. netd counts itself on a network only in the `COMPLETED` state. It asks `SIGNAL_POLL` for the signal level.
6. It raises `seq` when the state, the network or the bars have changed.
7. While joining, it ends the join successfully when the state is `COMPLETED` on the joining network's id, and as a failure when the join's time has run out.
8. It reads the scan results when new ones are ready, or when more than 5 s have passed since it last read them. It asks for a new scan every 15 s while the radio is on, no join is in progress, and a client has asked for `status`, `scan` or `list` in the last 30 s.

```mermaid
sequenceDiagram
    participant C as client
    participant N as roslin-netd
    participant W as wpa_supplicant
    C->>N: join SSID KEY
    N->>W: ADD_NETWORK, SET_NETWORK, SELECT_NETWORK
    N-->>C: ok
    loop every 0.2 s while joining
        N->>W: STATUS
        W-->>N: wpa_state=...
    end
    W-->>N: wpa_state=COMPLETED, id
    N->>N: joined_now(): keep the network
    C->>N: status
    N-->>C: ok ... state=joined ... seq=N
```

### 8.3 Keys and the keyring

netd keeps a key in its file until a keyring can hold it. The keyring's state, as netd sees it, is empty (no keeper), `none`, `locked` or `unlocked`.

1. Every 10 s netd asks the keeper for `STATUS`, with a timeout of 1.5 s.
2. While the keyring is unlocked and some key is still in the file, netd stores each key as the item `wifi:SSID` of kind `password`, with an empty account and the description "a Wi-Fi network's passphrase". It counts a key as stored only when a `GET` gives back the same key.
3. If every key is stored, netd marks each network as kept in the keyring, wipes the keys from memory and saves the file. If any key fails, it logs the failure and leaves every key in the file.
4. When the keyring becomes unlocked and some known network's key is in it, netd gives all the known networks to wpa_supplicant again, because those networks were left out while the keyring was locked. It does this only while the radio is present and on and no join is in progress.

To give all the known networks, netd removes every network from wpa_supplicant, and stops there if the radio is off. Otherwise it takes each known network, newest first, with a priority that counts down from the number of known networks. It fetches a key that is in the keyring with a timeout of 2 s, and skips the network if the key cannot be fetched. It then gives the network and enables it. At the end it asks wpa_supplicant to reconnect and to scan.

### 8.4 The join lifecycle

A join passes through three phases. The state word that `status` reports is derived from the phase, and the first rule that holds gives it:

1. `joining` while joining.
2. `joined` when the radio is present and on and wpa_supplicant is in `COMPLETED`.
3. `failed` in the failed phase.
4. `idle` otherwise.

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> JOINING : join accepted
    FAILED --> JOINING : join accepted
    JOINING --> IDLE : COMPLETED on the join's id
    JOINING --> FAILED : wrong key, refused, not found or timeout
    JOINING --> IDLE : forget, radio change or re-attach
    FAILED --> IDLE : forget or radio change
```

A join request is checked and started as follows.

1. netd refuses the join with "There is no Wi-Fi in this machine" when there is no radio, and with "Wi-Fi is turned off" when the radio is off.
2. It refuses an empty name, or one longer than 32 bytes, with "That name cannot be a network's". It refuses a network that the scan shows as `other` with "That network wants a kind of sign-in we do not have".
3. The key is the one typed, or else the known network's key from the file or from the keyring, fetched with a timeout of 5 s. When the key is in a keyring that gives nothing, netd refuses with "Its passphrase is in the keyring, which is locked: unlock it, or type the passphrase". When there is no key and the scan says the network is not open, it refuses with "That network needs a passphrase". For a key that should be there and was not fetched it says "That network's passphrase is not to hand".
4. A key must be 64 hexadecimal digits, or 8 to 63 bytes with no control character. Otherwise netd refuses with "A passphrase has at least 8 characters", "A passphrase has at most 63 characters" or "A passphrase cannot hold that character".
5. netd removes any earlier entry for the network from wpa_supplicant and adds a new one. It sets the name in quoted, escaped form, `scan_ssid 1`, and a priority one above the number of known networks. An open network gets `key_mgmt NONE`. Otherwise the key management comes from the scan: `WPA-PSK WPA-PSK-SHA256` for WPA2, `SAE` for WPA3 only, or `WPA-PSK WPA-PSK-SHA256 SAE` for both. A network with SAE also gets `ieee80211w` 1 when mixed and 2 when SAE only. The key is given as 64 unquoted hexadecimal digits, or as a quoted passphrase. When wpa_supplicant does not take a step, netd removes the new entry and refuses with "Wi-Fi is not answering", "That name cannot be a network's", "Wi-Fi did not take that network" or "That passphrase is not one a network can have".
6. netd selects the network, and refuses with "Wi-Fi did not take that network" if wpa_supplicant does not select it. It then enters the joining phase, sets the end of the join to the join timeout from the present time, resets its counters and raises `seq`. It logs only the kind of key.

The join succeeds when wpa_supplicant reaches `COMPLETED` on the join's id. netd then puts the network first in the known list. If the keyring is unlocked and stores the key, the file keeps only the marker `keyring`. netd saves the file, enables every known network again (selecting one disabled the others), returns to the idle phase, wipes the key and raises `seq`.

The join fails on these events:

| Event | Reason |
|---|---|
| `CTRL-EVENT-SSID-TEMP-DISABLED` for the join's network, with reason `WRONG_KEY` | `wrong-key` |
| The same event with another reason | `refused` |
| "pre-shared key may be incorrect" | `wrong-key` |
| The third `CTRL-EVENT-NETWORK-NOT-FOUND` | `not-found` |
| The third `CTRL-EVENT-ASSOC-REJECT` or `CTRL-EVENT-AUTH-REJECT` | `refused` |
| The join timeout, after a not-found event | `not-found` |
| The join timeout, otherwise | `timeout` |

On a failure netd records the reason and the network, and removes the network that was tried. If the network was already known, netd gives it back with its kept key and priority 0, unless that key is in the keyring and cannot be fetched. It enables every network, asks wpa_supplicant to reassociate, enters the failed phase, wipes the key and raises `seq`. A network is therefore remembered only after its key has worked.

### 8.5 Forgetting a network and switching the radio

To forget a network, netd checks that it is known ("That network is not one we know" otherwise), removes it from the list and saves the file ("The known networks could not be written" on failure). It ends a join of that network, removes the network from wpa_supplicant, clears the failure fields and a failed phase, and raises `seq`. The network's keyring item is kept.

To switch the radio, netd does nothing when the choice is unchanged. Otherwise it takes the new choice and writes the radio file. If the file cannot be written, netd answers "The choice could not be kept" and does nothing more, but keeps the new choice in memory. After a successful write it ends any join and clears the failure fields. On a machine, turning the radio off stops wpa_supplicant and takes the link down, and turning it on resets the restart delay. If netd is attached when the radio is turned on, it gives all the known networks. If it is attached when the radio is turned off, it removes every network and disconnects. Turning the radio off also clears the scan and the current state. netd then raises `seq`.

To choose a country, netd takes the two letters in either case and checks them against `proto/countries.h` ("That country is not one we know" otherwise). It writes the `country` file, or removes it when no country is chosen, sends `SET country CC` to wpa_supplicant, or `00` for none, asks for a scan unless a join is in progress, and raises `seq`. `00` is the kernel's name for the rules that hold everywhere, which allow the least. A Raspberry Pi's radio starts with rules of its own that are not allowed everywhere, so there netd asks for `00` until a country is chosen. A Mac's radio is left with its own rules.

### 8.6 The scan and the list

1. netd reads `SCAN_RESULTS`. It skips the header line and a last line without a newline. Each line holds the transmitter's address, frequency, level, flags and name. The name is unescaped from wpa_supplicant's form, and an empty or all-zero name is dropped.
2. The flags are classified. A network is `wpa` when the flags hold `WPA` or `RSN`. It is `sae` when they hold `SAE`, and `psk` when they hold `PSK`. It is open when it is not `wpa` and its flags hold neither `WEP` nor `OWE`. It is `other` when it is neither open nor `sae` nor `psk`.
3. Transmitters with the same name are merged into one entry with the strongest level and the union of the `sae` and `psk` flags. The entries are sorted stably, strongest first.
4. The bars come from the level: 4 at -60 dBm or more, 3 at -70 dBm or more, 2 at -80 dBm or more, and 1 below that.
5. The list is empty while the radio is off or absent. Otherwise the joined network comes first, with its kind from the scan or else from the known list. The scan's networks follow, and then the known networks that are out of range, with bars 0. Each name appears once.

### 8.7 Supervising wpa_supplicant

On a machine, `machine_step()` keeps one wpa_supplicant running for the radio.

```mermaid
stateDiagram-v2
    [*] --> NotRunning
    NotRunning --> Started : radio wanted on and delay passed
    Started --> Attached : PING and ATTACH answered
    Attached --> Given : known networks given
    Given --> NotRunning : wpa_supplicant ends#58; wait 4 to 60 s
    Given --> NotRunning : radio off#58; SIGTERM, 3 s, SIGKILL
    Started --> NotRunning : wpa_supplicant ends
```

1. When wpa_supplicant has ended, netd reaps it, logs its status and shuts the connection. The next start is due after the smaller of 60 s and `2 << min(spawns, 5)` seconds, which gives 4, 8, 16, 32 and then 60 s.
2. When there is no interface, or it has gone, netd takes the first entry of `/sys/class/net` in alphabetical order that has a `wireless` entry. With none, it logs this once and marks the radio absent.
3. When the radio is wanted on, no wpa_supplicant runs and the delay has passed, netd prepares the root. It needs an executable `ROOT/usr/sbin/wpa_supplicant`, and otherwise logs this once, marks the radio absent and tries again in 30 s. roslin-init has bound `/dev`, `/proc`, `/sys`, `/run` and `/tmp` into the root, and made `/run/roslin/wifi` and its `ctrl` folder user net's, before it started netd. netd does both itself only when it runs as root (`roslin.priv=off`). It writes `/run/roslin/wifi/wpa.conf` with mode 0600, holding only `ctrl_interface=/run/roslin/wifi/ctrl`, `update_config=0` and `p2p_disabled=1`.
4. netd clears the radio's soft block by writing an rfkill event for all WLAN devices, and brings the link up.
5. It removes a stale control socket and forks. The child starts a new session, sets its standard streams to `/dev/null`, changes its root to the Mesa root, sets `no_new_privs`, drops `CAP_SYS_CHROOT` from its ambient set, and runs `/usr/sbin/wpa_supplicant -i IFACE -c /run/roslin/wifi/wpa.conf`. It exits with 126 or 127 if it cannot.
6. The control path is `/run/roslin/wifi/ctrl/IFACE`. Because `/run` is bound into the Mesa root, the path is the same on both sides of the `chroot()`. The next `step()` attaches.

To stop wpa_supplicant, netd sends `SIGTERM`, waits up to 3 s, and then sends `SIGKILL`.

### 8.8 The route and the address

`via()` reads `/proc/net/route`, or the `--routes` file. Among the routes whose destination is 0 and whose flags include `RTF_UP` and `RTF_GATEWAY`, it takes the one with the lowest metric. It reports `wifi` when that route's interface is the radio's, `wired` for any other interface, and `none` when there is no such route. roslin-init's DHCP client asks for metric 100 for a cable's route and 600 for the radio's, which is what this file shows, so a cable is preferred.

`radio_addr()` gives the radio interface's IPv4 address from `getifaddrs()`. netd itself sets no address. Addresses come from roslin-init's DHCP client.

### 8.9 The socket conventions

The socket SWIs translate between RISC OS's 4.4BSD-style interface and Linux's.

- A socket number is its Linux descriptor. When a new descriptor is 256 or more, `low_fd()` moves it to the lowest free number from 3 to 255, and fails with `EMFILE` when none is free.
- Socket_Creat treats family 2 as `AF_INET` and passes the type and protocol to Linux, with `SOCK_CLOEXEC` added.
- An error is a RISC OS error block whose number is the BSD errno and whose text is `strerror()`'s. The numbers that differ between Linux and BSD are mapped, for example `EAGAIN` to 35, `EINPROGRESS` to 36, `EALREADY` to 37, `ENOTSOCK` to 38, `ECONNREFUSED` to 61, `EHOSTDOWN` to 64 and `EHOSTUNREACH` to 65.
- An address given to a SWI may be in 4.4BSD form, with a length byte and a family byte, or in the old form with a 16-bit family. Only `AF_INET` is accepted, and the block must be at least 8 bytes. Addresses are returned in 4.4BSD form, with length 16 and `AF_INET`, or in the old form by the `_1` SWIs. The length word is set to 16.
- The message flags `MSG_OOB`, `MSG_PEEK` and `MSG_DONTROUTE` have the same bits. BSD's `MSG_EOR` (&8), `MSG_WAITALL` (&40) and `MSG_DONTWAIT` (&80) are mapped, and so are `MSG_TRUNC` (&10) and `MSG_CTRUNC` (&20) on the way out. `MSG_NOSIGNAL` is added to every send.
- At level &FFFF, which is `SOL_SOCKET`, the BSD option names are mapped: &4 `SO_REUSEADDR`, &8 `SO_KEEPALIVE`, &20 `SO_BROADCAST`, &80 `SO_LINGER`, &200 `SO_REUSEPORT`, &1001 `SO_SNDBUF`, &1002 `SO_RCVBUF`, &1005 `SO_SNDTIMEO`, &1006 `SO_RCVTIMEO`, &1007 `SO_ERROR` (whose value is mapped to BSD) and &1008 `SO_TYPE`. At the IP level the names 1 to 4 and 9 to 13 are mapped. Other levels pass through unchanged. An unknown option fails with `ENOPROTOOPT`.
- Socket_Setsockopt reads the time value of `SO_SNDTIMEO` and `SO_RCVTIMEO` as two 32-bit words. Socket_Getsockopt returns Linux's value for these options unchanged.
- Socket_Select copies RISC OS's 256-bit descriptor sets, held as 32-bit words, to Linux's and back. Its descriptor count is capped at 256.
- Socket_Ioctl accepts `FIONBIO` (&8004667E), `FIONREAD` (&4004667F) and `FIOASYNC` (&8004667D). `FIOASYNC` is only remembered, and fails with `EBADF` for a socket number outside 0 to 255. Any other request fails with `EINVAL`.
- Socket_Recvmsg and Socket_Sendmsg take a 7-word 4.4BSD `msghdr` or the 6-word old one, with at most 64 `iovec`s of two 32-bit words each. Control data is not carried: the returned control length is 0, and sending control data fails with `EOPNOTSUPP`.
- Socket_Stat clears 64 bytes and sets the mode in word 2 to `S_IFSOCK | 0666`. Socket_Gettsize returns 256.
- Socket_Sysctl answers only six names under `CTL_KERN`: 1 `ostype` "RISC OS", 2 `osrelease` "5.30", 3 `osrevision` 530, 4 `version` "RISC OS 5.30 (ROSLIN)", 6 `maxsockbuf` 262144, and 10 `hostname`. Other names fail with `ENOENT`, setting a value fails with `EPERM`, and a short buffer fails with `ENOMEM`.
- The Resolver fills its static `hostent` from `getaddrinfo()`. If the `hostent` lies above 4 GiB, it fails with error &1E6, because its pointers are 32 bits wide.

### 8.10 A URL fetch

```mermaid
sequenceDiagram
    participant P as RISC OS program
    participant L as libriscos swix_url.c
    participant F as roslin-fetch in a cell
    P->>L: URL_Register
    L-->>P: handle
    P->>L: URL_GetURL handle, method, URL
    L->>F: start: METHOD - UA
    L->>F: URL line and data on stdin
    loop until the end
        P->>L: URL_Status or URL_ReadData
        L->>F: read stdout without blocking
        F-->>L: status line, headers, body
        L-->>P: status bits, data
    end
    P->>L: URL_Deregister
```

1. URL_Register takes the first free of the 32 sessions and returns its index plus 1 in R1.
2. URL_GetURL checks the handle, then resets the session, which ends any earlier fetch on it. It checks the method in the low byte of R2: 1 GET, 2 HEAD, 3 OPTIONS, 4 POST, 8 PUT or 16 DELETE. The URL must begin with `http://` or `https://`, in either case, and hold no CR or LF. The user agent in R6 is used only when bit 1 of R0 is set. Otherwise the helper's default user agent is sent.
3. The request is the URL, a newline, and for POST and PUT the data: R5 bytes, or the string's length when R5 is 0.
4. libriscos makes pipes for the output and the errors and a socket pair for the input, all close-on-exec. It runs the fetcher as `PROG METHOD - UA` in a cell with the network, with the input as descriptor 0, the output as 1 and the errors as 2. The fetcher's path is `$ROSLIN_FETCH`, else `roslin-fetch` beside the program, else `/roslin/bin/roslin-fetch`.
5. The status becomes 1. libriscos writes as much of the request as the socket takes without blocking, and closes the input when the request is all sent.
6. Each URL_Status and URL_ReadData pumps the session. It sends more of the request and reads output while less than 1 MiB is unread. The buffer starts at 64 KiB and doubles as needed. Once 12 bytes have arrived, the response code is read from `HTTP/x NNN`.
7. At the end of the output, libriscos reads up to 255 bytes of the errors as the reason and collects the exit code, which is 255 when the helper was ended by a signal. If the request's data was not all sent and the exit code is 0, the exit code becomes 55 with the reason "the request's data could not be sent". The status gains bit 32 (complete) or bit 64 (aborted). When libriscos has no memory for more data, it ends the helper and the status gains bit 64.
8. A fetch that failed before any data arrived is reported as error &80DE10 plus the exit code's low four bits, with the words "The fetch failed:" and the reason.
9. URL_ReadData copies at most R3 bytes. It returns the bytes read in R4, and in R5 the bytes left once the output has ended, or -1 before that.
10. URL_Stop sets bit 64 if the fetch has not finished and ends the helper with `SIGTERM`. URL_Deregister frees the session.

The status bits accumulate: 1 connected, 2 request sent, 4 data sent, 8 response started and 16 in progress, then 32 complete or 64 aborted, which clears 16.

### 8.11 An AcornSSL session

1. AcornSSL_Creat makes a socket with Socket_Creat and a session that owns it. AcornSSL_CreateSession adopts a socket that the program already has. The low byte of R1 must be 0 or 1, and otherwise the call fails with errno 22.
2. Connect, Getpeername, Getsockname, Stat, Getsockopt, Ioctl and the other Setsockopt options act on the session's socket through the socket SWIs. `FIONBIO` sets the session's non-blocking flag, and the socket's too until the TLS has begun. `FIONREAD`, once the session is ready, counts the plaintext waiting.
3. Setsockopt with &11E0 sets the host name, which must be one word of at most 255 bytes with no byte of 32 or below and no 127. Setsockopt with &11E1 sets the prompt flag.
4. The first Send, Recv, Read or Write begins the TLS. libriscos makes a stream socket pair for the plaintext and a sequenced-packet pair for control. It opens the exceptions file read-only, or `/dev/null`. It runs `roslin-tls` in a cell with no network, handing it the control end as descriptor 3, its own standard error as 2 and the file as 4. The helper's path is `$ROSLIN_TLS`, else `roslin-tls` beside the program, else `/roslin/bin/roslin-tls`. libriscos then sends `GO` with the network socket and the helper's plaintext end. If the helper cannot be started, or `GO` cannot be sent, the session fails at once.
5. libriscos reads the helper's messages. A blocking session waits for them, 30 s at a time. `OK` makes the session ready. `ERR` makes it fail. `CERT` is answered as the next list describes.
6. Data then flows through the plaintext socket. Send and Recv pass only the flags `MSG_PEEK` (2), `MSG_DONTWAIT` (&80) and `MSG_WAITALL` (&40).
7. AcornSSL_Shutdown after the TLS has begun shuts the plaintext end. AcornSSL_Close closes the plaintext and control descriptors, waits 200 ms for the helper, then sends `SIGTERM`, waits 500 ms and sends `SIGKILL`. It closes the network socket unless the session adopted it.

A certificate question is answered in this way:

- A program that is not a task answers `DENY`.
- A task shows an error box with OK and Cancel, with Cancel the default. The box names the host and the reason, and shows the SHA-256 fingerprint in groups of four characters. OK answers `ACCEPT once`, and Cancel answers `DENY`.
- Only when `ROSLIN_SSL_TESTING` is `1` does `ROSLIN_SSL_CONFIRM` answer instead, with `once`, `always` or `deny`. An `always` answer makes libriscos append `HOST SHA256HEX` to the exceptions file.

```mermaid
stateDiagram-v2
    [*] --> NotBegun
    NotBegun --> Handshake : first Send or Recv#58; helper started, GO sent
    Handshake --> Ready : OK
    Handshake --> Failed : ERR, or helper ended
    NotBegun --> Failed : helper could not start
    Ready --> [*] : Close
    Failed --> [*] : Close
```

### 8.12 What roslin-tls does

1. It receives `GO` and two descriptors on descriptor 3. Without them it reports `ERR 1 The session was not handed over`. The host must be one word, with no byte of 32 or below and no 127. Otherwise it reports `ERR 1 The host name is not a name`.
2. It makes both sockets blocking. It creates a TLS client context with a minimum of TLS 1.2. It loads the CA file from `$ROSLIN_CA_BUNDLE`, else NetSurf's bundle, else OpenSSL's defaults. When a host is given it sets the server name for SNI and the host name to check.
3. It runs the handshake with verification deferred, so that it can judge the result afterwards. A failed handshake is `ERR 1 Handshake error (REASON)`. A server that sends no certificate is `ERR 2 The server sent no certificate`.
4. When verification failed, or no host was given, it computes the certificate's SHA-256 and subject. It accepts the certificate if a host was given and a line of the exceptions file equals `HOST SHA`, ignoring case. Otherwise, with the prompt flag 0, it reports `ERR 2 The certificate could not be verified (REASON)`. With the flag set it sends `CERT` and waits. Any answer but `ACCEPT once` or `ACCEPT always` gives `ERR 2 The certificate was refused (REASON)`.
5. It makes the network socket non-blocking and sends `OK`.
6. It relays through a 16 KiB buffer. Data from the server goes to the plaintext socket, and when the server ends, the helper shuts the plaintext socket's writing side. Data from the program goes to `SSL_write()`, which is retried with the same bytes after a poll of up to 1 s when OpenSSL wants to read or write. When the program ends its side, the helper sends `close_notify` and carries the server's data until the program closes too.

### 8.13 Mounting an SMB share

```mermaid
sequenceDiagram
    participant N as !Network or roslin-init
    participant S as roslin-shares
    participant K as keeper
    participant L as Linux cifs
    N->>S: mount NAME //HOST/SHARE USER
    alt --keyring
        S->>K: GET smb://HOST/SHARE USER
        K-->>S: password
    else password typed
        N->>S: password on stdin
    end
    S->>L: mount(2) vers=3.0, else 2.1
    L-->>S: result
    S-->>N: NAME //HOST/SHARE, or words
```

1. The name must be 1 to 15 characters from `[A-Za-z0-9_-]`, and not `.` or `..`. The share must be `//HOST/SHARE`, with a host shorter than 256 bytes and an optional `:PORT` from 1 to 65535. The port is 445 by default.
2. The host is resolved to an IPv4 address with `getaddrinfo()`. A failure is reported as "there is no server called HOST".
3. With `--keyring` the password is the keyring item whose service is `smb:` followed by the share as written, so a port in the share is part of the service name. The account is the user, and the timeout is 70 s, because the keeper may wait up to 60 s. Otherwise, when a user is given and standard input is not a terminal, the password is one line read without buffering, of at most 510 bytes before its line end. A longer one is refused with "the password is too long". With no user, the share is mounted as a guest and no password is read, even with `--keyring`.
4. `roslin-shares` sends the name, the share, the user and the password to the mount service when it is not root. What follows is then done in the service's child. It refuses a user, host or share that holds a comma, with "a comma in it cannot be given". It makes `/run/roslin-shares` and `/run/roslin-shares/NAME` with mode 0755. It mounts with type `cifs`, trying SMB version 3.0 and then 2.1, and retrying only when the first try fails with `EOPNOTSUPP`, `EINVAL` or `EIO`. The options give the share, the address, the port, the version, `uid=0`, `gid=0`, `file_mode=0666`, `dir_mode=0777` and `noperm`, then the user and password, or `guest`. An option string that does not fit in 2600 bytes is refused with "the names are too long".
5. On success it wipes its buffers. With `--keep` it stores the password in the keyring, and reports a failure to do so without undoing the mount. It prints `NAME //HOST/SHARE`.
6. On failure it removes the folder and prints a reason, as [errors and failure](#10-errors-and-failure) lists.

`umount` tries `umount2()`. If the share is in use, it asks the service manager to release `Share.NAME`, so that a service given the share stops writing to it, and tries again for up to 12 s if one was stopped. A share that is still in use is unmounted lazily with `MNT_DETACH`. It then removes the folder. `mount-all` reads each line `NAME UNC [USER]` of `Choices/Shares`, decodes `%XX`, skips a share whose folder is already a mount (its device differs from the root's), and mounts the rest with their passwords from the keyring. roslin-init runs `mount-all` from a detached thread once after each unlock of the keyring when a default route exists.

### 8.14 Finding printers by mDNS

The search uses legacy unicast mDNS: a query sent from an ordinary port to 224.0.0.251:5353 is answered straight back, so no multicast group is joined.

`mdns_find_printers()` (`libriscos/mdnscell.c`) starts `roslin-printers MS` in a cell with the network, an empty root and no Home (`RISCOS_CELL_NET | RISCOS_CELL_BOUND`, 64 MB of address space). The program is `$ROSLIN_PRINTERS`, else the one beside the asking program, else `/roslin/bin/roslin-printers`; never one found along PATH. It searches as follows.

1. `mdns_search()` opens a UDP socket with a multicast TTL of 255. It sends PTR questions for `_ipp._tcp.local` and `_ipps._tcp.local` out of each IPv4 interface that is up, multicast and not loopback. With no such interface it sends once on the default interface. It collects answers for `ms` milliseconds in a 9000-byte buffer.
2. Each answer's sections are parsed. A PTR record to a printer service adds an instance. An SRV record gives the port and target host. A TXT record gives `rp`, `ty` and `note`. An A record maps a host name to an IPv4 address, and a 169.254 address never replaces a routable one. At most 32 instances and 32 hosts are kept, and name compression pointers are followed at most 32 times.
3. A second round of `ms/2+1` milliseconds asks for SRV and TXT records that are missing, with up to 16 questions. A third round asks for A records of targets without an address.
4. Each printer gets its shown name (the instance name before the service, with escapes removed), the URI `ipp://IP:PORT/RP` or `ipps://...`, where `RP` is `ipp/print` by default, the model from `ty` and the location from `note`. An `ipps` printer is listed only when no `ipp` printer has the same shown name.
5. It writes a `struct mdns_answer` and the printers to descriptor 3, and ends.

The caller refuses a list with the wrong first word or a count over 32. It leaves out any printer whose name is empty, whose text has no end, or whose address is not `ipp://` or `ipps://`, four numbers, a port from 1 to 65535 and a path of plain characters. The four numbers must be one machine's and not this one's: not 0, 127 or 224 and up. A control code, or a byte that is no part of UTF-8, becomes `?`.

### 8.15 Following the time zone

`rl_zone_follow()` is called by the programs that show local time: the Territory SWIs, the Filer, the Clock and `!Network`. At most once a second it checks the modification time of the time Choices file. When the time has changed, it reads the zone, sets `TZ` to the zone's POSIX string and calls `tzset()`. A change of zone in `!Network` therefore reaches every running program without a restart.

### 8.16 Removable discs

`roslin-shares serve` is the mount service. roslin-init starts it as root with only `CAP_SYS_ADMIN` and `CAP_DAC_READ_SEARCH`, in its bounding set too, and with `no_new_privs`, and starts it again when it ends.

1. It listens on `/run/roslin/mount/sock` and reads one line from each connection: `disc DEVICE`, `eject NAME`, `discs`, `list`, `share =NAME =//SERVER/SHARE =USER =PASSWORD` or `unshare NAME`. In a `share` line a space, a `%` and a control byte are written `%XX`. A line has at most 4095 bytes. The service accepts only root and the desktop's user, by `SO_PEERCRED`. A `share` or `unshare` is done in a child process, at most four at once. A second word after DEVICE, an unknown word, or a line with no end is refused. Each answer ends with a line `ok ...`, or is one line `error WORDS`.
2. `disc_check()` in `netd/discs.h` accepts DEVICE only when it is a kernel block name of lower-case letters, digits and `_`, its node is a block device of the number sysfs gives, and it is a partition, or a whole disc with no partition table, of a disc whose `removable` is 1 or whose sysfs path lies under a USB controller. A disc any of whose partitions is mounted outside `/run/roslin-discs`, is used for swap, or is held by the device mapper or RAID is the machine's own and is refused. A disc of size 0 is refused.
3. `disc_probe()` reads the file system from the partition itself. It accepts ext2, ext3 and ext4 (mounted as `ext4`), FAT12, FAT16 and FAT32 (`vfat`) and exFAT, and refuses any other in words.
4. `disc_name()` makes the name from the volume label: the root directory's label entry on FAT before the boot sector's, exFAT's UTF-16 label, or ext4's. Letters, digits, `-` and `_` are kept, any other character becomes `_`, a run of `_` becomes one, `_` at either end goes, and the name is at most 15 characters. With no label the name is `Disc`. A name that is taken becomes `NAME2`, `NAME3` and so on.
5. It makes the folder with `mkdir()`, which is the claim: it never mounts on a folder that was there. It mounts with `nosuid,nodev` always, and with `uid=1000,gid=1000,umask=077,utf8` for FAT (again without `utf8` on a kernel without it), `uid=1000,gid=1000,umask=077` for exFAT, and as the disc has it for ext4. A card whose lock is on is mounted read-only. Nothing the caller sends becomes an option.
6. Once a second it looks at `/sys/class/block`. A new device is tried once, a second after it appears, with every check above. A device that has gone or become empty is let go. A device is the same one while its name, number and `diskseq` are, so a disc ejected is not mounted again until it is taken out.
7. `eject NAME` asks the service manager to release `Disc.NAME`, writes the files out with `syncfs()`, unmounts, and removes the folder. A disc still in use is not detached, and the answer is "files on the disc are open: close them and eject it again".

The variables `ROSLIN_MOUNT_SOCK`, `ROSLIN_DISCS_ROOT` and `ROSLIN_DISCS_LOOP` move the socket and the folder, and let loop devices count as removable, for the tests. roslin-init sets none of them.

### 8.17 The firewall's local network

The [firewall](K21-services.md) lets some ports in from the local network alone, and keeps that network as two sets of addresses. netd has them made again when the machine's networks change.

1. With `--machine` or `--firewall`, netd opens a route socket for the kernel's messages about addresses and links. It looks at the addresses 1 s after its start, 0.5 s after a message, and every 30 s.
2. The local network is each subnet of an interface that is up, without loopback's and without IPv6's link-local ones. An address whose lifetime is renewed changes nothing in it.
3. When it differs from that of the last run that worked, and `/run/roslin/firewall` begins with `on`, netd runs `roslin-fw local`. A run that fails is tried again within 30 s.

`$ROSLIN_FW` and `$ROSLIN_FW_STATUS` move the program and the status file, for the tests.

## 9. Concurrency and resources

- netd is one process with one thread and a `poll()` loop. Every call to wpa_supplicant and to the keeper is made on that thread. A request to wpa_supplicant waits up to 2 s, and `PING` up to 1 s. A keeper `STATUS` waits up to 1.5 s and a `PUT` up to 5 s. A keeper `GET` waits up to 2 s when netd gives the known networks or ends a failed join, and up to 5 s in a join and in the read-back after a `PUT`. A slow keeper or wpa_supplicant therefore delays every client.
- netd serves clients without blocking, and acts on a request within 50 ms by bringing the next step forward.
- roslin-init watches netd from a detached thread every 2 s, and treats a zombie as dead. It waits 2 s before each of the first five restarts and 30 s before later ones.
- The URL and AcornSSL session tables are static in each program and have no lock. Each fetch and each TLS session is its own child process.
- A URL session is pumped only inside URL_Status and URL_ReadData, without blocking. At most 1 MiB of data is kept unread. When that is reached, the full pipe makes the helper wait.
- A blocking AcornSSL session waits for the handshake inside the SWI. `roslin-tls` has one thread and relays with `poll()`.
- `mdns_find_printers()` allocates its state for each call and uses no globals. The printing system runs it on its own thread.
- `roslin-shares` is a short-lived process, except as the mount service, which has one thread and up to four children at work on shares.

## 10. Errors and failure

### 10.1 netd

- An error to a client is `err` followed by plain words, as [the join lifecycle](#84-the-join-lifecycle) and [forgetting a network](#85-forgetting-a-network-and-switching-the-radio) give them.
- On a machine netd logs to `/dev/kmsg` as `<6>roslin-netd: ...`, or to descriptor 2, which roslin-init leaves as the kernel log. Otherwise it logs to standard error as `roslin-netd: ...`. A log line is at most 400 bytes and never holds a network's name or a key.
- netd exits with status 2 for bad usage or a socket path that is too long, and 1 when it cannot listen.
- When wpa_supplicant ends, netd restarts it. When netd ends, roslin-init restarts netd, and netd reloads its files and gives the known networks again.

### 10.2 The SWIs

| Number | Meaning |
|---|---|
| &80DE01 | There are too many URL sessions |
| &80DE02 | That is not a URL session |
| &80DE03 | That method is not one the URL module has |
| &80DE04 | There is no protocol module for that URL (not http or https, or a CR or LF in it) |
| &80DE05 | No memory, or no pipe, for the fetch |
| &80DE06 | The URL fetcher could not be started |
| &80DE10 + (exit code AND 15) | The fetch failed before any data arrived |
| &813F21 | An AcornSSL handshake error, with the helper's words, or "The TLS helper could not be started", or "Handshake error (the TLS helper ended)" |
| &813F22 | An AcornSSL certificate refused, with the helper's words |
| &813F23 | That is not an AcornSSL handle |
| &813F24 | There are too many AcornSSL sessions |
| 57 | "Handshake error (state -1)": a non-blocking AcornSSL session is still in its handshake |
| 22 | An invalid host name option, or bad CreateSession flags |
| 35 | `EWOULDBLOCK`, from a non-blocking socket or AcornSSL session |
| other BSD errnos | A socket failure, as [the socket conventions](#89-the-socket-conventions) map it |
| &1E6 | The Mac build, which has no sockets or AcornSSL, or a `hostent` above 4 GiB |

The Resolver reports an unknown name by R0 = 1, not by an error block.

### 10.3 The helpers

- `roslin-fetch` exits with curl's code, 3 for a missing or over-long URL line, or 2 for usage or memory.
- `roslin-tls` sends `ERR 1` or `ERR 2` with words. It exits with 1 if the session never became ready, and 0 after a session.
- `roslin-shares` gives these reasons for a failed mount:

| errno | Reason |
|---|---|
| `EACCES`, `EPERM` | the server refused the user and password |
| `ENOENT`, `ENXIO` | the server has no such share |
| `EHOSTUNREACH`, `ENETUNREACH` | the server cannot be reached |
| `ECONNREFUSED` | the server refused the connection (is it sharing files?) |
| `ETIMEDOUT`, `EHOSTDOWN` | the server did not answer |
| `EBUSY` | something is mounted there already |
| `ENODEV` | this machine's kernel has no SMB client |
| any other | the words of `strerror()` |

## 11. Configuration

| Setting | Effect |
|---|---|
| `$ROSLIN_NETD` | netd's socket path, read by netd and every client. The default is `/tmp/roslin-netd.sock` |
| `$ROSLIN_HOME` | The base of netd's default folder, `Choices/Shares`, `Choices/Time` and the exceptions file. roslin-init gives netd `ROSLIN_HOME=/home` |
| netd's options | `--machine`, `--ctrl`, `--socket`, `--dir`, `--iface`, `--root`, `--join-timeout`, `--routes`, `--world-rules`, `--firewall`, and `--ask [--names]` |
| `$ROSLIN_KEYRING_SOCKET` | The keeper's socket, in place of `/run/roslin/keyring/socket` |
| `$ROSLIN_DESKTOP_UID` | The desktop's user, whom netd and the mount service serve. The mount service takes 1000 when it is not set |
| `$ROSLIN_FW`, `$ROSLIN_FW_STATUS` | The firewall's program and status file, for tests |
| `$ROSLIN_FETCH`, `$ROSLIN_TLS` | The paths of the two helpers |
| `$ROSLIN_CA_BUNDLE` | The CA file of both helpers. The default is NetSurf's bundle when it is readable, and otherwise curl's or OpenSSL's defaults |
| `$ROSLIN_TLS_TRACE` | When set, `roslin-tls` writes trace lines to standard error |
| `$ROSLIN_SSL_TESTING=1` with `$ROSLIN_SSL_CONFIRM` | Answers the certificate question with `once`, `always` or `deny`, for tests only |
| `$ROSLIN_TEST_TLS_AT=ADDRESS:GOOD:BAD` | Makes `ssltest` and `urltest` use external servers |
| `roslin.nowifi` on the kernel command line | roslin-init does not start Wi-Fi |
| `roslin.wifimod=NAME` | The Wi-Fi driver module that roslin-init loads, `brcmfmac` by default |
| `roslin.priv=off` | roslin-init runs netd as root |
| `/home/.roslin/Firmware` | The firmware folder that roslin-init gives the kernel |
| The time Choices file | `network`, `servers`, `zone` and `asked`, as [the time Choices](#512-the-time-choices) describe |

## 12. Security

The component handles secrets and reads data from the network, so it follows the [privilege model](../01-high-level-design.md#10-security-and-privilege).

**Keys.** A Wi-Fi key travels only in a `join` line and in wpa_supplicant's `psk` setting. netd wipes its read buffer and each line after use, and `!Network` wipes its send buffer. The key never appears in a log, an answer, the status or `--ask` output. netd zero-fills the key of a join and each key it fetches from the keyring after use, and it is not dumpable. The known-networks file has mode 0600 in a folder of mode 0700. A key moves to the keyring item `wifi:SSID` only after the keyring gives back an identical copy, and only once every key in the file succeeds.

**Trust of the socket.** netd is not the desktop's user, so its socket is open to connect and netd closes the connection of any user but root, its own and the desktop's. Because a name in `/tmp` can be taken by another user's program while netd is not running, each client checks the listener with `peer_ok()` before it sends anything. `--ask` prints names only as their lengths and replaces control characters with `?`, because names come from the radio and reach root's terminal.

**Privilege.** On a machine netd runs as user net with `CAP_NET_ADMIN`, `CAP_NET_RAW` and `CAP_SYS_CHROOT`. wpa_supplicant runs chrooted with `no_new_privs` and without `CAP_SYS_CHROOT` in its ambient set. Its configuration holds no network and forbids it to write the configuration. The keeper serves user net only `STATUS` and `GET` and `PUT` of `wifi:` items, and only to the `roslin-netd` beside it. `smb:` items are reserved for `roslin-shares`.

**Fetches.** `roslin-fetch` runs in a cell that has the network and nothing else. It takes the URL on standard input, because a URL may hold a password. It refuses every protocol but `http` and `https`, on a redirect too. libriscos never finds a helper through `PATH`.

**TLS.** `roslin-tls` runs in a cell with no network at all and receives the connected socket by `SCM_RIGHTS`. It requires TLS 1.2 or later and checks the host name and the chain. A chain that fails needs a matching exception, by host and SHA-256 both, or the user's OK, with Cancel the default. A program that is not a task refuses. The `always` answer, and the write to the exceptions file, happen only under the test switch, and only libriscos writes that file. The file has mode 0600 in folders of mode 0700.

**Shares.** `roslin-shares` takes a password from standard input without buffering, or from the keyring, and never from its arguments. It wipes every buffer that held the password. Disc names are restricted, commas are refused in the user, host and share, and doubled in the password. Mounts are `nosuid` and `nodev`. Their files appear owned by root with modes 0666 and 0777 and `noperm`, so that the desktop's user may read and write them. The password goes to the mount service over its socket, which only root and the group desk may open.

**mDNS.** Answers are read in a cell with no files, and the list is checked ([section 8.14](#814-finding-printers-by-mdns)). Text from mDNS answers passes through `pr_label_char()` before it is shown. The tables are bounded, and compression pointers are followed at most 32 times.

## 13. Limits and performance

| Item | Limit |
|---|---|
| netd's clients | 16 |
| A client's input line | 4096 bytes |
| A client's pending output | 262144 bytes |
| netd's read size, listen backlog | 2048 bytes, 8 |
| A network's name | 1 to 32 bytes |
| A key | 64 hexadecimal digits, or 8 to 63 bytes |
| Join timeout | 30 s by default |
| Events that end a join | 3 not-found, or 3 rejects |
| netd's step | Every 1 s, or every 0.2 s while joining. A request is acted on within 50 ms |
| Attach retry | every 0.5 s |
| wpa_supplicant requests | 1 s for `PING`, 2 s for the others |
| Control datagram buffer | 64 KiB, and 4 KiB for events |
| Scan results | Read at least every 5 s. `SCAN` is asked every 15 s while a client has asked within 30 s |
| `SCAN_RESULTS` | One datagram, which wpa_supplicant may cut short |
| Keyring state | polled every 10 s |
| wpa_supplicant restarts | After 4, 8, 16, 32, then 60 s. After 30 s when the program is missing. 3 s to stop |
| A log line | 400 bytes |
| A known-networks line on reading | 1024 bytes |
| `--ask` | waits 3 s for each read |
| Signal bars | -60, -70 and -80 dBm |
| URL sessions | 32 |
| Unread URL data | 1 MiB. The buffer starts at 64 KiB |
| `roslin-fetch` | connect timeout 30 s, no total limit, aborted below 1 byte/s for 120 s, URL line 8191 bytes |
| AcornSSL sessions | 32 |
| AcornSSL host name | 255 bytes |
| Control messages | 1023 bytes |
| TLS relay buffer | 16 KiB |
| `SSL_write()` retry poll | 1 s |
| Handshake wait | 30 s for each round, repeated |
| AcornSSL close | 200 ms, then `SIGTERM` and 500 ms, then `SIGKILL` |
| Socket numbers | below 256 |
| `iovec`s | 64 |
| Socket_Select descriptor count | 256 |
| `maxsockbuf` | 262144 |
| `hostent` addresses | 8 |
| Disc name, password, option string | 15 characters, 510 bytes, 2600 bytes |
| Keyring timeouts in `roslin-shares` | `GET` 70 s, `PUT` 5 s |
| mDNS | 32 instances, 32 hosts, 16 questions a round, rounds of `ms` then `ms/2+1` twice, 9000-byte receive buffer, 1500-byte query |
| Shares being mounted or unmounted at once | 4 |
| A request to the mount service | 4095 bytes |
| Time zones | 43. `rl_zone_follow()` looks at most once a second |

## 14. Verification

The suites are named in `tests/suites.tab`, as [build and test](K20-build-test.md) describes.

| Test | What it covers | Requirements |
|---|---|---|
| `tests/nettest.cpp` (suite `nettest`) | The real netd with `--ctrl` against a wpa_supplicant stand-in running as a thread in the test, with invented networks. It checks `hello`, the folder's mode, the list (merging, a nameless network dropped, strongest first, bars, kinds), short keys refused before `ADD_NETWORK`, sign-in kinds refused, a wrong key failing and not remembered, the key management for WPA2, mixed WPA3 and open networks, the file's mode, not-found and rejoining, `via` from a routes file, forgetting, restarts of netd and of the supplicant, out-of-range rows, the radio choice kept, the country, unknown requests, the moves into the keyring, and the absence of keys from every log and answer. As root on a box it also runs netd as user net through roslin-init's own code, checks the keeper's rules for user net, and checks that another user's listener is refused | K17-R01, R03, R04, R07 to R18, R20, R42, R43 |
| `fw-local` (`tests/rosappstest.cpp`) | In a box, the firewall's local network kept by netd: an address of its own made, renewed and taken off, and the sets made again only when the network changes | K17-R44 |
| `tests/fakenetd.cpp` | A stand-in netd with invented networks and extra `test` requests, for the `!Network` tests in `apptest` | the protocol, from the client's side |
| `tests/socktest.c` (suite `socktest`) | A 32-bit-clean C program written for RISC OS. It covers a non-blocking connect with `EINPROGRESS`, Select and `SO_ERROR`, then Accept, Send, `FIONREAD`, Recv, Write, Read, Getpeername and Shutdown. It also covers a Select timeout, UDP with the old address form, Sendmsg, Recvmsg, `MSG_TRUNC` and the `_1` forms, Writev and Readv, Gettsize, Sysctl, `ECONNREFUSED`, and the Resolver for `localhost` and for a missing name | K17-R21, R22 |
| `tests/ssltest.c` with `tests/nstlsd.c` (suite `ssltest`) | AcornSSL_Version, and blocking sessions with a host name, Send, Recv and `MSG_PEEK`. A non-blocking session's `state -1` error, its data and `EWOULDBLOCK`. CreateSession leaving the socket open on Close. An unsigned certificate refused with the prompt flag 0, refused on deny, accepted on `always`, and then accepted from the exceptions file without a question | K17-R26 to R30 |
| `tests/urltest.c` (suite `urltest`) | GET, HEAD and POST against the test's own HTTP server. HTTPS through `nstlsd` with a good CA, and an unsigned certificate refused. A closed port. HTTP_GetData on a URL session | K17-R23 to R25 |
| `tests/sharestest.cpp` under `tests/run-vm.sh arm --shares` | A Samba server on the host, reached from a virtual machine: a wrong password refused with its reason, a share mounted as a disc whose Filer icon appears, a file read and written, and the icon gone on release. It then checks a share kept in the keyring and mounted by roslin-init at the next boot after the unlock | K17-R31 to R34 |
| `tests/mdnstest.c` (suite `mdnstest`) | 300,000 searches with damaged answers, on the Mac under the address sanitizer; the check of the list; a finder that lies, dies or is silent; in a box, what the cell can reach | K17-R35 |
| `tests/smalltest.c` (suite `smalltest`) | Compiles `libriscos/mdns.c` in and checks its name encoding and decoding | part of K17-R35 |
| `tests/run-vm.sh arm --time`, and `apptest` | The SNTP client with the time Choices, and the Time and Shares boxes of `!Network` | K17-R36, in part |
| `tests/disctest.c` (suite `discs`) | `netd/discs.h` on made-up sysfs trees and images: the file systems and their labels, the names, the options, which devices may be mounted. In a box, `roslin-shares serve` with its two capabilities: who may ask, refused requests, loop sticks mounted by label, an eject refused while a file is open, a sibling of the machine's disc refused | K17-R37 to R41 |

K17-R02, K17-R05, K17-R06 and K17-R19 rest on the code and on the machine part of `nettest`, without a test that targets each one alone.

## 15. Known limitations

- A network that hides its name can be joined only if it is already known. netd sets `scan_ssid 1`, but nameless networks are left out of the list, and the panel has no field for another name.
- 802.1X, WEP and OWE networks are listed as `other` and refused.
- WPA3 SAE is configured from the scan's flags. A network that the scan does not show is configured for WPA2 only. A WPA3 passphrase under 8 characters is refused.
- The list holds only what one `SCAN_RESULTS` datagram holds, and wpa_supplicant may cut that datagram short.
- netd sets no addresses. DHCP belongs to roslin-init, and netd only reports `via` and `addr`.
- netd has one thread and blocks on wpa_supplicant and on the keeper.
- Forgetting a network does not delete its keyring item.
- Internet events (`Event_Internet`, 19) are never raised, and `FIOASYNC` is only remembered. Programs must poll.
- Sockets are IPv4 only. Sendmsg and Recvmsg carry no control data. Socket_Stat gives only the mode. Socket_Sysctl answers six names.
- The Resolver's `hostent` is static and needs a 32-bit-clean process.
- URL_SetProxy has no effect. Only `http` and `https` are fetched, and redirects are left to the program, as AcornHTTP leaves them.
- AcornSSL's question offers only OK, for once, or Cancel. A program that is not a task always refuses a failing certificate. A session without `SO_ACORNSSL_HOSTNAME` always fails verification and needs the user's OK.
- A blocking AcornSSL handshake has no overall timeout. It ends when the helper reports or exits.
- `roslin-shares` uses SMB 3.0 and 2.1 only, IPv4 only, and the first address of a name. Files on a share appear owned by root and writable by all.
- mDNS finds nothing on QEMU's user network, which carries no multicast. Only IPv4 A records are used.
- netd has no part in Bluetooth. `roslin-btd` serves it, for [game controllers](../minor/M34-game-controllers.md).
- On the Mac, the socket and AcornSSL SWIs return error &1E6. netd builds there for its tests, but `via()` needs `--routes`, and `peer_ok()` always succeeds.

## 16. Related documents

- [The high-level design](../01-high-level-design.md), for the privilege model and [cells](../01-high-level-design.md#103-cells).
- [The glossary](../glossary.md).
- [roslin-init and the machine](K12-init.md), which starts netd, runs DHCP and SNTP, and runs `roslin-shares mount-all`.
- [Network settings and the Keyring](../minor/M03-network-keyring.md), for `!Network` and the keeper.
- [The SWI layer](K05-swi-layer.md), for the SWI table and the 32-bit-clean process.
- [The Wimp client](K03-libriscos-wimp.md), for the error box of the certificate question.
- [The Filer](K18-filer.md), which shows mounted shares as discs.
- [Printing](K19-printing.md), which calls the printer finder.
- [Shared libraries](../minor/M16-shared-libraries.md), for cells.
- [Web and documents](../minor/M11-web-documents.md), whose NetSurf build supplies the TLS libraries and CA bundle.
- [Desktop gadgets](../minor/M13-gadgets.md), whose Clock follows the time zone.
- [System SWIs](K08-swi-system.md), whose Territory SWIs follow the time zone.
- [Services and the firewall](K21-services.md), whose firewall takes the local network from netd.
- [Build, packaging and test](K20-build-test.md), for the test suites.
