# Programs, processes and threads

This chapter describes the modules a program uses to parse its command line (`argparse`), to run other programs (`subprocess`), to run code in threads (`threading`), and to handle signals (`signal`).

## argparse

The `argparse` module reads a program's options and arguments from `sys.argv`, checks them, converts them, and writes the usage and help messages.

#### argparse.ArgumentParser

```python
argparse.ArgumentParser(prog=None, usage=None, description=None, epilog=None, parents=[], formatter_class=argparse.HelpFormatter, prefix_chars="-", fromfile_prefix_chars=None, argument_default=None, conflict_handler="error", add_help=True, allow_abbrev=True, exit_on_error=True, *, suggest_on_error=False, color=True)
```

Creates a parser. `description` and `epilog` are shown in the help text, before and after the list of arguments. With `add_help=True`, the options `-h` and `--help` print the help and exit.

```python
import argparse

parser = argparse.ArgumentParser(description="Counts the lines of text files.")
parser.add_argument("files", nargs="+", help="the files to count")
parser.add_argument("-n", "--non-blank", action="store_true", help="skip blank lines")
parser.add_argument("--min", type=int, default=0, help="only report files with at least this many lines")
args = parser.parse_args()

for name in args.files:
    with open(name, encoding="utf-8") as f:
        lines = [l for l in f if l.strip() or not args.non_blank]
    if len(lines) >= args.min:
        print(f"{len(lines):6d} {name}")
```

```
*Python3 count.py --non-blank /home/a.txt /home/b.txt
*Python3 count.py --help
```

#### argparse.ArgumentParser.add_argument

```python
parser.add_argument(name or flags..., *, action, nargs, const, default, type, choices, required, help, metavar, dest, deprecated)
```

Declares one argument. A name without a leading `-` is a positional argument, whereas names such as `-v` and `--verbose` declare an option.

| Parameter | Meaning |
|---|---|
| `action` | What to do with the argument: `"store"` (the default), `"store_true"`, `"store_false"`, `"store_const"`, `"append"`, `"append_const"`, `"count"`, `"extend"`, `"version"`, `"help"`, or `argparse.BooleanOptionalAction` |
| `nargs` | How many words it takes: a number, `"?"` (0 or 1), `"*"` (any), `"+"` (at least 1), or `argparse.REMAINDER` |
| `default` | The value when the argument is absent |
| `type` | A function that converts the word, such as `int`, `float` or `pathlib.Path` |
| `choices` | The permitted values |
| `required` | Whether an option must be given |
| `help` | Its line of help text |
| `metavar` | Its name in the usage message |
| `dest` | The attribute name in the result |
| `deprecated` | When true, using it prints a warning |

```python
parser.add_argument("-v", "--verbose", action="count", default=0)
parser.add_argument("--mode", choices=["fast", "slow"], default="fast")
parser.add_argument("--colour", action=argparse.BooleanOptionalAction, default=True)
```

#### argparse.ArgumentParser.parse_args

```python
parser.parse_args(args=None, namespace=None)
```

Parses `args`, or `sys.argv[1:]`, and returns a `Namespace` with one attribute for each argument. For an invalid command line, it prints the usage and an error on standard error, and ends the program with the exit status 2.

```python
args = parser.parse_args(["--mode", "slow", "-vv", "file.txt"])
print(args.mode, args.verbose)
```

Errors: an invalid command line produces a message such as `error: argument --mode: invalid choice: 'quick' (choose from 'fast', 'slow')` and the exit status 2.

#### argparse.ArgumentParser.add_subparsers

```python
parser.add_subparsers(title=None, dest=None, required=False, help=None, ...)
```

Lets a program take commands, each with its own arguments, as `git` does. Its `add_parser(name, **kwargs)` returns the parser for one command.

```python
import argparse
p = argparse.ArgumentParser(prog="pane")
sub = p.add_subparsers(dest="command", required=True)
show = sub.add_parser("show")
show.add_argument("file")
sub.add_parser("clear")
print(p.parse_args(["show", "pic.png"]))    # Namespace(command='show', file='pic.png')
```

#### argparse.ArgumentParser.add_mutually_exclusive_group

```python
parser.add_mutually_exclusive_group(*, required=False)
```

Returns a group in which at most one argument may be given.

