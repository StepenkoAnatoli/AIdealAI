---
title: Distributed systems
subject: 0613/distributed-systems
order: 1
levels: [7]
sources: [wikipedia-en, python-docs, wikibooks]
further_reading: [mit-ocw]
---
# Distributed systems

A **distributed system** is a set of computers that work together over a network and appear to users as one system: a search engine, a payment network, a cloud database. Many machines bring capacity and fault tolerance, but messages are slow, can be lost or delayed, machines fail independently, and there is no clock everyone agrees on. This lesson covers why networks must be treated as unreliable, what latency means in practice, how data is replicated, the main consistency models, the CAP theorem stated carefully, how consensus works in outline, and how distributed systems order events without a shared clock.

## Networks fail, and you cannot always tell

On one computer, a function call either returns or the whole program crashes. Across a network there is a third outcome: **no answer**. If a client sends a request and hears nothing back, any of these may have happened:

- the request was lost before arriving;
- the server is down, or very slow because it is overloaded or paused for garbage collection;
- the server did the work, but the reply was lost.

The client cannot tell which. It can only wait for a **timeout**, which is a guess: too short and a slow but healthy server is declared dead; too long and users wait on a dead one.

Since a request may have run though no reply came, retrying is safe only if the operation is **idempotent**: doing it twice has the same effect as once. "Set the balance to 50" is idempotent; "add 10 to the balance" is not. Payment systems therefore tag each operation with a unique **request ID** and remember IDs already processed. Retries are usually spaced out by **exponential backoff** (wait 0.1 s, then 0.2, 0.4, 0.8 and so on), often with random **jitter** so that thousands of clients do not retry in lockstep.

The **fallacies of distributed computing**, a list drawn up by engineers at Sun Microsystems in the 1990s, name the assumptions newcomers wrongly make, starting with "the network is reliable", "latency is zero" and "bandwidth is infinite".

In a **network partition** the network splits into groups that cannot reach each other while every machine keeps running; to each side, the other looks dead. Partitions are rare but not rare enough to ignore.

## Latency

**Latency** is the time a message takes to travel; **bandwidth** is how much data per second the link can carry. More bandwidth does not reduce latency, and latency has a hard floor: light in optical fibre travels at roughly two-thirds of its speed in a vacuum, about 200,000 km per second. Within one data centre a round trip takes well under a millisecond; between continents it takes tens to hundreds of milliseconds.

A page making 20 requests one after another to a server with a 50 ms round trip spends a second just waiting, so systems batch requests, run them in parallel, cache near users and replicate data across regions. Any design where every operation waits for other continents to agree will be slow, the practical heart of the consistency trade-offs below.

**Tail latency** matters too: a request that fans out to 100 servers waits for the slowest of them.

## Replication

**Replication** keeps copies of data on several machines, for availability, durability, read capacity and nearness to users. The hard part is keeping copies in step. Three arrangements:

- **Single leader** (primary-backup): all writes go to one leader, which sends changes to **followers**. Reads may go to followers. If the leader fails, a follower must be promoted, a step that needs care so that two machines do not both believe they are leader (**split brain**).
- **Multi-leader**: several replicas accept writes, for example one per region, and exchange changes. Concurrent writes to the same item can conflict and must be resolved.
- **Leaderless**: clients write to and read from several replicas directly, using **quorums** (described below).

Replication is **synchronous** (the leader waits for followers before telling the client "done") or **asynchronous** (it replies at once and ships the change later). Synchronous loses no confirmed write if the leader dies, but a slow follower slows every write; asynchronous is fast, but recent writes may vanish if the leader fails.

In a leaderless system with N replicas, if each write must be confirmed by W replicas and each read asks R replicas, then **R + W > N** guarantees that every read quorum overlaps every write quorum in at least one replica, so a read sees the latest confirmed write (given a way, such as version numbers, to tell which reply is newest). A common choice is N = 3, W = 2, R = 2.

## Consistency models

A **consistency model** is a promise about what reads may return when data is replicated. The main ones, from strongest to weakest:

- **Linearizability** (strong consistency): the system behaves as if there were a single copy and each operation took effect at one instant between its start and its end. Once any client has read a new value, no client can afterwards read the old one.
- **Causal consistency**: operations that are causally related (a reply after the message it answers) are seen in that order by everyone; unrelated, concurrent operations may be seen in different orders.
- **Session guarantees**, such as **read-your-writes**: you always see your own updates, even if others may not yet.
- **Eventual consistency**: if writes stop, all replicas will eventually hold the same value; in the meantime reads may be stale or differ between replicas.

Stronger models are easier to program against but need more coordination, costing latency and, during partitions, availability. Weaker ones push the handling of stale or conflicting data onto the application. **CRDTs** (conflict-free replicated data types) merge concurrent updates automatically, easing this, for example in collaborative editors.

## The CAP theorem, stated carefully

The **CAP theorem** is often summarised as "consistency, availability, partition tolerance: pick two", a slogan that misleads. Eric Brewer proposed the idea as a conjecture in 2000, and Seth Gilbert and Nancy Lynch proved a precise version in 2002. In that version:

- **C** means linearizability;
- **A** means every request received by a non-failed node must eventually get a non-error response;
- **P** means the system keeps operating even though the network may lose arbitrarily many messages between nodes.

The theorem says no system can guarantee both C and A in every execution when partitions can occur. The reasoning is short: split the nodes into two sides that cannot communicate, and write a new value on one side. If a node on the other side must answer a read (availability), it cannot know about the write, so it returns the old value, breaking linearizability; to stay linearizable it must refuse or wait, breaking availability.

Points that the slogan hides:

- Partitions are not optional in a real network, so the actual choice is what to do **during a partition**: stay consistent and refuse some requests (often called CP), or keep answering and accept possibly stale or conflicting data (AP).
- When there is no partition, a system can offer both C and A. The theorem says nothing about that normal case.
- C and A here are specific, extreme definitions. Many useful systems offer neither in full: weaker consistency than linearizability and less than total availability.
- The more everyday trade-off is between consistency and **latency**, present even without failures. Daniel Abadi's **PACELC** formulation (2012) captures this: if Partitioned, choose Availability or Consistency; Else, choose Latency or Consistency.

## Consensus in outline

Many problems reduce to **consensus**: getting machines to agree on one value, such as who is leader or which command comes next in a replicated log. All non-faulty nodes must decide the same value (**agreement**), a value someone proposed (**validity**), and eventually decide (**termination**).

Two famous results frame the problem. The **Two Generals** problem shows that over a link that can lose messages, two parties can never be certain they agree. The **FLP result** (Fischer, Lynch and Paterson, 1985) shows that in a fully asynchronous system, where messages can be delayed without bound, no deterministic algorithm can guarantee consensus terminates if even one process may crash. Practical algorithms use timeouts: always safe, and making progress whenever the network behaves well for long enough.

The standard practical algorithms are **Paxos** (Leslie Lamport; its main paper was published in 1998) and **Raft** (Diego Ongaro and John Ousterhout, 2014), designed to be easier to understand. In outline, Raft works like this:

1. Nodes elect a **leader**. A candidate asks for votes and wins with a **majority**; each **term** has at most one leader.
2. Clients send commands to the leader, which appends them to its **log** and sends them to followers.
3. Once a majority has stored an entry, it is **committed**, and every node applies committed entries in log order to its own copy of the state.
4. If the leader goes silent past a timeout, a new election begins with a higher term number.

Majorities are the key: any two majorities of the same group share at least one node, so a new leader can always learn every committed entry. With 2f + 1 nodes the system tolerates f crashed nodes: 3 nodes survive 1 failure, 5 survive 2. Tolerating nodes that lie or misbehave (**Byzantine faults**) is harder and needs at least 3f + 1 nodes.

## Clocks and ordering events

Each computer's clock drifts. The **Network Time Protocol (NTP)** keeps clocks close, often within milliseconds over the internet, but never equal, and a corrected clock can jump backwards, so timestamps from different machines cannot reliably order close events. "Last write wins" based on wall-clock time can silently throw away a write that was really later.

