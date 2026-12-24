# Bundled packages

`!Tcl` includes the packages that come with Tcl 9.1 itself. Each is loaded with [package require](../language/08-packages.md#package-require). This chapter describes the commands each one provides. ROSLIN's own packages are described in [RISC OS and ROSLIN](../riscos/01-the-shell.md).

| Package | Version | Purpose |
|---|---|---|
| [msgcat](#msgcat) | 1.7.1 | Message catalogues, for programs in several languages |
| [tcltest](#tcltest) | 2.6.0 | A framework for writing tests |
| [http](#http) | 2.10.2 | An HTTP/1.1 client |
| [cookiejar](#cookiejar) | 0.2.0 | Cookie storage for `http` |
| [tcl::idna](#tclidna) | 1.0.1 | International domain names |
| [platform](#platform) | 1.2.0 | Names for the platform Tcl runs on |
| [platform::shell](#platformshell) | 1.1.4 | Names for the platform of another Tcl program |
| [opt](#opt) | 0.4.10 | An older argument parser |

## msgcat

### msgcat

```tcl
package require msgcat
namespace import msgcat::*
```

Keeps translations of a program's messages. Each namespace has its own catalogue. A message is looked up by its source text, usually English, in the user's preferred locales in turn. If it has no translation, the source text itself is used.

```tcl
package require msgcat
namespace import msgcat::mc msgcat::mcset
mcset fr "Hello, %s" "Bonjour, %s"
msgcat::mclocale fr
puts [mc "Hello, %s" Ada]        ;# Bonjour, Ada
```

| Command | Purpose |
|---|---|
| `mc src ?arg ...?` | The translation of `src` in the current locale, formatted with the arguments as [format](01-strings.md#format) does |
| `mcn namespace src ?arg ...?` | As `mc`, with the namespace given |
| `mcexists ?-exactnamespace? ?-exactlocale? ?-namespace ns? src` | Whether `src` has a translation |
| `mclocale ?newLocale?` | Sets or returns the current locale, such as `en_gb`. The default comes from the environment. |
| `mcpreferences ?locale ...?` | Sets or returns the list of locales searched, most specific first |
| `mcloadedlocales loaded\|clear` | The locales whose files are loaded, or forgets those not preferred |
| `mcload dirname` | Loads the files `locale.msg` from `dirname` for the preferred locales |
| `mcset locale src ?translation?` | Sets one translation |
| `mcmset locale {src translation ...}` | Sets several translations |
| `mcflset src ?translation?` | Sets a translation in the locale of the file being loaded |
| `mcflmset {src translation ...}` | Sets several, in the locale of the file being loaded |
| `mcunknown locale src ?arg ...?` | Called when a message has no translation. A program may redefine it. |
| `mcmax ?src ...?` | The length of the longest translation of the strings |
| `mcforgetpackage` | Forgets the current namespace's settings |
| `mcpackagelocale subcommand ?locale?` | Gives a namespace its own locale: `set`, `get`, `preferences`, `loaded`, `isset`, `unset`, `present`, `clear` |
| `mcpackageconfig subcommand option ?value?` | Per-namespace settings: `get`, `isset`, `set`, `unset`, with the options `mcfolder`, `loadcmd`, `changecmd` and `unknowncmd` |
| `mcpackagenamespaceget` | The namespace whose catalogue is used |
| `mcutil getsystemlocale\|getpreferences` | The system's locale, and the preferences derived from it |

The [clock](09-time.md#clock) command uses `msgcat` for month and day names in other languages.

See also: [encoding](08-binary-and-encodings.md#encoding), [clock](09-time.md#clock).

## tcltest

### tcltest

```tcl
package require tcltest
namespace import tcltest::*
```

A framework for test files. Each test runs a script and compares its result, output or error with what is expected. A summary is printed at the end.

```tcl
package require tcltest
namespace import tcltest::*

test add-1 {two plus two} -body {
    expr {2 + 2}
} -result 4

test split-1 {split a RISC OS name} -body {
    split Home.Work.Notes .
} -result {Home Work Notes}

cleanupTests
```

#### test

```tcl
test name description ?-option value ...?
```

Runs one test. Its name usually has a group and a number, as in `add-1`.

| Option | Meaning |
|---|---|
| `-body script` | The script under test |
| `-result value` | The expected result |
| `-match exact\|glob\|regexp` | How the result is compared. The default is `exact`. |
| `-output value` | The expected standard output |
| `-errorOutput value` | The expected standard error |
| `-returnCodes list` | The acceptable return codes, such as `{ok return}` or `error` |
| `-errorCode pattern` | The expected error code |
| `-setup script` | A script run before the body |
| `-cleanup script` | A script run after the body, whatever happened |
| `-constraints list` | Conditions under which the test runs, such as `unix` |

| Command | Purpose |
|---|---|
| `cleanupTests` | Prints the summary and removes the test files created |
| `configure ?option value ...?` | Sets the harness's options, such as `-verbose`, `-match`, `-skip`, `-file`, `-tmpdir`, `-testdir`, `-constraints`, `-limitconstraints`, `-singleproc`, `-debug`, `-load`, `-loadfile`, `-outfile`, `-errfile`, `-iterations`, `-preservecore`, `-notfile`, `-relateddir` and `-asidefromdir` |
| `runAllTests` | Runs every test file in the test directory, each in a child process or with `-singleproc 1` in this one |
| `testConstraint name ?boolean?` | Sets or reads a constraint |
| `customMatch mode script` | Adds a way of comparing results, for `-match` |
| `makeFile contents name ?dir?`, `removeFile name ?dir?` | Make and remove a scratch file |
| `makeDirectory name ?dir?`, `removeDirectory name ?dir?` | Make and remove a scratch directory |
| `viewFile name ?dir?` | Returns a file's contents |
| `loadTestedCommands` | Runs the script given by `-load` or `-loadfile` |
| `interpreter ?program?`, `outputChannel ?ch?`, `errorChannel ?ch?` | Settings used by `runAllTests` and for output |
| `debug`, `errorFile`, `limitConstraints`, `loadFile`, `loadScript`, `match`, `matchDirectories`, `matchFiles`, `outputFile`, `preserveCore`, `singleProcess`, `skip`, `skipDirectories`, `skipFiles`, `temporaryDirectory`, `testsDirectory`, `verbose`, `workingDirectory` | Older commands for the options of `configure` |

See also: [tcltest](#tcltest-1).

## http

### http

```tcl
package require http
```

Fetches web resources over HTTP. On ROSLIN, plain `http://` URLs work. `https://` needs a TLS package registered with `http::register`, and `!Tcl` includes none.

```tcl
package require http
set tok [http::geturl http://example.org/ -timeout 5000]
puts [http::responseCode $tok]
puts [string range [http::responseBody $tok] 0 200]
http::cleanup $tok
```

#### http::geturl

```tcl
http::geturl url ?-option value ...?
```

Fetches `url` and returns a token, the name of an array that contains the request's state. Without `-command`, it waits until the transfer is complete.

| Option | Meaning |
|---|---|
| `-method name` | The request method. The default is `GET`, or `POST` with `-query`. |
| `-query data` | The body of a `POST`, often made by [http::formatQuery](#httpformatquery) |
| `-querychannel ch`, `-queryblocksize n`, `-queryprogress cmd` | A body read from a channel |
| `-type mime` | The body's content type |
| `-headers dict` | Extra request headers |
| `-timeout ms` | Give up after this time |
| `-command cmd` | Return immediately, and call `cmd` with the token when done |
| `-channel ch` | Write the response body to a channel |
| `-handler cmd`, `-progress cmd`, `-blocksize n` | Handle the body as it arrives |
| `-binary bool` | Treat the body as bytes |
| `-validate bool` | Make a `HEAD` request |
| `-keepalive bool` | Keep the connection open for later requests |
| `-protocol version` | `1.1` or `1.0` |
| `-strict bool` | Reject malformed URLs |
| `-myaddr addr` | The local address to use |
| `-guesstype bool` | Guess the character set of the body |

See also: [http](#http-1), [http::config](#httpconfig).

#### http::config

```tcl
http::config ?-option value ...?
```

Sets or returns the package's defaults: `-accept`, `-cookiejar`, `-pipeline`, `-postfresh`, `-proxyauth`, `-proxyfilter`, `-proxyhost`, `-proxynot`, `-proxyport`, `-repost`, `-threadlevel`, `-urlencoding`, `-useragent` and `-zip`.

See also: [http](#http-1), [http::geturl](#httpgeturl), [http::formatQuery](#httpformatquery).

#### http::formatQuery

```tcl
http::formatQuery key value ?key value ...?
```

Returns the pairs encoded as an `application/x-www-form-urlencoded` query.

| Command | Result |
|---|---|
| `http::quoteString value` | `value` encoded for a URL |
| `http::status token` | `ok`, `eof`, `error`, `timeout` or `reset` |
| `http::responseCode token`, `http::responseLine token`, `http::reasonPhrase code` | The response's status code, its status line, and the text for a code |
| `http::responseBody token` | The body of the response |
| `http::responseHeaders token`, `http::responseHeaderValue token name` | The response headers, or one of them |
| `http::requestHeaders token`, `http::requestHeaderValue token name`, `http::requestLine token` | What was sent |
| `http::responseInfo token` | A dictionary describing the transfer |
| `http::size token` | The number of bytes received |
| `http::error token`, `http::postError token` | The error, if the transfer failed |
| `http::wait token` | Waits until an asynchronous request is complete |
| `http::reset token ?why?` | Stops a transfer |
| `http::cleanup token` | Frees the token's state |
| `http::register scheme port socketCmd`, `http::unregister scheme`, `http::registerError socket ?message?` | Add or remove a URL scheme, such as `https` with a TLS package |

See also: [http](#http-1), [http::config](#httpconfig).

## cookiejar

### cookiejar

```tcl
package require cookiejar
set jar [http::cookiejar new ?filename?]
http::config -cookiejar $jar
```

Stores cookies for the `http` package, in an SQLite database. The package requires the `sqlite3` package as it loads, and `!Tcl` includes none, so on ROSLIN `package require cookiejar` fails unless you provide one. Its methods are `getCookies`, `storeCookie`, `policyAllow`, `lookup`, `forceLoadDomainData` and `destroy`.

See also: [http](#http), [tcl::idna](#tclidna).

## tcl::idna

### tcl::idna

```tcl
package require tcl::idna
tcl::idna encode hostname
tcl::idna decode hostname
```

Converts international domain names to and from their ASCII form, such as `xn--bcher-kva.example` for `bücher.example`. `tcl::idna puny encode` and `puny decode` work on single labels, and `tcl::idna version` returns the package version.

See also: [http](#http), [cookiejar](#cookiejar).

## platform

### platform

```tcl
package require platform
platform::identify
platform::generic
platform::patterns identifier
```

`platform::identify` returns a name for the exact platform, which on Linux may include the C library's version. `platform::generic` returns a more general one, made of the system and the processor, such as `linux-x86_64` or `linux-aarch64`. `platform::patterns` returns the platform names whose packages can run on the given one, most specific first.

On ROSLIN, Tcl runs as a static Linux program on 64-bit Arm (`aarch64`) and Intel (`x86_64`) processors.

See also: [platform::shell](#platformshell), [tcl_platform](15-global-variables.md#tcl_platform).

## platform::shell

### platform::shell

```tcl
package require platform::shell
platform::shell::identify shell
platform::shell::generic shell
platform::shell::platform shell
```

The same as `platform`, for the Tcl program at the path `shell`, which is run to find out.

See also: [platform](#platform).

## opt

### opt

```tcl
package require opt
```

An older package for parsing options to procedures. Its main commands are `::tcl::OptProc`, which defines a procedure whose arguments are described by a specification, and `::tcl::OptParse`, which parses an argument list against one. New code usually parses its options with [tcl::prefix](01-strings.md#tclprefix) or a [dict](04-dicts-and-arrays.md#dict).

See also: [tcl::prefix](01-strings.md#tclprefix), [proc](../language/06-procedures.md#proc).

## See also

- [Packages](../language/08-packages.md)
- [Script library](13-script-library.md)