#### argparse.ArgumentParser.print_help

```python
parser.print_help(file=None)
```

Prints the help message. `print_usage()` prints only the usage line, and `format_help()` returns the help as a string.

#### argparse.ArgumentParser.error

```python
parser.error(message)
```

Prints the usage and the message, and ends the program with the exit status 2.

#### argparse.Namespace

```python
argparse.Namespace(**kwargs)
```

The simple object that `parse_args()` returns, with one attribute for each argument. `vars(ns)` returns its attributes as a dictionary.

```python
import argparse
ns = argparse.Namespace(width=640)
print(ns.width, vars(ns))    # 640 {'width': 640}
```

#### argparse.Action

```python
argparse.Action(option_strings, dest, nargs=None, const=None, default=None, type=None, choices=None, required=False, help=None, metavar=None)
```

The base class of the actions that `add_argument()` takes as `action=`. A subclass defines `__call__(self, parser, namespace, values, option_string=None)` to store or act on an argument.

```python
import argparse
class Upper(argparse.Action):
    def __call__(self, parser, ns, values, option_string=None):
        setattr(ns, self.dest, values.upper())
p = argparse.ArgumentParser()
p.add_argument("--name", action=Upper)
print(p.parse_args(["--name", "box"]).name)    # BOX
```

#### argparse.BooleanOptionalAction

```python
argparse.BooleanOptionalAction
```

An action that creates a pair of options, such as `--colour` and `--no-colour`, which set `True` and `False`.

```python
import argparse
p = argparse.ArgumentParser()
p.add_argument("--colour", action=argparse.BooleanOptionalAction, default=True)
print(p.parse_args(["--no-colour"]).colour)    # False
```

#### argparse.FileType

```python
argparse.FileType(mode='r', bufsize=-1, encoding=None, errors=None)
```

A type for `add_argument()` that opens the named file, or takes `-` as standard input or output. It is deprecated. Instead, accept the file name as a string and open it with a `with` statement.

#### argparse.HelpFormatter

```python
argparse.HelpFormatter
```

The class that lays out help text. Its subclasses are passed as `formatter_class=` to `ArgumentParser`.

#### argparse.RawDescriptionHelpFormatter

```python
argparse.RawDescriptionHelpFormatter
```

A help formatter that keeps the line breaks of the description and the epilogue.

```python
import argparse
p = argparse.ArgumentParser(description="Line one\nLine two", formatter_class=argparse.RawDescriptionHelpFormatter)
```

#### argparse.RawTextHelpFormatter

```python
argparse.RawTextHelpFormatter
```

A help formatter that keeps the line breaks of every help text.

#### argparse.ArgumentDefaultsHelpFormatter

```python
argparse.ArgumentDefaultsHelpFormatter
```

A help formatter that adds each argument's default to its help.

#### argparse.MetavarTypeHelpFormatter

```python
argparse.MetavarTypeHelpFormatter
```

A help formatter that names each value by its type, such as `int`, instead of its destination.

#### argparse.ArgumentError

```python
argparse.ArgumentError
```

The exception for a mistake in an argument or in its definition. With `exit_on_error=False`, `parse_args()` raises it instead of printing a message and exiting.

```python
import argparse
p = argparse.ArgumentParser(exit_on_error=False)
p.add_argument("--n", type=int)
try:
    p.parse_args(["--n", "x"])
except argparse.ArgumentError as e:
    print(e)    # argument --n: invalid int value: 'x'
```

#### argparse.ArgumentTypeError

```python
argparse.ArgumentTypeError
```

The exception that a `type=` function raises to reject a value with its own message.

```python
import argparse
def even(s):
    n = int(s)
    if n % 2:
        raise argparse.ArgumentTypeError(f"{n} is odd")
    return n
```

#### argparse.SUPPRESS

```python
argparse.SUPPRESS
```

A value that hides an argument from the help when given as `help=`, and leaves the attribute unset when given as `default=`.

#### argparse.REMAINDER

```python
argparse.REMAINDER
```

A value for `nargs` that gathers all the remaining words, options included, into a list. The other special values are `argparse.OPTIONAL` (`"?"`), `argparse.ZERO_OR_MORE` (`"*"`), `argparse.ONE_OR_MORE` (`"+"`) and `argparse.PARSER`.

