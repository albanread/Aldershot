# The service manager and the firewall: specification

The service manager, `roslin-services`, runs programs in the background
as services: each as a user of its own, in a cell, with the ports it asks
for, started again when it ends, with a log. The inbound firewall,
`roslin-fw`, refuses every inbound connection that no rule lets in, and
the manager opens a service's ports in it while the service runs. This
document states what each shall do, in EARS (section 3.1), one behaviour
to a requirement.

It sits under [K21, services, the firewall and the BEAM
runtimes](../../ROSLINSPEC/key/K21-services.md), which is the design and
states the requirements at a higher level (K21-Rnn).
docs/SERVICES.md is the longer account. Every
requirement here refines one of K21's, and says which, or covers a
behaviour K21 describes without a requirement.

Where the code does not keep a requirement today, section 8 says so. We
keep such a requirement, because it says what we want.

## 1. Scope

| part | source |
|---|---|
| the manager, its control socket and its client | `services/roslin-services.cpp` |
| the firewall | `netd/fw.c` |
| their start by roslin-init | `roslin_services_start()` and `roslin_firewall_start()` in `init/priv.c` |
| the local-network sets kept current | the firewall's part of `netd/netd.cpp` |

Out of scope, each to have a specification of its own or covered
elsewhere: the BEAM runtimes (`!Erlang`, `!Gleam`, `!Elixir`), the
shipped services (`!Hello`, `!Feeds`, `!DropBox`, `!Backup`,
`!Livebook`), `!Services`, the Task Manager's services tree, the `*`
commands, and cells themselves (`libriscos/cell.c`,
[M16](../../ROSLINSPEC/minor/M16-shared-libraries.md)).

## 2. Terms

| term | meaning |
|---|---|
| a description | a service's `!Service` (or `!Service,fff`) file: settings, one a line (K21 5.2) |
| a system service | one in the first folder of `$ROSLIN_SERVICES_DIRS` (`/roslin/Services`, shown as `System.Services`) |
| a Home service | one in a later folder (`/home/Services`, `Home.Services`) |
| STATE | the manager's state folder, `$ROSLIN_SERVICES_STATE` (`/home/.roslin/services`) |
| a quick end | an end not asked for, within 10 s of the start |
| a port opened by hand | one opened by the `open` request, not by a description |
| a client | a process connected to the control socket |
| the desktop's user | the user the desktop runs as: `$ROSLIN_DESKTOP_UID`, or 1000 when that is not set |
| allowed | said of a service in `Home.Services` whose present description the user has said yes to, by `start`, `boot NAME on` or `allow` |
| on, off | the firewall's state: its table loaded and checked, or not |

## 3. Conventions

### 3.1 EARS

| pattern | form |
|---|---|
| ubiquitous (U) | The \<system\> shall \<response\>. |
| event-driven (E) | When \<trigger\>, the \<system\> shall \<response\>. |
| state-driven (S) | While \<state\>, the \<system\> shall \<response\>. |
| unwanted behaviour (X) | If \<condition\>, then the \<system\> shall \<response\>. |
| optional feature (O) | Where \<feature is included\>, the \<system\> shall \<response\>. |

The \<system\> is the manager, the firewall (`roslin-fw`), roslin-init or
roslin-netd.

### 3.2 Numbers and traces

A requirement is numbered `SVC-Rnn`; a number is never reused for a
different requirement. The trace column names the K21 or HLD requirement
it refines, or "K21 n.n" for the section that describes the behaviour.

## 4. Decisions it meets

| id | in short |
|---|---|
| HLD-R22 | privileged programs hold only the capabilities they need |
| HLD-R23, HLD-R32 | a service runs in a cell, as a user of its own |
| HLD-R31 | inbound refused unless a rule lets it in; outbound not filtered |

## 5. Requirements

### 5.1 Starting the manager

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R01 | E | When `/roslin/bin/roslin-services` is executable and `/home` is writable, roslin-init shall start the manager after Wi-Fi is started. | K21 8.1 |
| SVC-R02 | U | roslin-init shall run the manager as root with only the capabilities of K21-R01, and with `no_new_privs`. | K21-R01, HLD-R22 |
| SVC-R03 | E | When the manager ends, roslin-init shall start it again after 2 s for the first five restarts and after 30 s for each later one. | K21 8.1 |
| SVC-R04 | S | While the machine is going down, roslin-init shall not start the manager again. | K21 8.1 |
| SVC-R05 | E | When there is no `/roslin/bin/roslin-fw`, roslin-init shall start the manager with `ROSLIN_FW` empty, so that it runs no firewall. | K21 8.1 |

