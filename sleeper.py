import os                                 # Gets the process ID
import socket                             # Gets the computer hostname
import time                               # Measures time and pauses execution
from datetime import datetime             # Gets the current date and time
from ctxswitch import context_switches, difference  # Measures context switches


def read_student_id(path="params.txt"):   # Reads my student ID from params.txt
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                return line.split(":", 1)[1].strip()

sleep_count = 1000                        # Number of sleep operations
sleep_time = 0.010                        # Sleep duration in seconds

def main():                               # Runs the sleeper program
    print(f"ID={read_student_id()} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    before = context_switches()           # Reads context switches before sleeping
    start_time = time.perf_counter()      # Starts the timer
    for number in range(sleep_count):     # Repeats the sleep operation 1000 times
        time.sleep(sleep_time)            # Gives the CPU away voluntarily
    end_time = time.perf_counter()        # Stops the timer
    elapsed_time = end_time - start_time  # Calculates the total running time
    process_id = os.getpid()              # Gets the current process ID
    after = context_switches()            # Reads context switches after sleeping
    switches = difference(before, after) # Calculates the context switch difference
    print(f"sleeper pid={process_id} elapsed={elapsed_time:.2f}s {switches}")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts the program