#### argparse.OPTIONAL

```python
argparse.OPTIONAL
```

The `nargs` value `"?"`, which means zero or one value.

#### argparse.ZERO_OR_MORE

```python
argparse.ZERO_OR_MORE
```

The `nargs` value `"*"`, which means any number of values.

#### argparse.ONE_OR_MORE

```python
argparse.ONE_OR_MORE
```

The `nargs` value `"+"`, which means at least one value.

#### argparse.PARSER

```python
argparse.PARSER
```

The `nargs` value that sub-commands use internally.

## subprocess

The `subprocess` module runs other programs as child processes, and lets a program communicate with them through pipes. The programs it runs are Linux programs. RISC OS `*` commands are not programs, and cannot be run this way. [The environment and processes](../riscos/03-environment-and-processes.md#running-other-programs) describes what a child process receives.

#### subprocess.run

```python
subprocess.run(args, *, stdin=None, input=None, stdout=None, stderr=None, capture_output=False, shell=False, cwd=None, timeout=None, check=False, encoding=None, errors=None, text=None, env=None, ...)
```

Runs a program, waits for it to end, and returns a `CompletedProcess`.

| Parameter | Meaning |
|---|---|
| `args` | The program and its arguments, as a list. A string is allowed only with `shell=True`. |
| `capture_output` | When true, collects standard output and standard error |
| `stdout`, `stderr`, `stdin` | Where each stream goes: `subprocess.PIPE`, `subprocess.DEVNULL`, a file, or `None` to share the parent's. `stderr=subprocess.STDOUT` joins it to standard output. |
| `input` | Data to write to the program's standard input |
| `text` | When true, the streams are text rather than bytes. `encoding` does the same. |
| `check` | When true, a non-zero exit status raises `CalledProcessError` |
| `timeout` | Seconds to wait before killing the program and raising `TimeoutExpired` |
| `cwd` | The child's current directory |
| `env` | The child's environment, as a dictionary, in place of the parent's |
| `shell` | When true, runs `args` as a command line of the Linux shell. See [`os.system()`](14-os-processes.md#ossystem) for which shell that is. |

A `CompletedProcess` has the attributes `args`, `returncode`, `stdout` and `stderr`, and the method `check_returncode()`.

```python
import subprocess, sys

r = subprocess.run([sys.executable, "-c", "print(6 * 7)"], capture_output=True, text=True)
print(r.returncode, r.stdout.strip())     # 0 42

r = subprocess.run(["pip", "--version"], capture_output=True, text=True, check=True)
print(r.stdout.split()[0])                # pip
```

Errors: `FileNotFoundError` when the program does not exist, `subprocess.CalledProcessError` with `check=True`, `subprocess.TimeoutExpired` after `timeout`.

#### subprocess.check_output

```python
subprocess.check_output(args, *, stdin=None, stderr=None, shell=False, cwd=None, encoding=None, errors=None, text=None, timeout=None, input=None, ...)
```

Runs a program and returns its standard output. A non-zero exit status raises `CalledProcessError`.

```python
import subprocess
print(subprocess.check_output(["python3", "--version"], text=True).strip())    # Python 3.14.8
```

#### subprocess.call

```python
subprocess.call(args, *, stdin=None, stdout=None, stderr=None, shell=False, cwd=None, timeout=None, ...)
```

Runs a program and returns its exit status. `run()` is preferred.

#### subprocess.check_call

```python
subprocess.check_call(args, ...)
```

Runs a program, and raises `CalledProcessError` if its exit status is not 0.

#### subprocess.Popen

```python
subprocess.Popen(args, bufsize=-1, executable=None, stdin=None, stdout=None, stderr=None, preexec_fn=None, close_fds=True, shell=False, cwd=None, env=None, text=None, encoding=None, errors=None, start_new_session=False, process_group=None, ...)
```

Starts a program and returns immediately, so that the parent can communicate with it while it runs.

| Method or attribute | Meaning |
|---|---|
| `communicate(input=None, timeout=None)` | Sends input, reads all output until the program ends, and returns `(stdout, stderr)` |
| `wait(timeout=None)` | Waits for the program to end and returns its exit status |
| `poll()` | Returns the exit status if the program has ended, otherwise `None` |
| `send_signal(sig)`, `terminate()`, `kill()` | Sends a signal, `SIGTERM` or `SIGKILL` |
| `stdin`, `stdout`, `stderr` | The pipes, when `PIPE` was given |
| `pid`, `returncode` | The process number and the exit status |

`Popen` is a context manager that waits for the program when the `with` block ends.

```python
import subprocess, sys
child = [sys.executable, "-c", "import sys\nfor l in sys.stdin: print(l.upper(), end='')"]
with subprocess.Popen(child, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as p:
    out, _ = p.communicate("hello\nworld\n")
print(out)
```

#### subprocess.CalledProcessError

The exception raised for a non-zero exit status when it is checked. Its attributes are `returncode`, `cmd`, `output` (also `stdout`) and `stderr`.

```python
import subprocess
try:
    subprocess.run(["false"], check=True)
except subprocess.CalledProcessError as e:
    print("failed with", e.returncode)
```

#### subprocess.TimeoutExpired

The exception raised when a timeout expires. Its attributes are `cmd`, `timeout`, `output` and `stderr`.

### subprocess constants

| Name | Meaning |
|---|---|
| `subprocess.PIPE` | Creates a pipe to the child |
| `subprocess.DEVNULL` | Connects the stream to `/dev/null` |
| `subprocess.STDOUT` | For `stderr`: joins it to standard output |

#### subprocess.PIPE

```python
subprocess.PIPE
```

A value for `stdin`, `stdout` or `stderr` that creates a pipe to the child, which is read or written through the `Popen` object or returned by `run()`.

```python
import subprocess
r = subprocess.run(["python3", "--version"], stdout=subprocess.PIPE, text=True)
print(r.stdout.split())    # ['Python', '3.14.8']
```

#### subprocess.DEVNULL

```python
subprocess.DEVNULL
```

A value for a stream that connects it to `/dev/null`, so that the child reads nothing or its output is discarded.

```python
import subprocess
subprocess.run(["python3", "--version"], stdout=subprocess.DEVNULL)
```

#### subprocess.STDOUT

```python
subprocess.STDOUT
```

A value for `stderr` that sends the child's errors to the same place as its standard output.

```python
import subprocess
r = subprocess.run(["python3", "/none.py"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(r.stdout)    # ... can't open file '/none.py': [Errno 2] No such file or directory
```

#### subprocess.CompletedProcess

```python
subprocess.CompletedProcess(args, returncode, stdout=None, stderr=None)
```

The result of `subprocess.run()`, which contains the `args`, the `returncode`, and the captured `stdout` and `stderr`. `check_returncode()` raises `CalledProcessError` for a non-zero status.

```python
import subprocess
r = subprocess.run(["true"])
print(r.returncode)    # 0
```

#### subprocess.SubprocessError

```python
subprocess.SubprocessError
```

The base class of the module's own exceptions, `CalledProcessError` and `TimeoutExpired`.

#### subprocess.getoutput

```python
subprocess.getoutput(cmd, *, encoding=None, errors=None)
```

Runs `cmd` in a Linux shell and returns its output, including standard error, without its final newline.

```python
import subprocess
print(subprocess.getoutput("echo $((6 * 7))"))    # 42
```

#### subprocess.getstatusoutput

```python
subprocess.getstatusoutput(cmd, *, encoding=None, errors=None)
```

Works as `getoutput()`, but returns a pair of the exit status and the output.

```python
import subprocess
print(subprocess.getstatusoutput("false"))    # (1, '')
```

## threading

The `threading` module runs functions in threads, which share the program's memory. This build has the global interpreter lock, so only one thread runs Python code at a time. Threads therefore help a program that waits for input, output or the network, but not one that computes. For computation in parallel, use `multiprocessing` or `concurrent.futures.ProcessPoolExecutor`.

#### threading.Thread

```python
threading.Thread(group=None, target=None, name=None, args=(), kwargs=None, *, daemon=None, context=None)
```

A thread that runs `target(*args, **kwargs)`. `start()` starts it, and `join(timeout=None)` waits for it to end. A **daemon** thread does not keep the program alive when the main thread ends.

```python
import threading, time

def worker(n):
    time.sleep(0.1 * n)
    print("worker", n, "done")

threads = [threading.Thread(target=worker, args=(i,)) for i in range(3)]
for t in threads:
    t.start()
for t in threads:
    t.join()
```

| Method or attribute | Meaning |
|---|---|
| `start()` | Starts the thread. It can be called once. |
| `join(timeout=None)` | Waits for the thread to end |
| `is_alive()` | Whether the thread is running |
| `name`, `ident`, `native_id`, `daemon` | Its name, identity, the system's thread number, and whether it is a daemon |
| `run()` | The method that runs `target`; a subclass can override it |

#### threading.Lock

```python
threading.Lock()
```

A lock that one thread at a time can hold. `acquire(blocking=True, timeout=-1)` acquires it, waiting if necessary, and `release()` releases it. Use it in a `with` statement.

```python
import threading
total = 0
lock = threading.Lock()

def add(n):
    global total
    for _ in range(n):
        with lock:
            total += 1

ts = [threading.Thread(target=add, args=(10000,)) for _ in range(4)]
for t in ts: t.start()
for t in ts: t.join()
print(total)       # 40000
```

#### threading.RLock

```python
threading.RLock()
```

A lock that the thread holding it can acquire again. It must then be released as many times.

#### threading.Event

```python
threading.Event()
```

A flag that threads can wait for. `set()` raises it, `clear()` lowers it, `is_set()` tests it, and `wait(timeout=None)` waits until it is raised.

```python
import threading
ready = threading.Event()
threading.Timer(0.5, ready.set).start()
ready.wait()
print("ready")
```

#### threading.Condition

```python
threading.Condition(lock=None)
```

Lets threads wait until another thread notifies them. Its methods are `wait()`, `wait_for(predicate)`, `notify(n=1)` and `notify_all()`, which are called while holding its lock.

#### threading.Semaphore

```python
threading.Semaphore(value=1)
```

A counter that limits how many threads can pass at once. `BoundedSemaphore` also refuses to be released more times than it was acquired.

#### threading.Barrier

```python
threading.Barrier(parties, action=None, timeout=None)
```

Makes a group of threads wait for each other. Each calls `wait()`, and all continue when `parties` threads are waiting.

#### threading.Timer

```python
threading.Timer(interval, function, args=None, kwargs=None)
```

A thread that calls the function after `interval` seconds, unless `cancel()` is called first.

#### threading.current_thread

```python
threading.current_thread()
```

Returns the `Thread` object of the calling thread.

#### threading.main_thread

```python
threading.main_thread()
```

Returns the main thread.

#### threading.enumerate

```python
threading.enumerate()
```

Returns a list of the threads that are alive.

#### threading.active_count

```python
threading.active_count()
```

Returns the number of threads that are alive.

#### threading.local

```python
threading.local()
```

An object whose attributes have a separate value in each thread.

#### threading.BoundedSemaphore

```python
threading.BoundedSemaphore(value=1)
```

A semaphore that raises `ValueError` if it is released more often than it was acquired.

```python
import threading
pool = threading.BoundedSemaphore(4)
with pool:
    pass
```

#### threading.BrokenBarrierError

```python
threading.BrokenBarrierError
```

The exception raised by a `Barrier` that is broken or reset while threads wait on it. It derives from `RuntimeError`.

#### threading.ThreadError

```python
threading.ThreadError
```

Another name for `RuntimeError`, kept for older programs.

#### threading.get_ident

```python
threading.get_ident()
```

Returns a number that identifies the current thread while it runs. The number can be reused after the thread ends.

```python
import threading
print(threading.get_ident())
```

#### threading.get_native_id

```python
threading.get_native_id()
```

Returns the Linux thread number of the current thread, as the system's tools show it.

```python
import threading, os
print(threading.get_native_id() == os.getpid())    # True in the main thread
```

#### threading.TIMEOUT_MAX

```python
threading.TIMEOUT_MAX
```

The largest `timeout` that the blocking calls, such as `Lock.acquire()`, accept, in seconds.

```python
import threading
print(threading.TIMEOUT_MAX)
```

#### threading.stack_size

```python
threading.stack_size([size])
```

Returns the stack size of new threads, where 0 means the system's default, and sets it if `size` is given. A size must be 0 or at least 32768 bytes.

```python
import threading
threading.stack_size(1024 * 1024)
```

#### threading.excepthook

```python
threading.excepthook(args, /)
```

The function called when a thread's `run()` raises an exception that it does not catch. It prints the traceback on standard error. Replace it to log such errors. `args` has the fields `exc_type`, `exc_value`, `exc_traceback` and `thread`.

```python
import threading
def hook(args):
    print("thread failed:", args.exc_value)
threading.excepthook = hook
```

#### threading.__excepthook__

```python
threading.__excepthook__
```

The original value of `threading.excepthook`.

#### threading.ExceptHookArgs

```python
threading.ExceptHookArgs
```

The type of the argument that `threading.excepthook` receives.

#### threading.settrace

```python
threading.settrace(func)
```

Sets a trace function, as `sys.settrace()` does, for every thread started afterwards. `threading.settrace_all_threads()` also sets it for the threads already running.

#### threading.settrace_all_threads

```python
threading.settrace_all_threads(func)
```

Sets a trace function for every thread, including those already running.

#### threading.gettrace

```python
threading.gettrace()
```

Returns the trace function set by `threading.settrace()`, or `None`.

#### threading.setprofile

```python
threading.setprofile(func)
```

Sets a profile function, as `sys.setprofile()` does, for every thread started afterwards.

#### threading.setprofile_all_threads

```python
threading.setprofile_all_threads(func)
```

Sets a profile function for every thread, including those already running.

#### threading.getprofile

```python
threading.getprofile()
```

Returns the profile function set by `threading.setprofile()`, or `None`.

## signal

A **signal** is a notice that Linux delivers to a process, such as an interrupt or a request to end. Python runs a signal's handler in the main thread, between two Python instructions.

| Signal | Number | Sent when |
|---|---|---|
| `signal.SIGINT` | 2 | Escape in a task window. The default handler raises `KeyboardInterrupt`. |
| `signal.SIGHUP` | 1 | The task window is closed |
| `signal.SIGTERM` | 15 | A polite request to end, as from `Popen.terminate()` |
| `signal.SIGKILL` | 9 | An end that cannot be caught |
| `signal.SIGALRM` | 14 | A timer set by `signal.alarm()` runs out |
| `signal.SIGPIPE` | 13 | A write to a pipe with no reader; Python ignores it and raises `BrokenPipeError` instead |
| `signal.SIGCHLD` | 17 | A child process ends |
| `signal.SIGWINCH` | 28 | The terminal changes size, as when the Task window is resized |

#### signal.signal

```python
signal.signal(signalnum, handler)
```

Sets the handler of a signal, which is a function `handler(signum, frame)`, `signal.SIG_IGN` to ignore it, or `signal.SIG_DFL` for the default. It returns the previous handler. It can be called only from the main thread.

```python
import signal, sys, time

def tidy(signum, frame):
    print("saving before closing")
    sys.exit(0)

signal.signal(signal.SIGHUP, tidy)     # the task window is being closed
signal.signal(signal.SIGTERM, tidy)
while True:
    time.sleep(1)
```

A task window that an editor shows kills the program 0.5 s after `SIGHUP`, so a handler must be quick.

#### signal.getsignal

```python
signal.getsignal(signalnum)
```

Returns the current handler of a signal.

#### signal.alarm

```python
signal.alarm(time)
```

Requests `SIGALRM` after `time` seconds. A value of 0 cancels the request.

#### signal.pause

```python
signal.pause()
```

Waits until a signal arrives.

#### signal.raise_signal

```python
signal.raise_signal(signum)
```

Sends a signal to the program itself.

#### signal.default_int_handler

The default handler of `SIGINT`, which raises `KeyboardInterrupt`.

#### signal.setitimer

```python
signal.setitimer(which, seconds, interval=0.0)
```

Sets an interval timer, `signal.ITIMER_REAL`, `ITIMER_VIRTUAL` or `ITIMER_PROF`, which sends a signal after `seconds` and then every `interval`.

#### signal.strsignal

```python
signal.strsignal(signalnum)
```

Returns the system's description of a signal.

```python
import signal
print(signal.strsignal(signal.SIGHUP))    # Hangup
```

#### signal.SIG_DFL

```python
signal.SIG_DFL
```

The handler that gives a signal the system's default action, such as ending the process.

```python
import signal
signal.signal(signal.SIGINT, signal.SIG_DFL)    # Escape now ends the program at once
```

#### signal.SIG_IGN

```python
signal.SIG_IGN
```

The handler that ignores a signal.

```python
import signal
signal.signal(signal.SIGHUP, signal.SIG_IGN)
```

#### signal.Signals

```python
signal.Signals
```

The enumeration of the signal numbers. Each name, such as `signal.SIGINT`, is one of its members.

```python
import signal
print(signal.Signals(2).name)    # SIGINT
```

#### signal.Handlers

```python
signal.Handlers
```

The enumeration of `SIG_DFL` and `SIG_IGN`.

#### signal.Sigmasks

```python
signal.Sigmasks
```

The enumeration of `SIG_BLOCK`, `SIG_UNBLOCK` and `SIG_SETMASK`, for `pthread_sigmask()`.

#### signal.NSIG

```python
signal.NSIG
```

One more than the highest signal number.

```python
import signal
print(signal.NSIG)
```

#### signal.valid_signals

```python
signal.valid_signals()
```

Returns the set of the signal numbers that this system has.

```python
import signal
print(len(signal.valid_signals()))
```

#### signal.getitimer

```python
signal.getitimer(which, /)
```

Returns the time left on an interval timer, and its interval, as a pair of seconds. `which` is `signal.ITIMER_REAL`, `signal.ITIMER_VIRTUAL` or `signal.ITIMER_PROF`.

```python
import signal
print(signal.getitimer(signal.ITIMER_REAL))    # (0.0, 0.0)
```

#### signal.ITIMER_REAL

```python
signal.ITIMER_REAL
signal.ITIMER_VIRTUAL
signal.ITIMER_PROF
```

The interval timers: real time, which sends `SIGALRM`; time spent running the process, which sends `SIGVTALRM`; and time spent by the process and by the system for it, which sends `SIGPROF`.

#### signal.ItimerError

```python
signal.ItimerError
```

The exception raised by `setitimer()` and `getitimer()` for a bad timer. It derives from `OSError`.

#### signal.pthread_kill

```python
signal.pthread_kill(thread_id, signalnum, /)
```

Sends a signal to one thread of this process, named by `threading.get_ident()` or a thread's `ident`.

#### signal.pthread_sigmask

```python
signal.pthread_sigmask(how, mask, /)
```

Changes the set of signals blocked for the calling thread, with `signal.SIG_BLOCK`, `signal.SIG_UNBLOCK` or `signal.SIG_SETMASK`, and returns the old set. A blocked signal waits until it is unblocked.

```python
import signal
old = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT})
# ... work that Escape must not interrupt ...
signal.pthread_sigmask(signal.SIG_SETMASK, old)
```

#### signal.SIG_BLOCK

```python
signal.SIG_BLOCK
signal.SIG_UNBLOCK
signal.SIG_SETMASK
```

The ways for `pthread_sigmask()` to change the mask: add the signals, remove them, or replace the whole set.

#### signal.sigpending

```python
signal.sigpending()
```

Returns the set of signals that have arrived while blocked.

#### signal.sigwait

```python
signal.sigwait(sigset, /)
```

Waits until one of the signals in `sigset` arrives, and returns its number. Block the signals first with `pthread_sigmask()`.

#### signal.sigwaitinfo

```python
signal.sigwaitinfo(sigset, /)
```

Works as `sigwait()`, and returns information about the signal, such as the process that sent it.

#### signal.sigtimedwait

```python
signal.sigtimedwait(sigset, timeout, /)
```

Works as `sigwaitinfo()`, but gives up after `timeout` seconds and returns `None`.

#### signal.set_wakeup_fd

```python
signal.set_wakeup_fd(fd, /, *, warn_on_full_buffer=True)
```

Names a non-blocking descriptor to which the number of each arriving signal is written as one byte, so that an event loop waiting with `select` wakes up. It returns the previous descriptor, and -1 turns it off.

#### signal.siginterrupt

```python
signal.siginterrupt(signalnum, flag, /)
```

Chooses whether a system call interrupted by the signal fails, with a true `flag`, or is restarted. Python itself retries interrupted calls, so this is seldom needed.

#### signal.pidfd_send_signal

```python
signal.pidfd_send_signal(pidfd, sig, siginfo=None, flags=0, /)
```

Sends a signal to the process that a process file descriptor, from `os.pidfd_open()`, refers to.

#### signal.SIGHUP

```python
signal.SIGHUP
```

The signal number 1: the terminal has closed. A task window sends it when its window closes.

#### signal.SIGINT

```python
signal.SIGINT
```

The signal number 2: an interrupt. Escape in a task window sends it, and Python raises `KeyboardInterrupt`.

#### signal.SIGQUIT

```python
signal.SIGQUIT
```

The signal number 3: a request to quit and leave a core file.

#### signal.SIGILL

```python
signal.SIGILL
```

The signal number 4: an illegal instruction.

#### signal.SIGTRAP

```python
signal.SIGTRAP
```

The signal number 5: a trap for a debugger.

#### signal.SIGABRT

```python
signal.SIGABRT
```

The signal number 6: an abort, as `os.abort()` sends.

#### signal.SIGBUS

```python
signal.SIGBUS
```

The signal number 7: a bad memory access.

#### signal.SIGFPE

```python
signal.SIGFPE
```

The signal number 8: an arithmetic fault.

#### signal.SIGKILL

```python
signal.SIGKILL
```

The signal number 9: kills the process. It cannot be caught or ignored.

#### signal.SIGUSR1

```python
signal.SIGUSR1
```

The signal number 10: for programs' own use.

#### signal.SIGSEGV

```python
signal.SIGSEGV
```

The signal number 11: an invalid memory reference.

#### signal.SIGUSR2

```python
signal.SIGUSR2
```

The signal number 12: for programs' own use.

#### signal.SIGPIPE

```python
signal.SIGPIPE
```

The signal number 13: a write to a pipe that nobody reads. Python ignores it and raises `BrokenPipeError` instead.

#### signal.SIGALRM

```python
signal.SIGALRM
```

The signal number 14: the timer of `signal.alarm()` or `ITIMER_REAL` has run out.

#### signal.SIGTERM

```python
signal.SIGTERM
```

The signal number 15: a request to end. GraphTask sends it to a program that is still running when its window closes.

#### signal.SIGCHLD

```python
signal.SIGCHLD
```

The signal number 17: a child process has stopped or ended.

#### signal.SIGCONT

```python
signal.SIGCONT
```

The signal number 18: continue after a stop. An editor's task window sends it when it is resumed.

#### signal.SIGSTOP

```python
signal.SIGSTOP
```

The signal number 19: stops the process. It cannot be caught. An editor's task window sends it when it is suspended.

#### signal.SIGTSTP

```python
signal.SIGTSTP
```

The signal number 20: a stop typed at a terminal.

#### signal.SIGTTIN

```python
signal.SIGTTIN
```

The signal number 21: a background process read from its terminal.

#### signal.SIGTTOU

```python
signal.SIGTTOU
```

The signal number 22: a background process wrote to its terminal.

#### signal.SIGURG

```python
signal.SIGURG
```

The signal number 23: urgent data on a socket.

#### signal.SIGXCPU

```python
signal.SIGXCPU
```

The signal number 24: the limit on processor time is exceeded.

#### signal.SIGXFSZ

```python
signal.SIGXFSZ
```

The signal number 25: the limit on file size is exceeded.

#### signal.SIGVTALRM

```python
signal.SIGVTALRM
```

The signal number 26: the `ITIMER_VIRTUAL` timer has run out.

#### signal.SIGPROF

```python
signal.SIGPROF
```

The signal number 27: the `ITIMER_PROF` timer has run out.

#### signal.SIGWINCH

```python
signal.SIGWINCH
```

The signal number 28: the terminal's size has changed. The Task window causes it when it is resized.

#### signal.SIGIO

```python
signal.SIGIO
```

The signal number 29: input or output is possible on a descriptor.

#### signal.SIGPWR

```python
signal.SIGPWR
```

The signal number 30: a power failure.

#### signal.SIGSYS

```python
signal.SIGSYS
```

The signal number 31: a bad system call.

## See also

- [The environment and processes](../riscos/03-environment-and-processes.md)
- [Task windows](../guide/04-task-windows.md)
- [The module catalogue](10-module-catalogue.md#concurrent-execution)