### 5.2 Descriptions

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R10 | U | The manager shall read a description as one setting a line, `name value`, with `\|` beginning a comment, each line up to 1023 bytes. | K21 5.2 |
| SVC-R11 | X | If a description holds a setting the manager does not know, a value outside a setting's range or words, or no `run` line, then the manager shall refuse the whole description, record `line N:` and the reason in the service's log and `list`, and shall not run the service. | K21-R02 |
| SVC-R12 | X | If a Home service says `user desktop` or `listen ... kernel`, then the manager shall refuse its description. | K21-R05 |
| SVC-R13 | X | If a service says `writes Disc.NAME` or `writes Share.NAME` without `user desktop`, then the manager shall refuse its description. | K21-R05 |
| SVC-R14 | X | If a description names a port twice, `own` on a port that is not `machine`, `start connection` with no `listen`, or a `needs` of itself, then the manager shall refuse it. | K21 10 |
| SVC-R15 | E | When a system service and a Home service have the same name, the manager shall use the system's and ignore the Home one. | K21-R20 |
| SVC-R16 | E | When a service's folder or a file in its directory is made, written, moved or removed, the manager shall read the descriptions again. | K21 8.3 |
| SVC-R17 | E | When a running service's description changes, the manager shall stop it, and start it with the new description if it was wanted and, for a Home service, the new description is allowed. | K21 8.3, K21-R47 |
| SVC-R18 | E | When a service's directory has gone, the manager shall stop the service and forget it. | K21 8.3 |
| SVC-R143 | X | If a Home service whose `start` is `boot`, `desktop` or `connection` is not allowed, then the manager shall not start it by that rule, nor bind its ports, and shall log why. | K21-R47 |
| SVC-R144 | E | When a Home service is allowed, the manager shall keep the text of its description in `STATE/NAME/allowed`, and take the service as not allowed once the description differs from that. | K21-R47 |
| SVC-R19 | U | Every service in `System.Services` that ROSLIN ships shall say `start asked`, or `start kept` (!Backup and !Daybook). | K21-R38 |

### 5.3 Starting a service

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R20 | U | The manager shall run each service as a user of its own, numbered 20000 to 29999 and kept in `STATE/NAME/uid`, so that it is the same at every start; a system service that says `user desktop` shall run as the desktop's user. | K21-R03, HLD-R32 |
| SVC-R21 | X | If no user number from 20000 to 29999 is left, then the manager shall not start the service, and mark it failed with the reason. | K21 10 |
| SVC-R22 | U | The manager shall run each service in a cell with the system read-only, and with `/home`, `/state`, `/run`, `/root`, `/sys`, `/boot`, `/esp`, `/roslin/ssh`, `/roslin/install`, STATE and the control socket's folder hidden. | K21-R04, HLD-R23 |
| SVC-R145 | U | The manager shall run a service in a network of its own that holds only loopback, unless its description says `network on`, `distribution loopback` or `user desktop`, or has a `network`, `anywhere` or `own` port; `network off` shall give it a network of its own all the same, but not with `distribution loopback`. | K21-R48 |
| SVC-R23 | U | The manager shall show the service's `data` folder read-write, its own directory read-only, and the application that holds its program read-only. | K21 8.4 |
| SVC-R24 | U | The manager shall show each `reads` folder read-only and each `writes` folder read-write, owned as Home's owner. | K21 8.4 |
| SVC-R25 | X | If a `reads` or `writes` folder resolves to a place outside Home, is not a folder, is one of the system's own at Home's top, or is to be written and belongs to root, then the manager shall not start the service, and mark it failed with the reason. | K21-R06 |
| SVC-R142 | U | The manager shall make, give away and judge a `reads` or `writes` folder through descriptors, following no link, and the cell shall bind that same folder or not be made. | K21 8.4 |
| SVC-R26 | E | When a `writes` folder does not exist, the manager shall make it a folder at a time as Home's owner; when a `reads` folder does not exist, the manager shall leave it out and log so. | K21 8.4 |
| SVC-R27 | U | The manager shall set each of a service's processes' `RLIMIT_AS` to its `memory` (512M by default) and `RLIMIT_NOFILE` to its `files` (1024 by default). | K21 5.2 |
| SVC-R28 | U | The manager shall give a service `/dev/null` as descriptor 0, its log pipe as 1 and 2, its listening sockets from 3 in the order of its `listen` lines, then its notify descriptor, and the environment of K21 5.3. | K21 5.3 |
| SVC-R29 | U | The manager shall start a service in a process group of its own, with the cell bound to the manager's life, so that every service ends when the manager ends, however it ends. | K21 9 |
| SVC-R30 | E | When a service it `needs` is not running or listening, the manager shall hold the service waiting, say once what it waits for, and start it when that service is up. | K21-R14 |
| SVC-R31 | X | If a system service `needs` a Home service, or a `needs` names no service, or the needs form a loop, then the manager shall not start the service and shall say why. | K21-R14, 8.8 |
| SVC-R138 | U | The manager shall accept `keyring` in a system service's description alone, with a kind the keeper gives out, and shall start such a service with a connection from the keeper's `SERVICE` as the descriptor in `SERVICE_KEYRING`. | K21-R05 |
| SVC-R139 | X | If the keeper is not running, then the manager shall hold a service that says `keyring` waiting, with its sockets open, for 30 s, and then start it without. | K21-R05 |
| SVC-R140 | E | When `boot NAME on` is sent for a service whose rule is `asked` or `kept`, the manager shall keep it in the service's state folder and start the service at each of its own starts until `boot NAME off`. | K21 5.4 |
| SVC-R150 | E | When `start` or `restart` is sent for a service whose rule is `kept`, the manager shall also do as for `boot NAME on`; when `stop` is sent for it, as for `boot NAME off`. | K21 5.4 |
| SVC-R151 | E | When the manager first reads a system service whose rule is `kept` and for which no choice is on record, it shall take the last start or stop by the user in the service's log for the choice, and keep it. | K21 8.3 |
| SVC-R32 | U | A service that stops shall not stop the services that need it. | K21 8.8 |

