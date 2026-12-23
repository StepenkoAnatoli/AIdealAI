---
title: Concurrency
subject: 0613/operating-systems
order: 2
levels: [6, 7]
sources: [wikipedia-en, python-docs, wikibooks]
further_reading: [mit-ocw]
---
# Concurrency

A program is **concurrent** when several activities are in progress at once: threads sharing a processor, cores working on shared data, or one program juggling hundreds of network connections. Concurrency makes software faster and more responsive, but it brings bugs that appear only sometimes, depending on exact timing. This lesson covers why they happen (race conditions), the tools that prevent them (locks, semaphores, condition variables), the problem those tools create (deadlock), the producer-consumer pattern, and asynchronous I/O. Because real timing bugs are unpredictable, several examples simulate interleavings step by step, so their output is the same on every run.

## Concurrency versus parallelism

- **Concurrency** is about structure: several tasks whose lifetimes overlap. On one core, the operating system switches between threads many times per second, so they progress in turns.
- **Parallelism** is about execution: things literally happening at the same instant on different cores or machines.

The bugs in this lesson need only concurrency. Once the scheduler may switch threads between any two instructions, the order of operations from different threads is not fixed. Each possible order is an **interleaving**, and a correct concurrent program must be correct under all of them.

A note on Python: the standard CPython interpreter has a **global interpreter lock (GIL)** that has traditionally let only one thread run Python bytecode at a time, so threads help with waiting on I/O but not with pure-Python computation. (Recent versions offer an experimental build without it.) The GIL never made `counter += 1` safe, because a thread can be switched out between the read and the write.

## Race conditions

A **race condition** is a bug whose result depends on the timing of threads. The classic case is two threads adding 1 to a shared counter. `counter = counter + 1` looks like one step but is several machine operations: load the value into a register, add 1, store it back. If thread 1 loads 0, then thread 2 loads 0, then both store 1, one increment is lost: a **lost update**.

Code that touches shared data and must not be interleaved with other threads doing the same is a **critical section**. We need **mutual exclusion**: at most one thread inside at a time. An operation is **atomic** if other threads can never see it half done.

