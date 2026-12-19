import socket                             # Gets the computer hostname
import sys                                # Manages thread switch intervals
import threading                          # Creates and manages threads
import time                               # Measures the running time
from datetime import datetime             # Gets the current date and time

round_count = 200000                      # Number of increments for each thread
run_count = 5                             # Number of runs for each experiment

counter = 0                               # Shared counter between threads
lock = threading.Lock()                   # Creates a lock for synchronization

def read_params(path="params.txt"):       # Reads parameters from the file
    student_id = None                     # Stores the student ID
    producer_count = None                 # Stores the number of producers
    with open(path, encoding="utf-8-sig") as file:
        for line in file:                 # Reads each line from the file
            if line.startswith("Student ID"):
                student_id = line.split(":", 1)[1].strip()
            elif line.startswith("Buffer slots"):
                producer_count = int(line.split("producers:")[1].split()[0])
    return student_id, producer_count

def unsafe():                             # Increases the counter without a lock
    global counter
    for number in range(round_count):
        counter += 1                      # Increases the shared counter

def nothing():                            # Creates an empty function call
    pass

def unsafe_split():                       # Separates reading and writing
    global counter
    for number in range(round_count):
        value = counter                   # Reads the current counter value
        nothing()                         # Allows a possible thread switch
        counter = value + 1               # Writes the updated counter value

def safe():                               # Increases the counter with a lock
    global counter
    for number in range(round_count):
        with lock:                        # Allows only one thread at a time
            counter += 1                  # Safely increases the counter

def safe_split():                         # Protects reading and writing with a lock
    global counter
    for number in range(round_count):
        with lock:                        # Protects the critical section
            value = counter               # Reads the current counter value
            nothing()                     # Calls the empty function
            counter = value + 1           # Safely writes the updated value

def run(function, thread_count):          # Runs one thread experiment
    global counter
    counter = 0                           # Resets the shared counter
    workers = []                          # Stores all worker threads
    for number in range(thread_count):
        worker = threading.Thread(target=function)  # Creates a thread
        workers.append(worker)            # Adds the thread to the list
    start_time = time.perf_counter()      # Starts the timer
    for worker in workers:
        worker.start()                    # Starts each thread
    for worker in workers:
        worker.join()                     # Waits for each thread to finish
    end_time = time.perf_counter()        # Stops the timer
    elapsed_time = end_time - start_time  # Calculates the running time
    return counter, elapsed_time          # Returns the counter and running time

def experiment(title, function, thread_count):  # Runs one experiment
    expected = thread_count * round_count       # Calculates the expected counter
    times = []                                  # Stores the running times
    print(f"\n{title}")
    for number in range(1, run_count + 1):
        result, seconds = run(function, thread_count)
        times.append(seconds)             # Saves the running time
        lost = expected - result          # Calculates the lost increments
        print(f"  run {number}: counter={result:7}  expected={expected}  "
              f"lost={lost:7}  time={seconds:.3f}s")
    average = sum(times) / len(times)     # Calculates the average running time
    print(f"  average time {average:.3f}s")
    return average                        # Returns the average running time

def main():                               # Runs all race condition experiments
    student_id, producer_count = read_params()
    print(f"ID={student_id} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    python_version = sys.version.split()[0]     # Gets the Python version
    old_interval = sys.getswitchinterval()     # Saves the default switch interval
    print(f"Python {python_version}, threads (PROD) = {producer_count}, "
          f"{round_count} increments each, default switch interval = {old_interval} s")
    unsafe_time = experiment("1) counter += 1 without a lock", unsafe,producer_count) # Tests the counter without a lock
    sys.setswitchinterval(0.000001)       # Requests more frequent thread switching
    experiment("2) counter += 1 without a lock, switch interval = 0.000001 s", unsafe, producer_count) # Tests unsafe increments with a smaller interval
    experiment("3) read / call / write without a lock, switch interval = 0.000001 s", unsafe_split, producer_count) # Tests separated reading and writing
    sys.setswitchinterval(old_interval)   # Restores the default switch interval
    safe_time = experiment("4) counter += 1 with threading.Lock", safe, producer_count) # Tests the counter with a lock
    sys.setswitchinterval(0.000001)       # Requests more frequent thread switching
    experiment("5) read / call / write with threading.Lock, switch interval = 0.000001 s", safe_split, producer_count) # Tests protected reading and writing
    sys.setswitchinterval(old_interval)   # Restores the default switch interval
    lock_cost = safe_time / unsafe_time   # Calculates the performance difference
    print(f"\nLock cost: {safe_time:.3f}s with lock vs {unsafe_time:.3f}s without "
          f"-> {lock_cost:.1f}x slower")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts all experiments