Leslie Lamport's 1978 paper on time and ordering in distributed systems gave the alternative: order events by **causality** instead of by clock time. Event a **happened before** event b if they are on the same process and a came first, or a is the sending of a message and b its receipt, or through a chain of such steps. Events with no such chain either way are **concurrent**. **Lamport clocks** assign a number to each event so that if a happened before b, a's number is smaller. **Vector clocks** keep one counter per process and go further: comparing two vectors tells you whether one event happened before the other or whether they are concurrent, which is exactly what is needed to detect conflicting writes.

Physical time can still be used with care: Google's Spanner database (described in 2012) bounds clock uncertainty with GPS and atomic clocks and waits out that uncertainty before confirming writes.

## Worked examples

**Example 1: Lamport clocks.**

```python
# Lamport clocks: each process keeps a counter.
#   local event or send: counter += 1 (a message carries the counter)
#   receive:             counter = max(counter, message time) + 1
clock = {"P1": 0, "P2": 0, "P3": 0}

def local(p, what):
    clock[p] += 1
    print(f"{p} {what:22s} time {clock[p]}")

def send(p, what):
    local(p, what)
    return clock[p]                      # the timestamp travels with the message

def receive(p, stamp, what):
    clock[p] = max(clock[p], stamp) + 1
    print(f"{p} {what:22s} time {clock[p]}")

local("P1", "edits a document")
m1 = send("P1", "sends m1 to P2")
local("P3", "does local work")
local("P3", "does more local work")
local("P3", "and more")
receive("P2", m1, "receives m1")
m2 = send("P2", "sends m2 to P3")
receive("P3", m2, "receives m2")
```

Output:

```
P1 edits a document       time 1
P1 sends m1 to P2         time 2
P3 does local work        time 1
P3 does more local work   time 2
P3 and more               time 3
P2 receives m1            time 3
P2 sends m2 to P3         time 4
P3 receives m2            time 5
```

P2 receives m1 stamped 2 with its counter at 0, so it jumps to max(0, 2) + 1 = 3. P3, at 3, receives m2 stamped 4 and moves to max(3, 4) + 1 = 5. Every send has a smaller number than its receive. The converse fails: P3's "and more" and P2's receipt of m1 both have time 3 but are unrelated, so numbers alone do not prove causation.

**Example 2: vector clocks detect conflicts.**

```python
# Vector clocks: one counter per process; compare them to find causal order.
def happened_before(a, b):
    return all(x <= y for x, y in zip(a, b)) and a != b

def relation(a, b):
    if happened_before(a, b):
        return "a happened before b"
    if happened_before(b, a):
        return "b happened before a"
    return "concurrent: neither caused the other"

base = [1, 0, 0]     # replica 0 wrote x = 1, and both other replicas saw it
w1 = [2, 0, 0]       # replica 0 then writes x = 2
w2 = [1, 1, 0]       # meanwhile replica 1 writes x = 3, without seeing w1
w3 = [2, 1, 1]       # replica 2 writes x = 4 after seeing both

print("base vs w1:", relation(base, w1))
print("w1 vs w2:  ", relation(w1, w2))
print("w2 vs w3:  ", relation(w2, w3))
merged = [max(x, y) for x, y in zip(w1, w2)]
print("merge of w1 and w2:", merged)
```

Output:

```
base vs w1: a happened before b
w1 vs w2:   concurrent: neither caused the other
w2 vs w3:   a happened before b
merge of w1 and w2: [2, 1, 0]
```

w1 = [2, 0, 0] and w2 = [1, 1, 0]: each is larger in one position, so neither saw the other: conflicting writes to resolve. The element-wise maximum is the clock of an event that has seen both.

**Example 3: quorum overlap.** Check every possible write quorum against every possible read quorum.

