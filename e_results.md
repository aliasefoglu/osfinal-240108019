# Part E - Disk scheduling and file I/O (results)

## E1. Disk scheduling (disk_output.txt)
Head at 33, requests 134 131 27 65 101 172 75 103, cylinders 0-199.

| Algorithm | Order of service | TOTAL head movement |
|---|---|---|
| FCFS | 33 -> 134 -> 131 -> 27 -> 65 -> 101 -> 172 -> 75 -> 103 | 478 |
| SSTF | 33 -> 27 -> 65 -> 75 -> 101 -> 103 -> 131 -> 134 -> 172 | 151 |
| SCAN | 33 -> 65 -> 75 -> 101 -> 103 -> 131 -> 134 -> 172 -> 199 -> 27 | 338 |
| CLOOK | 33 -> 65 -> 75 -> 101 -> 103 -> 131 -> 134 -> 172 -> 27 | 284 |

SSTF moved the head the least (151), about 3 times less than FCFS (478). For my requests
SSTF first goes down to 27 (only 6 cylinders away) and then just moves up once through all
the other requests. SCAN has to go up to 199 and come back down to 27, and CLOOK has to
jump back from 172 to 27 (145 cylinders, the jump counts as movement).

## E2. File I/O on my own disk (fileio_output.txt)
S = 128 MB, median of 3 runs. Python `open(..., buffering=0)`, so every `write()` is one
real call to the OS.

| Test | Median time | Speed |
|---|---|---|
| write 128 MB, 4 KB blocks, no fsync | 0.773 s | 165.5 MB/s |
| write 128 MB, 64 KB blocks, no fsync | 0.123 s | 1039.6 MB/s |
| write 128 MB, 1 MB blocks, no fsync | 0.056 s | 2271.9 MB/s |
| write 128 MB, 4 KB blocks, one fsync at the end | 0.719 s | 178.0 MB/s |
| write 128 MB, 64 KB blocks, one fsync at the end | 0.178 s | 720.8 MB/s |
| write 128 MB, 1 MB blocks, one fsync at the end | 0.099 s | 1288.8 MB/s |
| write 2 MB, 4 KB blocks, fsync after every block (512 fsyncs) | 0.245 s | 8.2 MB/s (0.479 ms per block) |
| read 128 MB, first read | 0.059 s | 2155.5 MB/s |
| read 128 MB, second read right after | 0.061 s | 2113.6 MB/s |

Predictions vs results:
- I predicted that 1 MB blocks would be faster than 4 KB blocks. Correct: 1 MB blocks were
  about 14 times faster (0.056 s vs 0.773 s). With 4 KB blocks the program makes 32,768
  write calls, with 1 MB blocks only 128, and every call to the OS has a fixed cost.
- I predicted that fsync would make writing about 10 times slower. It depends on how often
  fsync is called. One fsync at the end made the 1 MB test only 1.8 times slower
  (0.056 s -> 0.099 s; for 4 KB blocks the difference was within the noise). But fsync after
  every 4 KB block gave only 8.2 MB/s, about 20 times slower than 4 KB blocks without fsync
  (165.5 MB/s) and about 280 times slower than 1 MB blocks without fsync.

## Q12. Why can writing without fsync be faster than the disk really is? Where is the data?
Without fsync, the OS can return after accepting the data into its file cache in RAM,
without waiting for all the data to be written to the SSD. The rest is written later, in
the background. So the time I measure can be mostly the time to copy into RAM, not the
time of the disk.
At that moment the data is in RAM (the Windows file cache), not yet safely on the disk:
if the power went off, it could be lost.
My numbers show this: when I force the data to the disk, it gets slower. One fsync at the
end added about 0.04 s to the 1 MB test, and with an fsync after every 4 KB block the speed
fell to 8.2 MB/s, because then every block has to wait for the disk (about 0.48 ms each).

## Q13. Why is the second read faster? What would make it slow again?
In my test the second read was NOT faster: both reads were about 2.1 GB/s (0.059 s and
0.061 s). I think the reason is that my program wrote the file just before reading it, so
the whole 128 MB file was still in the Windows file cache in RAM (my laptop had about
19 GB of available RAM when I measured it in Part A; I did not measure it again in E2). So the first read was likely already served from the cache,
which may explain why the second read was not faster.
Normally the second read is faster because after the first read the file stays in the
cache, and reading from RAM is much faster than reading from the disk.
It would be slow again if the file is not in the cache any more: after a restart, when other
programs need the memory and Windows removes the file from the cache, when the file is
bigger than the free RAM, or when the cache is cleared on purpose. I did not test these
cases, so this is what I expect, not what I measured.

## Q14. SSDs have no moving head. Is disk scheduling still useful for them?
The main reason for SSTF, SCAN and CLOOK is to reduce head movement. In E1 SSTF moved the
head 151 cylinders instead of 478 with FCFS. On a hard disk this saves a lot of time,
because moving the head (seek) takes milliseconds. An SSD has no head: reading block 27 or
block 172 costs about the same, so sorting the requests by cylinder number does not help
much on an SSD.
But some scheduling is still useful. E2 showed that a few big requests are much faster than
many small ones (1 MB blocks 14 times faster than 4 KB blocks), and that every request that
must wait for the device is expensive (0.48 ms per 4 KB block with fsync). So an I/O
scheduler for an SSD can still help by merging small requests into bigger ones, by
deciding which requests go first (for example reads before background writes) and by being
fair between programs. So ordering requests by cylinder position is much less useful for
SSDs, but merging requests, managing priorities and ensuring fairness are still useful.