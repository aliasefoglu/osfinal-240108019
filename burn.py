import os                                 # Gets the process ID
import socket                             # Gets the computer hostname
import sys                                # Reads command line arguments
import time                               # Measures the running time
from datetime import datetime             # Gets the current date and time
from ctxswitch import context_switches, difference  # Measures context switches

def read_student_id(path="params.txt"):   # Reads my student ID from params.txt
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                return line.split(":", 1)[1].strip()

work_file = "burn_work.txt"               # Stores the number of loop rounds

def work(rounds):                         # Performs CPU-bound calculations
    result = 0                            # Stores the calculation result
    for number in range(rounds):          # Runs the given number of rounds
        result = (result * 31 + number) % 1000003  # Performs calculations
    return result                         # Returns the final result

def calibrate():                          # Calculates the work size for 15 seconds
    rounds = 1000000                      # Sets the initial number of rounds
    start_time = time.perf_counter()      # Starts the timer
    work(rounds)                          # Performs the initial calculations
    end_time = time.perf_counter()        # Stops the timer
    elapsed_time = end_time - start_time  # Calculates the running time
    rounds_15s = int(rounds * 15 / elapsed_time)  # Calculates rounds for 15 seconds
    with open(work_file, "w") as file:     # Opens the work file
        file.write(str(rounds_15s))       # Saves the calculated work size
    print(f"1,000,000 rounds took {elapsed_time:.3f} s -> "
          f"saved {rounds_15s} rounds (~15 s)")

def main():                               # Runs the CPU-bound program
    if "--calibrate" in sys.argv:         # Checks for calibration mode
        calibrate()                       # Calculates and saves the work size
        return                            # Ends the calibration mode
    with open(work_file) as file:         # Opens the saved work file
        rounds = int(file.read())         # Reads the fixed number of rounds
    count_switches = "--ctx" in sys.argv  # Checks if context switches are needed
    if count_switches:
        before = context_switches()       # Reads context switches before work
    start_time = time.perf_counter()      # Starts the timer
    work(rounds)                          # Performs the fixed CPU work
    end_time = time.perf_counter()        # Stops the timer
    elapsed_time = end_time - start_time  # Calculates the total running time
    process_id = os.getpid()              # Gets the current process ID
    result = f"burn pid={process_id} elapsed={elapsed_time:.2f}s"
    if count_switches:
        after = context_switches()        # Reads context switches after work
        result += " " + difference(before, after)  # Calculates the difference
    print(result, flush=True)             # Prints the result immediately

if __name__ == "__main__":                # Runs only when started directly
    if "--quiet" not in sys.argv:        # Checks if the header should be printed
        print(f"ID={read_student_id()} HOST={socket.gethostname()} "
              f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    main()                                # Starts the program