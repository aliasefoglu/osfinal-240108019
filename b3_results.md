# Part B3 - The real scheduler

My laptop: DESKTOP-4PDK1IR, 10 cores, 16 logical processors.

## How I started a process with the lowest priority
In run_burn.py I used `subprocess.Popen(..., creationflags=subprocess.IDLE_PRIORITY_CLASS)`.
From cmd the same thing is `start /low python burn.py`.
IDLE is the lowest priority class in Windows.

## How I counted context switches
Windows has a context switch counter for every thread. ctxswitch.py reads it with
PowerShell (Win32_PerfRawData_PerfProc_Thread, ContextSwitchesPersec) and adds up all
threads of the process. I read it before and after the work and take after - before.

## Single runs
| Program | Time | Context switches |
|---|---|---|
| burn.py | 13.85 s / 13.98 s | 979 |
| sleeper.py (1000 x sleep 10 ms) | 10.46 s | 1007 |

## Many copies at the same time
Every copy does the same work (145,213,051 loop rounds, about 14 s when it runs alone).
"Finished after" is the time from the start of the test until the copy ended.

| Test | Copies | Normal avg (min-max) | Low avg (min-max) | Total time |
|---|---|---|---|---|
| 1 | 16 normal | 23.37 s (22.01-26.40) | - | 26.5 s |
| 2 | 32 normal | 40.26 s (22.10-52.11) | - | 52.2 s |
| 3a | 16 normal + 16 low | 28.97 s (26.85-34.32) | 57.28 s (54.21-61.13) | 61.2 s |
| 3b | 32 normal + 32 low | 48.25 s (28.89-61.85) | 105.59 s (80.68-117.24) | 117.3 s |

The task text was not fully clear to me ("twice as many again" can mean 32 or 64
copies), so I ran both versions: 3a and 3b.

## Q3. Lowest waiting time and lowest response time
| Algorithm | Avg W | Avg TAT | Avg R |
|---|---|---|---|
| FCFS | 13.00 | 20.83 | 13.00 |
| SJF | 11.33 | 19.17 | 11.33 |
| RR (Q=4) | 22.67 | 30.50 | 6.00 |
| HRRN | 11.50 | 19.33 | 11.50 |

SJF had the lowest average waiting time (11.33) and RR had the lowest average
response time (6.00).

My prediction for response time (RR) was correct. For waiting time I predicted HRRN,
so I was wrong, but not by much (11.50 vs 11.33). The difference comes from t=9:
SJF picks P6 because it is shorter, HRRN picks P5 because P5 already waited longer.

They are different because they try to do different things. SJF puts short jobs first,
so short jobs do not wait behind long ones and the total waiting is small. It is
non-preemptive, so a job runs only once and response time = waiting time.
RR gives every job a turn very early, so response time is small. But long jobs are
cut into pieces of 4 and have to wait again after every piece, so their waiting time
becomes very big.

## Q4. Did low priority copies finish later? Did 2x copies take 2x time?
Yes. In test 3a the normal copies finished after 28.97 s on average and the low copies
after 57.28 s, so the low copies finished about 28 s later, almost two times later.
The normal copies were also a bit slower than in test 1 (28.97 s vs 23.37 s, about 24%
more), so the low copies still took some CPU time from them, but not much.
It looks like the low copies mostly ran after the normal ones were done. Test 3b
shows the same thing (normal 48 s, low 106 s).

Two times more copies took about two times longer: test 1 took 26.5 s and test 2
took 52.2 s (1.97x). Test 3b (117.3 s) is also about two times test 3a (61.2 s).
I think the reason is the 16 logical processors. With 16 copies there are enough
logical processors for all of them at the same time. With 32 copies there are about
two copies for every logical processor, so each copy gets about half of the CPU time.
Windows decides itself where each copy runs, so I cannot be sure that every copy had
its own processor, but the numbers fit this explanation.

Test 1 also took 22-26 s and not 14 s. I did not measure the reason, but my guess is
that 16 logical processors are only 10 real cores: on a P-core two threads share the
same core, and the E-cores are slower. Maybe the CPU also runs at a lower clock speed
when all cores are busy, but I did not check this.

## Q5. Why are the context switches of sleeper.py different from burn.py?
The numbers are close (979 and 1007), but I think the reasons are different.
sleeper.py stops itself 1000 times with time.sleep(0.01). Each sleep blocks the
thread, so it gives the CPU away by itself (voluntary context switch). 1007 is very
close to 1000, so it looks like about one switch per sleep, plus a few extra.
burn.py only calculates and never stops by itself. So most of its switches should be
involuntary: the scheduler can take the CPU away from burn.py when its time slice
ends or when another thread needs to run.
The Windows counter that I used does not show voluntary and involuntary switches
separately, it counts both kinds together in one number. So I cannot prove which
kind each switch was. I can only say it from how the programs behave.
Linux would show voluntary and nonvoluntary switches separately.