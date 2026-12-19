## Day 1 - 2026-12-17
Working hours: 22:00 - 23:50

### Work completed
- I cloned the repo into the wrong folder at first, then fixed it. I created the project files and pushed my first commit. I tried to run params.py, but the file was missing.

### Problems and solutions
- Initially cloned the repository into the wrong folder, then corrected the folder setup.

### What I learned
I learned how to clone a Git repository into the correct folder, commit changes, and push them to GitHub.



## Day 2 - 2026-12-18
Working hours: 20:00 - 23:00
Note: This entry was documented on the morning of Day 3.

### Work completed
- Generated my personalized parameters using params.py.
- Saved the generated parameters in params.txt.
- Completed Part A by collecting system information using PowerShell and Task Manager.
- Recorded hardware and operating system information in machine.md.
- Captured and saved the required screenshots.
- Compared my initial expectations with the actual system measurements.
- Completed questions Q1 and Q2.
- Committed and pushed the completed work to GitHub.

### Problems and solutions
- Encountered an encoding issue when saving params.txt.
- Resolved the issue using Out-File -Encoding utf8.
- Documented my recalled Part A predictions after the measurements and acknowledged the late recording.

### What I learned
- The difference between physical CPU cores and logical processors.
- How Hyper-Threading affects the number of logical processors.
- How to obtain system information using PowerShell.
- My system uses a page size of 4096 bytes.
- Why CPU scheduling is necessary even on multicore systems.




## Day 3 — 2026-12-19, 10:40–19:35 (with breaks)

### Work completed
- Part B: hand Gantt charts for RR and HRRN, sched.py, burn.py tests with 16/32/64
  copies, context switches, answers Q3-Q5.
- Part C: hand tables for LRU and Clock, paging.py, touch.py first-touch test,
  answers Q6-Q8.
- Part D: race.py, buffer.py, philo.py, wait-for graph on paper, answers Q9-Q11.

### Problems and solutions
- In my test, counter += 1 never lost an update, even with a tiny switch interval.
  My explanation: in my CPython 3.13.9 (with the GIL) a thread switch did not happen
  between the read and the write of counter += 1 in this test. When I put a function
  call between the read and the write, many updates were lost.
- My Clock table had page 2 in frame 1 two steps too early (steps 11-12). Claude found
  the error when it checked the photo of my paper. I corrected it on the paper before
  I committed the photo and before I wrote or ran paging.py. Later paging.py gave the
  same result as my corrected table.
- Tee-Object saved a file as UTF-16; I converted it to UTF-8.

### What I learned
- The order of Lock and Semaphore matters: taking the Lock first and then waiting on
  the semaphore gives a deadlock.
- A global order for taking forks breaks circular wait, but it is not fully fair
  (philosophers 0 and 4 ate about half as often).