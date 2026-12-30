# Networking

## Introduction and Overview

On RISC OS, networking is done by modules loaded into the operating system: the Internet module, the Resolver, URL_Fetcher, AcornHTTP, AcornSSL and LanManFS. ROSLIN has no shared modules, so the work is divided between Linux, a few small services, and the SWI layer inside each program.

| Part | What it does |
|---|---|
| `roslin-netd` | Owns the Wi-Fi radio and the known networks. One process, one thread, as user net |
| `roslin-fetch` | Makes one HTTP fetch, with libcurl |
| `roslin-tls` | Carries one TLS session, with OpenSSL |
| `roslin-shares` | Mounts SMB shares and removable discs as discs |
| The SWI layer | Answers the Internet, Resolver, URL_Fetcher, AcornHTTP and AcornSSL SWIs over Linux sockets and the helpers |
| The printer finder | Finds network printers by mDNS (`libriscos/mdns.h`) |

Addresses come from roslin-init's DHCP client, and the time from its SNTP client. No RISC OS program links curl, OpenSSL or an SMB library, and the code that parses data from the network runs with the least privilege it needs, so the fetcher runs in a cell with the network and the TLS helper in a cell without it.

```mermaid
flowchart TD
    N[Network panel]
    D[roslin-netd]
    W[wpa_supplicant]
    I[roslin-init]
    P[RISC OS program]
    L[libriscos SWIs]
    H[Fetch and TLS helpers]
    N -->|lines| D
    D -->|control socket| W
    I -->|starts| D
    P --> L
    L -->|in a cell| H
```

*The parts of networking*

## Technical details

### The radio

roslin-init loads the Wi-Fi driver, with the radio's firmware from `/home/.roslin/Firmware` where the machine needs it, and starts `roslin-netd --machine`. netd finds the wireless interface, brings it up and starts `wpa_supplicant` inside the glibc root, which does the WPA2 and WPA3 Personal handshakes. netd gives `wpa_supplicant` every network it knows, and `wpa_supplicant` joins the best one in range. If `wpa_supplicant` ends, netd starts it again; if netd ends, roslin-init starts it again.

When the radio has a link, roslin-init's DHCP client obtains an address for it. A cable's route has metric 100 and the radio's 600, so with both up the cable is used, and netd reports which (`via=`).

The known networks are kept in `/home/.roslin/wifi/networks`, mode 0600, one line each, newest first. A network is remembered only once its key has worked. When a keyring exists and is unlocked, the key is kept there instead, as `wifi:<network>`, and the line contains `keyring` (see the chapter *Network settings and the Keyring*). `/home/.roslin/wifi/radio` contains `off` when the radio has been turned off, and the radio stays off over a restart.

Each country has its own rules for radio. The user chooses the country in !Network, and netd keeps its two letters in `/home/.roslin/wifi/country` and gives them to `wpa_supplicant`. The file is absent while no country is chosen. A Raspberry Pi then has the whole world's rules (`00`), which allow only what is allowed everywhere, and any other machine keeps the rules its radio starts with.

### The netd socket

netd listens on a stream socket, `$ROSLIN_NETD`, else `/tmp/roslin-netd.sock`. Only the socket's owner and root may connect. A client checks who listens with `netd::peer_ok()` before it sends anything, above all a passphrase.

A request is one line, with a tab between fields. Fields are escaped. A percent sign, the byte 127 and every byte below a space (a tab and a line end among them) are written as a percent sign and two hexadecimal digits, so a network's name may be any bytes. The answer is one line whose first field is `ok` or `err`, except the answer to `list`. After `err` comes the reason, in words that can be shown. A key is sent to netd in a `join` and is never returned. No answer, status or log contains it.

`proto/netd_proto.h` provides the helpers, in namespace `netd`:

| Name | What it does |
|---|---|
| `uid_net` | The id of user net, 103 |
| `peer_ok(fd)` | True if the far end is root's, user net's or this user's own (Linux only; true elsewhere) |
| `socket_path()` | `$ROSLIN_NETD`, else `/tmp/roslin-netd.sock` |
| `escape()`, `unescape()` | The field escaping |
| `fields(line)` | The fields of a line, unescaped |
| `line(fields)` | The fields as one line, escaped, with tabs and a line end |
| `value(fields, key)` | The value of a `KEY=VALUE` field of a status answer |
| `shown(ssid)` | A name with each control character replaced by `?`, for display |

### Fetching URLs

