# Part C - Memory and paging (results)

## C2. Simulator results (paging_output.txt)
| Algorithm | F=4 | F=5 |
|---|---|---|
| FIFO | 8 | 8 |
| LRU | 8 | 8 |
| OPT | 7 | 7 |
| CLOCK | 8 | 8 |

My paper (photos/c1.jpg, c1_2.jpg, c1_3.jpg, c1_4.jpg) and the program agree: LRU 8 faults and Clock 8 faults with
4 frames, and the frames after every step are the same as in paging_steps.txt.

Predictions vs results:
- I predicted about 10 faults for LRU with 4 frames. The real number is 8. I was too
  high: after the first 4 pages are loaded, only 4 more faults happen.
- I predicted that one more frame would help FIFO. It did not help: FIFO has 8 faults
  with 4 and with 5 frames. My string has 7 different pages, so at least 7 faults always
  happen (first loads). With 4 frames there is only 1 fault more than that, so one more
  frame has almost nothing to improve.

Belady search: my program goes through the strings of length 12 in a fixed order (with
pages renamed in the order 0, 1, 2, ...), skips the textbook string and stops at the
first string where FIFO with 4 frames is worse than with 3 frames. It tried 2,900,514
strings and found `0 1 2 3 0 1 4 0 1 2 5 4`: FIFO has 9 faults with 3 frames but
10 faults with 4 frames. The string it found looks quite similar to the textbook example.
It does not check all possible strings, it only stops at the first good one.

## C3. First touch (touch_results.txt)
S = 128 MB, so touch.py reserves S/2 = 64 MB with mmap (anonymous memory) and writes one
byte into every page of 4096 bytes: 64 MB / 4 KB = 16,384 pages.
Tool for page faults: PowerShell, `Get-CimInstance Win32_Process` property `PageFaults`
(total page faults of the process) and `WorkingSetSize` (memory in RAM).

| Run | Faults before | Memory before | Pass 1 time | New faults pass 1 | Memory after pass 1 | Pass 2 time | New faults pass 2 | Memory after pass 2 |
|---|---|---|---|---|---|---|---|---|
| 1 | 4100 | 15.7 MB | 37.6 ms | 16,437 | 79.7 MB | 1.8 ms | 13 | 79.7 MB |
| 2 | 4004 | 15.3 MB | 41.7 ms | 16,438 | 79.4 MB | 1.7 ms | 12 | 79.4 MB |
| 3 | 4014 | 15.4 MB | 29.3 ms | 16,439 | 79.4 MB | 1.1 ms | 12 | 79.4 MB |

The first pass was 20.5x, 24.2x and 27.7x slower than the second pass.

## Q6. Why is the first pass slower than the second?
When mmap reserves 64 MB, Windows does not give real RAM to these pages yet. The first
time I write into a page, the CPU finds no mapping for it and makes a page fault. Then
Windows finds a free physical page, fills it with zeros, puts it into the page table and
lets my program continue. This happens 16,384 times, so the first pass is slow.
In the second pass all pages are already in RAM and in the page table, so writing a byte
is just a normal memory write, without requiring a page fault for each write. That is
why it was 20-28 times faster.

Expected faults for the first pass: 64 MB / 4096 B = 16,384.
I saw 16,437-16,439, so about 50 more than expected. I think the extra ones come from
my measuring itself and from Python: between the measurements the program starts a
PowerShell process and Python allocates some small objects, which also touches new
pages. This also explains the 12-13 faults in the second pass, where my 64 MB were
already in RAM. The memory used by the process also grew by about 64 MB
(from 15.5 MB to 79.5 MB) after the first pass and did not grow in the second pass,
which fits exactly with 16,384 new pages.
My prediction (about 16,384 faults, second pass faster) was very close: I saw on average
16,438 faults in the first pass, and the second pass was 20.5-27.7x faster.

## Q7. Are these the same kind of faults as in the simulator?
Not really. In the simulator a fault means that the page is not in one of the few frames,
so it must be loaded (in a real system usually from disk) and maybe another page must be
thrown out. In touch.py the pages are new and empty, so Windows should only have to give
a zeroed page of RAM and update the page table, without reading anything from disk.
In Part A my laptop had 19.1 GB of available RAM. I did not measure it again during C3,
but 64 MB is very small compared to that, so probably no page had to be thrown out.

- Minor (soft) page fault: the page does not need the disk. The OS only has to map a
  page that is already in RAM or give a new zero-filled page. This is fast (microseconds).
  I think the faults in touch.py are mostly this kind.
- Major (hard) page fault: the page is not in RAM and must be read from disk (from the
  page file or from a file). This is much slower (milliseconds on a disk).

The Windows PageFaults counter that I used counts both kinds together, so I cannot prove
from this number alone that all of them were minor. But the first pass took only about
30-40 ms for 16,384 faults (about 2-3 microseconds each), which is far too fast for disk
reads, so most of them were likely minor faults.

## Q8. Best algorithm, LRU vs OPT, and why a real OS cannot use OPT
OPT was the best for my string: 7 faults with 4 and with 5 frames. 7 is also the lowest
possible number, because my string has 7 different pages and every first load is a
fault. LRU had 8 faults, so it was only 1 fault worse than OPT (FIFO and Clock also 8).

A real OS cannot use OPT because OPT has to know the future: it replaces the page that
will be used again the latest. When a fault happens, the OS does not know which pages the
program will use next. In my simulator it works only because the whole reference string
is known before the start. OPT is still useful as the best possible result to compare
other algorithms with. LRU tries to guess the future from the past (a page that was not
used for a long time will probably not be used soon), and Clock is a cheaper
approximation of LRU that only needs one R bit per page.