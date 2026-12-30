# !Maps, a map viewer on ROSAPPS: specification

!Maps shows a map of the world in a desktop window: a picture you drag to
move, zoom with the wheel, the keys or a menu, search by a place's name or
by its coordinates, mark, and save as a sprite or a PNG. Its maps come from a
tile server on the network or from a map file the user has, and it works
with no network at all from that file and from what it has already shown.

It is built the way ROSLIN builds an application with an engine, **two
processes and one protocol**:

```
!Maps.!RunImage     the ROSAPPS shell (apps/rosapp), unchanged: the window,
                    its toolbar and search field, the menus, the save boxes,
                    the icon bar, every desktop protocol, read from AppConfig
!Maps.Engine        the map engine (apps/maps/engine): fetches, caches and
                    decodes tiles, draws the view, its markers, scale bar and
                    attribution into the shell's page, and answers searches
```

It sits under [K14, ROSAPPS](../../../ROSLINSPEC/key/K14-rosapps.md), whose
engine link and shell protocol (K14 5.2, 5.3) it uses unchanged. Each
requirement below is in EARS form ("When ..., the engine shall ...") and has
a number, MP-Rnn, which the suite's checks name. Section 8 lists the
requirements the code does not keep yet.

## 1. Scope

| part | source |
|---|---|
| the application's configuration: window, toolbar, menus, exports | `apps/maps/AppConfig` |
| the engine: protocol, view, tiles, cache, fetching, map files, drawing, search, exports | `apps/maps/engine/*.c` |
| the toolbar's icons (ROSAPPS' shared set and the map's own buttons) | `apps/maps/mkicons.py` |
| the tile sources and the geocoder, as data the user may change | `apps/maps/Sources` |
| the application directory, its `!Boot` and `!Run` | `apps/maps/Boot,feb`, `apps/maps/Run,feb` |
| the application's icon | `tools/mkappicons.py` (`maps`) |
| the build rule | `apps/maps/maps.mk` |
| the test tile set (made, never fetched) | `tools/mkmaptiles.py` |
| the offline demo map, Aldershot (drawn from a pinned OSM extract) | `tools/mkosmtiles.py`, `apps/maps/pins.txt` |
| the suite | `tests/rosappstest_maps.inc` (`rosapps-maps` in `tests/suites.tab`) |

Out of scope: vector tiles and their styling (section 2.2), routing, and
any editing of map data.

## 2. The engine chosen

### 2.1 What was weighed

| | a Rust tile renderer | MapLibre Native | our own raster client |
|---|---|---|---|
| what it is | a crate such as `walkers` or `galileo`: raster or vector tiles drawn by a GPU toolkit (egui, wgpu) | the C++ core of MapLibre GL: vector tiles styled and drawn by OpenGL | a C program on libcurl, libpng, libjpeg and zlib that places raster tiles in the page |
| licence | MIT or Apache-2.0 | BSD-2-Clause, with many bundled dependencies (ICU, Boost parts, protozero, earcut, ...) | ours (MIT); curl (curl licence), libpng (libpng licence), IJG libjpeg, zlib, all permissive |
| size | small crate, but a GPU toolkit and an async HTTP stack (tokio, reqwest, rustls) of 200+ crates, each to be fetched and pinned | about 400,000 lines; a static engine of 30 to 50 MB | about 2,500 lines; a static engine of about 4 MB with its libraries |
| static on aarch64 and x86_64 musl | the crates build, but wgpu needs a GPU surface the engine link does not give an engine (it draws into shared memory) | needs an OpenGL context and glibc-built ICU; ROSLIN has no musl build of it | yes: the libraries are already built static for both processors by the NetSurf rule (`out/<t>/ns/sysroot/lib`), with `zig cc -target <t>-linux-musl` |
| new downloads | the crates and their pins | the source and its submodules | none |
| fits K14 | no: it wants its own window | no: it wants its own window or a GL surface | yes: it draws pixels into the page as every ROSAPPS engine does |

**Choice: our own raster client.** It is the only one that draws into the
engine link's page as K14 asks (K14-R02, R03), builds static for both boxes
with what ROSLIN already has, and brings in nothing new to fetch or pin. Its
network path is ROSLIN's own: the curl and OpenSSL that NetSurf and
`roslin-fetch` use, with NetSurf's bundle of certificates, so the machine's
firewall and resolver see it as they see every other program.

### 2.2 Not chosen, and why it may come back