### 5.4 Ports

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R40 | U | The manager shall bind each `listen` port that is neither `kernel` nor `own` itself, with `SO_REUSEADDR`: a `machine` port on 127.0.0.1 alone, a `network` or `anywhere` port on `::` with `IPV6_V6ONLY` off. | K21-R07 |
| SVC-R41 | U | The manager shall keep a service's listening sockets open from its start until it is stopped, fails, is refused or is removed, so that a connection made while it starts again waits in the queue. | K21-R08 |
| SVC-R42 | E | When it holds a `network` or `anywhere` port's socket, or the description names a `kernel` port, the manager shall open the port in the firewall; when it closes the socket, it shall close the port. | K21-R09 |
| SVC-R43 | X | If the firewall cannot open a port, then the manager shall log `not done (no firewall loaded)` and run the service. | K21 10 |
| SVC-R44 | E | When a service with an `own` port says `READY`, the manager shall stop it unless each `own` port is in the LISTEN state on 127.0.0.1 or ::1 alone, owned by the service's user. | K21-R10 |
| SVC-R45 | E | When a `start connection` service is listening and a connection arrives on one of its sockets, the manager shall start it. | K21 5.2 |
| SVC-R46 | U | The manager shall keep each port opened by hand in `STATE/hand-ports`, written as a new file and renamed, and open it again in the firewall at each start. | K21-R30 |
| SVC-R137 | U | For `listen unix desktop` the manager shall make a Unix stream socket `unix/NAME` in the control socket's folder, in a folder of mode 0750 and itself of mode 0660, both root's and group 113's, hand it over as it does a port, and remove it when the service is stopped. | K21-R07 |
| SVC-R146 | E | When `reopen` is sent, the manager shall open again in the firewall every port it holds open, a service's or one opened by hand. | K21-R43 |
| SVC-R47 | X | If a `close` names a port that was not opened by hand, then the manager shall refuse it with an error. | K21-R30 |

