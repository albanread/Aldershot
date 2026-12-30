# Packages

A package is a named, versioned unit of Tcl code. A script loads one with [package require](#package-require). The package's code is usually in its own directory, with a file `pkgIndex.tcl` that tells Tcl how to load it, or in a single Tcl module file ending `.tm`.

## The packages on ROSLIN

`!Tcl` contains Tcl's own packages and ROSLIN's. All of them are in `!Tcl`'s `lib` directory, so a script needs nothing installed elsewhere.

| Package | Version | Loaded | What it is |
|---|---|---|---|
| `Tcl` | 9.1.0 | always | The language itself |
| `riscos` | 1.0 | always | RISC OS from Tcl: SWIs, `*` commands, system variables, files. See [The riscos package](../riscos/02-the-riscos-package.md). |
| `roshell` | 1.0 | always | Tcl as ROSLIN's shell. See [The shell](../riscos/01-the-shell.md). |
| `declaritive` | 1.1 | on request | Desktop windows declared as data. See [Windows](../riscos/05-windows.md). |
| `scene3d` | 1.0 | on request | 3D scenes in a Declaritive window. See [3D views](../riscos/05-windows.md#3d-views). |
| `wimp` | 1.0 | on request | Driving other tasks' windows. See [The wimp package](../riscos/06-the-wimp-package.md). |
| `rosapps` | 1.0 | on request | ROSAPPS engines and open documents. See [ROSAPPS applications](../riscos/07-rosapps.md). |
| `workflow` | 1.0 | on request | Documents taken through stages. See [Workflows](../riscos/08-workflows.md). |
| `gamepane` | 1.1 | on request | Drawing in `!GamePane` or `!GraphTask`. See [The game pane](../riscos/09-gamepane.md). |
| `gamepad` | 1.0 | on request | Game controllers. See [Game controllers](../riscos/09-gamepane.md#game-controllers). |
| `msgcat` | 1.7.1 | on request | Message catalogues. See [Bundled packages](../library/14-bundled-packages.md#msgcat). |
| `tcltest` | 2.6.0 | on request | A test harness. See [Bundled packages](../library/14-bundled-packages.md#tcltest). |
| `http` | 2.10.2 | on request | An HTTP client. See [Bundled packages](../library/14-bundled-packages.md#http). |
| `platform` | 1.2.0 | on request | Platform identifiers. See [Bundled packages](../library/14-bundled-packages.md#platform). |
| `platform::shell` | 1.1.4 | on request | Platform identifiers of another Tcl shell |
| `opt` | 0.4.10 | on request | An argument parser. See [Bundled packages](../library/14-bundled-packages.md#opt). |
| `cookiejar` | 0.2.0 | on request | Cookie storage for `http` |
| `tcl::idna` | 1.0.1 | on request | International domain names, for `cookiejar` |

```tcl
package require declaritive
package require wimp 1.0
```

`!Tcl`'s `tclsh` loads `roshell` as it starts, and `roshell` loads `riscos`. If `roshell` cannot be found, `tclsh` stops with an error that names the library directory, the search path and the program. See [Error messages](../appendix/01-errors.md#starting-tcl).

## Where packages are found

[package require](#package-require) looks for a package it does not yet know by calling the [package unknown](#package-unknown) handler. The default handler performs these steps:

1. It searches each directory in the global variable `auto_path`, and each directory's immediate subdirectories, for files named `pkgIndex.tcl`, and runs them. Each runs [package ifneeded](#package-ifneeded) to record how to load its packages.
2. It searches the Tcl module path for files named `name-version.tm`. A module file is the package's whole code. See [tcl::tm](../library/13-script-library.md#tcltmpath).

```mermaid
flowchart TD
    A["package require name"] --> B{"Is the package already loaded?"}
    B -->|"yes"| R["Return its version"]
    B -->|"no"| C{"Does an ifneeded script exist for a suitable version?"}
    C -->|"yes"| L["Run the ifneeded script"]
    C -->|"no"| D["Call the package unknown handler"]
    D --> E["Run pkgIndex.tcl files on auto_path"]
    E --> F["Register .tm modules on the module path"]
    F --> G{"A suitable version now?"}
    G -->|"yes"| L
    G -->|"no"| X["Error: can't find package"]
    L --> P["The script runs package provide"]
    P --> R
```

On ROSLIN, `auto_path` contains `!Tcl`'s `lib/tcl9.1` directory, where Tcl's scripts and the ROSLIN packages are, its parent `lib`, and the directories in the variable `tcl_pkgPath`. The variable `TCLLIBPATH` in the environment adds directories to the front of `auto_path`. `!GamePane` and `!GraphTask` set it when they run a Tcl program. Tcl's own modules (`msgcat`, `tcltest`, `http`, `platform`) are in `lib/tcl9`.

To use your own packages, add their directory to `auto_path`:

```tcl
lappend auto_path [file join [roshell::home] lib]
package require mytools
```

`roshell::home` is `<Choices$Write>.Tcl`, as a Linux path. See [roshell::home](../riscos/01-the-shell.md#roshellhome).

## Writing a package

A package needs two things: code that ends with [package provide](#package-provide), and an index entry.

```tcl
# File: mytools/mytools.tcl
namespace eval mytools {
    namespace export shout
    proc shout {s} { string toupper $s }
}
package provide mytools 1.0
```

```tcl
# File: mytools/pkgIndex.tcl
package ifneeded mytools 1.0 [list source [file join $dir mytools.tcl]]
```

When Tcl runs `pkgIndex.tcl`, the variable `dir` holds the directory the file is in. [pkg_mkIndex](../library/13-script-library.md#pkg_mkindex) can write the index for you.

Alternatively, save the code as `mytools-1.0.tm` in a directory on the module path and omit the index.

Shared libraries cannot be loaded on ROSLIN. The `load` command is present but reports an error. A package is Tcl code, or is built into `tclsh`. See [load](../library/12-interpreters.md#load).

## The package command

### package

```tcl
package subcommand ?arg ...?
```

Manages packages and their versions. A version is one or more integers separated by dots, such as `1.0` or `9.1.0`. A version may also have `a` (alpha) or `b` (beta) in place of one dot, as in `9.1a2`.

#### package files

```tcl
package files name
```

Returns the files that were loaded, by [source](../library/06-files.md#source), while the package `name` was being provided.

See also: [package](#package), [package forget](#package-forget).

#### package forget

```tcl
package forget ?name ...?
```

Removes all knowledge of each package from the interpreter: its provided version and its `ifneeded` scripts. The package's commands remain.

See also: [package](#package), [package files](#package-files), [package ifneeded](#package-ifneeded).

#### package ifneeded

```tcl
package ifneeded name version ?script?
```

Records `script` as the way to load version `version` of package `name`. With no script, returns the recorded script, or an empty string.

See also: [package](#package), [package forget](#package-forget), [package names](#package-names).

#### package names

```tcl
package names
```

Returns the names of all the packages this interpreter knows, whether loaded or only available.

See also: [package](#package), [package ifneeded](#package-ifneeded), [package prefer](#package-prefer).

#### package prefer

```tcl
package prefer ?latest|stable?
```

Sets or returns whether [package require](#package-require) chooses the latest version, or the latest stable version (one without `a` or `b`). The default is `stable`.

See also: [package](#package), [package names](#package-names), [package present](#package-present).

#### package present

```tcl
package present ?-exact? name ?requirement ...?
```

Returns the version of `name` that is loaded, if it satisfies the requirements. Unlike `require`, it never loads anything. Errors: `package mytools is not present`.

See also: [package](#package), [package prefer](#package-prefer), [package provide](#package-provide).

#### package provide

```tcl
package provide name ?version?
```

Declares that version `version` of package `name` is loaded. With no version, returns the version that is loaded, or an empty string.

See also: [package](#package), [package present](#package-present), [package require](#package-require).

#### package require

```tcl
package require ?-exact? name ?requirement ...?
```

Loads the package `name`, if it is not loaded already, and returns its version. Each requirement is a version or a range:

| Requirement | Satisfied by |
|---|---|
| `1.2` | 1.2 and later versions with major number 1 |
| `1.2-` | 1.2 and every later version |
| `1.2-2.0` | Versions from 1.2 up to, but not including, 2.0 |
| `-exact 1.2.3` | Only 1.2.3 |

With several requirements, a version that satisfies any of them is accepted.

```tcl
package require Tcl 9.0-       ;# 9.1.0
package require rosapps
```

Errors: `can't find package mytools`. `version conflict for package "x": have 1.0, need 2.0`.

See also: [package](#package), [package provide](#package-provide), [package unknown](#package-unknown).

#### package unknown

```tcl
package unknown ?command?
```

Sets or returns the command prefix that [package require](#package-require) calls when it needs a package it does not know. The prefix is called with the name and the requirements appended. The default is `::tcl::tm::UnknownHandler ::tclPkgUnknown`. The first searches the module path and then calls the second, which searches `auto_path`.

See also: [package](#package), [package require](#package-require), [package vcompare](#package-vcompare).

#### package vcompare

```tcl
package vcompare version1 version2
```

Returns -1, 0 or 1 as `version1` is less than, equal to or greater than `version2`.

See also: [package](#package), [package unknown](#package-unknown), [package versions](#package-versions).

#### package versions

```tcl
package versions name
```

Returns the versions of `name` that have `ifneeded` scripts.

See also: [package](#package), [package vcompare](#package-vcompare), [package vsatisfies](#package-vsatisfies).

#### package vsatisfies

```tcl
package vsatisfies version requirement ?requirement ...?
```

Returns 1 if `version` satisfies any of the requirements, otherwise 0.

```tcl
package vsatisfies 9.1.0 9.0-     ;# 1
```

See also: [package](#package), [package versions](#package-versions).

## See also

- [Namespaces](07-namespaces.md)
- [Script library](../library/13-script-library.md)
- [Bundled packages](../library/14-bundled-packages.md)