Vector tiles (MapLibre's and `vector.openstreetmap.org`'s) draw crisper
labels at every zoom, but they need a style engine and a text shaper. When
ROSLIN has a vector renderer that draws into memory, a vector source can be
another source kind (section 4.4) behind the same protocol.

## 3. The data and its terms

### 3.1 OpenStreetMap's tile servers

The default online source is OpenStreetMap's Standard tile layer. Its usage
policy (operations.osmfoundation.org/policies/tiles, read 28 Nov 2026) is
kept exactly:

| | the policy | what !Maps does |
|---|---|---|
| URL | `https://tile.openstreetmap.org/{z}/{x}/{y}.png`, not `http:`; not hard-coded | the URL is a line in `!Maps.Sources`, which the user may change (MP-R40) |
| User-Agent | a clear, unique one naming the application; no library default; never another program's | `ROSLIN-Maps/1.0 (RISC OS-style desktop map viewer)`; it names no user and no machine (MP-R43) |
| caching | honour `Cache-Control`, `Expires` and `ETag`; at least 7 days when they cannot be read; never `no-cache`; revalidate with `If-None-Match` / `If-Modified-Since` | MP-R50 to R55 |
| use | only the tiles needed for the view; no bulk download, no prefetch of areas or zoom stacks | only the tiles that the view shows are asked for; tiles that leave the view before they are fetched are dropped (MP-R44, R45) |
| offline | not permitted from `tile.openstreetmap.org`: no "save this area" | !Maps has no way to save an area; offline it shows the tiles already shown and the user's own map files (MP-R60 to R66) |
| connections | heavy use may be blocked | at most 2 connections to a host at once (MP-R46), HTTP/2 where the server offers it |
| attribution | "© OpenStreetMap contributors", clearly on the map, typically bottom right; never hidden | always drawn at the view's bottom right, in exports too (MP-R30 to R33) |

### 3.2 Nominatim, the geocoder

Searching for a place by name uses Nominatim
(`nominatim.openstreetmap.org`). Its policy
(operations.osmfoundation.org/policies/nominatim, read 28 Nov 2026):

| | the policy | what !Maps does |
|---|---|---|
| rate | an absolute maximum of 1 request a second, summed over the application's users | one request at a time, and at least 1.1 s from the last one by any copy of !Maps on the machine (MP-R72) |
| autocomplete | strictly forbidden | a search is sent only when the user presses Return in the search field (MP-R70) |
| identification | a User-Agent identifying the application | the same User-Agent as for tiles (MP-R43) |
| caching | results cached on the client | each answer is kept for 30 days and a repeated search is answered from it (MP-R73) |
| switching | the service can be changed without a new release | the geocoder's URL is a line in `!Maps.Sources` (MP-R40) |
| attribution | data © OpenStreetMap contributors, ODbL | the results' menu says "Search: Nominatim, © OpenStreetMap contributors" (MP-R75) |

### 3.3 Map files the user supplies

| kind | format | read |
|---|---|---|
| PMTiles | version 3, one file: a 127-byte header, directories compressed with gzip or not, raster tiles in PNG or JPEG | yes (MP-R61) |
| a tile folder | `z/x/y.png` or `.jpg` under one folder, as tile tools write them | yes (MP-R62) |
| MBTiles | an SQLite database of tiles | not yet (section 8): ROSLIN has no SQLite for the boxes; convert with `pmtiles convert` |

A map file's own attribution is drawn when its metadata gives one (PMTiles'
JSON `attribution`), otherwise the file's leaf name.

### 3.4 The offline demo map: Aldershot

!Maps comes with one map of its own, so that it shows a real place with no
network: Aldershot, Hampshire, about 5 by 5 km round the town centre
(51.230 to 51.275 N, 0.795 to 0.725 W), zoom 12 to 16, as
`!Maps.Maps.Aldershot.pmtiles`. Its tiles are not OpenStreetMap's (the tile
policy forbids taking those for offline use, 3.1): `tools/mkosmtiles.py`
draws them in ROSLIN's own look from OpenStreetMap data, one Overpass API
map call for that box fetched once, kept in
`BOX/caches/maps` and pinned by sha256 in `apps/maps/pins.txt` (never in
git). The data is © OpenStreetMap contributors under the Open Database
License 1.0; the tiles are a Produced Work of it. The file's metadata
carries the attribution `© OpenStreetMap contributors (ODbL)`, which is
drawn on the map, and its licence with `https://www.openstreetmap.org/copyright`.

