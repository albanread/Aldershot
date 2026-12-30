# Linux calls

Every ROSLIN program is a Linux process, so the system's own interfaces, POSIX's and Linux's, are available to it through musl: files by descriptor, directories, processes, threads, sockets, waiting on several things at once, shared memory and the clock. This chapter describes those a C or C++ program uses most, with what differs on a ROSLIN machine.

## Files and directories

`stdio.h`'s streams are built on *file descriptors*, small integers that the kernel assigns to each open file, pipe, socket or terminal. 0, 1 and 2 are standard input, output and error.

| Call | Does |
|---|---|
| `int open(const char *path, int flags, mode_t mode)` | Opens: `O_RDONLY`, `O_WRONLY`, `O_RDWR`, with `O_CREAT`, `O_TRUNC`, `O_APPEND`, `O_EXCL`, `O_CLOEXEC` |
| `ssize_t read(int fd, void *buf, size_t n)`, `write` | Reads, writes; may transfer fewer bytes than asked |
| `int close(int fd)` | Closes |
| `off_t lseek(int fd, off_t off, int whence)` | Moves |
| `int stat(const char *path, struct stat *st)`, `fstat`, `lstat` | Size (`st_size`), kind (`S_ISDIR(st_mode)`), times (`st_mtim`), owner |
| `int mkdir(const char *path, mode_t mode)`, `rmdir` | Creates, removes a directory |
| `int unlink(const char *path)`, `rename(from, to)` | Deletes, renames a file |
| `int chdir(const char *path)`, `char *getcwd(char *buf, size_t n)` | The working directory |
| `int access(const char *path, int mode)` | Whether it exists (`F_OK`), or may be read (`R_OK`) or written (`W_OK`) |
| `DIR *opendir(path)`, `struct dirent *readdir(DIR *)`, `closedir` | Lists a directory |
| `int nftw(path, fn, depth, flags)` | Walks a tree of directories |
| `int fsync(int fd)` | Writes the file's data to the disc now |

A RISC OS file type is in the file's Linux name (`Notes,fff`), so `readdir` sees the suffix. `ro_leaf_name()` and `ro_file_type()` return the desktop's view (see [Files, names and types](../riscos/03-files-names-and-types.md)). Paths are Linux paths, and the user's home is `$HOME`.

A program that writes a document should write it to a new file and rename that over the old one, so that a failure part way through leaves the old one intact:

```c
#include <stdio.h>

/* Writes text to path safely: a new file, then renamed over the old. */
int save_whole(const char *path, const char *text)
{
    char tmp[1024];
    snprintf(tmp, sizeof tmp, "%s.new", path);
    FILE *f = fopen(tmp, "w");
    if (!f) return -1;
    int ok = fputs(text, f) >= 0;
    if (fclose(f) != 0) ok = 0;
    if (!ok || rename(tmp, path) != 0) { remove(tmp); return -1; }
    return 0;
}
```

## Running other programs

`system()` and `popen()` pass their command to `/bin/sh`, which is busybox's on an installed machine. Do not depend on it. Start a program directly instead:

```c
#include <spawn.h>
#include <stdio.h>
#include <sys/wait.h>

extern char **environ;

int main(void)
{
    char *argv[] = {"/roslin/sdk/usr/bin/clang", "--version", NULL};
    pid_t pid;
    int e = posix_spawn(&pid, argv[0], NULL, NULL, argv, environ);
    if (e != 0) { fprintf(stderr, "cannot start: %d\n", e); return 1; }
    int status;
    waitpid(pid, &status, 0);
    if (WIFEXITED(status)) printf("it ended with status %d\n", WEXITSTATUS(status));
    return 0;
}
```

`posix_spawnp` searches `PATH` for the program. To read a program's output, give it a pipe as its standard output with `posix_spawn_file_actions_adddup2`, or use `fork()`, `pipe()`, `dup2()` and `execv()` as on any Unix. A `*` command, such as `*Filer_OpenDir`, is run with `os_cli()` from `riscos_os.h`. `riscos_spawn.h` starts a program with its output captured and its end reported to a poll loop.

Every child must be waited for (`waitpid`), or it stays as a *zombie* until the program ends.

## Threads

A program may run several threads, which share its memory. POSIX's threads (`pthread.h`) and C11's (`threads.h`) both work:

```c
#include <pthread.h>
#include <stdio.h>

enum { THREADS = 4 };
static long counts[THREADS];

static void *work(void *arg)
{
    long id = (long)arg;
    for (long i = 0; i < 10000000; i++)
        if (i % (id + 2) == 0) counts[id]++;
    return NULL;
}

int main(void)
{
    pthread_t t[THREADS];
    for (long i = 0; i < THREADS; i++) pthread_create(&t[i], NULL, work, (void *)i);
    for (int i = 0; i < THREADS; i++) pthread_join(t[i], NULL);
    for (int i = 0; i < THREADS; i++) printf("thread %d counted %ld\n", i, counts[i]);
    return 0;
}
```

