import os                                 # Manages file operations
import socket                             # Gets the computer hostname
import time                               # Measures the running time
from datetime import datetime             # Gets the current date and time

test_file = "fileio_test.bin"             # Stores the test file name
run_count = 3                             # Number of runs for each experiment
kb = 1024                                 # Number of bytes in one KB
mb = 1024 * 1024                          # Number of bytes in one MB

def read_params(path="params.txt"):        # Reads parameters from the file
    student_id = None
    size_mb = None
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                student_id = line.split(":", 1)[1].strip()
            elif line.startswith("File size"):
                size_mb = int(line.split(":", 1)[1].split()[0])
    return student_id, size_mb


def write_file(size, block, fsync_end=False, fsync_every=False):
    data = b"\xab" * block                # Creates a block of binary data
    block_count = size // block           # Calculates the number of blocks
    start_time = time.perf_counter()      # Starts the timer
    with open(test_file, "wb", buffering=0) as file:
        for number in range(block_count):
            file.write(data)              # Writes one block into the file
            if fsync_every:
                os.fsync(file.fileno())   # Synchronizes after every block
        if fsync_end:
            os.fsync(file.fileno())       # Synchronizes at the end
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    return elapsed_time


def read_file(block=mb):                  # Reads data from the test file
    start_time = time.perf_counter()
    with open(test_file, "rb", buffering=0) as file:
        while True:
            chunk = file.read(block)      # Reads one block from the file
            if not chunk:
                break                     # Stops at the end of the file
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    return elapsed_time

def median(values):                       # Finds the median value
    sorted_values = sorted(values)        # Sorts the running times
    middle = len(sorted_values) // 2      # Finds the middle position
    return sorted_values[middle]

def show(name, times, size_mb):           # Displays the experiment results
    median_time = median(times)
    speed = size_mb / median_time         # Calculates the speed in MB/s
    formatted_times = []
    for seconds in times:
        formatted_times.append(f"{seconds:.3f}")
    time_text = ", ".join(formatted_times)
    print(f"{name:42}: {time_text} s   "
          f"median {median_time:.3f} s = {speed:8.1f} MB/s")

def main():                               # Runs all file I/O experiments
    student_id, size_mb = read_params()
    size = size_mb * mb                   # Converts MB to bytes
    print(f"ID={student_id} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"S = {size_mb} MB, median of {run_count} runs for every test\n")
    blocks = [(4 * kb, "4 KB"), (64 * kb, "64 KB"), (mb, "1 MB")] # Stores different block sizes
    print("1) write S MB without fsync")
    for block, label in blocks:
        times = []
        for number in range(run_count):
            seconds = write_file(size, block)
            times.append(seconds)
        show(f"   write {label} blocks", times, size_mb)
    print("2) write S MB with one os.fsync at the end")
    for block, label in blocks:
        times = []
        for number in range(run_count):
            seconds = write_file(size, block, fsync_end=True)
            times.append(seconds)
        show(f"   write {label} blocks + fsync at end", times, size_mb)
    print("3) write only 2 MB with 4 KB blocks and os.fsync after every block (512 fsyncs)")
    times = []
    for number in range(run_count):
        seconds = write_file(2 * mb, 4 * kb, fsync_every=True)
        times.append(seconds)
    show("   write 2 MB, fsync every 4 KB", times, 2)
    block_count = 2 * mb // (4 * kb)      # Calculates the number of blocks
    time_per_block = median(times) / block_count * 1000
    print(f"   = {time_per_block:.3f} ms per 4 KB block with fsync")
    print("4) read the S MB file twice in a row (1 MB blocks)")
    write_file(size, mb, fsync_end=True)   # Creates a fresh file
    first = []                            # Stores the first reading times
    second = []                           # Stores the second reading times
    for number in range(run_count):
        first_time = read_file()          # Reads the file for the first time
        second_time = read_file()         # Reads the same file again
        first.append(first_time)
        second.append(second_time)
    show("   first read", first, size_mb)
    show("   second read (right after)", second, size_mb)
    os.remove(test_file)                  # Deletes the test file

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts all experiments