## 4. Requirements

### 4.1 The window and the view

| Id | Requirement |
|---|---|
| MP-R01 | When !Maps starts without a file, the engine shall open a view of the home place (default 51.5000 N, 0.1200 W at zoom 3) from the online source. |
| MP-R02 | The view shall be a Web Mercator map of 256-pixel tiles, zoom 0 to 18, whose whole world at the zoom is the window's work area, so that the scroll bars move over the world. |
| MP-R03 | When the user drags with SELECT on the map, the map shall follow the pointer, and the window shall scroll with it. |
| MP-R04 | When the wheel turns over the map, the engine shall zoom one level a notch, in towards the pointer for up and out for down, keeping the place under the pointer still. |
| MP-R05 | When the user double-clicks SELECT, the engine shall zoom in one level about that point; ADJUST double-click zooms out. |
| MP-R06 | When the window has the caret, the arrow keys shall move the map a quarter of the view, `+` or `=` zoom in, `-` zoom out, and Home go to the home place. |
| MP-R07 | The Map menu and the toolbar shall offer Zoom in, Zoom out and Home, which do as the keys do. |
| MP-R08 | While the pointer is over the map, the toolbar's readout shall give the latitude and longitude under it to 5 places, and the zoom. |
| MP-R09 | The window's title shall name the source, and the place last searched for when there is one. |
| MP-R10 | A tile not yet to hand shall be drawn as a light grey square with a darker grid, never black, and a tile of up to four zooms out shall be drawn enlarged in its place when the engine has one. |

### 4.2 Markers, the scale bar and the attribution

| Id | Requirement |
|---|---|
| MP-R20 | When the user clicks ADJUST on the map, or chooses Markers > Add marker at the centre, the engine shall put a marker there, numbered from 1. |
| MP-R21 | A marker shall be drawn as a red pin whose point is on its place, with its number, at every zoom. |
| MP-R22 | A search that finds a place shall put a marker on it, named by the search. |
| MP-R23 | Markers > Clear markers shall remove every marker. Markers > the marker's name shall centre the view on it. |
| MP-R24 | The scale bar shall be drawn at the view's bottom left: a bar of a round length (1, 2 or 5 times a power of ten) in metres or kilometres, at most 150 pixels long, true for the latitude of the view's centre. |
| MP-R30 | The attribution of every source whose tiles are in the view shall be drawn at the view's bottom right on a pale backing, at all times. |
| MP-R31 | No menu entry, choice, key or zoom shall hide the attribution or move it off the view. |
| MP-R32 | A view saved as a sprite or a PNG shall carry the attribution as drawn. |
| MP-R33 | The Map menu's About this map's data entry shall say where the data comes from and its licence, with `https://www.openstreetmap.org/copyright` for OpenStreetMap. |

### 4.3 Searching

| Id | Requirement |
|---|---|
| MP-R35 | When the user types into the toolbar's search field and presses Return, the engine shall take the text as coordinates if it reads as them, else as a place name. |
| MP-R36 | Coordinates shall be read as `LAT, LON` or `LAT LON` in decimal degrees, or with `N`, `S`, `E` and `W` after the numbers, optionally followed by `@Z` for a zoom; a latitude beyond 85.05 or a longitude beyond 180 is refused with a message. |
| MP-R37 | When coordinates are read, the engine shall centre the view on them, at zoom Z if given or else at least zoom 12, and put a marker there, without the network. |

### 4.4 Sources

| Id | Requirement |
|---|---|
| MP-R40 | The engine shall read its online tile sources and its geocoder from `!Maps.Sources`, one to a line, so that a URL is changed without a new build. |
| MP-R41 | A source line shall give a name, a URL with `{z}`, `{x}` and `{y}`, the highest zoom, and the attribution text. |
| MP-R42 | Map > Source shall list the sources, the map files opened, and tick the one shown. |
| MP-R43 | Every request the engine makes shall carry the User-Agent `ROSLIN-Maps/1.0 (RISC OS-style desktop map viewer)`, and no header that names the user, the machine or the network. |
| MP-R44 | The engine shall ask the network only for tiles that the view shows, at the view's zoom, and shall ask for none ahead of the view. |
| MP-R45 | When a tile leaves the view, or the zoom changes, before its request is sent, the engine shall drop the request. |
| MP-R46 | The engine shall have at most 2 connections open to a host at once. |
| MP-R47 | When a tile cannot be fetched, the engine shall draw the missing-tile square and say why in the readout once, and shall not ask for that tile again for 60 s. |