### 5.5 The lifecycle

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R50 | E | When a service's porter ends, the manager shall send `SIGKILL` to its process group, forget its login, log the rest of its output, and log how it ended and after how long. | K21 8.6 |
| SVC-R51 | E | When an end was asked for (a stop, a restart, a changed description), the manager shall set the count of quick ends to 0, and start the service again at once only if it is still wanted. | K21 8.6 |
| SVC-R52 | E | When an end was not asked for and the service's `restart` rule says not to start it again, the manager shall stop it and close its ports. | K21 8.6 |
| SVC-R53 | E | When an end was not asked for and is a quick end, the manager shall wait 1, 2, 4 and 8 s before the first four starts in a row, 60 s before the fifth to ninth, and mark it failed and close its ports at the tenth. | K21-R11 |
| SVC-R147 | E | When a `start connection` service is to be started again after an end not asked for, the manager shall listen on its sockets and start it at the next connection, without a wait. | K21 8.6 |
| SVC-R54 | E | When an end was not asked for after a run of 10 s or more, the manager shall set the count of quick ends to 0. | K21 8.6 |
| SVC-R55 | S | While a service is failed, the manager shall start it only on a `start` or `restart`, each of which sets its count of quick ends to 0. | K21 8.6.1 |
| SVC-R56 | E | When a service is to stop, the manager shall send its `stop` signal (`SIGTERM` or `SIGINT`) to its process group, and `SIGKILL` to the group if it has not ended within `stopwait`. | K21-R12 |
| SVC-R57 | X | If a `ready notify` service has not written `READY` within `startwait`, then the manager shall kill it and log `not ready in N s`. | K21-R13 |
| SVC-R58 | E | When the manager receives `SIGTERM` or `SIGINT`, it shall stop every service, kill those left after 12 s, close every port and remove its socket. | K21-R21 |
| SVC-R59 | U | The manager's waits shall be measured on a clock that does not go back. | K21 9 |

### 5.6 Notify, status and login

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R60 | E | When a `starting` service writes `READY` anywhere in its notify pipe, the manager shall check its `own` ports and make it `running`, or stop it. | K21 8.10 |
| SVC-R61 | E | When a service writes `STATUS=TEXT`, the manager shall keep the text, without control characters and cut to 200 bytes, as what it last said. | K21 5.3 |
| SVC-R62 | E | When a service writes `LOGIN=SECRET`, the manager shall keep the secret in memory only, cut to 256 bytes, give it to `login NAME`, and forget it when the program ends. | K21 5.3 |
| SVC-R63 | U | The manager shall never write a service's `LOGIN=` secret, or the value of a `token=`, to a log or a file, whatever its length. | K21-R16 |
| SVC-R64 | U | The manager shall keep at most 1024 bytes of a notify line not yet ended. | K21 8.10 |

### 5.7 Logs

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R70 | U | The manager shall write each line of a service's output to `STATE/NAME/log`, with the local time before it, in parts of at most 4096 bytes. | K21 8.11 |
| SVC-R71 | E | When a service's log is over 1 MiB, the manager shall rename it to `log.1`, replacing the older one, before it writes again. | K21 8.11 |
| SVC-R72 | U | The manager shall begin its own lines in a service's log with `[roslin-services]`. | K21 8.11 |

### 5.8 Discs and shares

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R80 | S | While none of the discs or shares a service writes is mounted, the manager shall hold it waiting, and say once which it waits for. | K21-R17 |
| SVC-R81 | E | When a disc a running service was given stops being a mount or is on another device, the manager shall stop the service. | K21-R17 |
| SVC-R82 | E | When another of a running service's discs appears, the manager shall stop it and start it again with that disc too. | K21 8.9 |
| SVC-R83 | E | When it is asked to `release Disc.NAME` or `Share.NAME`, the manager shall stop the services that write it, and not start any on it again until it has seen it gone. | K21-R18 |

### 5.9 The control socket

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R90 | U | The manager shall listen on `$ROSLIN_SERVICES_SOCK` (`/run/roslin/services/sock`), a Unix stream socket of mode 0660 and group 113, in a folder of mode 0750 owned by root and group 113. | K21-R15 |
| SVC-R91 | U | The manager shall check a client's user with `SO_PEERCRED` before it reads anything, and answer only user 0, the desktop's user and its own user. | K21-R15 |
| SVC-R92 | X | If a client of another user connects, then the manager shall answer `error not allowed` and close the connection. | K21 10 |
| SVC-R93 | X | If a client sends no line within 2 s, then the manager shall close the connection without answering. | K21 5.4 |
| SVC-R94 | U | The manager shall answer each request with its lines, then a line holding `.`, and close the connection; an error shall be a line beginning `error `. | K21 5.4 |
| SVC-R95 | X | If a request other than `list`, `usage`, `reload`, `remote`, `firewall`, `reopen`, `open`, `close`, `release` and `log` names a service whose description was refused, then the manager shall refuse it with the reason. | K21 5.4 |
| SVC-R96 | E | When `ask NAME WORD` is sent with a WORD of 1 to 32 small letters, the manager shall append WORD as a line to the service's `data/Asked`. | K21 5.4 |
| SVC-R141 | E | When `remote` is sent, the manager shall answer with the text of `/run/roslin/remote`; when `remote on` or `remote off` is sent, it shall put the word in `/run/roslin/remote.ask` for roslin-init. | K21 5.4 |
| SVC-R97 | U | The client shall exit with 0, with 1 when the answer is an error, and with 2 when the manager is not running or the command is not one it knows. | K21 5.5 |

