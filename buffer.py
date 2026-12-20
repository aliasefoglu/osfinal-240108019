import socket                             # Gets the computer hostname
import sys                                # Reads command line arguments
import threading                          # Creates and manages threads
import time                               # Measures the running time
from datetime import datetime             # Gets the current date and time

stop_item = None                          # Tells consumers to stop working

def read_params(path="params.txt"):       # Reads parameters from the file
    with open(path, encoding="utf-8-sig") as file:
        for line in file:                 # Reads each line from the file
            if line.startswith("Student ID"):
                student_id = line.split(":", 1)[1].strip()
            elif line.startswith("Buffer slots"):
                parts = line.replace(":", " ").split()
                buffer_size = int(parts[2])     # Gets the buffer size
                producer_count = int(parts[4])  # Gets the number of producers
                consumer_count = int(parts[6])  # Gets the number of consumers
                item_count = int(parts[9])      # Gets the number of items
    return student_id, buffer_size, producer_count, consumer_count, item_count

class BoundedBuffer:                      # Creates a bounded circular buffer
    def __init__(self, slots, mode="normal", slow=False):
        self.slots = [None] * slots       # Creates empty buffer slots
        self.size = slots                 # Stores the buffer size
        self.put_index = 0                # Stores the next writing position
        self.get_index = 0                # Stores the next reading position
        self.empty = threading.Semaphore(slots)  # Counts empty slots
        self.full = threading.Semaphore(0)      # Counts filled slots
        self.lock = threading.Lock()            # Protects the shared buffer
        self.mode = mode                  # Stores the synchronization mode
        self.slow = slow                  # Enables the extra function call

    def put(self, item):                  # Adds an item to the buffer
        if self.mode == "lockfirst":      # Uses the incorrect locking order
            with self.lock:
                self.empty.acquire()      # Waits while holding the lock
                self._write(item)         # Writes the item
            self.full.release()           # Increases the filled slot count
            return
        self.empty.acquire()              # Waits for an empty slot
        if self.mode == "nolock":
            self._write(item)             # Writes without a lock
        else:
            with self.lock:               # Protects the writing operation
                self._write(item)
        self.full.release()               # Increases the filled slot count

    def get(self):                        # Removes an item from the buffer
        if self.mode == "lockfirst":      # Uses the incorrect locking order
            with self.lock:
                self.full.acquire()       # Waits while holding the lock
                item = self._read()       # Reads the item
            self.empty.release()          # Increases the empty slot count
            return item
        self.full.acquire()               # Waits for a filled slot
        if self.mode == "nolock":
            item = self._read()           # Reads without a lock
        else:
            with self.lock:               # Protects the reading operation
                item = self._read()
        self.empty.release()              # Increases the empty slot count
        return item                       # Returns the consumed item

    def _write(self, item):               # Writes an item into the buffer
        index = self.put_index            # Reads the current writing index
        if self.slow:
            nothing()                     # Allows a possible thread switch
        self.slots[index] = item          # Stores the item in the buffer
        self.put_index = (index + 1) % self.size  # Moves to the next slot

    def _read(self):                      # Reads an item from the buffer
        index = self.get_index            # Reads the current reading index
        if self.slow:
            nothing()                     # Allows a possible thread switch
        item = self.slots[index]          # Gets the item from the buffer
        self.get_index = (index + 1) % self.size  # Moves to the next slot
        return item                       # Returns the item

def nothing():                            # Creates an empty function call
    pass

def producer(buffer, producer_id, producer_count, item_count):
    for item in range(producer_id, item_count + 1, producer_count):
        buffer.put(item)                  # Adds the assigned items

def consumer(buffer, taken):              # Consumes items from the buffer
    while True:
        item = buffer.get()               # Gets the next item
        if item is stop_item:             # Checks for the stop signal
            return
        taken.append(item)                # Saves the consumed item

def wait_all(threads, deadline):          # Waits for all threads to finish
    for worker in threads:
        if deadline is None:
            worker.join()                 # Waits without a time limit
        else:
            remaining_time = deadline - time.perf_counter()
            worker.join(max(0, remaining_time))  # Waits until the deadline
    for worker in threads:
        if worker.is_alive():             # Checks if a thread is still running
            return False
    return True                           # All threads have finished