Data that two threads change must be guarded by a mutex (`pthread_mutex_lock`, `mtx_lock`) or be atomic (`stdatomic.h`). A thread's stack is 128 KB unless set with `pthread_attr_setstacksize`. `sysconf(_SC_NPROCESSORS_ONLN)` returns the number of processors.

ROSLIN's libraries expect one thread to call them, so make every call to the Wimp, Declaritive and the SWIs from the same thread, and let the others compute. A worker thread can wake a desktop program's poll through a poll word (`wimp_poll_word()`), or use `riscos_workers.h`, which does this itself. C++'s threads are in [C++ concurrency](11-cpp-concurrency.md).

## Sockets

A socket is a descriptor for talking over a network, or between processes on the machine. This is a TCP client:

```c
#include <netdb.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

/* Connects to host:port; returns a descriptor, or -1. */
static int dial(const char *host, const char *port)
{
    struct addrinfo hints = {0}, *res;
    hints.ai_socktype = SOCK_STREAM;
    if (getaddrinfo(host, port, &hints, &res) != 0) return -1;
    int fd = -1;
    for (struct addrinfo *a = res; a && fd < 0; a = a->ai_next) {
        fd = socket(a->ai_family, a->ai_socktype, a->ai_protocol);
        if (fd >= 0 && connect(fd, a->ai_addr, a->ai_addrlen) != 0) close(fd), fd = -1;
    }
    freeaddrinfo(res);
    return fd;
}

int main(void)
{
    int fd = dial("127.0.0.1", "8086");
    if (fd < 0) { perror("connect"); return 1; }
    const char *req = "GET / HTTP/1.0\r\n\r\n";
    write(fd, req, strlen(req));
    char buf[512];
    ssize_t n;
    while ((n = read(fd, buf, sizeof buf)) > 0) fwrite(buf, 1, (size_t)n, stdout);
    close(fd);
    return 0;
}
```

A server creates a socket, `bind`s it to a port, `listen`s, and `accept`s each connection. On ROSLIN a service is given its listening socket by the service manager, which binds the port for it. The Services part of Programming for ROSLIN describes this, with a C service. The firewall decides which ports other machines may reach.

`signal(SIGPIPE, SIG_IGN)` prevents a write to a connection that the other end has closed from ending the program. For encrypted connections, OpenSSL is in the SDK: see [Boost and OpenSSL](12-boost-and-openssl.md).

## Waiting on several things

`poll()` waits until one of several descriptors is ready, or a time passes:

```c
#include <poll.h>
#include <stdio.h>
#include <unistd.h>

int main(void)
{
    struct pollfd p = {.fd = 0, .events = POLLIN};
    printf("type a line within five seconds\n");
    fflush(stdout);
    int r = poll(&p, 1, 5000);
    if (r == 0) printf("too slow\n");
    else if (r > 0) {
        char buf[256];
        ssize_t n = read(0, buf, sizeof buf - 1);
        if (n > 0) buf[n] = 0, printf("you typed: %s", buf);
    }
    return 0;
}
```

`epoll` (`sys/epoll.h`) does the same for many descriptors efficiently. A desktop program waits in `wimp_poll()` instead, and `wimp_poll_word()` lets it watch its own descriptor while it waits.

## Shared memory and mapped files

`mmap()` maps a file, or anonymous memory, into the program's addresses. `!GamePane`'s canvas is such a file, which a program maps by the path in `ROSLIN_GAMEPANE`. `shm_open()` creates shared memory between processes, and needs `/dev/shm`.

## Command-line options

`getopt` (`unistd.h`) and `getopt_long` (`getopt.h`) read a command's options in Unix's style:

```c
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv)
{
    int verbose = 0, count = 1, c;
    while ((c = getopt(argc, argv, "vn:")) != -1) {
        switch (c) {
        case 'v': verbose = 1; break;
        case 'n': count = atoi(optarg); break;
        default: fprintf(stderr, "usage: %s [-v] [-n count] file...\n", argv[0]); return 2;
        }
    }
    for (int i = optind; i < argc; i++)
        for (int k = 0; k < count; k++) printf("%s%s\n", argv[i], verbose ? " (verbose)" : "");
    return 0;
}
```

A command in RISC OS's style, with keywords such as `-to` and switches, reads its arguments with `os_read_args()` from `riscos_os.h`.

## Users and privileges

A program started from the desktop runs as the desktop's user, with the same rights as the desktop's own programs. A service runs in its own cell, with only the rights its `!Service` file grants. The Services part of Programming for ROSLIN describes them.

## See also

- [The C library](01-the-c-library.md)
- [System variables and commands](../riscos/04-system-variables-and-commands.md)
- [Other libraries](../riscos/11-other-libraries.md)
