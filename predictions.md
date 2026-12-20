# Project Predictions

## Part A - Machine Profile

Recalled initial expectations, documented after measurement.

| Parameter | Prediction | Reason |
|---|---|---|
| Physical CPU cores | 16 | I believed my processor had 16 physical cores. |
| Total RAM | 32 GB | I remembered the RAM capacity from when I purchased my laptop. |
| Running processes | 250 | I expected Windows to run many background processes. |
| Page size | 8 KB | I expected memory pages to be relatively small. |

## Part B - CPU Scheduling (written before calculations)

- Lowest average waiting time: I predict HRRN because it considers both the burst time and the waiting time of each process when selecting the next job.

- Lowest average response time: I predict Round Robin because it gives each process a turn on the CPU, allowing processes to start execution earlier.

## Part C - Memory and paging (before simulation)

1. I predict around 10 page faults for LRU with 4 frames because there are 7 different pages and some pages may need to be loaded again.

2. I expect fewer page faults when the number of FIFO frames increases from 4 to 5 because more pages can stay in memory. However, Belady's anomaly is also possible.

## Part C3 - First touch (written BEFORE running touch.py)

- I expect around 16,384 page faults in the first pass because we access each page for the first time.
- I think the second pass will be faster because the pages are already in RAM and there should be fewer page faults.

## Part D - Threads and synchronization (written BEFORE running anything)

- D1: Out of 800,000 increments, I expect about 100,000 to be lost because multiple threads can update the counter at the same time.
- D2: The fastest buffer size will be 50 slots because it can store more items and threads will spend less time waiting.

## Part E - File I/O (written BEFORE running fileio.py)

- E1: I expect writing with 1 MB blocks to be faster than 4 KB blocks because we can write more data at once and make fewer system calls.
- E2: I expect writing with fsync to be about 10 times slower because the program has to wait for the data to be written to the disk.