Races are hard to find because the bad interleaving may be rare: a program can pass its tests thousands of times and then fail on a busier machine. **Race detectors** (such as ThreadSanitizer for C and C++, or Go's built-in detector) watch memory accesses at run time and report unsynchronised conflicts even when no wrong answer appeared.

A **check-then-act** race happens when a program checks a condition and acts on it, but the condition changes in between: two people both see the last cinema seat as free and both book it. The fix is the same: make check and act one atomic step.

## Locks and mutual exclusion

A **lock** (or **mutex**) has two operations, **acquire** and **release**, and only one thread can hold it at a time; others trying to acquire it wait. Wrapping a critical section in acquire and release makes it atomic with respect to other threads using the same lock.

But checking "is it free?" and then taking it is itself a check-then-act race. So hardware provides **atomic instructions** that read and write a memory word in one indivisible step, such as **test-and-set** and **compare-and-swap**. A **spinlock** loops on such an instruction until it succeeds; since spinning wastes CPU time, operating systems also offer **blocking** locks that put a waiting thread to sleep.

Good practice:

- Keep critical sections short; others wait while you hold the lock.
- Protect every access to the shared data, reads included, with the same lock.
- Always release, even on errors. Python's `with lock:` does this automatically.
- One lock for everything limits parallelism; many small locks invite mistakes and deadlock.

Locks are not the only answer: **lock-free** data structures use compare-and-swap directly, and some designs avoid shared mutable data entirely by passing messages, as in Erlang or Go's channels.

## Deadlock

Locks fix races but bring a new danger. A **deadlock** is a state where each thread in a set waits for something another one holds, so none can continue. The simplest case: thread 1 holds lock A and waits for B; thread 2 holds B and waits for A.

An analysis by Coffman and colleagues (1971) lists four conditions that must all hold:

1. **Mutual exclusion**: a resource can be held by only one thread at a time.
2. **Hold and wait**: a thread holds one resource while waiting for another.
3. **No preemption**: resources cannot be taken away, only released.
4. **Circular wait**: a cycle of threads, each waiting for a resource held by the next.

Breaking any one prevents deadlock. The most practical is a **lock ordering**: always acquire locks in one agreed order, so no cycle can form. Alternatives are taking all locks at once, trying with a timeout and backing off, or detecting cycles in a **wait-for graph** and aborting one thread, as databases do with transactions.

Related failures are **livelock**, where threads keep reacting to each other without progress (two people in a corridor stepping aside the same way again and again), and **starvation**, where one thread never gets a turn.

## Semaphores and condition variables

A **semaphore**, introduced by Edsger Dijkstra in the 1960s, is a counter with two atomic operations:

- **wait** (P, down): if the counter is above zero, decrease it; otherwise sleep until it is.
- **signal** (V, up): increase the counter and wake one waiting thread, if any.

Starting at 1, a semaphore acts as a lock. Starting at N, it lets at most N threads use a resource, such as 10 database connections. Starting at 0, it lets one thread wait until another signals that something happened.

A **condition variable** is used with a lock to sleep until some condition on shared data becomes true. Hold the lock, test the condition in a `while` loop, and call `wait` if it is false; `wait` releases the lock while sleeping and retakes it before returning. Another thread changes the data under the lock and calls `notify`. The `while` is essential: the woken thread must recheck, because another thread may have got there first, and some systems allow **spurious wakeups**.

## The producer-consumer problem

Many systems have **producers** that create items (web requests, video frames, log lines) and **consumers** that process them, joined by a **bounded buffer**. A producer must wait while the buffer is full, a consumer while it is empty, and the buffer must never be changed by two threads at once.

The textbook solution uses a lock for the buffer, a semaphore `empty` counting free slots (starting at the buffer size) and a semaphore `full` counting filled slots (starting at 0). A producer waits on `empty`, adds under the lock, then signals `full`; a consumer waits on `full`, removes under the lock, then signals `empty`. Order matters: a producer that took the lock first and then waited on `empty` would sleep holding the lock, and no consumer could ever free a slot. In everyday Python, `queue.Queue(maxsize=...)` is a ready-made bounded buffer.

## Asynchronous I/O

Many programs spend most of their time waiting for networks, disks or users. A thread per task costs memory and context switches, which adds up with thousands of connections. **Asynchronous I/O** instead has one thread run an **event loop** that starts many operations without waiting and resumes each task when its data is ready, asking the OS which sockets are ready (`epoll` on Linux, `kqueue` on BSD and macOS).

Languages hide the loop behind **async/await**. In Python's `asyncio`, an `async def` function is a **coroutine**; at an `await` on something not ready, it pauses and the loop runs another task. This is **cooperative** multitasking: switches happen only at an `await`, never in the middle of `x = x + 1`. That removes many races but not all: a task that reads shared state, awaits, then writes may find the state changed meanwhile.

| Approach | Good for | Watch out for |
|---|---|---|
| Threads | blocking libraries, parallel work | races, deadlocks, memory per thread |
| Processes | isolation, CPU-heavy Python | slower communication |
| Async I/O | very many waiting connections | one blocking call stalls every task |

## Worked examples

**Example 1: every interleaving of two increments.** Rather than hoping to catch a race, list every order of each thread's two steps.

```python
from itertools import combinations

# Each thread runs "counter = counter + 1" as two machine-like steps:
#   step 0: load the shared counter into a private register
#   step 1: store register + 1 back into the shared counter
def run(schedule):
    counter = 0
    reg = {"T1": None, "T2": None}
    step = {"T1": 0, "T2": 0}
    for t in schedule:
        if step[t] == 0:
            reg[t] = counter          # load
        else:
            counter = reg[t] + 1      # store
        step[t] += 1
    return counter

# Every possible interleaving: choose which 2 of the 4 time slots belong to T1
results = {}
for slots in combinations(range(4), 2):
    schedule = ["T1" if i in slots else "T2" for i in range(4)]
    results[" ".join(schedule)] = run(schedule)

for schedule, value in results.items():
    print(f"{schedule}  ->  counter = {value}")
```

Output:

```
T1 T1 T2 T2  ->  counter = 2
T1 T2 T1 T2  ->  counter = 1
T1 T2 T2 T1  ->  counter = 1
T2 T1 T1 T2  ->  counter = 1
T2 T1 T2 T1  ->  counter = 1
T2 T2 T1 T1  ->  counter = 2
```

There are 4!/(2!·2!) = 6 interleavings. Only the two where one thread finishes before the other starts are right; the other four lose an update.

**Example 2: a lock makes the result certain.** Four real threads each add 1 to a shared counter 100,000 times, inside a lock.

```python
import threading

counter = 0
lock = threading.Lock()

def work(n):
    global counter
    for _ in range(n):
        with lock:                    # only one thread at a time in here
            counter += 1

threads = [threading.Thread(target=work, args=(100_000,)) for _ in range(4)]
for t in threads:
    t.start()
for t in threads:
    t.join()                          # wait for all four to finish
print("counter =", counter)
```

Output:

```
counter = 400000
```

With the lock this is always 4 × 100,000 = 400,000. Without it the language promises nothing: depending on interpreter and machine you may get 400,000 on one run and less on another.

**Example 3: watching a deadlock happen.** Two simulated threads take turns, one step each.

```python
# Two simulated threads that each need locks A and B, taking turns one step at a time.
def simulate(programs):
    owner = {}                                   # lock name -> thread holding it
    pc = {t: 0 for t in programs}                # next step of each thread
    while True:
        progress = False
        for t in programs:                       # round robin: T1, T2, T1, T2, ...
            if pc[t] == len(programs[t]):
                continue                         # this thread has finished
            action, lock = programs[t][pc[t]]
            if action == "acquire" and lock in owner:
                print(f"  {t} waits for {lock} (held by {owner[lock]})")
                continue
            if action == "acquire":
                owner[lock] = t
            else:
                del owner[lock]
            print(f"  {t} {action}s {lock}")
            pc[t] += 1
            progress = True
        if all(pc[t] == len(programs[t]) for t in programs):
            return "all threads finished"
        if not progress:                         # a whole round with nobody moving
            return "DEADLOCK: every unfinished thread is waiting"

def steps(first, second):
    return [("acquire", first), ("acquire", second),
            ("release", second), ("release", first)]

print("opposite lock order:")
print(simulate({"T1": steps("A", "B"), "T2": steps("B", "A")}))
print("same lock order:")
print(simulate({"T1": steps("A", "B"), "T2": steps("A", "B")}))
```

Output:

```
opposite lock order:
  T1 acquires A
  T2 acquires B
  T1 waits for B (held by T2)
  T2 waits for A (held by T1)
DEADLOCK: every unfinished thread is waiting
same lock order:
  T1 acquires A
  T2 waits for A (held by T1)
  T1 acquires B
  T2 waits for A (held by T1)
  T1 releases B
  T2 waits for A (held by T1)
  T1 releases A
  T2 acquires A
  T2 acquires B
  T2 releases B
  T2 releases A
all threads finished
```

In the first run all four Coffman conditions hold, with the cycle T1 → B → T2 → A → T1. One lock order (A before B) breaks circular wait.

**Example 4: producer-consumer with semaphores.** Two producers pass 1 to 100 through 5 slots to two consumers.

```python
import threading
from collections import deque

CAPACITY = 5
buffer = deque()
mutex = threading.Lock()                     # protects the buffer itself
empty = threading.Semaphore(CAPACITY)        # counts free slots
full = threading.Semaphore(0)                # counts filled slots
consumed = []
largest = 0                                  # most items ever in the buffer

def producer(items):
    global largest
    for item in items:
        empty.acquire()                      # wait for a free slot
        with mutex:
            buffer.append(item)
            largest = max(largest, len(buffer))
        full.release()                       # one more item to take

def consumer(count):
    for _ in range(count):
        full.acquire()                       # wait for an item
        with mutex:
            item = buffer.popleft()
            consumed.append(item)
        empty.release()                      # one more free slot

threads = [threading.Thread(target=producer, args=(range(1, 51),)),
           threading.Thread(target=producer, args=(range(51, 101),)),
           threading.Thread(target=consumer, args=(50,)),
           threading.Thread(target=consumer, args=(50,))]
for t in threads:
    t.start()
for t in threads:
    t.join()
print("items consumed:", len(consumed))
print("sum of items:", sum(consumed))
print("every item exactly once:", sorted(consumed) == list(range(1, 101)))
print("buffer never over capacity:", largest <= CAPACITY)
```

Output:

```
items consumed: 100
sum of items: 5050
every item exactly once: True
buffer never over capacity: True
```

The consumption order changes between runs, so the program prints only what the design guarantees: 100 items summing to 100 × 101 / 2 = 5050, each once, never more than 5 buffered.

**Example 5: async tasks overlap their waiting.**

```python
import asyncio, time

async def fetch(name, seconds):
    print(f"start {name}")
    await asyncio.sleep(seconds)     # stands in for waiting on a network reply
    print(f"done  {name}")
    return name

async def main():
    t0 = time.perf_counter()
    results = await asyncio.gather(fetch("slow", 0.3), fetch("fast", 0.1),
                                   fetch("medium", 0.2))
    elapsed = time.perf_counter() - t0
    print("results in call order:", results)
    print("took under 0.5 s, not 0.6 s:", elapsed < 0.5)

asyncio.run(main())
```

Output:

```
start slow
start fast
start medium
done  fast
done  medium
done  slow
results in call order: ['slow', 'fast', 'medium']
took under 0.5 s, not 0.6 s: True
```

All three start before any finishes, because each `await` hands control back to the loop. They finish in order of delay, the run takes about 0.3 s rather than 0.6 s, and `gather` returns results in call order, all on one thread.

## Common mistakes

- Believing a single line such as `x += 1` is atomic. It is a read, a change and a write.
- Protecting writes with a lock but reading the same data without it.
- Trusting a few passing test runs; races can be very rare.
- Taking locks in different orders in different places, which invites deadlock.
- Using `if` instead of `while` around a condition-variable wait.
- Calling a blocking function such as `time.sleep` inside an async task, which freezes the whole loop.
- Assuming async code cannot have races. It can, across any `await`.

## Key terms

- **concurrency**: overlapping tasks whose steps may interleave.
- **interleaving**: one particular order in which the steps of several threads happen.
- **race condition**: a bug whose outcome depends on the timing of threads.
- **critical section**: code that accesses shared data and must not run in two threads at once.
- **lock (mutex)**: an object that only one thread can hold at a time.
- **deadlock**: a cycle of threads each waiting for a resource held by another.
- **lock ordering**: always acquiring locks in one global order, which prevents circular wait.
- **semaphore**: an atomic counter with wait and signal operations.
- **condition variable**: a way to sleep, with a lock, until a condition on shared data may be true.
- **event loop**: the scheduler at the heart of asynchronous I/O that resumes tasks when their data is ready.
- **coroutine**: a function that can pause at `await` and be resumed later.

## Check yourself

1. Two threads each run `x = x + 1` once, starting from `x = 0`. What final values are possible, and why?
Answer: 2 if one finishes before the other loads; 1 if both load 0 before either stores.

2. How many interleavings are there of two threads with 3 steps each?
Answer: choose which 3 of the 6 slots belong to the first thread: 6!/(3!·3!) = 20.

3. Name the four conditions for deadlock and say which one lock ordering breaks.
Answer: mutual exclusion, hold and wait, no preemption, circular wait. Lock ordering breaks circular wait.

4. What should the semaphores `empty` and `full` start at for a bounded buffer of size 8?
Answer: `empty` starts at 8 (all slots free) and `full` starts at 0 (nothing to consume yet).

5. Why must a producer wait on `empty` before taking the buffer lock, not after?
Answer: sleeping on a full buffer while holding the lock stops every consumer from removing an item, so everyone waits forever.

6. Why is a `while` loop, not an `if`, used around a condition-variable wait?
Answer: on waking the condition may be false again (another thread got there first, or the wakeup was spurious).

7. Ten tasks each wait 1 second on a network reply. Roughly how long does `asyncio.gather` on all ten take, and why?
Answer: about 1 second, because the waits overlap; each task yields at its `await`.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Race condition", "Mutual exclusion", "Deadlock", "Semaphore (programming)", "Producer–consumer problem" and "Asynchronous I/O".
- [Python documentation](https://docs.python.org/3/): the `threading`, `queue` and `asyncio` modules, and the glossary entry on the global interpreter lock.
- [Wikibooks](https://en.wikibooks.org): "Operating System Design", chapters on concurrency and synchronisation.
- [MIT OpenCourseWare](https://ocw.mit.edu): operating-systems and distributed-systems courses, which cover locks, condition variables and their pitfalls in depth.
