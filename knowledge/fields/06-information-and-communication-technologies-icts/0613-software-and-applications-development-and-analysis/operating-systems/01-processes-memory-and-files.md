---
title: Processes, memory and files
subject: 0613/operating-systems
order: 1
levels: [6]
sources: [wikipedia-en, wikibooks, python-docs]
further_reading: [mit-ocw]
---
# Processes, memory and files

An operating system (OS) lets many programs share one machine safely: each behaves as if it had the processor and memory to itself, and none can wreck the others. This lesson explains how that illusion is built: the kernel and the system calls that programs use to ask it for help, processes and threads, how the scheduler shares the CPU, how virtual memory and paging give every process its own private address space, and how file systems arrange bytes on a disk into named files and folders. The examples use Python on a Unix-like system (Linux or macOS).

## The kernel and system calls

The **kernel** is the core of the operating system, the one program with full control of the hardware. Processors support at least two privilege levels: **kernel mode**, in which every instruction is allowed, and **user mode**, in which instructions that touch hardware directly, change memory mappings or disable interrupts are forbidden. Ordinary programs run in user mode; a forbidden instruction traps to the kernel, which usually ends the program.

To read a file or send a packet, a program makes a **system call**: it puts a request number and arguments in agreed registers and executes a special trap instruction (`syscall` on x86-64, `ecall` on RISC-V). The CPU switches to kernel mode and jumps to a fixed kernel entry point. The kernel checks the request (is this file allowed? is this memory really yours?), does the work and returns to user mode with a result. Unix-like systems have a few hundred system calls; some central ones are:

| System call | What it does |
|---|---|
| `open`, `read`, `write`, `close` | use files and other byte streams |
| `fork`, `exec`, `exit`, `wait` | create, replace, end and wait for processes |
| `mmap` | map files or fresh memory into the address space |
| `kill` | send a signal to a process |

Library functions such as C's `printf` or Python's `open` make the system calls for you. A system call costs far more than a function call, which is why libraries buffer output and write it in large pieces.

The kernel also runs when a device raises an **interrupt** (a key press, a finished disk read, a timer tick). The timer interrupt matters most: it lets the kernel take the CPU back from a program that would never give it up.

A **monolithic kernel** (such as Linux) keeps drivers, file systems and networking inside the kernel for speed; a **microkernel** runs most of these as separate user-mode servers, isolating faults better at the cost of more communication.

## Processes and threads

A **process** is a program in execution: the code plus its registers, its own address space (code, data, heap and stack), its open files and its security identity, all recorded by the kernel in a **process control block**.

A process moves between states:

- **running**: on a CPU right now;
- **ready**: able to run, waiting for a CPU;
- **blocked** (or waiting): waiting for something such as a disk read or a key press;
- **terminated**: finished, waiting for its parent to collect its exit status.

On Unix, new processes are made in two steps. `fork` creates a copy of the calling process; the copy (the **child**) gets return value 0, while the parent gets the child's process ID. The child then usually calls `exec`, which replaces its program with a new one while keeping the same process. A shell runs a command exactly this way. To avoid copying a whole address space, kernels use **copy-on-write**: parent and child share pages until one writes to a page, and only then is it copied.

A **thread** is a flow of execution inside a process. Threads of one process share its memory and open files but each has its own registers and stack. Threads are cheaper to create and switch between than processes, and they can share data directly, which is both their power and their danger (see the lesson on concurrency). A rough rule: processes are for isolation, threads are for cooperation.

Switching the CPU from one process or thread to another is a **context switch**. The kernel saves the registers of the old one, loads those of the new one and, when switching processes, changes the memory mapping. It is costly and disturbs the caches, so schedulers avoid needless switches.

## Scheduling the CPU

With more ready threads than cores, the **scheduler** picks who runs next. Its goals conflict: high **throughput** (jobs finished per hour), short **turnaround time** (time from arrival to completion), short **waiting time**, quick **response** for interactive programs, and **fairness**.

Classic algorithms:

