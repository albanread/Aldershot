# M26 Chat, Maps, ViewHelp and the manuals shelf

This chapter covers three network programs and the manuals one of them shows. `!Chat` is a background [service](../glossary.md) that will hold a chat room which many people read and a few post to. As built, it is the service's shell: its ports, its certificate, TLS and the web client's files. `!Maps` is a map viewer built as a [ROSAPPS](../key/K14-rosapps.md) application, a shell and an engine, that draws raster map tiles from a tile server or from the user's own map files. `!ViewHelp` is a small desktop task that starts the `!HelpView` service and opens its front page in `!Browser`, so that ROSLIN's HTML manuals can be read and searched. The manuals it shows are ROSLINLANG, the language manuals, and ROSLINSPEC itself, which the image puts in Home's Documents.

## 1. Purpose

This document specifies what each program does, what it offers the rest of ROSLIN, the rules it keeps on the network, and where its source is. `!Maps` has a detailed requirements document of its own, `apps/maps/spec.md`, whose requirements are numbered `MP-Rnn`. This chapter summarises it and does not repeat it.

The sources are:

| Path | Lines | Content |
|---|---|---|
| `apps/chat/!Service` | 13 | `!Chat`'s service description |
| `apps/chat/Chat` | 8 | `!Chat`'s settings file, as shipped |
| `apps/chat/gleam.toml`, `apps/chat/manifest.toml` | 11, 18 | The Gleam project and its locked packages |
| `apps/chat/src/chat.gleam` | 57 | The service's main program |
| `apps/chat/src/chat/settings.gleam` | 54 | The settings file's reader |
| `apps/chat/src/chat/web.gleam` | 19 | The room's web routes |
| `apps/chat/src/chat/ffi.gleam` | 72 | The Gleam side of the Erlang functions |
| `apps/chat/src/chat_ffi.erl` | 261 | Sockets, TLS, HTTP, the status line and the administration port |
| `apps/chat/src/chat_cert.erl` | 151 | The certificate: made, kept and renewed |
| `apps/chat/web/` | 840 | The web client's three files |
| `apps/maps/AppConfig` | 58 | The shell's configuration for `!Maps` |
| `apps/maps/Sources` | 16 | The online tile sources and the geocoder |
| `apps/maps/engine/*.c`, `maps.h` | 2749 | The map engine |
| `apps/maps/mkicons.py` | 60 | The toolbar's icons |
| `apps/maps/maps.mk` | 68 | The build rule |
| `apps/maps/spec.md` | 312 | `!Maps`'s requirements |
| `tools/mkmaptiles.py` | | The test world's tiles, drawn at build time |
| `tools/mkosmtiles.py` | | The offline demo map, drawn from a pinned OpenStreetMap extract |
| `apps/viewhelp/viewhelp.cpp` | 299 | `!ViewHelp` |
| `apps/viewhelp/viewhelp.mk` | 16 | Its `!Boot` and `!Run` |
| `ROSLINLANG/` | | The language manuals in Markdown, `shelf.json` and the shelf's `index.html` |
| `ROSLINSPEC/tools/build-site.mjs`, `build-shelf.mjs` | | The generators of a book's site and of the shelf |

The following terms are used throughout.

- A **service** is a background program that the service manager runs as a user of its own in a [cell](../glossary.md). [Services and the firewall](../key/K21-services.md) specifies the manager, the description file `!Service` and what a running service is given.
- A **tile** is one 256 by 256 pixel square of a map at one zoom, named by `z/x/y` in the Web Mercator scheme.
- A **PMTiles file** is a single-file archive of map tiles, version 3.
- The **geocoder** is the web service that turns a place's name into coordinates.
- A **book** is one manual: a folder with a `book.json`, its Markdown chapters and a built web site in `site/`.
- The **shelf** is ROSLINLANG's list of books, `shelf.json`, and the page `index.html` that links to each book's site.

## 2. Context

```mermaid
flowchart LR
    mgr["roslin-services"] -->|"fds 3 and 4, cell"| chat["!Chat service"]
    br["A web browser"] -->|"TLS, 8087"| chat
    shell["!Maps shell (rosapp)"] -->|"engine link"| eng["Maps engine"]
    eng -->|"HTTPS, curl"| tiles["Tile server and geocoder"]
    eng --> cache["Disc cache"]
    vh["!ViewHelp"] -->|"control socket"| mgr
    mgr --> hv["!HelpView service"]
    vh -->|"Message_URL"| browser["!Browser"]
    browser -->|"HTTP, 8084"| hv
    hv --> docs["Home.Documents.ROSLINLANG and ROSLINSPEC"]
```