### 5.10 Erlang distribution

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R100 | O | Where a description says `distribution loopback`, the manager shall give the service a node on 127.0.0.1 alone, with no epmd, at a free loopback port. | K21-R19 |
| SVC-R101 | O | Where a description says `distribution loopback`, the manager shall read the cookie from `data/.erlang.cookie` or make one of 20 capital letters from `getrandom()`, written with `O_EXCL` and `O_NOFOLLOW`, mode 0400, owned by the service's user. | K21-R19 |
| SVC-R102 | X | If there is no free port or no cookie, then the manager shall start the service without distribution and log so. | K21 8.13 |
| SVC-R103 | U | The manager shall give no service distribution unless its description says `distribution loopback`. | K21-R19 |

### 5.11 The firewall at boot

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R110 | U | roslin-init shall load the firewall before it starts the control shell and the DHCP client, while only loopback is up. | K21-R22 |
| SVC-R111 | U | roslin-init shall run `roslin-fw` with `CAP_NET_ADMIN` alone. | K21-R23, HLD-R22 |
| SVC-R112 | O | Where `roslin.nofw` is given, `/home/.roslin/firewall-off` exists or there is no `/roslin/bin/roslin-fw`, roslin-init shall not load the firewall, shall write `off: WHY`, and shall say in capitals that the machine is open to the network. | K21-R32 |
| SVC-R113 | X | If `roslin-fw boot` runs for more than 30 s, then roslin-init shall kill it, run `roslin-fw off` for up to 15 s, and write the reason. | K21-R26 |
| SVC-R114 | U | roslin-init shall bring the network up whether the firewall loaded or not. | K21-R26 |
| SVC-R148 | E | When the control shell is turned on or off, roslin-init shall load the firewall again with or without the shell's rule, and send the manager `reopen`; if the mark `firewall-off` is there by then, it shall take the table off instead. | K21 8.15 |
| SVC-R149 | E | When the first IPv4 address comes within 10 minutes of the load, roslin-init shall put the local network in the firewall's sets with `roslin-fw local`. | K21 8.15 |
| SVC-R115 | E | When it loads the ruleset, the firewall shall make the table and delete it first, so that a reload replaces an old table whole, and load it with one `nft -f -`. | K21 8.15 |
| SVC-R116 | U | The ruleset's input and forward chains shall have the policy drop, and it shall have no output chain. | K21-R24, HLD-R31 |
| SVC-R117 | U | The input chain shall let in only what K21 8.15's table lists, in that order: loopback, replies, DHCP, the ICMP and ICMPv6 types named, mDNS from the local network, the control shell when asked, and the open ports' sets. | K21 8.15 |
| SVC-R118 | E | When the ruleset has loaded, the firewall shall list the input chain and check that each named rule (`roslin: loopback`, `replies`, `dhcp`, `icmp`, `mdns`, and `control shell` with `--ssh`) and the drop policy are there. | K21-R25 |
| SVC-R119 | X | If `nft` is missing, the ruleset does not load within `$ROSLIN_FW_TIMEOUT` (10 s), it cannot be read back, or the read-back lacks a named rule or the drop policy, then `roslin-fw boot` shall take its table off whole, write `off:` and the reason in its status file, say so in capitals and exit with 1. | K21-R25 |
| SVC-R120 | X | If the table cannot be taken off, then the firewall shall add `(and the table would not come off)` to the reason. | K21 10 |
| SVC-R121 | U | The firewall shall let the control shell's port in only from `local4` and `local6`. | K21-R28 |
| SVC-R122 | U | The firewall shall log a refused packet at most once a second on average, with a burst of 5, under the prefix `roslin-fw refused: `, and drop broadcast and multicast packets that no rule lets in without a line in the log. | K21-R31, K21-R44 |
| SVC-R123 | U | The firewall shall answer refused TCP from the local network with a reset, and drop everything else refused. | K21 8.15 |
| SVC-R124 | U | The firewall shall write its status file as a new file renamed into place. | K21 5.7 |
| SVC-R125 | U | The firewall shall wait for `nft` on a pidfd, so that a timer slack inherited from its caller cannot stretch the wait. | K21 8.15 |