- **First-come, first-served (FCFS)**: run jobs in arrival order to completion. Simple, but one long job makes everyone behind it wait (the "convoy effect").
- **Shortest job first (SJF)**: run the shortest job next. It gives the lowest average waiting time when all jobs are known, but the OS rarely knows how long a job will take, and long jobs can starve.
- **Round robin (RR)**: each job runs for a fixed **time slice** (quantum), then goes to the back of the queue. Good for response time; too small a slice wastes time in context switches, too large a slice turns it back into FCFS.
- **Priority scheduling**: run the highest-priority job. To stop low-priority jobs starving, systems use **aging**, raising a job's priority the longer it waits.

**Preemptive** schedulers can take the CPU away from a running job (using the timer interrupt); **non-preemptive** ones wait for the job to block or finish. Real general-purpose schedulers mix these ideas, and many favour jobs that often block for input, since those are usually interactive.

## Virtual memory and paging

If programs used physical addresses directly, any program could overwrite any other. With **virtual memory**, each process sees its own **virtual address space** (typically code near the bottom, the heap growing up and the stack growing down from near the top). Hardware called the **memory management unit (MMU)** translates every virtual address into a physical address, using tables set up by the kernel.

The usual method is **paging**. Virtual memory is cut into fixed-size **pages** and physical memory into **frames** of the same size; 4 KiB (4,096 bytes) is the common size. A virtual address splits into a **page number** and an **offset** within the page. The **page table** maps page numbers to frame numbers, plus permission bits (readable, writable, executable, user-accessible) and a **valid** (present) bit. With 4 KiB pages the offset is the low 12 bits, because 2^12 = 4096.

If a page is not present, the MMU raises a **page fault** and the kernel takes over. The fault may be:

- a page that was never loaded yet (**demand paging**: programs load lazily, page by page, as they are touched);
- a page that was moved out to disk to free memory (**swapping** or paging out), which must be read back;
- a copy-on-write page that must now be copied;
- a genuine bug, such as following a bad pointer, in which case the process gets a **segmentation fault** and is usually ended.

A full page table for a 64-bit address space would be enormous, so real systems use **multi-level page tables** (a tree, with only the used parts filled in). Walking the tree on every memory access would be slow, so the MMU caches recent translations in a **translation lookaside buffer (TLB)**.

When memory is full the kernel must evict a page. The ideal victim is the page not needed for the longest time, which needs knowledge of the future, so real systems approximate **least recently used (LRU)**, often with the **clock** algorithm. A system that keeps evicting pages it needs at once spends its time moving pages instead of working: **thrashing**.

## File systems

A disk is a huge array of numbered blocks. A **file system** organises them into named files and directories, tracks free space and records metadata such as size, owner, permissions and timestamps.

