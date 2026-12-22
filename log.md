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
- My Clock table had page 2 in frame 1 two steps too early (steps 11-12). I found
  the error when I checked the photo of my paper. I corrected it on the paper before
  I committed the photo and before I wrote or ran paging.py. Later paging.py gave the
  same result as my corrected table.
- Tee-Object saved a file as UTF-16; I converted it to UTF-8.

### What I learned
- The order of Lock and Semaphore matters: taking the Lock first and then waiting on
  the semaphore gives a deadlock.
- A global order for taking forks breaks circular wait, but it is not fully fair
  (philosophers 0 and 4 ate about half as often).




## Day 4 - 2026-12-20
Working hours: 19:50 - 21:40

### Work completed
- Wrote the Part E predictions before running anything and committed them.
- Part E: disk.py (FCFS, SSTF, SCAN, CLOOK) and fileio.py (4 KB / 64 KB / 1 MB blocks,
  one fsync at the end, fsync after every 4 KB block, two reads in a row).
- Answered Q12-Q14 in e_results.md.
- Made the final report.pdf (at most 10 pages) with prediction / result / why different tables
  for every part, the answers to Q1-Q14, screenshots and the "What surprised me" page.
- Rewrote ai_use.md so that it lists every use of AI on every day.
- Applied fixes after a code review and ran the changed programs again.
- Checked the .github folder of a VS Code extension: it was never in the repository,
  so I only added it to .gitignore.

### Problems and solutions
- The first versions of disk.py and fileio.py did not follow the task text (MOVE instead
  of TOTAL, no 64 KB test, different fsync tests). I found it by reading the task again,
  corrected both programs and ran them again.
- With 4 KB blocks, writing with fsync at the end was slightly faster than without fsync.
  The runs overlap (0.617-0.843 s vs 0.700-0.723 s), so I explained it as run-to-run
  variation, not as a real effect of fsync.
- The second read of the file was not faster than the first, probably because the file
  was still in the cache after writing it.
- A code review found three problems: FCFS in disk.py did not follow Exact rule 11 (a
  request at the head position must be served at once), five programs printed a fixed
  student ID, and buffer.py checked only the last of 3 runs. I fixed them and ran the
  programs again: disk.py gives the same TOTAL lines for my head (33) and serves 101 at
  once with --head 101 (disk_head101.txt); buffer.py now checks all 3 runs
  (buffer_check_all_runs.txt, all True); burn.py and sleeper.py now print the
  ID/HOST/TIME line (ctx_output.txt: 1181 and 1020 context switches). The report uses my
  first measurement (979 and 1007, ctx_results.txt); the new numbers are a bit different,
  but sleeper.py again made about one switch per sleep.

### What I learned
- Writing without fsync can return before the data is on the disk; fsync after every
  small block made writing about 20 times slower.
- For an SSD, ordering requests by cylinder helps much less than on a hard disk, but
  merging small requests into big ones still helps a lot (1 MB blocks 14x faster).
- My programs must follow the exact rules also for other parameters (for example another
  head position or another student ID), not only for my own numbers.



## Day 5 - 2026-12-21
Working hours: 10:00 - 17:30

### Work completed
- Completed the final report.pdf and the 12-slide presentation for the defense.
- Prepared the presentation in Canva, covering all five parts (A-E) of the project.
- Included handwritten calculations, program outputs, diagrams and experimental
  results in the presentation.
- Compared my initial predictions with the actual results and explained the
  main differences.
- Organized the presentation to explain my work within the 10-12 minute defense.
- Updated ai_use.md with today's use of AI.

### Problems and solutions
- There were too many results to include in a short presentation, so I selected
  the most important measurements and findings from each part.
- Some slides contained too much information, so I simplified their layout
  and used tables, diagrams and short explanations instead of long text.

### What I learned
- Presenting experimental results clearly is as important as obtaining them.
- I should be able to explain not only what my programs produced, but also
  why they produced those results.
- Observing no errors during an experiment does not guarantee that a program
  is correct.



## Day 6 - 2026-12-22 - Final update

- Added the GitHub repository link to the final report.
- Changed the repository visibility to public.