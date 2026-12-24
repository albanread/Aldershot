# C++ concurrency

A program may do several things at once, in several *threads*, which share its memory, on the processor's several cores. This chapter describes C++'s threads, how they share data safely with mutexes, condition variables and atomics, futures for results computed elsewhere, and the rule for threads in a ROSLIN desktop program.

## Threads

```cpp
#include <print>
#include <thread>
#include <vector>

int main()
{
    unsigned n = std::thread::hardware_concurrency();
    std::vector<long> sums(n);
    {
        std::vector<std::jthread> workers;
        for (unsigned t = 0; t < n; ++t)
            workers.emplace_back([t, n, &sums] {
                for (long i = t; i < 100'000'000; i += n) sums[t] += i % 7;
            });
    }                                           // each jthread joins as it ends
    long total = 0;
    for (long s : sums) total += s;
    std::println("{} threads, total {}", n, total);
}
```

`std::jthread` (C++20) runs a function in a new thread, and waits for it (joins) when the `jthread` object ends. `std::thread` is the older form, which must be joined (`t.join()`) or detached (`t.detach()`) by hand before it is destroyed, otherwise the program ends with an error. `std::thread::hardware_concurrency()` returns the number of processors. `std::this_thread::sleep_for(100ms)` sleeps, and `std::this_thread::yield()` gives way to other threads.

A `jthread`'s function may take a `std::stop_token` as its first parameter. `request_stop()` on the `jthread` then asks it to stop, and the thread checks `token.stop_requested()`.

A thread's stack is 128 KB on ROSLIN unless set larger, which is musl's default, so keep large arrays on the heap (in a `std::vector`), not in a thread's local variables.

## Sharing data

Two threads that touch the same data, where at least one writes, must take turns, or the program has a *data race*, whose behaviour is undefined. These are the tools:

| Tool | Header | Use |
|---|---|---|
| `std::mutex`, with `std::lock_guard` or `std::scoped_lock` | `<mutex>` | One thread at a time in a section |
| `std::shared_mutex`, with `std::shared_lock` | `<shared_mutex>` | Many readers or one writer |
| `std::condition_variable` | `<condition_variable>` | Waiting until another thread signals that something has changed |
| `std::atomic<T>` | `<atomic>` | A single value changed safely without a lock |
| `std::latch`, `std::barrier` | `<latch>`, `<barrier>` | Waiting until a number of threads have reached a point |
| `std::counting_semaphore` | `<semaphore>` | At most N threads at once |
| `std::call_once`, a function's `static` local | `<mutex>` | Doing something once, whichever thread is first |

```cpp
#include <condition_variable>
#include <mutex>
#include <print>
#include <queue>
#include <thread>

class Jobs {
public:
    void push(int job)
    {
        {
            std::scoped_lock lock(m_);
            q_.push(job);
        }
        ready_.notify_one();
    }
    int pop()                           // waits for a job
    {
        std::unique_lock lock(m_);
        ready_.wait(lock, [this] { return !q_.empty(); });
        int job = q_.front();
        q_.pop();
        return job;
    }

private:
    std::mutex m_;
    std::condition_variable ready_;
    std::queue<int> q_;
};

int main()
{
    Jobs jobs;
    std::jthread worker([&jobs] {
        for (int j; (j = jobs.pop()) >= 0;) std::println("done job {}", j);
    });
    for (int i = 1; i <= 3; ++i) jobs.push(i);
    jobs.push(-1);                      // the end
}
```

Lock with `std::scoped_lock` or `std::lock_guard`, which unlock when they are destroyed, and never with `m.lock()` and `m.unlock()` by hand. `std::scoped_lock lock(a, b);` locks two mutexes together without deadlock.

### Atomics

```cpp
#include <atomic>
#include <thread>
#include <vector>

std::atomic<long> hits{0};

void count_hits()
{
    std::vector<std::jthread> ts;
    for (int t = 0; t < 4; ++t)
        ts.emplace_back([] { for (int i = 0; i < 1000; ++i) hits.fetch_add(1, std::memory_order_relaxed); });
}
```

`std::atomic<T>` for integers, `bool` and pointers has `load`, `store`, `exchange`, `compare_exchange_weak` and `_strong`, `fetch_add` and the like, and the operators `++`, `+=`. The default order, `memory_order_seq_cst`, is the simplest to reason about, and `relaxed` is enough for a counter that nothing else depends on.

## Futures

```cpp
#include <future>
#include <print>

static long slow_sum(long n)
{
    long s = 0;
    for (long i = 1; i <= n; ++i) s += i;
    return s;
}

int main()
{
    std::future<long> f = std::async(std::launch::async, slow_sum, 100'000'000L);
    std::println("working...");
    std::println("the sum is {}", f.get());     // waits for it
}
```

`std::async` runs a function in another thread and returns a `std::future`, whose `get()` waits for the result, and rethrows an exception the function threw. `std::promise` and `std::packaged_task` make futures by hand.

## Threads in a desktop program

ROSLIN's libraries must not be called from several threads at once. A desktop program calls the Wimp, Declaritive and the SWIs from one thread, which is the thread that polls. Other threads compute, and pass their results to that thread. These are the ways to wake the polling thread when a result is ready:

- `wimp_poll_word()` (`riscos_wimp.h`): the poll returns `WR_POLLWORD` (13) while a word the program names is not zero. To wake a poll that is waiting, the program also names a descriptor, such as a pipe's reading end, and a function that the poll calls when the descriptor is readable, which sets the word. A worker thread writes a byte to the pipe when its work is done;
- `riscos_workers.h`'s pool, which does this itself;
- a Declaritive window's `tick`, at which the program looks for finished work.

```cpp
#include <atomic>
#include <cstdint>
#include <fcntl.h>
#include <thread>
#include <unistd.h>

#include "riscos_wimp.h"

static volatile uint32_t done_word;     // not zero: WR_POLLWORD
static int wake[2];                     // the worker writes to wake[1]
static std::atomic<long> answer;

static void woken(void *)               // called inside wimp_poll when wake[0] is readable
{
    char b[16];
    while (read(wake[0], b, sizeof b) > 0) {}
    done_word = 1;
}

void start_work()
{
    if (pipe2(wake, O_NONBLOCK | O_CLOEXEC) != 0) return;
    wimp_poll_word(&done_word, wake[0], woken, nullptr);
    std::thread([] {
        long s = 0;
        for (long i = 0; i < 500'000'000; ++i) s += i & 3;
        answer = s;
        char c = 1;
        (void)write(wake[1], &c, 1);
    }).detach();
}

// In the poll loop:  case WR_POLLWORD: done_word = 0; show(answer); break;
```

## See also

- [Linux calls](05-linux-calls.md#threads)
- [Other libraries](../riscos/11-other-libraries.md#workers)
