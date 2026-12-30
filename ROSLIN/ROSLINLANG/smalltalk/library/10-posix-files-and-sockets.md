# POSIX, files and sockets

The classes in this chapter are MACVM's on macOS. They are not in the world that `!Smalltalk` loads. On ROSLIN a program reads and writes files with `Box query:` (see [files and paths](../riscos/04-files-and-paths.md#reading-and-writing-files)), and it can call the C functions named below from methods of its own.

The world reaches the operating system through its foreign function interface (FFI). A method whose body is `<primitive: FFI function: #name ...>` calls the C function of that name. The world was written for macOS, so it passes macOS's numbers and structures. On ROSLIN the engine is a static Linux program, and it resolves each name in its own table. Where Linux and macOS agree the entry is the C library's function, and otherwise it is a wrapper that translates macOS's flags, structures and error numbers to Linux's and back. A name that is not in the table cannot be called, and its primitive fails.

The functions the table provides are `localtime_r`, `lseek`, `read`, `write`, `getenv`, `malloc`, `free`, `memcpy`, `memset`, `strlen`, `creat`, `getpid`, `listen`, `munmap`, `pipe`, `shutdown`, `unlink`, `__error`, `mmap`, `open`, `close`, `clock_gettime`, `dlopen`, `socket`, `socketpair`, `bind`, `connect`, `accept`, `getsockname`, `send`, `sendto`, `recv`, `recvfrom`, `setsockopt`, `getsockopt`, `getaddrinfo`, `freeaddrinfo`, `gai_strerror`, `inet_ntop`, `kqueue` and `kevent` (implemented with Linux's `epoll` and `eventfd`), and the Accelerate functions that [vectors and numeric arrays](11-vectors-and-numeric-arrays.md) use, implemented as plain loops.

Paths in these classes are Linux paths, not RISC OS ones, for example `/home/user/notes.txt` and not `HostFS::$.notes/txt`. [Files and paths](../riscos/04-files-and-paths.md) explains how the two relate and which to use.

## Files

```smalltalk
| path text |
path := '/tmp/greeting.txt'.
PosixFile spit: path contents: 'Hello from Smalltalk' , (String with: Character nl).
text := PosixFile slurp: path.
Transcript show: text.
PosixFile delete: path
```

### PosixFile

- Superclass: `Object`.
- Instance variables: `fd`.
- Class variables: `Scratch`.
- Defined in: `61_posix_io.mst`.

A `PosixFile` is an open file descriptor. The class side opens files and has the two whole-file helpers `slurp:` and `spit:contents:`. The flag constants are macOS's, and the engine translates them.

#### slurp:

```smalltalk
PosixFile slurp: aPath
```

Answers the whole file as a `String` of its bytes, or `nil` when the file cannot be opened.

#### spit:contents:

```smalltalk
PosixFile spit: aPath contents: aString
```

Creates the file, or empties it, writes the string's bytes, and answers the number of bytes written, or `nil` when the file cannot be created. A new file has the mode `8r644`.

#### openForRead:

```smalltalk
PosixFile openForRead: aPath
PosixFile createForWrite: aPath
PosixFile open: aPath flags: anInteger
```

Open a file and answer a `PosixFile`, or `nil`. Read it with `readAll`, write with `writeAll:`, and `close` it when done. Put the `close` in an `ensure:` block.

```smalltalk
| f |
f := PosixFile createForWrite: '/tmp/log.txt'.
[ f writeAll: 'line one' , (String with: Character nl) ] ensure: [ f close ]
```

Class side of `PosixFile`:

| Message | What it does |
|---|---|
| `createForWrite: aPath` | Creates or truncates a file for writing, with mode `8r644`, and answers it, or `nil`. |
| `createForWrite: aPath mode: m` | Creates or truncates a file with the given mode. |
| `defaultMode` | Answers 420, which is `8r644`. |
| `delete: aPath` | Deletes the file and answers true if it succeeded. |
| `exists: aPath` | Answers true when the file can be opened for reading. |
| `oAppend` | Answers 8. |
| `oCreat` | Answers 512. |
| `oExcl` | Answers 2048. |
| `open: aPath flags: fl` | Opens the file with the flags and answers it, or `nil`. |
| `openForRead: aPath` | Opens the file for reading and answers it, or `nil`. |
| `oRdOnly` | Answers 0. |
| `oRdWr` | Answers 2. |
| `oTrunc` | Answers 1024. |
| `oWrOnly` | Answers 1. |
| `seekCur` | Answers 1. |
| `seekEnd` | Answers 2. |
| `seekSet` | Answers 0. |
| `slurp: aPath` | Answers the whole file as a `String`, or `nil` when it cannot be opened. |
| `spit: aPath contents: aString` | Writes the string as the whole file and answers the number of bytes written, or `nil`. |

Internal methods, used by the class itself: `cStringOf:into:`, `scratch`.

Instance side of `PosixFile`:

| Message | What it does |
|---|---|
| `close` | Closes the file. |
| `fd` | Answers the file descriptor. |
| `isOpen` | Answers true while the file is open. |
| `readAll` | Reads from the current position to the end and answers a `String`. |
| `readInto: aBuffer count: n` | Reads into a `NativeBuffer`. |
| `seekTo: off from: whence` | Moves the position and answers the new offset. |
| `sizeInBytes` | Answers the file's size. |
| `writeAll: aString` | Writes every byte of the string and answers the number written. |
| `writeFrom: aBuffer count: n` | Writes from a `NativeBuffer`. |

Internal methods, used by the class itself: `setFd:`.

### NativeBuffer

- Superclass: `Object`.
- Instance variables: `addr`, `alien`.
- Defined in: `61_posix_io.mst`, `61c_sockets.mst`.

A `NativeBuffer` is one page of 4096 bytes outside the Smalltalk heap, at an address that does not move. Pass its `address` to FFI calls that take a pointer. Offsets in its methods start at 0, as C's do.

Class side of `NativeBuffer`:

| Message | What it does |
|---|---|
| `page` | Answers a buffer of one 4096-byte page that the garbage collector does not move. |

Instance side of `NativeBuffer`:

| Message | What it does |
|---|---|
| `address` | Answers the page's address, for passing to C. |
| `byteAt: off` | Answers the byte at a 0-based offset. |
| `byteAt: off put: v` | Stores a byte at a 0-based offset. |
| `i64At: off` | Answers the signed 64-bit integer at a 0-based offset. |
| `i64At: off put: v` | Stores a signed 64-bit integer. |
| `keventAt: off ident: fd filter: filt flags: fl` | Writes a kevent record. |
| `keventAt: off ident: fd filter: filt flags: fl fflags: ff` | Writes a kevent record with filter flags. |
| `keventDataAt: off` | Reads a kevent record's data. |
| `keventFilterAt: off` | Reads a kevent record's filter. |
| `keventFlagsAt: off` | Reads a kevent record's flags. |
| `keventIdentAt: off` | Reads a kevent record's identifier. |
| `sockaddrInAddr: a b: b c: c d: d port: port at: off` | Writes an IPv4 socket address. |
| `sockaddrInLoopbackAt: off port: port` | Writes the IPv4 socket address of 127.0.0.1 and a port. |
| `sockaddrInOctetsAt: off` | Answers the four octets of an IPv4 socket address. |
| `sockaddrInPortAt: off` | Answers the port of an IPv4 socket address. |
| `timespecAt: off ms: ms` | Writes a timespec of the given milliseconds. |
| `u16At: off` | Answers the unsigned 16-bit integer at an offset. |
| `u16At: off put: v` | Stores an unsigned 16-bit integer. |
| `u32At: off` | Answers the unsigned 32-bit integer at an offset. |
| `u32At: off put: v` | Stores an unsigned 32-bit integer. |
| `zero: nBytes at: off` | Zeroes n bytes from an offset. |

Internal methods, used by the class itself: `initPage`.

### Posix

- Superclass: `Object`.
- Class variables: `Scratch`.
- Defined in: `61_posix_io.mst`, `61a_accelerate.mst`, `61c_sockets.mst`, `75_dns.mst`.

`Posix`'s class side contains the raw bindings, one method for each C function, and the constants they need, in macOS's numbering. The methods answer what the C function answers, which is usually a descriptor or a count, or -1 on failure, when `Posix errno` gives the reason.

Class side of `Posix`:

| Message | What it does |
|---|---|
| `accept: fd addr: sa lenPtr: lp` | Calls `accept`. Answers the new descriptor, or -1. |
| `acceptOn: fd` | Accepts a connection on a listening socket, ignoring the peer's address. |
| `afInet` | Answers 2, `AF_INET`. |
| `bind: fd addr: sa len: l` | Calls `bind`. |
| `boundPortOf: fd` | Answers the local port a socket is bound to. |
| `close: fd` | Calls `close` on a descriptor. |
| `connect: fd addr: sa len: l` | Calls `connect`. |
| `creatPath: pathAddr mode: m` | Calls `creat` with the address of a C string. |
| `errno` | Answers the last error number, in Darwin's numbering. |
| `freeaddrinfo: ai` | Calls `freeaddrinfo`. |
| `gaiStrerror: code` | Calls `gai_strerror` and answers the address of its text. |
| `getaddrinfoNode: node service: serv hints: hints result: resPtr` | Calls `getaddrinfo`. |
| `getsockname: fd addr: sa lenPtr: lp` | Calls `getsockname`. |
| `getsockoptFd: fd level: l name: nm val: v lenPtr: vlp` | Calls `getsockopt`. |
| `inetNtop: family src: srcAddr dst: dstAddr size: n` | Calls `inet_ntop`. |
| `ipprotoIp` | Answers 0, `IPPROTO_IP`. |
| `ipprotoTcp` | Answers 6, `IPPROTO_TCP`. |
| `ipTtl` | Answers 4, `IP_TTL`. |
| `keventKq: kq changes: cl nChanges: nc events: ev nEvents: ne timeout: ts` | Calls `kevent`. On ROSLIN it is implemented with `epoll`. |
| `kqueue` | Calls `kqueue`. On ROSLIN it is implemented with `epoll` and `eventfd`. |
| `listen: fd backlog: b` | Calls `listen`. |
| `lseekFd: fd offset: off whence: w` | Calls `lseek`. |
| `mmapAddr: a length: l prot: pr flags: f fd: fd offset: o` | Calls `mmap`. |
| `mmapPage` | Maps one anonymous page of 4096 bytes and answers its address. |
| `munmapAddr: a length: l` | Calls `munmap`. |
| `openPath: pathAddr flags: fl` | Calls `open` with the address of a C string. |
| `pipeInto: fdsAddr` | Calls `pipe`. |
| `protoIcmp` | Answers 1. |
| `protoTcp` | Answers 6. |
| `protoUdp` | Answers 17. |
| `read: fd into: bufAddr count: n` | Calls `read`. |
| `recvFd: fd buf: b len: n flags: f` | Calls `recv`. |
| `recvfromFd: fd buf: b len: n flags: f addr: a addrLenPtr: alp` | Calls `recvfrom`. |
| `sendFd: fd buf: b len: n flags: f` | Calls `send`. |
| `sendtoFd: fd buf: b len: n flags: f addr: a addrLen: al` | Calls `sendto`. |
| `setsockoptFd: fd level: l name: nm val: v len: vl` | Calls `setsockopt`. |
| `shutdownFd: fd how: h` | Calls `shutdown`, where 0 is read, 1 is write and 2 is both. |
| `soBroadcast` | Answers 32, `SO_BROADCAST`. |
| `sockDgram` | Answers 2, `SOCK_DGRAM`. |
| `socketDomain: d type: t protocol: p` | Calls `socket`. |
| `socketpairDomain: d type: t protocol: p into: svAddr` | Calls `socketpair`. |
| `sockRaw` | Answers 3, `SOCK_RAW`. |
| `sockStream` | Answers 1, `SOCK_STREAM`. |
| `solSocket` | Answers 65535, `SOL_SOCKET`. |
| `soRcvbuf` | Answers 4098, `SO_RCVBUF`. |
| `soReuseaddr` | Answers 4, `SO_REUSEADDR`. |
| `soReuseport` | Answers 512, `SO_REUSEPORT`. |
| `soSndbuf` | Answers 4097, `SO_SNDBUF`. |
| `tcpConnectLoopback: port` | Connects a TCP socket to a port on 127.0.0.1 and answers the descriptor, or a negative number. |
| `tcpListenLoopback: backlog` | Creates a TCP socket listening on 127.0.0.1 on a port the kernel chooses. |
| `tcpNodelay` | Answers 1, `TCP_NODELAY`. |
| `tcpSocket` | Answers a new TCP socket's descriptor. |
| `unlinkPath: pathAddr` | Calls `unlink` with the address of a C string. |
| `write: fd from: bufAddr count: n` | Calls `write`. |

Internal methods, used by the class itself: `errnoAddress`, `scratch`.

### Kqueue

- Superclass: `Object`.
- Instance variables: `kq`, `buf`.
- Defined in: `61_posix_io.mst`.

A `Kqueue` watches file descriptors until they are ready to read or write. The calls are macOS's `kqueue` and `kevent`, which the engine implements with `epoll` on ROSLIN.

Class side of `Kqueue`:

| Message | What it does |
|---|---|
| `new` | Answers a new readiness watcher. |
| `onFd: anFd` | Answers a watcher on an existing descriptor. |

Instance side of `Kqueue`:

| Message | What it does |
|---|---|
| `close` | Closes the watcher. |
| `fd` | Answers its descriptor. |
| `pollForever` | Waits with no time limit and answers the events. |
| `pollMs: ms` | Waits up to the given milliseconds and answers an `Array` of events, each `{ident. filter. data. flags}`. |
| `registerUserEvent` | Registers the user event that `triggerUserEvent` fires. |
| `triggerUserEvent` | Ends a wait from elsewhere. |
| `unwatchRead: fd` | Stops watching a descriptor for reading. |
| `unwatchWrite: fd` | Stops watching a descriptor for writing. |
| `watchRead: fd` | Watches a descriptor for data to read. |
| `watchWrite: fd` | Watches a descriptor for room to write. |

Internal methods, used by the class itself: `buffer`, `change:filter:flags:`, `change:filter:flags:fflags:`, `init`, `initOnFd:`, `pollTimeoutPtr:`.

## Networks

```smalltalk
| s reply |
s := UdpSocket boundToLoopback.
s sendTo: InetAddress loopback port: s localPort data: 'ping'.
reply := s receive.
Transcript showCr: (reply at: 1).
s close
```

A blocking `receive` or `connectTo:port:` waits, and the engine handles no window events while it waits. Use them for short exchanges.

### InetAddress

- Superclass: `Object`.
- Instance variables: `a`, `b`, `c`, `d`.
- Defined in: `61c_sockets.mst`.

An IPv4 address of four octets.

Class side of `InetAddress`:

| Message | What it does |
|---|---|
| `a: aa b: bb c: cc d: dd` | Answers the address of four octets. |
| `any` | Answers 0.0.0.0. |
| `fromOctets: anArray` | Answers the address of an array of four octets. |
| `fromString: aString` | Answers the address of a dotted quad such as `'192.0.2.10'`, or `nil`. |
| `loopback` | Answers 127.0.0.1. |

Instance side of `InetAddress`:

| Message | What it does |
|---|---|
| `= other` | Answers true for the same address. |
| `a` | Answers the first octet. |
| `b` | Answers the second octet. |
| `c` | Answers the third octet. |
| `d` | Answers the fourth octet. |
| `hash` | Answers the address as one integer. |
| `octets` | Answers the four octets. |
| `packInto: buf port: port at: off` | Writes the address and a port as a socket address into a `NativeBuffer`. |
| `printOn: aStream` | Writes the dotted quad. |

Internal methods, used by the class itself: `setA:b:c:d:`.

### Socket

- Superclass: `Object`.
- Instance variables: `fd`, `buf`, `io`.
- Defined in: `61c_sockets.mst`.

A `Socket` is a BSD socket of any domain, type and protocol. Each socket has a `NativeBuffer` for its addresses and data. `send:` and `sendTo:port:data:` take the bytes of a string, and the receiving methods answer strings.

Class side of `Socket`:

| Message | What it does |
|---|---|
| `domain: d type: t protocol: p` | Answers a socket of any domain, type and protocol. |
| `onFd: anFd` | Answers a socket on an open descriptor. |
| `rawInetProtocol: p` | Answers a raw IPv4 socket. It needs privileges that a ROSLIN program does not have. |

Instance side of `Socket`:

| Message | What it does |
|---|---|
| `bindTo: anInetAddress port: port` | Binds the socket to an address and port. |
| `buffer` | Answers the socket's `NativeBuffer`. |
| `close` | Closes the socket. |
| `connectTo: anInetAddress port: port` | Connects to an address and port. |
| `fd` | Answers the descriptor. |
| `isOpen` | Answers true while the socket is open. |
| `localPort` | Answers the local port, after a bind to port 0. |
| `optionLevel: level name: name` | Answers a socket option's integer value. |
| `printOn: aStream` | Writes the class name and the descriptor. |
| `receive` | Receives one datagram and answers `{bytes. address. port}`. |
| `receiveBufferSize: n` | Sets `SO_RCVBUF`. |
| `receiveUpTo: max` | Receives up to n bytes, at most 3072, and answers them as a `String`. |
| `reuseAddress: aBoolean` | Sets `SO_REUSEADDR`. |
| `send: aString` | Sends the string's bytes on a connected socket. |
| `sendTo: anInetAddress port: port data: aString` | Sends a datagram to an address and port. |
| `setOption: level name: name to: anInt` | Sets a socket option to an integer. |
| `shutdown: how` | Shuts down reading (0), writing (1) or both (2). |
| `unwatchFrom: iow` | Stops an `IoWorker` watching the socket. |
| `via: iow onPacket: aBlock` | Has an `IoWorker` call the block with each datagram. |

Internal methods, used by the class itself: `option:level:name:put:`, `setFd:`.

### UdpSocket

- Superclass: `Socket`.
- Defined in: `61c_sockets.mst`.

A datagram socket for IPv4.

Class side of `UdpSocket`:

| Message | What it does |
|---|---|
| `boundToLoopback` | Answers a UDP socket bound to 127.0.0.1 on a port the kernel chooses. |
| `new` | Answers an unbound UDP socket. |

### IcmpSocket

- Superclass: `Socket`.
- Defined in: `61c_sockets.mst`.

An ICMP datagram socket, the kind an unprivileged program can use to ping. On Linux, such a socket needs the system's `net.ipv4.ping_group_range` setting to include the program's group. Otherwise, opening it fails.

Class side of `IcmpSocket`:

| Message | What it does |
|---|---|
| `echoReplyType` | Answers 0. |
| `echoRequestType` | Answers 8. |
| `new` | Answers an unprivileged ICMP datagram socket. |

Instance side of `IcmpSocket`:

| Message | What it does |
|---|---|
| `receiveReply` | Waits for one reply and answers its contents. |
| `sendEchoTo: anInetAddress id: id seq: seq` | Sends one echo request. |
| `via: iow onReply: aBlock` | Has an `IoWorker` call the block with each reply. |

Internal methods, used by the class itself: `buildEchoId:seq:`, `checksumAt:len:`.

### Ping

- Superclass: `Object`.
- Instance variables: `sock`, `addr`, `sent`, `received`, `totalRtt`, `replies`, `sendAt`, `tick`.
- Defined in: `61d_ping.mst`.

A ping written in Smalltalk on `IcmpSocket`. `Ping host: '127.0.0.1'` sends four echo requests and writes each reply's time and a summary to the Transcript.

Class side of `Ping`:

| Message | What it does |
|---|---|
| `host: aString` | Pings the host four times, waiting for each reply, and writes the results to the Transcript. |
| `host: aString count: n` | Pings the host the given number of times. |
| `loopback` | Pings 127.0.0.1 four times. |
| `via: iow host: aString count: n` | Pings through an `IoWorker`, without waiting. |

Instance side of `Ping`:

Internal methods, used by the class itself: `blockingPingSeq:`, `open`, `prepareHost:`, `reportSeq:rtt:`, `runBlockingHost:count:`, `runVia:host:count:`, `summary`.

### Dns

- Superclass: `Object`.
- Class variables: `Scratch`.
- Defined in: `75_dns.mst`.

Name lookup through `getaddrinfo`. `Dns blockingResolve: 'localhost'` answers an `Array` of addresses as text, such as `#('127.0.0.1')`, or the array `{#dnsError. code. message}`. It waits for the answer.

Class side of `Dns`:

| Message | What it does |
|---|---|
| `blockingResolve: hostString` | Answers an `Array` of the host's addresses as text, or `{#dnsError. code. message}`. |
| `isErrorShape: r` | Answers true for the failure array `blockingResolve:` answers. |
| `stringFromAddress: addr max: n` | Answers the C string at an address. |

Internal methods, used by the class itself: `ntop:src:into:`, `scratch`, `u32Of:at:`, `u64Of:at:`.

## Classes that need worker virtual machines

These classes run their work in a second virtual machine, a worker (see [workers](12-workers.md)). The `!Smalltalk` engine does not start workers, so `IoWorker spawn` and the services built on it do not work there.

### IoWorker

- Superclass: `Object`.
- Instance variables: `worker`, `kq`, `readHandlers`, `acceptHandlers`, `datagramHandlers`, `pumping`.
- Class variables: `Kq`, `Buf`, `Accepting`, `Datagrams`.
- Defined in: `62_ioworker.mst`.

A worker that watches many descriptors and sends their data back as messages.

Class side of `IoWorker`: `bootSourceOnKq:`, `drain:`, `drainAccepts:into:`, `drainData:`, `drainDatagram:`, `handle:`, `pump:`, `serveOnKq:`, `spawn`, `unwatchAcceptFd:`, `unwatchDatagramFd:`, `unwatchReadFd:`, `watchAcceptFd:`, `watchDatagramFd:`, `watchReadFd:`.

Instance side of `IoWorker`: `deliver:`, `poke`, `pumpOnce:`, `rebindAfterRestart:`, `setWorker:kqueue:`, `startPumping`, `startPumping:`, `stopPumping`, `terminate`, `unwatchAccept:`, `unwatchDatagram:`, `unwatchRead:`, `watchAccept:onConnection:`, `watchDatagram:onPacket:`, `watchRead:onData:`, `worker`.

### IoStream

- Superclass: `Object`.
- Instance variables: `io`, `fd`, `inBuf`, `eof`, `pending`, `servicing`.
- Class variables: `Scratch`.
- Defined in: `62a_iostreams.mst`.

A buffered reader and writer over a descriptor that an `IoWorker` watches, with continuations in place of blocking reads.

Class side of `IoStream`: `connectLoopback:on:`, `on:fd:`, `scratch`.

Instance side of `IoStream`: `atEnd`, `buffered`, `close`, `deliverData:eof:`, `eachLineDo:`, `fd`, `fireHead`, `headSatisfiable`, `lfIndex`, `nextCount:do:`, `nextLineDo:`, `service`, `setIo:fd:`, `takeAll`, `takeCount:`, `takeLine`, `upToEndDo:`, `write:`, `writeLine:`.

### TcpListener

- Superclass: `Object`.
- Instance variables: `io`, `fd`, `port`.
- Defined in: `62a_iostreams.mst`.

A TCP listener on 127.0.0.1 that hands each connection to a block as an `IoStream`.

Class side of `TcpListener`: `on:backlog:`.

Instance side of `TcpListener`: `close`, `fd`, `onConnection:`, `port`, `setIo:fd:`.

### DnsService

- Superclass: `Object`.
- Class variables: `Sup`.
- Defined in: `75_dns.mst`.

Name lookup in a supervised worker, with a time limit.

Class side of `DnsService`: `defaultTimeoutMs`, `ensureStarted`, `resolve:onReply:`, `resolve:timeoutMs:onReply:onError:`, `stop`.