In Unix-style file systems (such as Linux's ext4) each file is described by an **inode**, a record holding the file's metadata and pointers to its data blocks. The file's name is not in the inode. A **directory** is a special file that lists pairs of (name, inode number). This design has neat consequences:

- A **hard link** is a second directory entry pointing to the same inode. The inode counts its links, and the file's data is freed only when the count reaches zero and no process has it open.
- Renaming a file within one file system just changes a directory entry; no data moves.
- A **symbolic link** is different: a small file containing a path to another name, which can dangle if the target is removed.

Programs use files through **file descriptors**: small integers that index a per-process table of open files kept by the kernel. Descriptors 0, 1 and 2 are standard input, standard output and standard error, so the first file a program opens usually gets descriptor 3. Unix treats pipes, terminals and devices as files too, so the same `read` and `write` calls work on all of them.

A power cut halfway through an update could leave a directory entry pointing at an inode that was never written. Modern file systems use **journaling** (write a description of the change to a log first, then apply it, so recovery can redo or discard it) or **copy-on-write** designs that never overwrite live data in place. Even so, programs that need data to survive a crash must ask the OS to flush it, for example with `fsync`, because writes normally sit in a memory **page cache** for a while before reaching the disk.

## Worked examples

**Example 1: comparing schedulers.** Three jobs arrive at time 0 needing 24, 3 and 3 ms of CPU time. Waiting time is the time a job spends ready but not running.

```python
# Three jobs that all arrive at time 0: (name, CPU time needed in ms)
jobs = [("A", 24), ("B", 3), ("C", 3)]

def fcfs(jobs):
    t, waits = 0, {}
    for name, burst in jobs:          # run each job to completion, in arrival order
        waits[name] = t
        t += burst
    return waits

def sjf(jobs):
    return fcfs(sorted(jobs, key=lambda j: j[1]))   # shortest job first

def round_robin(jobs, quantum):
    remaining = dict(jobs)
    finish, t = {}, 0
    queue = [name for name, _ in jobs]
    while queue:
        name = queue.pop(0)
        run = min(quantum, remaining[name])
        t += run
        remaining[name] -= run
        if remaining[name] == 0:
            finish[name] = t
        else:
            queue.append(name)                       # back of the line
    burst = dict(jobs)
    return {n: finish[n] - burst[n] for n in burst}  # wait = finish - work done

for label, waits in [("FCFS", fcfs(jobs)), ("SJF", sjf(jobs)),
                     ("RR q=4", round_robin(jobs, 4))]:
    avg = sum(waits.values()) / len(waits)
    print(f"{label:7s} waits {waits}  average {avg:.2f} ms")
```

Output:

```
FCFS    waits {'A': 0, 'B': 24, 'C': 27}  average 17.00 ms
SJF     waits {'B': 0, 'C': 3, 'A': 6}  average 3.00 ms
RR q=4  waits {'A': 6, 'B': 4, 'C': 7}  average 5.67 ms
```

Trace round robin by hand: A runs 0 to 4; B runs 4 to 7 (waited 4); C runs 7 to 10 (waited 7); A runs alone from 10 to 30, so it waited 30 − 24 = 6; average 17 / 3 ≈ 5.67 ms. FCFS suffers the convoy effect; SJF is best but needs job lengths in advance; round robin comes close without them (ignoring switch costs).

**Example 2: translating addresses.** With 4 KiB pages, the last three hex digits of an address (12 bits) are the offset and the rest is the page number.

```python
PAGE_SIZE = 4096                     # 4 KiB pages, so the low 12 bits are the offset

# A toy page table: virtual page number -> physical frame number (None = not in RAM)
page_table = {0: 5, 1: 9, 2: None, 3: 2}

def translate(vaddr):
    page, offset = divmod(vaddr, PAGE_SIZE)
    frame = page_table.get(page)
    if frame is None:
        return f"virtual {vaddr:#07x}: page {page} -> PAGE FAULT"
    paddr = frame * PAGE_SIZE + offset
    return f"virtual {vaddr:#07x}: page {page}, offset {offset:#05x} -> physical {paddr:#07x}"

for v in [0x00123, 0x01ABC, 0x02010, 0x03FFF]:
    print(translate(v))
```

Output:

```
virtual 0x00123: page 0, offset 0x123 -> physical 0x05123
virtual 0x01abc: page 1, offset 0xabc -> physical 0x09abc
virtual 0x02010: page 2 -> PAGE FAULT
virtual 0x03fff: page 3, offset 0xfff -> physical 0x02fff
```

Check the second line: 0x1ABC = 6844 = 1 × 4096 + 2748, so page 1, offset 2748 (0xABC). Frame 9 gives 9 × 4096 + 2748 = 39612 = 0x9ABC. Only the page number changes; the offset is kept.

**Example 3: fork gives the child its own memory.** (Unix only; `os.waitstatus_to_exitcode` needs Python 3.9 or later.)

```python
import os

counter = 100
pid = os.fork()                      # one process goes in, two come out
if pid == 0:
    counter += 1                     # only the child's copy changes
    print("child: counter =", counter, flush=True)
    os._exit(7)                      # end the child with exit status 7
else:
    _, status = os.waitpid(pid, 0)   # parent waits for the child to finish
    print("parent: child exit status =", os.waitstatus_to_exitcode(status))
    print("parent: counter =", counter)
```

Output:

```
child: counter = 101
parent: child exit status = 7
parent: counter = 100
```

After `fork`, the two processes have separate address spaces, so the child's change is invisible to the parent. The order of the lines is fixed because the parent prints only after `waitpid` returns. `flush=True` matters: `os._exit` ends the child at once without flushing Python's output buffer.

**Example 4: names and inodes.** This creates a file, gives it a second name with a hard link, then deletes the first name.

```python
import os, tempfile

with tempfile.TemporaryDirectory() as d:
    a = os.path.join(d, "notes.txt")
    b = os.path.join(d, "same-notes.txt")
    with open(a, "w") as f:
        f.write("hello\n")
    os.link(a, b)                    # a second name (hard link) for the same file
    sa, sb = os.stat(a), os.stat(b)
    print("same inode:", sa.st_ino == sb.st_ino)
    print("link count:", sa.st_nlink)
    os.remove(a)                     # remove one name ...
    print("still readable:", open(b).read().strip())
    print("link count now:", os.stat(b).st_nlink)
```

Output:

```
same inode: True
link count: 2
still readable: hello
link count now: 1
```

"Deleting" removes a name; the data goes only when the last name is gone, which is why the Unix system call is called `unlink`.

## Common mistakes

- Treating "process" and "program" as the same thing. One program file can be running as many processes at once.
- Thinking threads in one process are isolated like processes. They share memory, so one thread's bug can corrupt another's data.
- Believing virtual memory just means "using the disk as RAM"; its main job is isolation.
- Assuming a `write` has reached the disk once it returns. It usually sits in the page cache until flushed.
- Forgetting that a segmentation fault is the OS protecting memory, not a random crash.

## Key terms

- **kernel**: the part of the OS that runs in privileged mode and controls the hardware.
- **system call**: a controlled request from a user program to the kernel.
- **process**: a running program with its own address space and resources.
- **thread**: a flow of execution within a process, sharing its memory.
- **context switch**: saving one thread's CPU state and loading another's.
- **virtual memory**: giving each process its own address space, translated to physical memory by hardware.
- **page table**: the kernel-maintained map from pages to frames, with permissions.
- **page fault**: the trap raised when a page is not present or the access is not allowed.
- **inode**: the record holding a file's metadata and the location of its data.
- **file descriptor**: a small integer naming an open file within a process.
- **journaling**: logging intended changes so a file system can recover after a crash.

## Check yourself

1. Why can a user program not simply disable interrupts?
Answer: disabling interrupts is a privileged instruction; in user mode the hardware refuses it and traps to the kernel, which protects the system from programs that never give back the CPU.

2. What does `fork` return to the parent and to the child?
Answer: the child's process ID to the parent, and 0 to the child (or −1 to the parent on failure).

3. Four jobs of 8, 4, 2 and 1 ms arrive together. What is the average waiting time under SJF?
Answer: order 1, 2, 4, 8; waits 0, 1, 3, 7; average 11 / 4 = 2.75 ms.

4. With 4 KiB pages, what are the page number and offset of virtual address 0x5A3F?
Answer: page 5 and offset 0xA3F, because the low 12 bits (three hex digits) are the offset.

5. Give two different reasons a page fault might happen.
Answer: any two of: the page has not been loaded yet (demand paging), it was swapped out to disk, it is a copy-on-write page being written, or the access is invalid (a bug).

6. What is thrashing?
Answer: a state where memory is so overcommitted that the system spends most of its time moving pages between memory and disk instead of doing useful work.

7. Why is a file not freed when you remove one of two hard links to it?
Answer: both names point to the same inode; the inode's link count drops from 2 to 1, and data is freed only when it reaches 0 and no process has the file open.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "System call", "Process (computing)", "Scheduling (computing)", "Virtual memory", "Page table", "Translation lookaside buffer" and "Inode".
- [Wikibooks](https://en.wikibooks.org): the book "Operating System Design" for a structured walk through these topics.
- [Python documentation](https://docs.python.org/3/): the `os` module (`fork`, `waitpid`, `open`, `read`, `write`, `link`, `stat`).
- [MIT OpenCourseWare](https://ocw.mit.edu): operating-system engineering courses, whose labs build a small Unix-like kernel.