`!Chat` and `!HelpView` are Gleam services. The build makes each with `tools/build-gleam-service.sh` into `out/services/!Name`, and `tools/build-image.sh` copies every such directory into `System.Services`. [!HelpView](../key/K21-services.md#513-the-shipped-services) is specified in K21. `!Maps` and `!ViewHelp` are desktop applications in Apps.

## 3. Behaviour

### 3.1 !Chat's description and settings

`!Chat`'s `!Service` asks for these:

| Line | Meaning |
|---|---|
| `run erl-shipment erlang-shipment` | The service is a Gleam erlang-shipment |
| `start asked` | Off until the user starts it |
| `ready notify` | It says `READY` when it is ready |
| `listen tcp 8087 machine` | The room's port, for this machine only |
| `listen tcp 8088 machine` | The administration port, for this machine only |
| `memory 4G`, `files 16384` | Its limits |

The settings file `Chat`, beside the description, has one setting a line, with `|` starting a comment to the end of the line. `name NAME` adds a DNS name for the certificate (letters, digits, `-` and `.`, 1 to 253 characters; a name that is not one is ignored). `title TEXT` sets the room's title, cut to 60 characters. The default title is `Chat`.

### 3.2 !Chat's start

1. The service reads `SERVICE_DIR` and `SERVICE_STATE` from its environment, starts Erlang's `ssl` application, and opens its line to the manager on the descriptor `SERVICE_NOTIFY` names.
2. It reads its settings.
3. It makes or reads its certificate (section 3.3).
4. It takes the sockets the manager hands over, `LISTEN_FDS`, in the order of the `listen` lines: descriptor 3 for the room, 4 for administration. Run by hand without `LISTEN_FDS`, it listens on 127.0.0.1 at 8087 and 8088.
5. It logs the certificate's SHA-256 fingerprint and whether it made the certificate.
6. It starts the room's and the administration port's acceptors, and says `READY`.
7. Every 10 seconds it says `STATUS=` with the pages answered, the plain connections sent to https, and the fingerprint. [!Services](../key/K21-services.md#59-services) shows this line.

If the certificate or either socket cannot be had, the service logs why and ends, and the manager handles it as any service that ends.

### 3.3 !Chat's certificate

The certificate and its key are `cert.pem` and `key.pem` in the service's state folder. At the first start the service makes an ECDSA P-256 key and a certificate signed by it for the names in its settings and the machine's addresses, valid for 397 days, and writes a file `cert.made` that records the names. A certificate the service made is made again, with the same key, 30 days before it expires or when the names in the settings change. When `cert.pem` and `key.pem` exist without `cert.made`, they are the administrator's own, and the service only reads them and never replaces them. The key file has mode 0400.

### 3.4 !Chat's room port

Each connection to 8087 runs in an Erlang process of its own, not linked to the acceptor, so that a fault in one connection ends that connection only. The first byte says what the connection is. A TLS handshake (byte 22) is handed to `ssl`, with TLS 1.3 or 1.2 and ALPN `http/1.1`. Anything else is taken for plain HTTP and answered with one `301` to the same path at `https://`, and closed. A client has 10 seconds for its handshake and its request's head, which may be at most 8192 bytes and 64 headers.

After TLS one request is read and routed. Only `GET` and `HEAD` are answered: `/` and `/index.html`, `/app.js` and `/app.css`, each a fixed file of the web client, never a path looked up. Any other path is `404`, and any other method `405`. Answers carry a Content-Security-Policy that allows only the page's own origin, `X-Content-Type-Options: nosniff` and `Referrer-Policy: no-referrer`. There is no Strict-Transport-Security header, because a certificate the service made would then stop a browser from letting its reader accept it. No log line holds a connection's address. The first 20 failed handshakes are logged with their reason, and the rest are only counted.

The administration port, 8088, answers each connection with one JSON line saying that administration is not built yet, and closes it.

### 3.5 !Maps

`!Maps` is two processes and one protocol, as every ROSAPPS application is. Its `!RunImage` is the ROSAPPS shell, unchanged, configured by `AppConfig`: a viewport window with a toolbar (Zoom out, Zoom in, Home, Add marker, Offline), a search field and a readout, and the menus File, Map and Markers. Its engine, `Engine-<cpu>`, fetches, caches and decodes tiles, draws the view with its markers, scale bar and attribution into the shell's page, and answers searches. It is a static C program built with `zig cc` for both musl targets, on the curl, OpenSSL, libpng, libjpeg-turbo and zlib that the NetSurf rule builds.

The engine keeps these rules (the numbers are `apps/maps/spec.md`'s):

- It reads its online tile sources and its geocoder from `!Maps.Sources`, so that a server is changed without a new build (MP-R40). As shipped, the tiles are OpenStreetMap's Standard layer and the geocoder is Nominatim.
- Every request carries the User-Agent `ROSLIN-Maps/1.0 (RISC OS-style desktop map viewer)` and no header that names the user, the machine or the network (MP-R43).
- It asks only for the tiles the view shows, drops a request whose tile has left the view, and keeps at most 2 connections to a host (MP-R44 to R46).
- It caches each tile on disc with its expiry, `ETag` and `Last-Modified`, under `$XDG_CACHE_HOME/roslin-maps` or else `<ROSLIN_HOME or HOME>/.cache/roslin-maps`. A tile is kept at least 7 days and revalidated when it has expired. The engine never sends `no-cache`. The cache is kept under 256 MB unless the choices say otherwise (MP-R50 to R55).
- The attribution of every source in the view is drawn at the view's bottom right at all times, in exports too (MP-R30 to R32).
- A geocoder request is sent only when the user presses Return in the search field, one at a time, at least 1.1 s after the last request from any copy of `!Maps` on the machine, and each answer is kept for 30 days (MP-R70 to R73). Coordinates typed in the field need no network (MP-R37).
- With Offline ticked, it makes no network request of any kind, and draws only from map files and the cache (MP-R60).
- It reads PMTiles files and folders of `z/x/y` tiles that the user opens or drops, from the file alone, never into the cache (MP-R61 to R63).
- Network work runs on a thread of its own, so drawing and the protocol never wait for the network. A tile that cannot be decoded, or is not 256 by 256, is treated as missing (MP-R91, R92).

It exports the view as a sprite file (&FF9) or a PNG (&B60), and saves a view as a text file (&FFF, starting `# ROSLIN Maps view`) that restores the source, centre, zoom and markers.

When the build finds the pinned OpenStreetMap extract in the tree's map cache, it draws a small offline demo map from it with `tools/mkosmtiles.py` and puts it in `!Maps.Maps` as a PMTiles file. Without the extract, `!Maps` is made without the demo map. The extract is not in git.

### 3.6 !ViewHelp

`!ViewHelp` is a Declaritive task named `ViewHelp` with an icon on the icon bar and a menu of Info and Quit. Its Info window shows the address of the front page.

1. At its start it looks for another task named `ViewHelp`. If there is one, it sends that task a Message_URL and ends, so that the first copy opens the page again.
2. It asks the service manager, on its control socket, for the `HelpView` service's line. If the service is running it opens the page at once. Otherwise it sends `start HelpView` and waits.
3. While it waits it checks the service's state every quarter of a second. On `running` it opens the page. On `failed` or `refused`, or if the service has gone, it shows an error box with the last lines of the service's log. If the service is still listed as stopped after 15 seconds it asks once more. After 60 seconds it gives up with an error box.
4. To open the page it finds the task named `Browser`. If there is none it runs `<Browser$Dir>.!Run` and waits up to 10 seconds for the task. It then sends the Browser a recorded Message_URL (&4AF80) with `http://ADDRESS:8084/`. ADDRESS is the first IPv4 address of an interface that is up and is not the loopback, or 127.0.0.1, so that the address can be typed into another device on the local network.

A click on the icon opens the page again. Quit ends `!ViewHelp` and leaves the service running.

### 3.7 The manuals shelf

ROSLINLANG holds one book for each language ROSLIN provides, books on programming for ROSLIN and on the ROSAPPS applications, guides to ROSLIN on each kind of machine, and books on some of the games. `shelf.json` gives the shelf's title, its introduction and the books' order. Each book's `book.json` gives its title and its groups of chapters, as ROSLINSPEC's own does. `node build-site.mjs` in `ROSLINSPEC/tools` turns a book's Markdown into its site, and `node build-shelf.mjs` writes the shelf's `index.html`, which lists each book with the first paragraph of its `README.md`. The built sites are kept in the repository.

`tools/check-books.py` reads the group `languages` of `tools/install-groups.tab` and fails when one of its applications has no book on the shelf. A book that is not written yet is listed there as owed, which is a note and not a failure. `tools/build-image.sh` runs it first, so that an image is not made with a book forgotten. `tests/dylan-manual.py` runs every program of the Dylan book and compares what it writes with what the book says. `tests/pascal-manual.py` does so for the Pascal book, and also compares its list of names with those that the compiler knows.

`tools/build-image.sh` copies the shelf's `index.html` and `shelf.json` and every book's `site/` into `Home.Documents.ROSLINLANG`, and ROSLINSPEC's `site/` into `Home.Documents.ROSLINSPEC`. It stops with an error when a book's site or ROSLINSPEC's site has no `index.html`. `!HelpView` serves these two folders, and a double click on a page opens it in the browser. The ROSAPPS guides in `ROSLINLANG/rosapps/apps/` also become each ROSAPPS application's `!Help` (`tools/rosapp-help.py`).

## 4. Requirements

- **M26-R01** `!Chat` shall listen only on the sockets the service manager hands it, and both of its ports shall be for this machine only as shipped.
- **M26-R02** `!Chat` shall answer the room's port only over TLS, and shall answer a plain connection with one redirect to `https://` and nothing else.
- **M26-R03** `!Chat` shall serve only the web client's fixed files, shall answer only `GET` and `HEAD`, and shall never look up a path from a request.
- **M26-R04** `!Chat` shall never replace a certificate and key that it did not make.
- **M26-R05** `!Chat` shall close a connection that has not sent its handshake and request head within 10 seconds.
- **M26-R06** `!Chat` shall write no connection's address to its log.
- **M26-R07** A fault in one of `!Chat`'s connections shall end that connection only.
- **M26-R08** `!Maps`'s engine shall keep the rules of `apps/maps/spec.md` section 4, in particular MP-R30, R43 to R46, R54, R60 and R70 to R72.
- **M26-R09** `!Maps`'s engine shall do its network work on a thread of its own.
- **M26-R10** `!ViewHelp` shall start the HelpView service through the service manager's control socket, never by running it itself.
- **M26-R11** `!ViewHelp` shall leave the HelpView service running when it quits.
- **M26-R12** Only one copy of `!ViewHelp` shall run. A second shall ask the first to open the page, and end.
- **M26-R13** The image shall not be built when a book's site or ROSLINSPEC's site is missing.

## 5. Interfaces

### 5.1 Provided

| Interface | Provider | Form |
|---|---|---|
| The room's web page | `!Chat` | HTTPS on TCP 8087 |
| The administration port | `!Chat` | TCP 8088, a JSON line |
| `READY`, `STATUS=` | `!Chat` | Lines on the manager's notify descriptor ([K21 section 8.10](../key/K21-services.md#810-ready-status-and-login)) |
| The engine's lines | `!Maps`'s engine | The ROSAPPS shell protocol ([K14 section 5.3](../key/K14-rosapps.md#53-the-shells-protocol)); `apps/maps/spec.md` section 6 lists the lines it takes and sends |
| Exports | `!Maps` | Sprite (&FF9), PNG (&B60), view file (&FFF) |
| Message_URL `x-roslin:open` | `!ViewHelp` | A second copy's request to the first |
| `Home.Documents.ROSLINLANG`, `Home.Documents.ROSLINSPEC` | the image | The built manuals |

### 5.2 Used

| From | What |
|---|---|
| [Services and the firewall](../key/K21-services.md) | The manager, the description, the handed-over sockets, `SERVICE_DIR`, `SERVICE_STATE`, `SERVICE_NOTIFY`, the control socket and its `start` and state lines; `!HelpView` |
| [ROSAPPS](../key/K14-rosapps.md) | The shell, `AppConfig`, the engine link and the page |
| [netd and networking](../key/K17-netd.md) | The network the engine's curl reaches through the kernel |
| [Web and documents](M11-web-documents.md) | `!Browser`, which receives Message_URL; NetSurf's bundle of certificates, copied into `!Maps` |
| [Declaritive](../key/K13-declaritive.md) | `!ViewHelp`'s icon, menu and Info window |
| [libriscos](../key/K03-libriscos-wimp.md) | `taskmanager_enumerate_tasks()`, `wimp_send_message()`, `os_start_task()` |

## 6. Configuration

| Variable or file | Program | Meaning |
|---|---|---|
| `apps/chat/Chat`, as `Chat` beside `!Service` | `!Chat` | `name` and `title` lines |
| `!Maps.Sources` | `!Maps` | `tiles ID\|NAME\|URL\|HIGHEST ZOOM\|ATTRIBUTION` and `geocoder URL` lines |
| `ROSLIN_MAPS_SOURCES` | `!Maps` | A sources file in place of `!Maps.Sources` |
| `ROSLIN_MAPS_CA` | `!Maps` | A certificate bundle in place of `!Maps.ca-bundle` |
| `XDG_CACHE_HOME`, `ROSLIN_HOME` | `!Maps` | Where the disc cache is |
| `ROSLIN_SERVICES_SOCK` | `!ViewHelp` | The manager's control socket, in place of `/run/roslin/services/sock` |
| `Browser$Dir` | `!ViewHelp` | Where `!Browser` is, to start it |

## 7. Errors and limits

| Condition | Result |
|---|---|
| `!Chat` has no certificate or no socket | It logs why and ends |
| A client is silent | `!Chat` closes it after 10 s |
| A tile cannot be fetched | `!Maps` draws the missing-tile square, says why once, and does not ask for that tile again for 60 s |
| The network is unreachable at start | `!Maps` goes on from the cache and says so once in the readout |
| The geocoder finds nothing or cannot be reached | `!Maps` says so and leaves the view as it was |
| The service manager is not running | `!ViewHelp` says the service cannot be started |
| There is no `!HelpView` | `!ViewHelp` says it is not in `System.Services` or `Home.Services` |
| There is no browser | `!ViewHelp` says so and gives the page's address |

| Item | Limit |
|---|---|
| `!Chat` request head | 8192 bytes, 64 headers, 10 s |
| `!Chat` certificate | 397 days, renewed 30 days before |
| `!Maps` connections to a host | 2 |
| `!Maps` disc cache | 256 MB by default |
| `!Maps` tiles in memory | 256 |
| `!Maps` geocoder | 1 request at a time, 1.1 s apart, 8 results, answers kept 30 days |
| `!ViewHelp` wait for the service | 60 s |
| `!ViewHelp` wait for `!Browser` | 10 s |

## 8. Verification

| Suite | Tags | What it checks |
|---|---|---|
| `svc-chat` | | `!Chat` under a manager of the test's own: both ports for this machine only; `READY`; a certificate of its own for its names and addresses, its key 0400, its fingerprint in the list; the client's files over TLS 1.3 with the security policy and no HSTS; other paths and a `POST` refused; plain HTTP sent to `https://` and nothing else; a silent client closed in 10 s; its BEAM killed and back with the same certificate; the administrator's certificate never made again; no address in its log |
| `rosapps-maps` | | `!Maps` on a test world from a tile server of the test's own on loopback: the server's log (User-Agent, no `no-cache`, only the view's tiles, at most two at once); attribution and scale bar by pixels; drag, wheel, `+` and `-`; coordinates and a searched place, the geocoder asked once; a restart from the disc cache; Offline with the server gone; a PMTiles file; exports against the screen; no engine left after Quit |
| `viewhelp-desktop` | | `!ViewHelp` in the filer: with no service an error box; with it, the service started, `READY`, and the browser task sent the front page at the machine's address; Select on its icon and a second copy send it again; Quit leaves the service running; then the real `!Browser` showing the front page, where the box has WebKit's root |
| `svc-helpview` | | `!HelpView` serving the manuals and the specification, and its search ([K21 section 14](../key/K21-services.md#14-verification)) |

`tools/mkmaptiles.py` draws the test world at build time, so the suite never touches the internet. `make maps-selftest` runs the engine's own checks on the Mac.

## 9. Known limitations

- `!Chat` is its shell only. The room itself (the WebSocket, posting, accounts, signing in, limits and administration) is not built yet. The web client's files are a placeholder until then.
- `!Chat` cannot yet be opened to the local network or the internet from the desktop. Both ports are for this machine.
- `!Chat` does not fetch certificates by ACME. A certificate the service made is one a browser will warn of.
- `!Maps` does not read MBTiles files, draws no vector tiles, and does not print.
- `!Maps` has no way to save an area for offline use from an online source, because OpenStreetMap's tile policy does not allow it.
- `!ViewHelp` takes the first IPv4 address it finds. On a machine with several interfaces up, that may not be the one another device can reach.
- The manuals in an image are the sites kept in the repository. A chapter changed in Markdown reaches a machine only after its site is built again.

## 10. Related documents

- [The high-level design](../01-high-level-design.md)
- [The security chapter](../02-security.md)
- [ROSAPPS: the application shell and engines](../key/K14-rosapps.md)
- [netd and networking](../key/K17-netd.md)
- [Services, the firewall and the BEAM runtimes](../key/K21-services.md)
- [Help, StrongHelp and the manuals](M04-help.md)
- [Web and documents](M11-web-documents.md)
- `apps/maps/spec.md`, `!Maps`'s requirements