### 4.5 The disc cache

| Id | Requirement |
|---|---|
| MP-R50 | The engine shall keep each fetched tile on disc in `<cache>/<source>/<z>/<x>/<y>.<ext>` with a sidecar giving its expiry, `ETag` and `Last-Modified`, where `<cache>` is `$XDG_CACHE_HOME/roslin-maps` or else `<ROSLIN_HOME or HOME>/.cache/roslin-maps`. |
| MP-R51 | A tile's expiry shall be its `Cache-Control: max-age`, else its `Expires`, else 7 days from its fetch, and never less than 7 days when the server gives no usable time. |
| MP-R52 | While a cached tile has not expired, the engine shall draw it and not ask the network for it. |
| MP-R53 | When an expired tile is shown online, the engine shall draw the cached copy at once and revalidate it with `If-None-Match` or `If-Modified-Since`; a `304` renews its expiry. |
| MP-R54 | The engine shall never send `Cache-Control: no-cache` or `Pragma: no-cache`. |
| MP-R55 | The cache shall be kept under its limit, 256 MB unless Choices say otherwise (`cache_mb`), by removing the tiles least recently shown, when the engine starts and whenever it passes the limit. |
| MP-R56 | Map > Empty cache shall remove every tile from the cache after asking. |

### 4.6 Offline

| Id | Requirement |
|---|---|
| MP-R60 | When Map > Offline is ticked, the engine shall make no network request of any kind, and shall draw tiles only from map files and the cache, whatever their expiry. |
| MP-R61 | When a PMTiles file is dropped on the window or the icon bar icon, or opened from Map > Open map file, the engine shall show it as the source, from its own centre and zoom when its header gives them. |
| MP-R62 | When a folder holding `z/x/y` tiles is dropped on the window, the engine shall show it as a source. |
| MP-R63 | A map file's tiles shall be read from the file alone, never from the network and never into the cache. |
| MP-R64 | Offline, a search for a place name shall be answered from the geocoder's cache, or else say that place names need the network, and coordinates shall work as online. |
| MP-R65 | When the engine starts with the network unreachable, it shall go on with the cache and say so once in the readout, without an error box. |
| MP-R66 | Offline mode and the last map file shall be kept in Choices and restored when !Maps starts. |
| MP-R67 | The map files in `!Maps.Maps` shall be offered in Map > Source when !Maps starts. |
| MP-R68 | When a map file is chosen from Map > Source, the engine shall show it at its own centre and zoom when its header gives them. |

### 4.7 Searching by name

| Id | Requirement |
|---|---|
| MP-R70 | The engine shall send a geocoder request only when the user has pressed Return in the search field, never while they type. |
| MP-R71 | A place name search shall ask the geocoder for at most 8 results; one result shall be shown at once, several offered in a menu at the search field whose choice is shown. |
| MP-R72 | The engine shall send at most one geocoder request at a time, and none within 1.1 s of the last request by any copy of !Maps on the machine (a time kept in `<cache>/geocoder.last`). |
| MP-R73 | The engine shall keep each search's answer for 30 days in `<cache>/geocoder/`, and answer the same search from it. |
| MP-R74 | When the geocoder finds nothing, or cannot be reached, the engine shall say so in a message and leave the view as it was. |
| MP-R75 | The results' menu shall carry the geocoder's attribution as its last entry. |

### 4.8 Saving

| Id | Requirement |
|---|---|
| MP-R80 | File > Export > Sprite shall save the view as drawn, attribution included, as a RISC OS sprite file (&FF9) of one 32 bpp sprite named `map`. |
| MP-R81 | File > Export > PNG shall save the view as drawn as a PNG file (&B60). |
| MP-R82 | File > Save shall save the view as a text file (&FFF) giving the source, the centre, the zoom and the markers; opening it restores them. |
| MP-R83 | The view is never "modified": closing a window does not ask. |

### 4.9 The engine as a process

| Id | Requirement |
|---|---|
| MP-R90 | The engine shall be a static program for aarch64 and x86_64 Linux, started by the shell through the engine link (K14-R01). |
| MP-R91 | Network work shall be done on a thread of its own, so that drawing and the protocol never wait on the network. |
| MP-R92 | A tile that cannot be decoded, or decodes to other than 256 by 256 pixels, shall be treated as missing and never crash the engine. |
| MP-R93 | The engine shall keep at most 256 decoded tiles (64 MB) in memory, dropping those least recently drawn. |
| MP-R94 | The engine shall draw only the view, and tell the shell `damage` for it once the tiles in it have changed. |

