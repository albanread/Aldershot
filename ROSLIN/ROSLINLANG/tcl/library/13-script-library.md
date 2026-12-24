# Script library

Tcl's script library is a set of procedures written in Tcl, kept in the directory that [info library](11-introspection.md#info-library) returns. On ROSLIN it is `!Tcl`'s `lib/tcl9.1`. Some are loaded when Tcl starts, and others are loaded the first time they are called, through the auto-load index. This chapter describes the procedures intended for programs. [parray](04-dicts-and-arrays.md#parray), [history](11-introspection.md#history), [readFile](06-files.md#readfile), [writeFile](06-files.md#writefile), [foreachLine](06-files.md#foreachline) and [auto_execok](10-processes.md#auto_execok) are described with the subjects they belong to.

## Auto-loading

When a command is not found, [unknown](11-introspection.md#unknown) calls [auto_load](#auto_load), which looks the name up in the `tclIndex` files found in the directories of `auto_path`. Each `tclIndex` maps procedure names to the scripts that define them. This is how `parray`, `history` and the other library procedures become available without a `package require`.

### auto_load

```tcl
auto_load cmd ?namespace?
```

Loads the definition of `cmd` from the auto-load index, if it is there, and returns 1. Otherwise it returns 0. With `namespace`, the name is resolved as from that namespace.

See also: [auto_mkindex](#auto_mkindex), [auto_mkindex_old](#auto_mkindex_old).

### auto_mkindex

```tcl
auto_mkindex dir ?pattern ...?
```

Writes a `tclIndex` file in `dir` for the procedures defined in the files that match the patterns, by default `*.tcl`. Add `dir` to `auto_path` to make them auto-loadable.

```tcl
auto_mkindex [file join [roshell::home] lib] *.tcl
```

See also: [auto_load](#auto_load), [auto_mkindex_old](#auto_mkindex_old).

### auto_mkindex_old

```tcl
auto_mkindex_old dir ?pattern ...?
```

The older form of [auto_mkindex](#auto_mkindex), which finds procedures by looking for lines that start with `proc` instead of running the files.

See also: [auto_mkindex](#auto_mkindex), [auto_reset](#auto_reset).

### auto_reset

```tcl
auto_reset
```

Discards what has been read from the indexes, and deletes the procedures loaded from them, so that the indexes are read again.

See also: [auto_mkindex_old](#auto_mkindex_old), [auto_qualify](#auto_qualify).

### auto_qualify

```tcl
auto_qualify cmd namespace
```

Returns the list of fully qualified names under which `cmd` could be found from `namespace`, in the order they are tried.

See also: [auto_reset](#auto_reset), [auto_import](#auto_import).

### auto_import

```tcl
auto_import pattern
```

Called by [namespace import](../language/07-namespaces.md#namespace-import) to load the commands that match `pattern` from the index before they are imported.

See also: [auto_qualify](#auto_qualify), [auto_load_index](#auto_load_index).

### auto_load_index

```tcl
auto_load_index
```

Reads the `tclIndex` files of `auto_path` into the array `auto_index`. It is called by [auto_load](#auto_load).

See also: [auto_import](#auto_import), [auto_qualify](#auto_qualify).

## Packages

### pkg_mkIndex

```tcl
pkg_mkIndex ?-direct? ?-lazy? ?-load pkgPat? ?-verbose? dir ?pattern ...?
```

Writes a `pkgIndex.tcl` file in `dir` for the packages that the files matching the patterns provide. It loads each file into a child interpreter to see which `package provide` calls it makes.

| Option | Meaning |
|---|---|
| `-direct` | The index loads the package immediately when it is required. This is the default. |
| `-lazy` | The index defers loading each command until it is first used |
| `-load pkgPat` | Load the packages matching `pkgPat` first, because the files need them |
| `-verbose` | Report each file as it is examined |

See also: [tclPkgUnknown](#tclpkgunknown), [tclPkgSetup](#tclpkgsetup).

### tclPkgUnknown

```tcl
tclPkgUnknown name ?version ...?
```

The handler that looks for `pkgIndex.tcl` files in the directories of `auto_path`, and in their immediate subdirectories, and runs them. It is the second part of the default [package unknown](../language/08-packages.md#package-unknown) handler.

See also: [pkg_mkIndex](#pkg_mkindex), [tclPkgSetup](#tclpkgsetup).

### tclPkgSetup

```tcl
tclPkgSetup dir pkg version files
```

Used by an index made with `pkg_mkIndex -lazy`, to set up commands that load their package when they are first called.

See also: [tclPkgUnknown](#tclpkgunknown), [pkg::create](#pkgcreate).

### pkg::create

```tcl
::pkg::create -name name -version version ?-load file? ?-source file? ...
```

Returns the `package ifneeded` script for a package made of the named files to be loaded or sourced. It is a helper for writing `pkgIndex.tcl` files by hand.

```tcl
::pkg::create -name mytools -version 1.0 -source [file join $dir mytools.tcl]
```

See also: [tclPkgSetup](#tclpkgsetup), [tcl_findLibrary](#tcl_findlibrary).

### tcl_findLibrary

```tcl
tcl_findLibrary basename version patch initScript enVarName varName
```

Finds and sources the script library of an extension. It looks in the directory that the environment variable `enVarName` names, then in directories relative to the program and to `auto_path`, for a directory `basenameVersion` that contains `initScript`, and sets the global `varName` to the directory found.

See also: [pkg::create](#pkgcreate), [tclPkgSetup](#tclpkgsetup).

## Tcl modules

A Tcl module is a package contained in one file named `name-version.tm`, such as `http-2.10.2.tm`. A module needs no index, because `package require` finds it by its file name on the module path. A `::` in a package name corresponds to a subdirectory, so `platform::shell` is found as `platform/shell-1.1.4.tm`.

### tcl::tm::path

```tcl
tcl::tm::path add path ?path ...?
tcl::tm::path remove path ?path ...?
tcl::tm::path list
```

Manages the module path. `add` inserts directories at the front, `remove` removes them, and `list` returns the path.

On ROSLIN the module path contains `lib/tcl9/9.1`, `lib/tcl9/9.0` and `lib/tcl9/site-tcl` below `!Tcl`'s `lib` directory, where Tcl's own modules are kept. Directories named by the environment variables `TCL9.1_TM_PATH`, `TCL9_1_TM_PATH`, `TCL9.0_TM_PATH` and `TCL9_0_TM_PATH`, if set, are added too, separated by `:`.

See also: [tcl::tm::roots](#tcltmroots).

### tcl::tm::roots

```tcl
tcl::tm::roots paths
```

Adds to the module path the directories for this Tcl version below each of `paths`: for each path `P`, the directories `P/tcl9/9.1` down to `P/tcl9/9.0`, and `P/tcl9/site-tcl`.

See also: [tcl::tm::path](#tcltmpath).

## Word boundaries

These procedures find word boundaries in a string. What counts as a word character is set by the global variables `tcl_wordchars` and `tcl_nonwordchars`, which are regular expressions. On Linux a word is a run of letters, digits and underscores.

### tcl_endOfWord

```tcl
tcl_endOfWord str start
```

Returns the index just after the end of the first word that ends after `start`, or -1.

See also: [tcl_startOfNextWord](#tcl_startofnextword), [tcl_startOfPreviousWord](#tcl_startofpreviousword).

### tcl_startOfNextWord

```tcl
tcl_startOfNextWord str start
```

Returns the index of the first word start after `start`, or -1.

See also: [tcl_endOfWord](#tcl_endofword), [tcl_startOfPreviousWord](#tcl_startofpreviousword).

### tcl_startOfPreviousWord

```tcl
tcl_startOfPreviousWord str start
```

Returns the index of the first word start before `start`, or -1.

See also: [tcl_startOfNextWord](#tcl_startofnextword), [tcl_wordBreakAfter](#tcl_wordbreakafter).

### tcl_wordBreakAfter

```tcl
tcl_wordBreakAfter str start
```

Returns the index of the first word boundary after `start`, or -1.

See also: [tcl_startOfPreviousWord](#tcl_startofpreviousword), [tcl_wordBreakBefore](#tcl_wordbreakbefore).

### tcl_wordBreakBefore

```tcl
tcl_wordBreakBefore str start
```

Returns the index of the first word boundary before `start`, or -1.

```tcl
tcl_startOfNextWord "hello big world" 0     ;# 6
```

See also: [tcl_wordBreakAfter](#tcl_wordbreakafter), [tcl_startOfPreviousWord](#tcl_startofpreviousword).

## Logging

### tclLog

```tcl
tclLog string
```

Writes a message on standard error. The library uses it for warnings, and a program may redefine it to send them elsewhere.

## See also

- [Packages](../language/08-packages.md)
- [Bundled packages](14-bundled-packages.md)
