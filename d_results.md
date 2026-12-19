# Part D - Threads, synchronization and deadlock (results)

Python 3.13.9 (the conda Python in my terminal), PROD = 4, CONS = 3, BUF = 5, K = 4700.

## D1. Race condition (race_output.txt)
4 threads, each does `counter += 1` 200,000 times, so the correct result is 800,000.

| Test | Lost updates (5 runs) | Average time |
|---|---|---|
| 1) `counter += 1`, no lock | 0, 0, 0, 0, 0 | 0.074 s |
| 2) `counter += 1`, no lock, switch interval 0.000001 s | 0, 0, 0, 0, 0 | 0.095 s |
| 3) read / function call / write, no lock, switch interval 0.000001 s | 467,696 / 434,282 / 460,299 / 470,474 / 465,830 | 0.178 s |
| 4) `counter += 1` with `threading.Lock` | 0, 0, 0, 0, 0 | 0.773 s |
| 5) read / call / write with `threading.Lock` | 0, 0, 0, 0, 0 | 1.976 s |

Prediction: I expected about 100,000 lost updates. With the plain `counter += 1` I never
lost a single update, even after 10 runs. This was the result that surprised me most.

Why I did not lose updates, and what `sys.setswitchinterval` changes:
In CPython only one thread can run Python code at a time (the GIL). The switch interval
(default 0.005 s) is how long a thread may run before Python asks it to give the GIL to
another thread. `sys.setswitchinterval(0.000001)` makes Python ask much more often.
As far as I understand, the running thread gives the GIL away only at certain points in
the bytecode (for example at a function call or at the start of the next loop round).
In my test with CPython 3.13.9 (with the GIL) this did not happen between reading
`counter` and writing it back: `counter += 1` behaved like one step and no update was
lost in 10 runs, even with a tiny switch interval.  This may be different in other
Python versions (for example the free-threaded build without the GIL). Changing the interval only
made the program a bit slower (0.074 s -> 0.095 s), because of more thread switches.

To show that the race is still real, test 3 does the same in three steps: read the value,
call an empty function, write value + 1. Now a switch can happen after the read, another
thread writes a newer value, and then the first thread overwrites it with its old value.
More than half of the updates were lost. With a Lock around these steps the result was
always 800,000.

Cost of the Lock: 0.773 s with the lock vs 0.074 s without, about 10.5x slower in this
run (in a first run without saving to a file it was 3.6x: 0.270 s vs 0.074 s). The time
with the lock changed a lot between runs (0.29 s to 1.19 s), I think because the 4 threads
compete for the same lock and it depends on when Windows wakes them up.

## D2. Bounded buffer (buffer_output.txt)
Two `threading.Semaphore` objects (`empty` starts at BUF, `full` starts at 0) and one
`threading.Lock` around the change of the buffer and its two indexes. Producer j makes
the items j, j+4, j+8, ... up to 4700. After the producers are done, one "stop" item per
consumer ends the consumers.

| Slots | 3 runs | Median | Every item once | SUM |
|---|---|---|---|---|
| 1 | 0.174, 0.199, 0.212 s | 0.199 s | True | 11047350 = EXPECTED |
| 5 (BUF) | 0.088, 0.114, 0.117 s | 0.114 s | True | 11047350 = EXPECTED |
| 50 (10*BUF) | 0.037, 0.046, 0.046 s | 0.046 s | True | 11047350 = EXPECTED |

Expected sum = 4700 * 4701 / 2 = 11,047,350.
Prediction: I predicted that 50 slots would be fastest. This was correct.

## D3. Dining philosophers (philo_output.txt)
Version 1 (everybody takes the left fork, waits 0.1 s, then takes the right fork):
after 3 s without a meal the watchdog printed DEADLOCK. Every fork f was held by
philosopher f and every philosopher p was waiting for fork p+1. Nobody ate (0 meals).

Version 2 (fix: always take the fork with the smaller number first): no deadlock in 30 s.
Meals per philosopher: [74, 147, 148, 149, 73] (total 591).
Philosophers 0 and 4 ate only about half as often as the others. Both of them want
fork 0 first, so they often wait for each other. The fix removes the deadlock, but it is
not completely fair.

## Q9. Wait-for graph of the deadlock, and which Coffman condition the fix breaks
Wait-for graph from the DEADLOCK output (an arrow means "waits for"):

```
              P0
           ^      \
     fork 0        fork 1
        /             v
      P4               P1
       ^               |
     fork 4          fork 2
        \              v
         P3 <-fork 3-- P2
```
(An arrow from Pa to Pb with "fork f" means: Pa waits for fork f, which Pb holds.)
P0 -> P1 -> P2 -> P3 -> P4 -> P0. It is one cycle with all 5 philosophers, so it is a
deadlock.

The four Coffman conditions were all true in version 1:
1. Mutual exclusion: a fork (Lock) can be held by only one philosopher.
2. Hold and wait: each philosopher holds the left fork while waiting for the right one.
3. No preemption: nobody can take a fork away from another philosopher.
4. Circular wait: the cycle above.

My fix breaks circular wait. All philosophers take the forks in the same global order
(smaller number first). Philosopher 4 now takes fork 0 before fork 4, like philosopher 0,
so they compete for fork 0 first, and a cycle where everyone holds one fork and waits for
the next one cannot happen anymore.

## Q10. Removing the Lock / taking the Lock before the semaphore
Without the Lock (`--nolock`): in the normal version I saw no error in 5 runs, probably
for the same reason as in D1 (in my test no thread switch happened between reading and
changing the index). When I added a function call between reading the index and writing it, it went
wrong in all 5 runs: 655-787 items were missing and about the same number were consumed
twice (two producers wrote into the same slot, or two consumers read the same slot), the
SUM was wrong, and in 3 runs the program got stuck, probably because a "stop" item was
overwritten and a consumer waited forever. So the semaphores only count the slots,
the Lock is needed so that two threads do not change the same slot and index at once.

Lock before the semaphore (`--lockfirst`): the program got stuck and my 5 s timeout
reported it. A thread takes the Lock and then waits on the semaphore (for
example a producer waits for a free slot while holding the Lock). The thread that could
free a slot (a consumer) first needs the Lock, so it waits for the producer, and the
producer waits for it: a deadlock. The Lock must be taken only after the wait on the
semaphore.

## Q11. Timing with 1, BUF and 10*BUF slots
1 slot: 0.199 s, 5 slots: 0.114 s, 50 slots: 0.046 s (medians), so 50 slots was about
4x faster than 1 slot.
With 1 slot the producers and consumers have to take turns all the time: after every
single item a producer must wait until a consumer takes it, and a consumer must wait for
the next item. Almost every put and get blocks and causes a thread switch.
With more slots a producer can put several items without waiting and a consumer can take
several items in a row, so there is less waiting and fewer switches. In my runs going
from 1 to 5 slots made it 1.7x faster and going from 5 to 50 slots another 2.5x. The
times also changed between runs, so part of the difference depends on the scheduling.
With 50 slots the work was not shared equally between consumers ([3300, 350, 1050]),
because one consumer could take many items in a row while the others were waiting.