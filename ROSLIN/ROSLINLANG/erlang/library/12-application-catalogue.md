# The application catalogue

OTP is a set of **applications**, each a directory in `!Erlang`'s `lib` with its modules in `ebin`. This chapter lists every application in `!Erlang`, with its version in OTP 29.1.2, and those that this build omits.

## Applications in !Erlang

### The base

| Application | Version | Holds |
|---|---|---|
| `erts` | 17.1.1 | The run-time system's own modules: `erlang`, `init`, `prim_file` and others |
| `kernel` | 11.0.4 | Code loading, files, networking, `logger`, distribution, `os` |
| `stdlib` | 8.1.1 | Lists, maps, strings, `gen_server`, `supervisor`, `ets`, `json`, the shell |
| `compiler` | 10.0.7 | The Erlang compiler |
| `sasl` | 4.4 | Release handling and upgrades |

### Data and storage

| Application | Version | Holds |
|---|---|---|
| `mnesia` | 4.27.1 | The database; see [ETS and Mnesia](08-ets-and-mnesia.md) |
| `xmerl` | 2.2 | XML reading and writing |
| `asn1` | 5.5.2 | ASN.1 compiler and run-time, with its native part linked in |

### Networking and security

| Application | Version | Holds |
|---|---|---|
| `crypto` | 5.10 | Hashes, ciphers, random bytes, over OpenSSL linked in |
| `public_key` | 1.21.8 | Keys, certificates, signatures |
| `ssl` | 11.7.8 | TLS and DTLS |
| `ssh` | 6.0.7 | SSH client and server, and SFTP |
| `inets` | 9.8.1 | The HTTP client `httpc` and server `httpd` |
| `ftp` | 1.2.6 | FTP client |
| `tftp` | 1.3 | TFTP client and server |
| `eldap` | 1.3.1 | LDAP client |
| `diameter` | 2.7.2 | The Diameter protocol |
| `megaco` | 4.9.2 | The Megaco/H.248 protocol |
| `snmp` | 5.20.6 | SNMP agent and manager |

### Tools

| Application | Version | Holds |
|---|---|---|
| `tools` | 4.2.3 | `cover`, `eprof`, `fprof`, `tprof`, `xref`, `make` |
| `runtime_tools` | 2.5 | `dbg`, `msacc`, `observer_backend`, tracing |
| `dialyzer` | 6.0.4 | Dialyzer and TypEr |
| `edoc` | 1.5 | Documentation from comments |
| `syntax_tools` | 4.1.1 | Parse-tree tools, `merl`, `erl_prettypr` |
| `parsetools` | 2.8 | `yecc` and `leex` |
| `reltool` | 1.1 | Release building, without its graphical part |
| `os_mon` | 2.12 | Memory, disc and processor monitoring |

### Testing

| Application | Version | Holds |
|---|---|---|
| `eunit` | 2.11 | Unit tests |
| `common_test` | 1.31.2 | Test suites, with the runner `ct_run` |

### Interfaces to C

| Application | Version | Holds |
|---|---|---|
| `erl_interface` | 5.8.2 | The C library for C nodes and for encoding terms. ROSLIN has no C compiler for programs, so it is of little use there |
| `odbc` | 2.17.2 | The Erlang modules only. The program that talks to ODBC is not built, so `odbc:connect/2` cannot succeed |

## Left out

| Application | Why |
|---|---|
| `wx` | It needs wxWidgets, which ROSLIN does not have |
| `observer` | Built on `wx`; this also removes `etop`, `cdv` and `ttb`'s viewer |
| `debugger` | Built on `wx` |
| `et` | Built on `wx` |
| `jinterface` | It needs Java |

## Changes to OTP's sources

`!Erlang` is built from OTP's release with one change. On other systems `os_mon` starts its helper programs `memsup` and `cpu_sup` through `/bin/sh`, but here it starts them directly. ROSLIN has no `/bin/sh`, and without the change `os_mon` could not start. Livebook, which runs on `!Erlang` through `!Elixir`, needs `memsup`.

## Native parts linked in

On other systems several applications load native code from shared libraries in their `priv` directories at run time. A ROSLIN program cannot load a shared library, so these are linked into the emulator:

- `crypto`'s NIF, with OpenSSL;
- `asn1`'s NIF;
- ROSLIN's own NIF, `riscos_file`; see [File names and file types](../riscos/02-file-names-and-types.md#the-riscos_file-module);
- the drivers that OTP builds statically.

A NIF of any other package cannot be loaded. A package from Hex with a NIF in C or Rust fails at its first call with an error such as `{nif_not_loaded, ...}`, or as `erlang:nif_error/1` reports it.
