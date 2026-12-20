import random                             # Generates random thinking times
import socket                             # Gets the computer hostname
import sys                                # Reads command line arguments
import threading                          # Creates and manages threads
import time                               # Measures time and pauses threads
from datetime import datetime             # Gets the current date and time


def read_student_id(path="params.txt"):   # Reads my student ID from params.txt
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                return line.split(":", 1)[1].strip()

philosopher_count = 5                    # Number of philosophers and forks
forks = []                               # Stores the locks for each fork

for number in range(philosopher_count):
    forks.append(threading.Lock())        # Creates a lock for each fork

holder = [None] * philosopher_count      # Stores the holder of each fork
waiting_for = [None] * philosopher_count # Stores the fork each philosopher needs
meals = [0] * philosopher_count          # Counts meals for each philosopher

last_meal = time.perf_counter()          # Stores the time of the last meal
state_lock = threading.Lock()            # Protects shared state information
stop = threading.Event()                 # Signals the threads to stop

def take(philosopher_id, fork_id):        # Takes a fork
    with state_lock:
        waiting_for[philosopher_id] = fork_id # Records the requested fork
    forks[fork_id].acquire()                  # Waits until the fork becomes available
    with state_lock:
        waiting_for[philosopher_id] = None    # Clears the waiting information
        holder[fork_id] = philosopher_id      # Records the fork holder

def put(philosopher_id, fork_id):         # Releases a fork
    with state_lock:
        holder[fork_id] = None            # Clears the fork holder
    forks[fork_id].release()              # Makes the fork available

def philosopher(philosopher_id, version): # Runs one philosopher
    global last_meal
    left = philosopher_id                # Gets the left fork
    right = (philosopher_id + 1) % philosopher_count  # Gets the right fork
    if version == 1:
        first = left                     # Takes the left fork first
        second = right                   # Takes the right fork second
    else:
        first = min(left, right)         # Takes the smaller numbered fork first
        second = max(left, right)        # Takes the larger numbered fork second

    while not stop.is_set():
        take(philosopher_id, first)       # Takes the first fork
        time.sleep(0.1)                   # Waits before taking the second fork
        take(philosopher_id, second)      # Takes the second fork
        with state_lock:
            meals[philosopher_id] += 1    # Increases the meal count
            last_meal = time.perf_counter()  # Updates the last meal time
        time.sleep(0.05)                  # Simulates eating
        put(philosopher_id, second)       # Releases the second fork
        put(philosopher_id, first)        # Releases the first fork
        thinking_time = random.uniform(0, 0.05)
        time.sleep(thinking_time)         # Simulates thinking

def fork_state():                         # Shows the current state of the forks
    with state_lock:
        lines = []                        # Stores the state information

        for fork_id in range(philosopher_count):
            if holder[fork_id] is not None:
                who = f"held by philosopher {holder[fork_id]}"
            else:
                who = "free"
            lines.append(f"  fork {fork_id}: {who}")

        for philosopher_id in range(philosopher_count):
            if waiting_for[philosopher_id] is not None:
                fork_id = waiting_for[philosopher_id]
                lines.append(
                    f"  philosopher {philosopher_id} waits for fork {fork_id} "
                    f"(held by philosopher {holder[fork_id]})"
                )
        return "\n".join(lines)           # Combines all state information

def watchdog(seconds_without_meal=3):    # Checks for a possible deadlock
    while not stop.is_set():
        time.sleep(0.2)                   # Checks the state every 0.2 seconds
        with state_lock:
            idle_time = time.perf_counter() - last_meal
        if idle_time >= seconds_without_meal:
            print(f"DEADLOCK: nobody has eaten for {idle_time:.1f} s")
            print(fork_state())           # Shows the current fork state
            stop.set()                    # Sends the stop signal
            return

def main():                               # Runs the dining philosophers experiment
    if len(sys.argv) > 1:
        version = int(sys.argv[1])        # Reads the selected version
    else:
        version = 1                       # Uses version 1 by default
    print(f"ID={read_student_id()} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    if version == 1:
        description = "everyone takes the left fork first"
    else:
        description = "forks are taken in order (smaller number first)"
    print(f"Version {version}: {description}")
    threads = []                          # Stores all philosopher threads
    for philosopher_id in range(philosopher_count):
        worker = threading.Thread(target=philosopher, args=(philosopher_id, version), daemon=True) # Creates a philosopher thread
        threads.append(worker)
    watchdog_thread = threading.Thread(target=watchdog, daemon=True) # Creates the deadlock detection thread
    start_time = time.perf_counter()      # Starts the timer
    for worker in threads:
        worker.start()                    # Starts each philosopher
    watchdog_thread.start()               # Starts deadlock detection
    if version == 2:
        time_limit = 30                   # Runs the fixed version for 30 seconds
    else:
        time_limit = 60                   # Sets the maximum time for version 1
    while not stop.is_set() and time.perf_counter() - start_time < time_limit:
        time.sleep(0.1)                   # Waits until the experiment finishes
    deadlocked = stop.is_set()            # Checks if a deadlock was reported
    stop.set()                            # Sends the stop signal
    elapsed_time = time.perf_counter() - start_time
    if not deadlocked:
        print(f"No deadlock in {elapsed_time:.0f} s")
    total_meals = sum(meals)              # Calculates the total number of meals
    print(f"Meals per philosopher: {meals}  (total {total_meals})")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts the experiment