```mermaid
sequenceDiagram
    participant P as Program
    participant L as libriscos
    participant F as roslin-fetch
    P->>L: URL_GetURL
    L->>F: start, URL on standard input
    loop until the end
        P->>L: URL_ReadData
        F-->>L: status, headers, body
        L-->>P: data
    end
    P->>L: URL_Deregister
```

*A URL fetch*

URL_Fetcher's SWIs, and AcornHTTP's on the same handlers, run `roslin-fetch` for each fetch, in a cell with the network. The URL must begin with `http://` or `https://`. The program reads the status line, the headers and the body as the server sent them, which is the form AcornHTTP returns. Redirects are left to the program. The fetcher is `$ROSLIN_FETCH`, else `roslin-fetch` beside the program, else `/roslin/bin/roslin-fetch`. There are 32 sessions.

The status bits accumulate: 1 connected, 2 request sent, 4 data sent, 8 response started and 16 in progress, then 32 complete or 64 aborted. A fetch that failed before any data arrived returns error &80DE10 plus the low four bits of the fetcher's exit code, with "The fetch failed:" and the reason.

### TLS

AcornSSL's SWIs run `roslin-tls` for each session, in a cell with no network, at the first Send, Recv, Read or Write. libriscos hands it the connected socket and one end of a socket pair for the plain text. It checks the server's certificate against the CA bundle (`$ROSLIN_CA_BUNDLE`, else NetSurf's, else OpenSSL's), with TLS 1.2 at least. A certificate that fails is accepted only if it is in the exceptions file, `$ROSLIN_HOME/Choices/WWW/AcornSSL/CertExcept` (lines of `HOST SHA256HEX`), or if the program allows a question and OK is clicked in the box that names the host, the reason and the fingerprint. A program that is not a task always refuses.

Two socket options at level &FFFF are AcornSSL's own: `SO_ACORNSSL_HOSTNAME` (&11E0) sets the server's host name, and `SO_ACORNSSL_PROMPTTIME` (&11E1) sets whether a question may be asked, where 0 refuses without asking. A session without a host name always fails verification and needs OK in that box. AcornSSL_Version returns 109.

### SMB shares

`roslin-shares` mounts a share with the kernel's own SMB client (SMB 3.0, then 2.1) at `/run/roslin-shares/NAME`, and the Filer shows it as a disc. The password is the first line of its standard input, never an argument, or comes from the keyring. The known shares are kept in `$ROSLIN_HOME/Choices/Shares`, one line each, `NAME UNC [USER]`, with a space inside a field written as `%20`. A password is never stored there.

| Command | What it does |
|---|---|
| `mount NAME //SERVER[:PORT]/SHARE [USER]`, with `--keep` or `--keyring` | Mounts a share. `--keep` stores the password in the keyring after it works; `--keyring` takes it from there |
| `mount-all` | Mounts each share of `Choices/Shares` not yet mounted, with its password from the keyring |
| `umount NAME` | Unmounts the share |
| `list` | Prints `NAME //SERVER/SHARE` for each share mounted |
| `disc DEVICE`, `eject NAME`, `discs` | Removable discs, mounted at `/run/roslin-discs/NAME` |
| `serve` | Runs as the mount service |

It exits with 0 on success, 1 with one line of words on standard error on failure, and 2 for an unknown command.

### The time

roslin-init sets the clock with an SNTP client once an interface has an address, and asks again each hour. It writes its state to `/run/roslin-time` (`RL_TIME_STATUS`). The settings are `$ROSLIN_HOME/Choices/Time` (`proto/time_choices.h`):

| Line | Meaning | Default |
|---|---|---|
| `network on` or `off` | Whether the clock is set from the network | `on` |
| `servers NAME[,NAME]` | The time servers | DHCP option 42's servers, else `pool.ntp.org` |
| `zone NAME` | One of the 43 zones of `RL_ZONES`, each a POSIX TZ string and its name in the IANA database | `UTC` |
| `asked N` | How often the desktop has asked for the zone and been told Later, while none has been chosen | `0` |

`rl_time_read()` and `rl_time_write()` read and write the file, `rl_zone_tz()` returns a zone's TZ string, `rl_zone_chosen()` the zone in a Home's Choices, `rl_zone_file()` writes a zone file for a program that is given a zone by name, and `rl_zone_follow()`, called at most once a second by the programs that show local time, sets `TZ` and calls `tzset()` when the file has changed. A change of zone therefore reaches every running program without a restart.

### The SWIs

