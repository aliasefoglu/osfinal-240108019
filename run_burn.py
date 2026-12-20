import os                                 # Gets the number of logical processors
import socket                             # Gets the computer hostname
import subprocess                         # Creates and manages processes
import sys                                # Checks the operating system
import time                               # Measures the running time
from datetime import datetime             # Gets the current date and time


def read_student_id(path="params.txt"):   # Reads my student ID from params.txt
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                return line.split(":", 1)[1].strip()

processor_count = os.cpu_count()          # Stores the number of logical processors

def start_copy(low):                      # Starts one copy of burn.py
    command = [sys.executable, "burn.py", "--quiet"]
    if sys.platform == "win32":           # Checks if the system is Windows
        if low:
            flags = subprocess.IDLE_PRIORITY_CLASS  # Sets the lowest priority
        else:
            flags = 0                     # Uses normal priority
        return subprocess.Popen(command, stdout=subprocess.PIPE, text=True, creationflags=flags)
    if low:                               # Sets the lowest priority on Linux
        nice = lambda: os.nice(19)
    else:
        nice = None                       # Uses normal priority
    return subprocess.Popen(command, stdout=subprocess.PIPE, text=True, preexec_fn=nice)

def experiment(title, normal, low):       # Runs one CPU experiment
    start_time = time.perf_counter()      # Starts the timer
    processes = []                        # Stores all created processes
    for number in range(normal):          # Creates normal priority processes
        process = start_copy(False)
        processes.append((process, "normal"))
    for number in range(low):             # Creates low priority processes
        process = start_copy(True)
        processes.append((process, "low"))
    finish_times = {}                     # Stores process completion times
    while len(finish_times) < len(processes):
        for process, priority in processes:
            if process not in finish_times:
                if process.poll() is not None:  # Checks if the process has finished
                    finish_times[process] = time.perf_counter() - start_time
        time.sleep(0.05)                  # Waits before checking again
    end_time = time.perf_counter()        # Stops the timer
    total_time = end_time - start_time    # Calculates the total running time
    print(f"\n{title}  (total wall time {total_time:.1f} s)")
    for priority in ("normal", "low"):    # Shows results for each priority
        times = []                        # Stores completion times
        for process, process_priority in processes:
            if process_priority == priority:
                times.append(finish_times[process])
        if times:                         # Checks if there are any results
            minimum = min(times)          # Gets the minimum completion time
            maximum = max(times)          # Gets the maximum completion time
            average = sum(times) / len(times)  # Calculates the average time
            print(f"  {priority:6} copies={len(times):2}  "
                  f"finished after: min={minimum:6.2f}s  "
                  f"avg={average:6.2f}s  max={maximum:6.2f}s")

def main():                               # Runs all CPU experiments
    print(f"ID={read_student_id()} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"logical processors N = {processor_count}")
    experiment(
        f"Test 1: N = {processor_count} copies",
        processor_count, 0
    )                                     # Runs N normal priority processes

    experiment(
        f"Test 2: 2N = {2 * processor_count} copies",
        2 * processor_count, 0
    )                                     # Runs 2N normal priority processes

    experiment(
        f"Test 3a: 2N = {2 * processor_count} copies, half at lowest priority",
        processor_count, processor_count
    )                                     # Runs N normal and N low processes

    experiment(
        f"Test 3b: 4N = {4 * processor_count} copies, half at lowest priority",
        2 * processor_count, 2 * processor_count
    )                                     # Runs 2N normal and 2N low processes

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts all experiments