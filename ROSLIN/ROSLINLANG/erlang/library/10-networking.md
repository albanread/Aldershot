# Networking

OTP provides TCP and UDP through `gen_tcp` and `gen_udp`, which `inet` supports with addresses and options. `ssl` adds TLS, and the `inets` application contains an HTTP client. This chapter describes them. Who may reach a program's ports on ROSLIN, and how a service takes the ports the service manager opened for it, are described in [Writing a service](../riscos/04-writing-a-service.md) and [Ports, the firewall and the desktop](../riscos/06-ports-firewall-desktop.md).

## Addresses

An IPv4 address is a tuple of four integers, `{127, 0, 0, 1}`, and an IPv6 address a tuple of eight, `{0, 0, 0, 0, 0, 0, 0, 1}`. A host can also be given by name, as a string.

| Function | Returns |
|---|---|
| `inet:getaddr(Host, inet)`, `inet:getaddr(Host, inet6)` | `{ok, Address}` for a name |
| `inet:gethostname()` | `{ok, Name}`, the machine's name |
| `inet:parse_address(String)`, `inet:ntoa(Address)` | Between addresses and their text |
| `inet:getifaddrs()` | The machine's interfaces and their addresses |
| `inet:peername(Socket)`, `inet:sockname(Socket)` | The two ends of a connection |
| `inet:setopts(Socket, Opts)`, `inet:getopts(Socket, Names)` | A socket's options |

Names are looked up by the emulator's helper `inet_gethost`, which uses the machine's resolver settings.

## TCP

### A client

```erlang
{ok, S} = gen_tcp:connect("example.org", 80, [binary, {active, false}], 5000),
ok = gen_tcp:send(S, "HEAD / HTTP/1.0\r\nHost: example.org\r\n\r\n"),
{ok, Reply} = gen_tcp:recv(S, 0, 5000),
gen_tcp:close(S).
```

### A server

```erlang
start(Port) ->
    {ok, L} = gen_tcp:listen(Port, [binary, {packet, line}, {active, false}, {reuseaddr, true}]),
    accept(L).

accept(L) ->
    {ok, S} = gen_tcp:accept(L),
    Pid = spawn(fun() -> receive go -> echo(S) end end),
    ok = gen_tcp:controlling_process(S, Pid),
    Pid ! go,
    accept(L).

echo(S) ->
    case gen_tcp:recv(S, 0) of
        {ok, Line} -> gen_tcp:send(S, Line), echo(S);
        {error, closed} -> ok
    end.
```

Each connection has its own process, which is the usual way to write an Erlang server. `controlling_process/2` gives the socket to that process, so that the socket's messages are sent to it and the socket closes when it ends.

### Functions

| Function | Does |
|---|---|
| `connect(Host, Port, Options, Timeout)` | Opens a connection |
| `listen(Port, Options)` | Opens a listening socket |
| `accept(Listen)`, `accept(Listen, Timeout)` | Waits for a connection |
| `send(Socket, Data)` | Sends an iolist |
| `recv(Socket, Length)`, `recv(Socket, Length, Timeout)` | Receives, in passive mode; `Length` 0 means whatever is available |
| `close(Socket)`, `shutdown(Socket, How)` | Closes |
| `controlling_process(Socket, Pid)` | Changes the owner |

### Options

| Option | Meaning |
|---|---|
| `binary`, `list` | Data as binaries, or as lists |
| `{active, false}` | Data is read with `recv` |
| `{active, true}` | Data arrives as messages `{tcp, Socket, Data}`, and `{tcp_closed, Socket}` |
| `{active, once}`, `{active, N}` | Messages for the next one, or next N, packets, then passive again |
| `{packet, raw}`, `{packet, 1 \| 2 \| 4}`, `{packet, line}`, `{packet, http_bin}` | How data is split: as it comes; by a length header; by lines; as HTTP requests and headers |
| `{reuseaddr, true}` | The port can be listened on again immediately after a restart |
| `{ip, Address}` | The address to bind to |
| `inet`, `inet6`, `{ipv6_v6only, false}` | The address family |
| `{fd, N}` | Uses the already open socket on file descriptor N |
| `{nodelay, true}`, `{keepalive, true}`, `{send_timeout, Ms}`, `{backlog, N}` | The usual socket options |

`{active, once}` is the usual choice for a server that must also receive other messages. Each packet arrives as a message, and the process requests the next with `inet:setopts(S, [{active, once}])` when it is ready.

### A socket handed over

A service on ROSLIN is given its listening sockets as file descriptors 3, 4 and so on. `gen_tcp:listen(0, [{fd, 3} | Options])` takes one. With `{fd, N}`, the port must be 0 and no `ip` option may be given. The family must match the socket's, which is `inet6` for one that the manager bound for the network. [Writing a service](../riscos/04-writing-a-service.md#its-ports) shows the whole procedure.

## UDP

```erlang
{ok, S} = gen_udp:open(5000, [binary, {active, false}]),
ok = gen_udp:send(S, {127, 0, 0, 1}, 5001, <<"ping">>),
{ok, {Addr, Port, Data}} = gen_udp:recv(S, 0, 1000),
gen_udp:close(S).
```

In active mode, packets arrive as `{udp, Socket, Address, Port, Data}`.

## The socket module

`socket` is a lower-level interface to Linux sockets, close to the C calls, for programs that need options `gen_tcp` does not offer. Most programs need only `gen_tcp` and `gen_udp`.

## TLS

The `ssl` application adds TLS to TCP. It uses OpenSSL, linked into `!Erlang`'s emulator, through `crypto` and `public_key`.

```erlang
{ok, _} = application:ensure_all_started(ssl),
CAs = "/roslin/Apps/!NetSurf/Resources/ca-bundle.txt",
{ok, S} = ssl:connect("example.org", 443,
                      [binary, {active, false}, {verify, verify_peer},
                       {cacertfile, CAs},
                       {server_name_indication, "example.org"}], 5000),
ok = ssl:send(S, "GET / HTTP/1.0\r\nHost: example.org\r\n\r\n"),
{ok, Data} = ssl:recv(S, 0, 5000),
ssl:close(S).
```

The certificate authorities that ROSLIN trusts are in the file named above, in PEM form. `public_key:cacerts_get()` looks in `/etc/ssl` and similar places, which a ROSLIN machine does not have, and raises `no_cacerts_found`. After `public_key:cacerts_load(CAs)` it returns the certificates of that file.

A TLS server uses `ssl:listen/2` with `{certfile, ...}` and `{keyfile, ...}`, then `ssl:transport_accept/1` and `ssl:handshake/1`.

## HTTP

The `inets` application has an HTTP client, `httpc`:

```erlang
{ok, _} = application:ensure_all_started([inets, ssl]),
CAs = "/roslin/Apps/!NetSurf/Resources/ca-bundle.txt",
{ok, {{_, 200, _}, Headers, Body}} =
    httpc:request(get, {"https://example.org/", []},
                  [{ssl, [{verify, verify_peer}, {cacertfile, CAs}]}],
                  [{body_format, binary}]).
```

`inets` also has a small web server, `httpd`, and `ftp` and `tftp` are separate applications.

## Distribution

Erlang nodes talk to each other over TCP with their own protocol. On ROSLIN this is disabled unless requested; see [Distribution and \*ServiceShell](../riscos/05-distribution-and-service-shell.md).