def run(slots, producer_count, consumer_count, item_count,
        mode="normal", timeout=None, slow=False):
    buffer = BoundedBuffer(slots, mode, slow)  # Creates the shared buffer
    taken = []                            # Stores items for each consumer
    producers = []                        # Stores producer threads
    consumers = []                        # Stores consumer threads
    for number in range(consumer_count):
        taken.append([])                  # Creates a list for each consumer
    for number in range(1, producer_count + 1):
        worker = threading.Thread(target=producer, args=(buffer, number, producer_count, item_count), daemon=True)  # Creates a producer thread
        producers.append(worker)
    for number in range(consumer_count):
        worker = threading.Thread(target=consumer, args=(buffer, taken[number]), daemon=True) # Creates a consumer thread
        consumers.append(worker)
    start_time = time.perf_counter()      # Starts the timer
    for worker in consumers + producers:
        worker.start()                    # Starts all threads
    if timeout is None:
        deadline = None                   # Runs without a time limit
    else:
        deadline = start_time + timeout   # Calculates the deadline
    stuck = not wait_all(producers, deadline)  # Waits for all producers

    if not stuck:
        for number in range(consumer_count):
            buffer.put(stop_item)         # Sends one stop signal per consumer
        stuck = not wait_all(consumers, deadline)  # Waits for all consumers
    end_time = time.perf_counter()        # Stops the timer
    elapsed_time = end_time - start_time  # Calculates the running time
    all_items = []                        # Stores all consumed items
    per_consumer = []                     # Stores the item count per consumer
    for items in taken:
        per_consumer.append(len(items))   # Counts items for each consumer
        for item in items:
            all_items.append(item)        # Combines all consumed items
    return all_items, per_consumer, elapsed_time, stuck

def check(all_items, item_count):         # Checks the consumed items
    total = sum(all_items)                # Calculates the actual sum
    expected = item_count * (item_count + 1) // 2  # Calculates the expected sum
    expected_items = list(range(1, item_count + 1))
    once = sorted(all_items) == expected_items  # Checks if every item appears once
    return total, expected, once

def main():                               # Runs all buffer experiments
    student_id, buffer_size, producer_count, consumer_count, item_count = read_params()
    print(f"ID={student_id} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"producers={producer_count} consumers={consumer_count} "
          f"BUF={buffer_size} items K={item_count}")
    if "--lockfirst" in sys.argv:         # Tests the incorrect locking order
        print("\nQ10: Lock taken BEFORE waiting on the semaphore "
              "(wrong order), 5 s timeout")
        items, per_consumer, seconds, stuck = run(buffer_size, producer_count, consumer_count, item_count, "lockfirst", timeout=5)
        if stuck:                         # Checks if the threads are stuck
            print(f"  STUCK after {seconds:.1f} s: a thread holds the lock "
                  f"and waits on a semaphore, the others wait for the lock "
                  f"-> deadlock")
        else:
            total, expected, once = check(items, item_count)
            print(f"  finished: SUM {total} EXPECTED {expected} once={once}")
        return
    
    if "--nolock" in sys.argv:            # Tests the buffer without a lock
        sys.setswitchinterval(0.000001)   # Requests frequent thread switching
        tests = [(False, "no Lock"), (True, "no Lock + a function call between reading and writing the index")] # Stores both no-lock experiments
        for slow, title in tests:
            print(f"\nQ10: {title} (switch interval 0.000001 s), 5 runs")
            for number in range(1, 6):    # Runs each experiment five times
                items, per_consumer, seconds, stuck = run(buffer_size, producer_count, consumer_count, item_count, "nolock", timeout=10, slow=slow)
                total, expected, once = check(items, item_count)
                expected_items = set(range(1, item_count + 1))
                consumed_items = set(items)
                missing = len(expected_items - consumed_items)  # Counts missing items
                twice = len(items) - len(consumed_items)         # Counts extra occurrences

                if stuck:
                    state = f"STUCK after {seconds:.1f} s"
                else:
                    state = "finished"
                print(f"  run {number}: {state}  SUM {total} "
                      f"EXPECTED {expected}  consumed={len(items)}  "
                      f"missing={missing}  twice={twice}  "
                      f"every item once={once}")
        return

    for slots in (1, buffer_size, 10 * buffer_size):
        times = []                        # Stores the running times
        all_once = True                   # Becomes False if any run is wrong
        for number in range(3):           # Runs each buffer size three times
            items, per_consumer, seconds, stuck = run(slots, producer_count, consumer_count, item_count)
            times.append(seconds)         # Saves the running time
            total, expected, once = check(items, item_count)   # Checks EVERY run
            if not once or total != expected:
                all_once = False
        times.sort()                      # Sorts the three running times
        median = times[1]                 # Gets the middle running time
        formatted_times = []
        for seconds in times:
            formatted_times.append(f"{seconds:.3f}")
        time_text = ", ".join(formatted_times)
        print(f"\nslots={slots:3}: times {time_text} s  "
              f"median={median:.3f} s")
        print(f"  items per consumer: {per_consumer}")
        print(f"  every item 1..{item_count} consumed exactly once in all 3 runs: {all_once}")
        print(f"SUM {total} EXPECTED {expected}")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts all buffer experiments