The Internet module's SWIs are answered in `libriscos/swix_socket.c` over Linux sockets, IPv4 only:

| SWIs | Numbers |
|---|---|
| Socket_Creat to Socket_Gettsize | &41200 to &41218 |
| Socket_Sysctl | &4121A |
| Socket_Accept_1 to Socket_Getsockname_1 | &4121B to &41220 (addresses in the old form, with a 16-bit family) |
| Resolver_GetHostByName, Resolver_GetHost | &46000, &46001 |
| URL_Register to URL_Deregister | &83E00 to &83E06 |
| HTTP_GetData, HTTP_Status, HTTP_ReadData, HTTP_Stop | &83F80 to &83F83 |
| AcornSSL_Creat to AcornSSL_Send | &50F80 to &50F8F |

Internet events (Event_Internet, 19) are never raised, so programs must poll. The Resolver's lookup is made immediately, so its first answer is final, and it returns at most 8 addresses. URL_SetProxy is accepted and has no effect.

## The netd lines

### `hello`

**Syntax**

`hello`

**Answer**

`ok`, `netd 1`, then a field for each thing the service can do: `scan`, `join`, `forget`, `radio` and `country`.

**Use**

A panel shows only what `hello` says the service can do.

### `status`

**Syntax**

`status`

**Answer**

`ok`, then fields `KEY=VALUE`:

| Key | Value |
|---|---|
| `radio` | `none` if there is no radio, or `off` or `on` |
| `state` | `idle`, `joining`, `joined` or `failed` |
| `ssid` | The network joined or being joined |
| `bars` | Its signal, 0 to 4 |
| `addr` | The radio's address, when it has one |
| `via` | Where the Internet is reached: `wired`, `wifi` or `none` |
| `why` | Why the last join failed: `wrong-key`, `refused`, `not-found` or `timeout` |
| `failed` | The network whose join failed |
| `country` | The country chosen, as two letters, or empty |
| `seq` | A number that increases at every change to the status or the list |

### `scan`

**Syntax**

`scan`

**Answer**

`ok`

**Use**

Asks netd to look again soon for the networks in range.

### `list`

**Syntax**

`list`

**Answer**

`ok` and a number N, then N lines: `net`, the network's name, its bars, its kind, 1 if it is known and 1 if it is joined.

**Use**

The kind is `open`, `key` or `other`, which is a sign-in netd cannot perform (802.1X, WEP, OWE). Bars of 0 mean the network is out of range. Networks that hide their names are omitted.

### `join`

**Syntax**

`join`, a network's name, a key

**Answer**

`ok`, or `err` and the reason.

**Use**

Starts to join the network. An empty key means an open network, or the key netd keeps for a known one. `ok` means only that the join has started; `status` reports how it ends. A WPA3 passphrase shorter than 8 characters is refused.

### `forget`

**Syntax**

`forget`, a network's name

**Answer**

`ok`, or `err` and the reason.

**Use**

Forgets a known network. Its keyring item is not deleted.

### `radio`

**Syntax**

`radio`, `on` or `off`

**Answer**

`ok`, or `err` and the reason.

### `country`

**Syntax**

`country`, a country's two letters

**Answer**

`ok`, or `err` and the reason.

**Use**

Chooses the country whose radio rules are used, from the list in `proto/countries.h`, and keeps the choice. An empty field takes the choice back.

## The calls

### `mdns_find_printers()`

**Prototype**

```
#define MDNS_MAX 32u

struct mdns_printer {
    char name[64];                  /* its instance name: what the printer calls itself */
    char uri[256];                  /* ipp://address:port/path */
    char model[64];                 /* the TXT record's ty */
    char location[64];              /* the TXT record's note */
};

unsigned mdns_find_printers(struct mdns_printer *out, unsigned max, unsigned ms);
```

**On exit**

The number of printers found, at most `max`.

**Threads**

Any thread may call it.

**Use**

Asks the local network for IPP printers (`_ipp._tcp.local` and `_ipps._tcp.local`) by mDNS, from each IPv4 interface that is up. It listens `ms` milliseconds for the first answers and up to half that for each of two further rounds, which ask for the records still missing. An `ipps` printer is listed only when no `ipp` printer has the same name. The printing system calls it with `MDNS_MAX` entries and 1500 ms. It finds nothing on a network that carries no multicast.

### `ipp_t_ask()`

**Prototype**