```python
from itertools import combinations

def always_overlap(n, w, r):
    nodes = range(n)
    return all(set(ws) & set(rs)
               for ws in combinations(nodes, w)
               for rs in combinations(nodes, r))

for n, w, r in [(3, 2, 2), (3, 1, 1), (5, 3, 3), (5, 4, 2), (5, 2, 3)]:
    print(f"N={n} W={w} R={r}: R+W>N is {r + w > n}, every read meets the latest write: {always_overlap(n, w, r)}")
```

Output:

```
N=3 W=2 R=2: R+W>N is True, every read meets the latest write: True
N=3 W=1 R=1: R+W>N is False, every read meets the latest write: False
N=5 W=3 R=3: R+W>N is True, every read meets the latest write: True
N=5 W=4 R=2: R+W>N is True, every read meets the latest write: True
N=5 W=2 R=3: R+W>N is False, every read meets the latest write: False
```

Whenever R + W > N, some replica is in both quorums (the pigeonhole principle). With N = 5, W = 2, R = 3 a read can hit exactly the three replicas a write missed.

**Example 4: the floor on latency.** New York and London are about 5,600 km apart. At about 200,000 km/s in fibre, a round trip takes at least 2 × 5,600 / 200,000 s = 56 ms before any detours or processing, so a protocol needing two such round trips per write cannot beat about 110 ms.

## Common mistakes

- Treating a timeout as proof the operation did not happen.
- Retrying non-idempotent operations without request IDs, which can, for example, charge a customer twice.
- Reading CAP as "pick any two". Partitions happen; the choice is about behaviour during them.
- Ordering events across machines by wall-clock timestamps.
- Running consensus on an even number of nodes for extra safety: 4 nodes tolerate only 1 failure, the same as 3.

## Key terms

- **partition**: a network failure that splits nodes into groups unable to communicate.
- **idempotent**: having the same effect whether performed once or many times.
- **quorum**: the number of replicas that must take part in a read or write.
- **linearizability**: behaving as if there were one copy, with each operation taking effect at a single instant.
- **eventual consistency**: replicas converge once writes stop.
- **CAP theorem**: during a partition, a system cannot be both linearizable and always available.
- **consensus**: agreement among nodes on a single value despite failures.
- **happened-before**: the causal ordering of events defined by Lamport.
- **vector clock**: per-process counters that reveal whether two events are ordered or concurrent.

## Check yourself

1. A request times out. Give three things that might have happened.
Answer: the request was lost; the server crashed or is slow; or the work was done and the reply lost.

2. Which is idempotent: "set status to shipped" or "add one item to the cart"?
Answer: "set status to shipped"; repeating it changes nothing further.

3. With N = 5 replicas and W = 3, what is the smallest R that guarantees reads see the latest write?
Answer: R = 3, since R + W must exceed 5.

4. State precisely what the CAP theorem rules out.
Answer: a system that, when network partitions can occur, guarantees both linearizability and that every request to a non-failed node gets a non-error response.

5. How many node failures can a 7-node Raft cluster survive, and why?
Answer: 3. A majority of 7 is 4, so the cluster keeps working while at least 4 nodes are up.

6. Are the vector clocks [3, 1, 2] and [2, 2, 2] ordered or concurrent?
Answer: concurrent: the first is larger in position 0, the second in position 1.

7. Why is "last write wins" by wall-clock time risky?
Answer: clocks on different machines differ and can jump, so a causally later write can carry an earlier timestamp and be discarded.

## Sources and further reading
- [English Wikipedia (Wikimedia's cleaned parquet export, 2023-11-01)](https://en.wikipedia.org): articles "Fallacies of distributed computing", "CAP theorem", "PACELC theorem", "Raft (algorithm)", "Paxos (computer science)", "Lamport timestamp" and "Vector clock".
- [MIT OpenCourseWare](https://ocw.mit.edu): the graduate distributed-systems course, whose labs build a Raft-based replicated service.
- [Python documentation](https://docs.python.org/3/): the `itertools` module used in Example 3, and `asyncio` for writing networked programs with timeouts.
- [Wikibooks](https://en.wikibooks.org): books on computer networks for the underlying protocols.
