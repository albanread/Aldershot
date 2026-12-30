# Command table

This appendix lists, in alphabetical order, every command, subcommand, procedure, variable and SWI that has its own entry in this manual, with the chapter that contains the entry. Commands that are described only in a table, such as those of the `msgcat`, `tcltest` and `http` packages, are found in the entry for their package. Names in a namespace, such as `riscos::swi`, are sorted by their full name, and a leading `::` or `*` is ignored for sorting.

## A

| Name | Described in |
|---|---|
| `abs` | [Numbers and mathematics](../library/05-numbers.md#abs) |
| `acos` | [Numbers and mathematics](../library/05-numbers.md#acos) |
| `acosh` | [Numbers and mathematics](../library/05-numbers.md#acosh) |
| `after` | [The event loop](../language/12-events.md#after) |
| `append` | [Strings](../library/01-strings.md#append) |
| `apply` | [Procedures](../language/06-procedures.md#apply) |
| `argc` | [Global variables](../library/15-global-variables.md#argc) |
| `argv` | [Global variables](../library/15-global-variables.md#argv) |
| `argv0` | [Global variables](../library/15-global-variables.md#argv0) |
| `array` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array) |
| `array anymore` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-anymore) |
| `array default` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-default) |
| `array donesearch` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-donesearch) |
| `array exists` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-exists) |
| `array for` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-for) |
| `array get` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-get) |
| `array names` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-names) |
| `array nextelement` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-nextelement) |
| `array set` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-set) |
| `array size` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-size) |
| `array startsearch` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-startsearch) |
| `array statistics` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-statistics) |
| `array unset` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#array-unset) |
| `asin` | [Numbers and mathematics](../library/05-numbers.md#asin) |
| `asinh` | [Numbers and mathematics](../library/05-numbers.md#asinh) |
| `atan` | [Numbers and mathematics](../library/05-numbers.md#atan) |
| `atan2` | [Numbers and mathematics](../library/05-numbers.md#atan2) |
| `atanh` | [Numbers and mathematics](../library/05-numbers.md#atanh) |
| `auto_execok` | [Processes and the environment](../library/10-processes.md#auto_execok) |
| `auto_import` | [Script library](../library/13-script-library.md#auto_import) |
| `auto_index` | [Global variables](../library/15-global-variables.md#auto_index) |
| `auto_load` | [Script library](../library/13-script-library.md#auto_load) |
| `auto_load_index` | [Script library](../library/13-script-library.md#auto_load_index) |
| `auto_mkindex` | [Script library](../library/13-script-library.md#auto_mkindex) |
| `auto_mkindex_old` | [Script library](../library/13-script-library.md#auto_mkindex_old) |
| `auto_noexec` | [Global variables](../library/15-global-variables.md#auto_noexec) |
| `auto_noload` | [Global variables](../library/15-global-variables.md#auto_noload) |
| `auto_path` | [Global variables](../library/15-global-variables.md#auto_path) |
| `auto_qualify` | [Script library](../library/13-script-library.md#auto_qualify) |
| `auto_reset` | [Script library](../library/13-script-library.md#auto_reset) |

## B

| Name | Described in |
|---|---|
| `bgerror` | [Errors](../language/09-errors.md#bgerror) |
| `binary` | [Binary data and encodings](../library/08-binary-and-encodings.md#binary) |
| `binary decode` | [Binary data and encodings](../library/08-binary-and-encodings.md#binary-decode) |
| `binary encode` | [Binary data and encodings](../library/08-binary-and-encodings.md#binary-encode) |
| `binary format` | [Binary data and encodings](../library/08-binary-and-encodings.md#binary-format) |
| `binary scan` | [Binary data and encodings](../library/08-binary-and-encodings.md#binary-scan) |
| `bool` | [Numbers and mathematics](../library/05-numbers.md#bool) |
| `break` | [Control flow](../language/05-control-flow.md#break) |

## C

| Name | Described in |
|---|---|
| `callback` | [Objects](../language/10-objects.md#callback) |
| `catch` | [Errors](../language/09-errors.md#catch) |
| `cbrt` | [Numbers and mathematics](../library/05-numbers.md#cbrt) |
| `cd` | [Files and directories](../library/06-files.md#cd) |
| `ceil` | [Numbers and mathematics](../library/05-numbers.md#ceil) |
| `chan` | [Channels](../library/07-channels.md#chan) |
| `chan blocked` | [Channels](../library/07-channels.md#chan-blocked) |
| `chan close` | [Channels](../library/07-channels.md#chan-close) |
| `chan configure` | [Channels](../library/07-channels.md#chan-configure) |
| `chan copy` | [Channels](../library/07-channels.md#chan-copy) |
| `chan create` | [Channels](../library/07-channels.md#chan-create) |
| `chan eof` | [Channels](../library/07-channels.md#chan-eof) |
| `chan event` | [Channels](../library/07-channels.md#chan-event) |
| `chan flush` | [Channels](../library/07-channels.md#chan-flush) |
| `chan gets` | [Channels](../library/07-channels.md#chan-gets) |
| `chan isbinary` | [Channels](../library/07-channels.md#chan-isbinary) |
| `chan names` | [Channels](../library/07-channels.md#chan-names) |
| `chan pending` | [Channels](../library/07-channels.md#chan-pending) |
| `chan pipe` | [Channels](../library/07-channels.md#chan-pipe) |
| `chan pop` | [Channels](../library/07-channels.md#chan-pop) |
| `chan postevent` | [Channels](../library/07-channels.md#chan-postevent) |
| `chan push` | [Channels](../library/07-channels.md#chan-push) |
| `chan puts` | [Channels](../library/07-channels.md#chan-puts) |
| `chan read` | [Channels](../library/07-channels.md#chan-read) |
| `chan seek` | [Channels](../library/07-channels.md#chan-seek) |
| `chan tell` | [Channels](../library/07-channels.md#chan-tell) |
| `chan truncate` | [Channels](../library/07-channels.md#chan-truncate) |
| `check` | [Workflows](../riscos/08-workflows.md#check) |
| `classvariable` | [Objects](../language/10-objects.md#classvariable) |
| `clock` | [Time](../library/09-time.md#clock) |
| `clock add` | [Time](../library/09-time.md#clock-add) |
| `clock clicks` | [Time](../library/09-time.md#clock-clicks) |
| `clock format` | [Time](../library/09-time.md#clock-format) |
| `clock microseconds` | [Time](../library/09-time.md#clock-microseconds) |
| `clock milliseconds` | [Time](../library/09-time.md#clock-milliseconds) |
| `clock monotonic` | [Time](../library/09-time.md#clock-monotonic) |
| `clock scan` | [Time](../library/09-time.md#clock-scan) |
| `clock seconds` | [Time](../library/09-time.md#clock-seconds) |
| `close` | [Channels](../library/07-channels.md#close) |
| `concat` | [Lists](../library/03-lists.md#concat) |
| `const` | [Variables](../language/03-variables.md#const) |
| `continue` | [Control flow](../language/05-control-flow.md#continue) |
| `cookiejar` | [Bundled packages](../library/14-bundled-packages.md#cookiejar-1) |
| `copysign` | [Numbers and mathematics](../library/05-numbers.md#copysign) |
| `coroinject` | [Coroutines](../language/11-coroutines.md#coroinject) |
| `coroprobe` | [Coroutines](../language/11-coroutines.md#coroprobe) |
| `coroutine` | [Coroutines](../language/11-coroutines.md#coroutine) |
| `cos` | [Numbers and mathematics](../library/05-numbers.md#cos) |
| `cosh` | [Numbers and mathematics](../library/05-numbers.md#cosh) |

## D

| Name | Described in |
|---|---|
| `declaritive::bind` | [Windows](../riscos/05-windows.md#declaritivebind) |
| `declaritive::box` | [Windows](../riscos/05-windows.md#declaritivebox) |
| `declaritive::close` | [Windows](../riscos/05-windows.md#declaritiveclose) |
| `declaritive::delete` | [Windows](../riscos/05-windows.md#declaritivedelete) |
| `declaritive::draw` | [Windows](../riscos/05-windows.md#declaritivedraw) |
| `declaritive::event` | [Windows](../riscos/05-windows.md#declaritiveevent) |
| `declaritive::front` | [Windows](../riscos/05-windows.md#declaritivefront) |
| `declaritive::get` | [Windows](../riscos/05-windows.md#declaritiveget) |
| `declaritive::json` | [Windows](../riscos/05-windows.md#declaritivejson) |
| `declaritive::links` | [Windows](../riscos/05-windows.md#declaritivelinks) |
| `declaritive::load` | [Windows](../riscos/05-windows.md#declaritiveload) |
| `declaritive::model` | [Windows](../riscos/05-windows.md#declaritivemodel) |
| `declaritive::nodes` | [Windows](../riscos/05-windows.md#declaritivenodes) |
| `declaritive::number` | [Windows](../riscos/05-windows.md#declaritivenumber) |
| `declaritive::open` | [Windows](../riscos/05-windows.md#declaritiveopen) |
| `declaritive::patch` | [Windows](../riscos/05-windows.md#declaritivepatch) |
| `declaritive::press` | [Windows](../riscos/05-windows.md#declaritivepress) |
| `declaritive::quit` | [Windows](../riscos/05-windows.md#declaritivequit) |
| `declaritive::report` | [Windows](../riscos/05-windows.md#declaritivereport) |
| `declaritive::run` | [Windows](../riscos/05-windows.md#declaritiverun) |
| `declaritive::saved` | [Windows](../riscos/05-windows.md#declaritivesaved) |
| `declaritive::set` | [Windows](../riscos/05-windows.md#declaritiveset) |
| `declaritive::stay` | [Windows](../riscos/05-windows.md#declaritivestay) |
| `declaritive::swi` | [Windows](../riscos/05-windows.md#declaritiveswi) |
| `declaritive::task` | [Windows](../riscos/05-windows.md#declaritivetask) |
| `declaritive::text` | [Windows](../riscos/05-windows.md#declaritivetext) |
| `declaritive::tree` | [Windows](../riscos/05-windows.md#declaritivetree) |
| `declaritive::update` | [Windows](../riscos/05-windows.md#declaritiveupdate) |
| `declaritive::validate` | [Windows](../riscos/05-windows.md#declaritivevalidate) |
| `declaritive::wait` | [Windows](../riscos/05-windows.md#declaritivewait) |
| `declaritive::window` | [Windows](../riscos/05-windows.md#declaritivewindow) |
| `declaritive::windows` | [Windows](../riscos/05-windows.md#declaritivewindows) |
| `dict` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict) |
| `dict append` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-append) |
| `dict create` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-create) |
| `dict exists` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-exists) |
| `dict filter` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-filter) |
| `dict for` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-for) |
| `dict get` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-get) |
| `dict getdef` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-getdef) |
| `dict getwithdefault` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-getwithdefault) |
| `dict incr` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-incr) |
| `dict info` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-info) |
| `dict keys` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-keys) |
| `dict lappend` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-lappend) |
| `dict map` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-map) |
| `dict merge` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-merge) |
| `dict remove` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-remove) |
| `dict replace` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-replace) |
| `dict set` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-set) |
| `dict size` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-size) |
| `dict unset` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-unset) |
| `dict update` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-update) |
| `dict values` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-values) |
| `dict with` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#dict-with) |
| `dim` | [Numbers and mathematics](../library/05-numbers.md#dim) |
| `divmod` | [Numbers and mathematics](../library/05-numbers.md#divmod) |
| `double` | [Numbers and mathematics](../library/05-numbers.md#double) |

## E

| Name | Described in |
|---|---|
| `encoding` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding) |
| `encoding convertfrom` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-convertfrom) |
| `encoding convertto` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-convertto) |
| `encoding dirs` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-dirs) |
| `encoding names` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-names) |
| `encoding profiles` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-profiles) |
| `encoding system` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-system) |
| `encoding user` | [Binary data and encodings](../library/08-binary-and-encodings.md#encoding-user) |
| `entier` | [Numbers and mathematics](../library/05-numbers.md#entier) |
| `env` | [Processes and the environment](../library/10-processes.md#env), [Global variables](../library/15-global-variables.md#env) |
| `eof` | [Channels](../library/07-channels.md#eof) |
| `erf` | [Numbers and mathematics](../library/05-numbers.md#erf) |
| `erfc` | [Numbers and mathematics](../library/05-numbers.md#erfc) |
| `error` | [Errors](../language/09-errors.md#error) |
| `errorCode` | [Global variables](../library/15-global-variables.md#errorcode) |
| `errorInfo` | [Global variables](../library/15-global-variables.md#errorinfo) |
| `eval` | [Procedures](../language/06-procedures.md#eval) |
| `exec` | [The shell](../riscos/01-the-shell.md#exec) |
| `exit` | [Processes and the environment](../library/10-processes.md#exit) |
| `exp` | [Numbers and mathematics](../library/05-numbers.md#exp) |
| `exp2` | [Numbers and mathematics](../library/05-numbers.md#exp2) |
| `expm1` | [Numbers and mathematics](../library/05-numbers.md#expm1) |
| `expr` | [Expressions](../language/04-expressions.md#expr) |

## F

| Name | Described in |
|---|---|
| `fblocked` | [Channels](../library/07-channels.md#fblocked) |
| `fconfigure` | [Channels](../library/07-channels.md#fconfigure) |
| `fcopy` | [Channels](../library/07-channels.md#fcopy) |
| `file` | [Files and directories](../library/06-files.md#file) |
| `file atime` | [Files and directories](../library/06-files.md#file-atime) |
| `file attributes` | [Files and directories](../library/06-files.md#file-attributes) |
| `file channels` | [Files and directories](../library/06-files.md#file-channels) |
| `file copy` | [Files and directories](../library/06-files.md#file-copy) |
| `file delete` | [Files and directories](../library/06-files.md#file-delete) |
| `file dirname` | [Files and directories](../library/06-files.md#file-dirname) |
| `file executable` | [Files and directories](../library/06-files.md#file-executable) |
| `file exists` | [Files and directories](../library/06-files.md#file-exists) |
| `file extension` | [Files and directories](../library/06-files.md#file-extension) |
| `file home` | [Files and directories](../library/06-files.md#file-home) |
| `file isdirectory` | [Files and directories](../library/06-files.md#file-isdirectory) |
| `file isfile` | [Files and directories](../library/06-files.md#file-isfile) |
| `file join` | [Files and directories](../library/06-files.md#file-join) |
| `file link` | [Files and directories](../library/06-files.md#file-link) |
| `file lstat` | [Files and directories](../library/06-files.md#file-lstat) |
| `file mkdir` | [Files and directories](../library/06-files.md#file-mkdir) |
| `file mtime` | [Files and directories](../library/06-files.md#file-mtime) |
| `file nativename` | [Files and directories](../library/06-files.md#file-nativename) |
| `file normalize` | [Files and directories](../library/06-files.md#file-normalize) |
| `file owned` | [Files and directories](../library/06-files.md#file-owned) |
| `file pathtype` | [Files and directories](../library/06-files.md#file-pathtype) |
| `file readable` | [Files and directories](../library/06-files.md#file-readable) |
| `file readlink` | [Files and directories](../library/06-files.md#file-readlink) |
| `file rename` | [Files and directories](../library/06-files.md#file-rename) |
| `file rootname` | [Files and directories](../library/06-files.md#file-rootname) |
| `file separator` | [Files and directories](../library/06-files.md#file-separator) |
| `file size` | [Files and directories](../library/06-files.md#file-size) |
| `file split` | [Files and directories](../library/06-files.md#file-split) |
| `file stat` | [Files and directories](../library/06-files.md#file-stat) |
| `file system` | [Files and directories](../library/06-files.md#file-system) |
| `file tail` | [Files and directories](../library/06-files.md#file-tail) |
| `file tempdir` | [Files and directories](../library/06-files.md#file-tempdir) |
| `file tempfile` | [Files and directories](../library/06-files.md#file-tempfile) |
| `file tildeexpand` | [Files and directories](../library/06-files.md#file-tildeexpand) |
| `file type` | [Files and directories](../library/06-files.md#file-type) |
| `file volumes` | [Files and directories](../library/06-files.md#file-volumes) |
| `file writable` | [Files and directories](../library/06-files.md#file-writable) |
| `fileevent` | [Channels](../library/07-channels.md#fileevent) |
| `floor` | [Numbers and mathematics](../library/05-numbers.md#floor) |
| `flush` | [Channels](../library/07-channels.md#flush) |
| `fma` | [Numbers and mathematics](../library/05-numbers.md#fma) |
| `fmod` | [Numbers and mathematics](../library/05-numbers.md#fmod) |
| `for` | [Control flow](../language/05-control-flow.md#for) |
| `foreach` | [Control flow](../language/05-control-flow.md#foreach) |
| `foreachLine` | [Files and directories](../library/06-files.md#foreachline) |
| `format` | [Strings](../library/01-strings.md#format) |
| `fpclassify` | [Numbers and mathematics](../library/05-numbers.md#fpclassify) |
| `frexp` | [Numbers and mathematics](../library/05-numbers.md#frexp) |

## G

| Name | Described in |
|---|---|
| `gamepane::attach` | [The game pane](../riscos/09-gamepane.md#gamepaneattach) |
| `gamepane::begin` | [The game pane](../riscos/09-gamepane.md#gamepanebegin) |
| `gamepane::clear` | [The game pane](../riscos/09-gamepane.md#gamepaneclear) |
| `gamepane::colour` | [The game pane](../riscos/09-gamepane.md#gamepanecolour) |
| `gamepane::finish` | [The game pane](../riscos/09-gamepane.md#gamepanefinish) |
| `gamepane::getkey` | [The game pane](../riscos/09-gamepane.md#gamepanegetkey) |
| `gamepane::key` | [The game pane](../riscos/09-gamepane.md#gamepanekey) |
| `gamepane::line` | [The game pane](../riscos/09-gamepane.md#gamepaneline) |
| `gamepane::linecolour` | [The game pane](../riscos/09-gamepane.md#gamepanelinecolour) |
| `gamepane::plot` | [The game pane](../riscos/09-gamepane.md#gamepaneplot) |
| `gamepane::pointer` | [The game pane](../riscos/09-gamepane.md#gamepanepointer) |
| `gamepane::present` | [The game pane](../riscos/09-gamepane.md#gamepanepresent) |
| `gamepane::rect` | [The game pane](../riscos/09-gamepane.md#gamepanerect) |
| `gamepane::scene` | [The game pane](../riscos/09-gamepane.md#gamepanescene) |
| `gamepane::text` | [The game pane](../riscos/09-gamepane.md#gamepanetext) |
| `gamepane::wait` | [The game pane](../riscos/09-gamepane.md#gamepanewait) |
| `gamma` | [Numbers and mathematics](../library/05-numbers.md#gamma) |
| `gets` | [Channels](../library/07-channels.md#gets) |
| `glob` | [Files and directories](../library/06-files.md#glob) |
| `global` | [Variables](../language/03-variables.md#global) |

## H

| Name | Described in |
|---|---|
| `help` | [Workflows](../riscos/08-workflows.md#help) |
| `history` | [Introspection and commands](../library/11-introspection.md#history-1) |
| `http` | [Bundled packages](../library/14-bundled-packages.md#http-1) |
| `http::config` | [Bundled packages](../library/14-bundled-packages.md#httpconfig) |
| `http::formatQuery` | [Bundled packages](../library/14-bundled-packages.md#httpformatquery) |
| `http::geturl` | [Bundled packages](../library/14-bundled-packages.md#httpgeturl) |
| `hypot` | [Numbers and mathematics](../library/05-numbers.md#hypot) |

## I

| Name | Described in |
|---|---|
| `if` | [Control flow](../language/05-control-flow.md#if) |
| `incr` | [Variables](../language/03-variables.md#incr) |
| `info` | [Introspection and commands](../library/11-introspection.md#info) |
| `info args` | [Introspection and commands](../library/11-introspection.md#info-args) |
| `info body` | [Introspection and commands](../library/11-introspection.md#info-body) |
| `info class` | [Objects](../language/10-objects.md#info-class) |
| `info cmdcount` | [Introspection and commands](../library/11-introspection.md#info-cmdcount) |
| `info cmdtype` | [Introspection and commands](../library/11-introspection.md#info-cmdtype) |
| `info commands` | [Introspection and commands](../library/11-introspection.md#info-commands) |
| `info complete` | [Introspection and commands](../library/11-introspection.md#info-complete) |
| `info constant` | [Introspection and commands](../library/11-introspection.md#info-constant) |
| `info consts` | [Introspection and commands](../library/11-introspection.md#info-consts) |
| `info coroutine` | [Introspection and commands](../library/11-introspection.md#info-coroutine) |
| `info default` | [Introspection and commands](../library/11-introspection.md#info-default) |
| `info errorstack` | [Introspection and commands](../library/11-introspection.md#info-errorstack) |
| `info exists` | [Introspection and commands](../library/11-introspection.md#info-exists) |
| `info frame` | [Introspection and commands](../library/11-introspection.md#info-frame) |
| `info functions` | [Introspection and commands](../library/11-introspection.md#info-functions) |
| `info globals` | [Introspection and commands](../library/11-introspection.md#info-globals) |
| `info hostname` | [Introspection and commands](../library/11-introspection.md#info-hostname) |
| `info level` | [Introspection and commands](../library/11-introspection.md#info-level) |
| `info library` | [Introspection and commands](../library/11-introspection.md#info-library) |
| `info loaded` | [Introspection and commands](../library/11-introspection.md#info-loaded) |
| `info locals` | [Introspection and commands](../library/11-introspection.md#info-locals) |
| `info nameofexecutable` | [Introspection and commands](../library/11-introspection.md#info-nameofexecutable) |
| `info object` | [Objects](../language/10-objects.md#info-object) |
| `info patchlevel` | [Introspection and commands](../library/11-introspection.md#info-patchlevel) |
| `info procs` | [Introspection and commands](../library/11-introspection.md#info-procs) |
| `info script` | [Introspection and commands](../library/11-introspection.md#info-script) |
| `info sharedlibextension` | [Introspection and commands](../library/11-introspection.md#info-sharedlibextension) |
| `info tclversion` | [Introspection and commands](../library/11-introspection.md#info-tclversion) |
| `info vars` | [Introspection and commands](../library/11-introspection.md#info-vars) |
| `input` | [Workflows](../riscos/08-workflows.md#input) |
| `int` | [Numbers and mathematics](../library/05-numbers.md#int) |
| `interp` | [Interpreters and loading](../library/12-interpreters.md#interp) |
| `interp alias` | [Interpreters and loading](../library/12-interpreters.md#interp-alias) |
| `interp aliases` | [Interpreters and loading](../library/12-interpreters.md#interp-aliases) |
| `interp bgerror` | [Errors](../language/09-errors.md#interp-bgerror), [Interpreters and loading](../library/12-interpreters.md#interp-bgerror) |
| `interp cancel` | [Interpreters and loading](../library/12-interpreters.md#interp-cancel) |
| `interp children` | [Interpreters and loading](../library/12-interpreters.md#interp-children) |
| `interp create` | [Interpreters and loading](../library/12-interpreters.md#interp-create) |
| `interp debug` | [Interpreters and loading](../library/12-interpreters.md#interp-debug) |
| `interp delete` | [Interpreters and loading](../library/12-interpreters.md#interp-delete) |
| `interp eval` | [Interpreters and loading](../library/12-interpreters.md#interp-eval) |
| `interp exists` | [Interpreters and loading](../library/12-interpreters.md#interp-exists) |
| `interp expose` | [Interpreters and loading](../library/12-interpreters.md#interp-expose) |
| `interp hidden` | [Interpreters and loading](../library/12-interpreters.md#interp-hidden) |
| `interp hide` | [Interpreters and loading](../library/12-interpreters.md#interp-hide) |
| `interp invokehidden` | [Interpreters and loading](../library/12-interpreters.md#interp-invokehidden) |
| `interp issafe` | [Interpreters and loading](../library/12-interpreters.md#interp-issafe) |
| `interp limit` | [Interpreters and loading](../library/12-interpreters.md#interp-limit) |
| `interp marktrusted` | [Interpreters and loading](../library/12-interpreters.md#interp-marktrusted) |
| `interp recursionlimit` | [Interpreters and loading](../library/12-interpreters.md#interp-recursionlimit) |
| `interp set` | [Interpreters and loading](../library/12-interpreters.md#interp-set) |
| `interp share` | [Interpreters and loading](../library/12-interpreters.md#interp-share) |
| `interp target` | [Interpreters and loading](../library/12-interpreters.md#interp-target) |
| `interp transfer` | [Interpreters and loading](../library/12-interpreters.md#interp-transfer) |
| `isfinite` | [Numbers and mathematics](../library/05-numbers.md#isfinite) |
| `isinf` | [Numbers and mathematics](../library/05-numbers.md#isinf) |
| `isnan` | [Numbers and mathematics](../library/05-numbers.md#isnan) |
| `isnormal` | [Numbers and mathematics](../library/05-numbers.md#isnormal) |
| `isqrt` | [Numbers and mathematics](../library/05-numbers.md#isqrt) |
| `issubnormal` | [Numbers and mathematics](../library/05-numbers.md#issubnormal) |
| `isunordered` | [Numbers and mathematics](../library/05-numbers.md#isunordered) |

## J

| Name | Described in |
|---|---|
| `join` | [Lists](../library/03-lists.md#join) |

## L

| Name | Described in |
|---|---|
| `lappend` | [Lists](../library/03-lists.md#lappend) |
| `lassign` | [Lists](../library/03-lists.md#lassign) |
| `ldexp` | [Numbers and mathematics](../library/05-numbers.md#ldexp) |
| `ledit` | [Lists](../library/03-lists.md#ledit) |
| `lfilter` | [Control flow](../language/05-control-flow.md#lfilter) |
| `lgamma` | [Numbers and mathematics](../library/05-numbers.md#lgamma) |
| `lindex` | [Lists](../library/03-lists.md#lindex) |
| `link` | [Objects](../language/10-objects.md#link) |
| `linsert` | [Lists](../library/03-lists.md#linsert) |
| `list` | [Lists](../library/03-lists.md#list) |
| `llength` | [Lists](../library/03-lists.md#llength) |
| `lmap` | [Control flow](../language/05-control-flow.md#lmap) |
| `load` | [Interpreters and loading](../library/12-interpreters.md#load) |
| `log` | [Numbers and mathematics](../library/05-numbers.md#log) |
| `log10` | [Numbers and mathematics](../library/05-numbers.md#log10) |
| `log1p` | [Numbers and mathematics](../library/05-numbers.md#log1p) |
| `log2` | [Numbers and mathematics](../library/05-numbers.md#log2) |
| `logb` | [Numbers and mathematics](../library/05-numbers.md#logb) |
| `lpop` | [Lists](../library/03-lists.md#lpop) |
| `lrange` | [Lists](../library/03-lists.md#lrange) |
| `lremove` | [Lists](../library/03-lists.md#lremove) |
| `lrepeat` | [Lists](../library/03-lists.md#lrepeat) |
| `lreplace` | [Lists](../library/03-lists.md#lreplace) |
| `lreverse` | [Lists](../library/03-lists.md#lreverse) |
| `lsearch` | [Lists](../library/03-lists.md#lsearch) |
| `lseq` | [Lists](../library/03-lists.md#lseq) |
| `lset` | [Lists](../library/03-lists.md#lset) |
| `lsort` | [Lists](../library/03-lists.md#lsort) |

## M

| Name | Described in |
|---|---|
| `max` | [Numbers and mathematics](../library/05-numbers.md#max) |
| `min` | [Numbers and mathematics](../library/05-numbers.md#min) |
| `modf` | [Numbers and mathematics](../library/05-numbers.md#modf) |
| `msgcat` | [Bundled packages](../library/14-bundled-packages.md#msgcat-1) |
| `my` | [Objects](../language/10-objects.md#my) |
| `mymethod` | [Objects](../language/10-objects.md#mymethod) |

## N

| Name | Described in |
|---|---|
| `namespace` | [Namespaces](../language/07-namespaces.md#namespace) |
| `namespace children` | [Namespaces](../language/07-namespaces.md#namespace-children) |
| `namespace code` | [Namespaces](../language/07-namespaces.md#namespace-code) |
| `namespace current` | [Namespaces](../language/07-namespaces.md#namespace-current) |
| `namespace delete` | [Namespaces](../language/07-namespaces.md#namespace-delete) |
| `namespace ensemble` | [Namespaces](../language/07-namespaces.md#namespace-ensemble) |
| `namespace eval` | [Namespaces](../language/07-namespaces.md#namespace-eval) |
| `namespace exists` | [Namespaces](../language/07-namespaces.md#namespace-exists) |
| `namespace export` | [Namespaces](../language/07-namespaces.md#namespace-export) |
| `namespace forget` | [Namespaces](../language/07-namespaces.md#namespace-forget) |
| `namespace import` | [Namespaces](../language/07-namespaces.md#namespace-import) |
| `namespace inscope` | [Namespaces](../language/07-namespaces.md#namespace-inscope) |
| `namespace origin` | [Namespaces](../language/07-namespaces.md#namespace-origin) |
| `namespace parent` | [Namespaces](../language/07-namespaces.md#namespace-parent) |
| `namespace path` | [Namespaces](../language/07-namespaces.md#namespace-path) |
| `namespace qualifiers` | [Namespaces](../language/07-namespaces.md#namespace-qualifiers) |
| `namespace tail` | [Namespaces](../language/07-namespaces.md#namespace-tail) |
| `namespace unknown` | [Namespaces](../language/07-namespaces.md#namespace-unknown) |
| `namespace upvar` | [Namespaces](../language/07-namespaces.md#namespace-upvar) |
| `namespace which` | [Namespaces](../language/07-namespaces.md#namespace-which) |
| `next` | [Objects](../language/10-objects.md#next) |
| `nextafter` | [Numbers and mathematics](../library/05-numbers.md#nextafter) |
| `nextto` | [Objects](../language/10-objects.md#nextto) |

## O

| Name | Described in |
|---|---|
| `oo::abstract` | [Objects](../language/10-objects.md#ooabstract) |
| `oo::class` | [Objects](../language/10-objects.md#ooclass) |
| `oo::configurable` | [Objects](../language/10-objects.md#ooconfigurable) |
| `oo::copy` | [Objects](../language/10-objects.md#oocopy) |
| `oo::define` | [Objects](../language/10-objects.md#oodefine) |
| `oo::objdefine` | [Objects](../language/10-objects.md#ooobjdefine) |
| `oo::object` | [Objects](../language/10-objects.md#ooobject) |
| `oo::singleton` | [Objects](../language/10-objects.md#oosingleton) |
| `open` | [Channels](../library/07-channels.md#open) |
| `opt` | [Bundled packages](../library/14-bundled-packages.md#opt-1) |
| `output` | [Workflows](../riscos/08-workflows.md#output) |

## P

| Name | Described in |
|---|---|
| `package` | [Packages](../language/08-packages.md#package) |
| `package files` | [Packages](../language/08-packages.md#package-files) |
| `package forget` | [Packages](../language/08-packages.md#package-forget) |
| `package ifneeded` | [Packages](../language/08-packages.md#package-ifneeded) |
| `package names` | [Packages](../language/08-packages.md#package-names) |
| `package prefer` | [Packages](../language/08-packages.md#package-prefer) |
| `package present` | [Packages](../language/08-packages.md#package-present) |
| `package provide` | [Packages](../language/08-packages.md#package-provide) |
| `package require` | [Packages](../language/08-packages.md#package-require) |
| `package unknown` | [Packages](../language/08-packages.md#package-unknown) |
| `package vcompare` | [Packages](../language/08-packages.md#package-vcompare) |
| `package versions` | [Packages](../language/08-packages.md#package-versions) |
| `package vsatisfies` | [Packages](../language/08-packages.md#package-vsatisfies) |
| `parray` | [Dictionaries and arrays](../library/04-dicts-and-arrays.md#parray) |
| `pid` | [Processes and the environment](../library/10-processes.md#pid) |
| `pkg::create` | [Script library](../library/13-script-library.md#pkgcreate) |
| `pkg_mkIndex` | [Script library](../library/13-script-library.md#pkg_mkindex) |
| `platform` | [Bundled packages](../library/14-bundled-packages.md#platform-1) |
| `platform::shell` | [Bundled packages](../library/14-bundled-packages.md#platformshell-1) |
| `pow` | [Numbers and mathematics](../library/05-numbers.md#pow) |
| `proc` | [Procedures](../language/06-procedures.md#proc) |
| `property` | [Objects](../language/10-objects.md#property) |
| `puts` | [Channels](../library/07-channels.md#puts) |
| `pwd` | [Files and directories](../library/06-files.md#pwd) |

## R

| Name | Described in |
|---|---|
| `rand` | [Numbers and mathematics](../library/05-numbers.md#rand) |
| `read` | [Channels](../library/07-channels.md#read) |
| `readFile` | [Files and directories](../library/06-files.md#readfile) |
| `regexp` | [Regular expressions](../library/02-regular-expressions.md#regexp) |
| `regsub` | [Regular expressions](../library/02-regular-expressions.md#regsub) |
| `remainder` | [Numbers and mathematics](../library/05-numbers.md#remainder) |
| `remquo` | [Numbers and mathematics](../library/05-numbers.md#remquo) |
| `rename` | [Introspection and commands](../library/11-introspection.md#rename) |
| `return` | [Procedures](../language/06-procedures.md#return) |
| `riscos::block` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock) |
| `riscos::block address` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock-address) |
| `riscos::block free` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock-free) |
| `riscos::block get` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock-get) |
| `riscos::block new` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock-new) |
| `riscos::block set` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock-set) |
| `riscos::block size` | [The riscos package](../riscos/02-the-riscos-package.md#riscosblock-size) |
| `riscos::commands` | [The riscos package](../riscos/02-the-riscos-package.md#riscoscommands) |
| `riscos::ctl` | [The riscos package](../riscos/02-the-riscos-package.md#riscosctl) |
| `riscos::file` | [The riscos package](../riscos/02-the-riscos-package.md#riscosfile) |
| `riscos::file info` | [The riscos package](../riscos/02-the-riscos-package.md#riscosfile-info) |
| `riscos::file list` | [The riscos package](../riscos/02-the-riscos-package.md#riscosfile-list) |
| `riscos::file settype` | [The riscos package](../riscos/02-the-riscos-package.md#riscosfile-settype) |
| `riscos::file type` | [The riscos package](../riscos/02-the-riscos-package.md#riscosfile-type) |
| `riscos::gstrans` | [The riscos package](../riscos/02-the-riscos-package.md#riscosgstrans) |
| `riscos::iscommand` | [The riscos package](../riscos/02-the-riscos-package.md#riscosiscommand) |
| `riscos::modules` | [The riscos package](../riscos/02-the-riscos-package.md#riscosmodules) |
| `riscos::name` | [The riscos package](../riscos/02-the-riscos-package.md#riscosname) |
| `riscos::oscli` | [The riscos package](../riscos/02-the-riscos-package.md#riscososcli) |
| `riscos::path` | [The riscos package](../riscos/02-the-riscos-package.md#riscospath) |
| `riscos::putenv` | [The riscos package](../riscos/02-the-riscos-package.md#riscosputenv) |
| `riscos::read` | [The riscos package](../riscos/02-the-riscos-package.md#riscosread) |
| `riscos::shell` | [The riscos package](../riscos/02-the-riscos-package.md#riscosshell) |
| `riscos::star` | [The riscos package](../riscos/02-the-riscos-package.md#riscosstar) |
| `riscos::swi` | [The riscos package](../riscos/02-the-riscos-package.md#riscosswi) |
| `riscos::swiname` | [The riscos package](../riscos/02-the-riscos-package.md#riscosswiname) |
| `riscos::swinumber` | [The riscos package](../riscos/02-the-riscos-package.md#riscosswinumber) |
| `riscos::tasks` | [The riscos package](../riscos/02-the-riscos-package.md#riscostasks) |
| `riscos::var` | [The riscos package](../riscos/02-the-riscos-package.md#riscosvar) |
| `riscos::var exists` | [The riscos package](../riscos/02-the-riscos-package.md#riscosvar-exists) |
| `riscos::var get` | [The riscos package](../riscos/02-the-riscos-package.md#riscosvar-get) |
| `riscos::var names` | [The riscos package](../riscos/02-the-riscos-package.md#riscosvar-names) |
| `riscos::var set` | [The riscos package](../riscos/02-the-riscos-package.md#riscosvar-set) |
| `riscos::var unset` | [The riscos package](../riscos/02-the-riscos-package.md#riscosvar-unset) |
| `rosapps::attach` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsattach) |
| `rosapps::change` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappschange) |
| `rosapps::close` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsclose) |
| `rosapps::do` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsdo) |
| `rosapps::export` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsexport) |
| `rosapps::facts` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsfacts) |
| `rosapps::lines` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappslines) |
| `rosapps::linux` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappslinux) |
| `rosapps::load` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsload) |
| `rosapps::locate` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappslocate) |
| `rosapps::open` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsopen) |
| `rosapps::path` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappspath) |
| `rosapps::press` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappspress) |
| `rosapps::record` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsrecord) |
| `rosapps::running` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsrunning) |
| `rosapps::save` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappssave) |
| `rosapps::verbs` | [ROSAPPS applications](../riscos/07-rosapps.md#rosappsverbs) |
| `ROSApps_Close` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_close) |
| `ROSApps_Command` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_command) |
| `ROSApps_Enumerate` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_enumerate) |
| `ROSApps_Info` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_info) |
| `ROSApps_Last` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_last) |
| `ROSApps_LinuxPath` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_linuxpath) |
| `ROSApps_Open` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_open) |
| `ROSApps_Poll` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_poll) |
| `ROSApps_Record` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_record) |
| `ROSApps_Send` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_send) |
| `ROSApps_Tap` | [SWIs and memory](../riscos/04-swis-and-memory.md#rosapps_tap) |
| `roshell::apps` | [The shell](../riscos/01-the-shell.md#roshellapps) |
| `roshell::clashes` | [The shell](../riscos/01-the-shell.md#roshellclashes) |
| `roshell::escape` | [The shell](../riscos/01-the-shell.md#roshellescape) |
| `roshell::eventloop` | [The shell](../riscos/01-the-shell.md#roshelleventloop) |
| `roshell::home` | [The shell](../riscos/01-the-shell.md#roshellhome) |
| `roshell::Line` | [The shell](../riscos/01-the-shell.md#roshellline) |
| `roshell::main` | [The shell](../riscos/01-the-shell.md#roshellmain) |
| `roshell::prompt` | [The shell](../riscos/01-the-shell.md#roshellprompt) |
| `roshell::readline` | [The shell](../riscos/01-the-shell.md#roshellreadline) |
| `roshell::Star` | [The shell](../riscos/01-the-shell.md#roshellstar) |
| `round` | [Numbers and mathematics](../library/05-numbers.md#round) |
| `run` | [Workflows](../riscos/08-workflows.md#run) |

## S

| Name | Described in |
|---|---|
| `safe::interpAddToAccessPath` | [Interpreters and loading](../library/12-interpreters.md#safeinterpaddtoaccesspath) |
| `safe::interpConfigure` | [Interpreters and loading](../library/12-interpreters.md#safeinterpconfigure) |
| `safe::interpCreate` | [Interpreters and loading](../library/12-interpreters.md#safeinterpcreate) |
| `safe::interpDelete` | [Interpreters and loading](../library/12-interpreters.md#safeinterpdelete) |
| `safe::interpFindInAccessPath` | [Interpreters and loading](../library/12-interpreters.md#safeinterpfindinaccesspath) |
| `safe::interpInit` | [Interpreters and loading](../library/12-interpreters.md#safeinterpinit) |
| `safe::setLogCmd` | [Interpreters and loading](../library/12-interpreters.md#safesetlogcmd) |
| `safe::setSyncMode` | [Interpreters and loading](../library/12-interpreters.md#safesetsyncmode) |
| `scan` | [Strings](../library/01-strings.md#scan) |
| `seek` | [Channels](../library/07-channels.md#seek) |
| `self` | [Objects](../language/10-objects.md#self) |
| `set` | [Variables](../language/03-variables.md#set) |
| `signbit` | [Numbers and mathematics](../library/05-numbers.md#signbit) |
| `sin` | [Numbers and mathematics](../library/05-numbers.md#sin) |
| `sinh` | [Numbers and mathematics](../library/05-numbers.md#sinh) |
| `socket` | [Channels](../library/07-channels.md#socket) |
| `source` | [Files and directories](../library/06-files.md#source) |
| `split` | [Lists](../library/03-lists.md#split) |
| `sqrt` | [Numbers and mathematics](../library/05-numbers.md#sqrt) |
| `srand` | [Numbers and mathematics](../library/05-numbers.md#srand) |
| `stage` | [Workflows](../riscos/08-workflows.md#stage) |
| `star` | [The shell](../riscos/01-the-shell.md#star) |
| `string` | [Strings](../library/01-strings.md#string) |
| `string cat` | [Strings](../library/01-strings.md#string-cat) |
| `string compare` | [Strings](../library/01-strings.md#string-compare) |
| `string equal` | [Strings](../library/01-strings.md#string-equal) |
| `string first` | [Strings](../library/01-strings.md#string-first) |
| `string index` | [Strings](../library/01-strings.md#string-index) |
| `string insert` | [Strings](../library/01-strings.md#string-insert) |
| `string is` | [Strings](../library/01-strings.md#string-is) |
| `string last` | [Strings](../library/01-strings.md#string-last) |
| `string length` | [Strings](../library/01-strings.md#string-length) |
| `string map` | [Strings](../library/01-strings.md#string-map) |
| `string match` | [Strings](../library/01-strings.md#string-match) |
| `string range` | [Strings](../library/01-strings.md#string-range) |
| `string repeat` | [Strings](../library/01-strings.md#string-repeat) |
| `string replace` | [Strings](../library/01-strings.md#string-replace) |
| `string reverse` | [Strings](../library/01-strings.md#string-reverse) |
| `string tolower` | [Strings](../library/01-strings.md#string-tolower) |
| `string totitle` | [Strings](../library/01-strings.md#string-totitle) |
| `string toupper` | [Strings](../library/01-strings.md#string-toupper) |
| `string trim` | [Strings](../library/01-strings.md#string-trim) |
| `string trimleft` | [Strings](../library/01-strings.md#string-trimleft) |
| `string trimright` | [Strings](../library/01-strings.md#string-trimright) |
| `string wordend` | [Strings](../library/01-strings.md#string-wordend) |
| `string wordstart` | [Strings](../library/01-strings.md#string-wordstart) |
| `subst` | [Strings](../library/01-strings.md#subst) |
| `switch` | [Control flow](../language/05-control-flow.md#switch) |

## T

| Name | Described in |
|---|---|
| `tailcall` | [Procedures](../language/06-procedures.md#tailcall) |
| `tan` | [Numbers and mathematics](../library/05-numbers.md#tan) |
| `tanh` | [Numbers and mathematics](../library/05-numbers.md#tanh) |
| `*Tcl` | [The !Tcl application](../guide/01-the-application.md#tcl) |
| `::tcl::build-info` | [Interpreters and loading](../library/12-interpreters.md#tclbuild-info) |
| `tcl::idna` | [Bundled packages](../library/14-bundled-packages.md#tclidna-1) |
| `::tcl::mathop` | [Numbers and mathematics](../library/05-numbers.md#tclmathop) |
| `tcl::prefix` | [Strings](../library/01-strings.md#tclprefix) |
| `::tcl::process` | [Processes and the environment](../library/10-processes.md#tclprocess) |
| `tcl::tm::path` | [Script library](../library/13-script-library.md#tcltmpath) |
| `tcl::tm::roots` | [Script library](../library/13-script-library.md#tcltmroots) |
| `::tcl::unix_exec` | [Processes and the environment](../library/10-processes.md#tclunix_exec) |
| `::tcl::unsupported` | [Introspection and commands](../library/11-introspection.md#tclunsupported) |
| `tcl_endOfWord` | [Script library](../library/13-script-library.md#tcl_endofword) |
| `tcl_findLibrary` | [Script library](../library/13-script-library.md#tcl_findlibrary) |
| `tcl_interactive` | [Global variables](../library/15-global-variables.md#tcl_interactive) |
| `tcl_library` | [Global variables](../library/15-global-variables.md#tcl_library) |
| `tcl_nonwordchars` | [Global variables](../library/15-global-variables.md#tcl_nonwordchars) |
| `tcl_patchLevel` | [Global variables](../library/15-global-variables.md#tcl_patchlevel) |
| `tcl_pkgPath` | [Global variables](../library/15-global-variables.md#tcl_pkgpath) |
| `tcl_platform` | [Global variables](../library/15-global-variables.md#tcl_platform) |
| `tcl_precision` | [Global variables](../library/15-global-variables.md#tcl_precision) |
| `tcl_prompt1` | [Global variables](../library/15-global-variables.md#tcl_prompt1) |
| `tcl_prompt2` | [Global variables](../library/15-global-variables.md#tcl_prompt2) |
| `tcl_rcFileName` | [Global variables](../library/15-global-variables.md#tcl_rcfilename) |
| `tcl_startOfNextWord` | [Script library](../library/13-script-library.md#tcl_startofnextword) |
| `tcl_startOfPreviousWord` | [Script library](../library/13-script-library.md#tcl_startofpreviousword) |
| `tcl_version` | [Global variables](../library/15-global-variables.md#tcl_version) |
| `tcl_wordBreakAfter` | [Script library](../library/13-script-library.md#tcl_wordbreakafter) |
| `tcl_wordBreakBefore` | [Script library](../library/13-script-library.md#tcl_wordbreakbefore) |
| `tcl_wordchars` | [Global variables](../library/15-global-variables.md#tcl_wordchars) |
| `tclLog` | [Script library](../library/13-script-library.md#tcllog) |
| `tclPkgSetup` | [Script library](../library/13-script-library.md#tclpkgsetup) |
| `tclPkgUnknown` | [Script library](../library/13-script-library.md#tclpkgunknown) |
| `*Tclsh` | [The !Tcl application](../guide/01-the-application.md#tclsh) |
| `tcltest` | [Bundled packages](../library/14-bundled-packages.md#tcltest-1) |
| `tell` | [Channels](../library/07-channels.md#tell) |
| `test` | [Bundled packages](../library/14-bundled-packages.md#test), [Workflows](../riscos/08-workflows.md#test) |
| `throw` | [Errors](../language/09-errors.md#throw) |
| `time` | [Time](../library/09-time.md#time-1) |
| `timer` | [The event loop](../language/12-events.md#timer) |
| `timerate` | [Time](../library/09-time.md#timerate) |
| `trace` | [Introspection and commands](../library/11-introspection.md#trace) |
| `trunc` | [Numbers and mathematics](../library/05-numbers.md#trunc) |
| `try` | [Errors](../language/09-errors.md#try) |

## U

| Name | Described in |
|---|---|
| `unicode` | [Strings](../library/01-strings.md#unicode) |
| `unknown` | [Introspection and commands](../library/11-introspection.md#unknown), [The shell](../riscos/01-the-shell.md#unknown) |
| `unload` | [Interpreters and loading](../library/12-interpreters.md#unload) |
| `unset` | [Variables](../language/03-variables.md#unset) |
| `update` | [The event loop](../language/12-events.md#update) |
| `uplevel` | [Procedures](../language/06-procedures.md#uplevel) |
| `upvar` | [Variables](../language/03-variables.md#upvar) |

## V

| Name | Described in |
|---|---|
| `variable` | [Variables](../language/03-variables.md#variable) |
| `vwait` | [The event loop](../language/12-events.md#vwait) |

## W

| Name | Described in |
|---|---|
| `which` | [The shell](../riscos/01-the-shell.md#which) |
| `while` | [Control flow](../language/05-control-flow.md#while) |
| `wide` | [Numbers and mathematics](../library/05-numbers.md#wide) |
| `wimp::choose` | [The wimp package](../riscos/06-the-wimp-package.md#wimpchoose) |
| `wimp::click` | [The wimp package](../riscos/06-the-wimp-package.md#wimpclick) |
| `wimp::close` | [The wimp package](../riscos/06-the-wimp-package.md#wimpclose) |
| `wimp::drag` | [The wimp package](../riscos/06-the-wimp-package.md#wimpdrag) |
| `wimp::find` | [The wimp package](../riscos/06-the-wimp-package.md#wimpfind) |
| `wimp::front` | [The wimp package](../riscos/06-the-wimp-package.md#wimpfront) |
| `wimp::icon` | [The wimp package](../riscos/06-the-wimp-package.md#wimpicon) |
| `wimp::icons` | [The wimp package](../riscos/06-the-wimp-package.md#wimpicons) |
| `wimp::key` | [The wimp package](../riscos/06-the-wimp-package.md#wimpkey) |
| `wimp::menu` | [The wimp package](../riscos/06-the-wimp-package.md#wimpmenu) |
| `wimp::picture` | [The wimp package](../riscos/06-the-wimp-package.md#wimppicture) |
| `wimp::point` | [The wimp package](../riscos/06-the-wimp-package.md#wimppoint) |
| `wimp::settle` | [The wimp package](../riscos/06-the-wimp-package.md#wimpsettle) |
| `wimp::state` | [The wimp package](../riscos/06-the-wimp-package.md#wimpstate) |
| `wimp::type` | [The wimp package](../riscos/06-the-wimp-package.md#wimptype) |
| `wimp::windows` | [The wimp package](../riscos/06-the-wimp-package.md#wimpwindows) |
| `work` | [Workflows](../riscos/08-workflows.md#work) |
| `workflow` | [Workflows](../riscos/08-workflows.md#workflow) |
| `*Workflow` | [Workflows](../riscos/08-workflows.md#workflow-1), [The !Tcl application](../guide/01-the-application.md#workflow) |
| `writeFile` | [Files and directories](../library/06-files.md#writefile) |

## Y

| Name | Described in |
|---|---|
| `yield` | [Coroutines](../language/11-coroutines.md#yield) |
| `yieldto` | [Coroutines](../language/11-coroutines.md#yieldto) |

## Z

| Name | Described in |
|---|---|
| `zipfs` | [Files and directories](../library/06-files.md#zipfs) |
| `zlib` | [Binary data and encodings](../library/08-binary-and-encodings.md#zlib) |

## See also

- [Error messages](01-errors.md)
- [Differences](03-differences.md)