```
struct ipp_printer {
    uint32_t formats;                   /* IPP_FMT_ bits */
    uint32_t colour;                    /* IPP_COLOUR_ bits */
    uint32_t dpi;                       /* for PWG Raster; 0 if it did not say */
    uint32_t state;                     /* 3 idle, 4 processing, 5 stopped */
    char model[64];
    char info[64];                      /* printer-info: its name for itself */
    char location[64];
    char message[96];                   /* printer-state-message */
    char media[64];
};
int ipp_t_ask(const char *uri, struct ipp_printer *out, char *why, size_t whymax);
```

**On exit**

0, or -1 with the reason as text in `why`.

**Threads**

Any thread may call it.

**Use**

Performs Get-Printer-Attributes. The formats are `IPP_FMT_PDF` (1), `IPP_FMT_PWG` (2), `IPP_FMT_URF` (4) and `IPP_FMT_JPEG` (8), and the colour types are `IPP_COLOUR_SRGB` (1) and `IPP_COLOUR_SGRAY` (2). IPP Everywhere requires PWG Raster of every printer and only recommends PDF.

### `ipp_t_print()`

**Prototype**

```
struct ipp_job {
    uint32_t id;
    uint32_t state;                     /* IPP_JOB_, or 0 if it did not say */
    uint32_t pages_done;
    char message[96];
};
int ipp_t_print(const char *uri, const char *job_name, const char *format, const void *doc,
                size_t doclen, uint32_t copies, struct ipp_job *job, char *why, size_t whymax);
```

**Use**

Performs Print-Job, sending `doclen` bytes of a document in `format` (a MIME type), `copies` times. Text is UTF-8, including the job's name.

### `ipp_t_job()`

**Prototype**

```
int ipp_t_job(const char *uri, uint32_t id, struct ipp_job *job, char *why, size_t whymax);
int ipp_t_cancel(const char *uri, uint32_t id, char *why, size_t whymax);
```

**Use**

Perform Get-Job-Attributes and Cancel-Job. A job's state is `IPP_JOB_PENDING` (3), `IPP_JOB_HELD` (4), `IPP_JOB_PROCESSING` (5), `IPP_JOB_STOPPED` (6), `IPP_JOB_CANCELED` (7), `IPP_JOB_ABORTED` (8) or `IPP_JOB_COMPLETED` (9).

### `ipp_t_cups_printers()`

**Prototype**

```
struct ipp_found {
    char uri[256];
    char name[64];
    char info[64];
    char model[64];
    uint32_t state;
};
int ipp_t_cups_printers(const char *server, struct ipp_found *out, unsigned max, unsigned *got,
                        char *why, size_t whymax);
const char *ipp_format_name(uint32_t format);
```

**Use**

Performs CUPS-Get-Printers, which returns the printers a CUPS server lists, at most `max`, with their number in `*got`. `ipp_format_name()` returns the name of one `IPP_FMT_` bit.

## Application notes

### Commands

| Command | Use |
|---|---|
| `roslin-netd --machine [--root DIR]` | Owns the radio and runs `wpa_supplicant`, in the root DIR (`/roslin/gl` by default) |
| `roslin-netd --ctrl PATH` | Attaches to a `wpa_supplicant` control socket, for tests |
| `roslin-netd --ask [--names] WORD...` | Sends one request to the running netd and prints the answer; exit status 0 for `ok`, 1 otherwise |
| `roslin-fetch METHOD URL [USER-AGENT [FROM]]` | One fetch; a URL of `-` is the first line of standard input, and the rest is the data of a POST or PUT. With FROM, a number of bytes, it asks the server for what follows them |
| `ros wifi` | The control shell's view of netd |

netd's options are `--socket PATH`, `--dir DIR` (the folder of the known networks, the radio's file and the country's), `--iface NAME`, `--join-timeout S` (30 by default), `--routes FILE` and `--world-rules` (the whole world's rules while no country is chosen, on any machine, for tests).

### Variables

| Variable | Meaning |
|---|---|
| `ROSLIN_NETD` | netd's socket |
| `ROSLIN_FETCH` | The fetch helper |
| `ROSLIN_TLS` | The TLS helper |
| `ROSLIN_CA_BUNDLE` | The certificate authorities' file |

### Limits

- Sockets are IPv4 only, and Sendmsg and Recvmsg carry no control data.
- A network that hides its name can be joined only if it is already known.
- netd sets no addresses.
- `roslin-shares` uses the first address of a name, IPv4 only. Files on a share appear owned by root and writable by all.
- Bluetooth is for game controllers only (volume 3, the chapter on game controllers).
