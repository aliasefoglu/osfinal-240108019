# Machine profile — DESKTOP-4PDK1IR (user: ali)

| Item | Value | Command / tool used |
|---|---|---|
| OS name and version | Microsoft Windows 11 Pro, version 10.0.26300 (build 26300) | `Get-CimInstance Win32_OperatingSystem \| Select Caption, Version, BuildNumber` |
| CPU model | 13th Gen Intel(R) Core(TM) i7-13620H, base speed 2.40 GHz | Task Manager → Performance → CPU |
| Physical cores | 10 (6 Performance-cores + 4 Efficient-cores) | Task Manager → Performance → CPU |
| Logical processors | 16 (P-cores have Hyper-Threading: 6×2 + 4 = 16) | Task Manager → Performance → CPU |
| Total RAM | 32.0 GB DDR5 (31.7 GB usable, 307 MB hardware reserved) | Task Manager → Performance → Memory |
| Free (available) RAM | 19.1 GB (12.6 GB in use) | Task Manager → Performance → Memory |
| Page size | 4096 bytes (4 KB) | `python -c "import mmap; print(mmap.PAGESIZE)"` |
| Running processes | 361 | Task Manager → Performance → CPU |
| Running threads | 5346 | Task Manager → Performance → CPU |
| File system of C: | NTFS (851.99 GB, 232.11 GB free) | `Get-Volume -DriveLetter C` |
| Cluster / block size | 4096 bytes (4 KB) | `Get-CimInstance Win32_Volume -Filter "DriveLetter='C:'" \| Select DriveLetter, FileSystem, BlockSize` |
| Last boot time | 18 December 2026 18:58:29 (up time 0:01:34:13 at 20:32) | `(Get-CimInstance Win32_OperatingSystem).LastBootUpTime` |

Screenshots: `photos/a1_terminal.png` (user + host name), `photos/a2_taskmgr_cpu.png` (CPU), `photos/a3_taskmgr_mem.png` (memory).

## Q1. Which guess was furthest from the truth?

| Item | Guess | Real | Relative error |
|---|---|---|---|
| Physical cores | 16 | 10 | 60% |
| Total RAM | 32 GB | 32 GB | 0% (correct) |
| Processes | 250 | 361 | 30.75% |
| Page size | 8 KB | 4 KB | 100% |

Relative to the real value, the page size guess was the furthest (2× wrong).
I guessed 8 KB because I thought pages are "small", but did not know the
x86-64 standard page is 4 KB. The core guess was also wrong for an interesting
reason: I mixed up physical cores and logical processors. My CPU has 10 cores
(6 P-cores + 4 E-cores), but only the P-cores have Hyper-Threading, so Windows
shows 6×2 + 4 = 16 logical processors. I remembered the number 16 but it is
the number of logical processors, not cores.

## Q2. How many Part B jobs could really run at the same time?

My machine has 16 logical processors, so all six jobs of Part B could
theoretically run simultaneously, provided they are ready to execute.

However, my system has 361 processes and 5346 threads sharing only 16 logical
processors. Although not all threads are ready to run at the same time (many
are waiting for I/O, timers or events), the operating system must decide which
ready threads to execute, for how long, and with what priority.

Each logical processor can execute one software thread at a time. The
single-CPU scheduling algorithms in Part B simplify this problem to help us
understand and compare scheduling decisions without the additional complexity
of multicore scheduling.