## 5. The window's parts (AppConfig)

- A viewport window (`viewport 1`) with the shell's toolbar: Zoom out,
  Zoom in, Home, Add marker, Offline (the map's own icons, `mp_*`), and the
  search field (`formula_bar 1`, `address_bar 1`); the readout (`readout
  560`) gives the pointer's place.
- No palette, properties pane, inspector or rulers; no printing (`prints 0`).
- Menus: File (the shell's: Save, Export > Sprite, PNG), Map (Zoom in, Zoom
  out, Home, Set home here, Offline, Open map file..., Source >, Empty cache,
  About this map's data), Markers (Add marker at the centre, Clear markers,
  then one entry for each marker).
- Exports: Sprite (&FF9, `ff9`) and PNG (&B60, `png`).
- Files it opens: its own view files (&FFF text starting `# ROSLIN Maps view`)
  and any file dropped on it that is a PMTiles file (`imports_any 1`; the
  engine reads the first bytes).

The look is the ROSAPPS shell's and ROSLIN's: no other map program's
interface is copied.

## 6. The engine's protocol

The shell's lines (K14 5.3) that the engine takes: `new`, `open PATH`,
`drop PATH`, `save PATH`, `export EXT PATH`, `page ...`, `shown`, `view X Y`,
`press`, `drag`, `release`, `dclick`, `pointer`, `key`, `wheel`, `set TEXT`
(the search field's Return), `action NAME` (the toolbar), `menu M I`,
`popupchose ID N`, `answer ID TEXT`, `quit`.

The lines it sends: `hello`, `title`, `doc`, `extent W H`, `scrollto X Y`,
`damage`, `wheel`, `readout`, `setmenu`, `popup`, `question`, `ask`, `note`,
`error`, `saved`.

Its environment: `ROSLIN_MAPS_SOURCES` names a sources file in place of
`!Maps.Sources` (the suite's local server), `ROSLIN_MAPS_CA` a certificate
bundle in place of `!Maps.ca-bundle`.

## 7. Verification

The suite `rosapps-maps` runs in an Arm and an Intel box and never touches
the internet. `tools/mkmaptiles.py` draws a test world at build time: an
imaginary island, Kestrel Island, with its coast, a lake, a road and a
grid of labelled tiles, zoom 0 to 8 around it, as a tile folder and as a
PMTiles file. The suite serves the folder from a web server of its own on
loopback, named by a sources file of its own, and drives !Maps as a user
does, by the pointer, the keys and the menus, checking what the screen shows
by its pixels and what the server was asked:

1. !Maps starts from its !Run; its window opens; the island's sea and land
   are drawn from the local server (MP-R01, R02).
2. The server saw the User-Agent of MP-R43, no `no-cache`, only tiles of the
   view (MP-R43, R44, R54), and never more than 2 connections at once (R46).
3. The attribution is at the bottom right; the scale bar at the bottom left
   (MP-R24, R30).
4. A drag moves the map; the wheel zooms; `+` and `-` zoom; the readout gives
   the zoom (MP-R03, R04, R06, R08).
5. Coordinates typed and Return put a marker and centre the view (MP-R36, R37).
6. A place name searched goes to the test's geocoder once, a second search is
   answered from the cache (MP-R70, R73).
7. Opening the same view again asks the server for nothing: the disc cache
   (MP-R50, R52).
8. Offline is ticked, the server stopped: the map is still drawn (MP-R60).
9. The PMTiles file is opened by Map > Open map file: its map is drawn, its
   own attribution shown, the server asked nothing (MP-R61, R63).
   Then the Aldershot demo map from Map > Source: drawn at its own centre,
   with OpenStreetMap's credit and the ODbL (MP-R30, R67, R68).
10. Export > PNG and Export > Sprite write files whose pixels match the
    screen's, attribution included (MP-R32, R80, R81).
11. Quit leaves no engine running (K14-R12).

## 8. Not kept yet

- MBTiles (section 3.3): no SQLite in the boxes' build.
- Vector tiles (section 2.2).
- Printing.
- Retina tiles (`@2x`) for screens of square pixels at 180 dpi.