### 5.12 The firewall after boot

| id | pat. | requirement | trace |
|---|---|---|---|
| SVC-R130 | U | After boot, the firewall shall change only the elements of the ruleset's sets, never its rules. | K21-R27 |
| SVC-R131 | U | The firewall shall open a port, and make the local-network sets again, with one `nft -f -` each, so that the change is applied whole or not at all. | K21 5.6 |
| SVC-R132 | E | When a port is closed, the firewall shall remove it from both scopes' sets, and a port in neither shall not be an error. | K21 5.6 |
| SVC-R133 | E | When an interface's addresses change, roslin-netd shall make the local-network sets again 0.5 s after the burst of messages, and compare the addresses every 30 s for a change it did not hear of. | K21-R29 |
| SVC-R134 | S | While the firewall's status file does not begin `on`, roslin-netd shall not change the local-network sets. | K21-R29 |
| SVC-R135 | O | Where the firewall was loaded as a trial, it shall take its table off when the trial ends, unless `roslin-fw keep` has been run. | K21-R33 |
| SVC-R136 | O | Where the firewall was loaded as a trial, its keeper shall run in a session of its own, with no descriptor of its caller left open and its errors to `/dev/kmsg`. | K21 8.16 |

## 6. Interfaces

K21 holds them: a service directory and its description (5.1, 5.2), what a
running service is given (5.3), the control socket's requests (5.4), the
command lines of `roslin-services` and `roslin-fw` (5.5, 5.6), the
firewall's status file (5.7), files and places (5.14), configuration (11)
and limits (13).

## 7. Verification

The suites are rows of `tests/suites.tab`; K21 14 says what each does.

| suite | requirements |
|---|---|
| `fw-rules` | SVC-R117, SVC-R121 to SVC-R123, SVC-R130, SVC-R132 |
| `fw-boot` | SVC-R118, SVC-R119 |
| `fw-local` | SVC-R133, SVC-R146 |
| `svc-core` | SVC-R11, SVC-R16, SVC-R20, SVC-R29, SVC-R30, SVC-R40, SVC-R41, SVC-R45, SVC-R53, SVC-R140, SVC-R143, SVC-R145, SVC-R150, SVC-R151 |
| `svc-cell` | SVC-R20, SVC-R22 to SVC-R26 |
| `svc-desktop` | SVC-R46, SVC-R47 |
| `svc-gleam` | SVC-R100, SVC-R103 |
| `svc-backup`, `svc-backup-fat` | SVC-R12, SVC-R13, SVC-R80, SVC-R81, SVC-R83 |
| `svc-livebook` | SVC-R44, SVC-R57, SVC-R62, SVC-R63 |
| `svc-postbag` | SVC-R137 to SVC-R140 |

No automated test covers these, and each needs one: a short `LOGIN=`
secret printed by a service (SVC-R63); a client that sends its request in
two writes (SVC-R93, R94); the manager's restarts by roslin-init and their
back-off (SVC-R03, R04); the firewall's trial ending and `keep`
(SVC-R135); and a refused description of each kind in K21 10 (SVC-R11 to
R14).

## 8. Where the code does not yet keep a requirement

| requirement | what the code does |
|---|---|
| SVC-R63 | `unsecret()` replaces a service's login in its log lines only when the login is 8 bytes or longer, so a shorter secret that the service prints is written to its log in clear. (`token=` values are hidden whatever their length.) K21 8.11 describes the 8-byte rule; K21-R16 says never. Either a short `LOGIN=` should be refused, or every login hidden. |

## 9. Known limitations

K21 15 lists them. Those that bear on these requirements:

- The manager is one thread and runs `roslin-fw` on it, so a slow `nft`
  delays every client and every service's start.
- A client's request is read with one `read()`; a request sent in pieces
  may be cut short.
- Nothing going out is filtered (SVC-R116): a service can reach anything
  the machine can.

## 10. Related documents

- [K21](../../ROSLINSPEC/key/K21-services.md): the design.
- docs/SERVICES.md: the account.
- [init/spec.md](../init/spec.md): roslin-init, which starts both.
- [M16, shared libraries](../../ROSLINSPEC/minor/M16-shared-libraries.md): cells.
- [K17, netd and networking](../../ROSLINSPEC/key/K17-netd.md): roslin-netd and the removable discs.
