import mmap                               # Creates anonymous memory
import os                                 # Gets the process ID
import socket                             # Gets the computer hostname
import subprocess                         # Runs PowerShell commands
import sys                                # Checks the operating system
import time                               # Measures the running time
from datetime import datetime             # Gets the current date and time


def read_student_id(path="params.txt"):   # Reads my student ID from params.txt
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                return line.split(":", 1)[1].strip()

page_size = 4096                          # Stores the page size in bytes

def read_size_mb(path="params.txt"):       # Reads the file size from params.txt
    with open(path, encoding="utf-8-sig") as file:
        for line in file:                 # Reads each line from the file
            if line.startswith("File size"):
                value = line.split(":", 1)[1].split()[0]
                return int(value)         # Returns the file size in MB

def faults_and_memory():                  # Reads page faults and memory usage
    process_id = os.getpid()              # Gets the current process ID
    if sys.platform == "win32":           # Checks if the system is Windows
        command = (
            f"$p = Get-CimInstance Win32_Process -Filter 'ProcessId={process_id}'; "
            "\"$($p.PageFaults) $($p.WorkingSetSize)\""
        )                                 # Gets page faults and working set size
        result = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, text=True) # Runs the PowerShell command
        output = result.stdout.split()    # Reads the command output
        faults = int(output[0])           # Gets the total page faults
        memory = int(output[1]) / 2**20   # Converts memory from bytes to MB
        return faults, memory             # Returns Windows process information
    with open(f"/proc/{process_id}/stat") as file:
        fields = file.read().rsplit(")", 1)[1].split()
    faults = int(fields[7])               # Gets minor page faults on Linux
    with open(f"/proc/{process_id}/status") as file:
        for line in file:
            if line.startswith("VmRSS"):
                memory = int(line.split()[1]) / 1024  # Converts KB to MB
                break
    return faults, memory                 # Returns Linux process information

def one_pass(memory, size):               # Writes one byte into each page
    start_time = time.perf_counter()      # Starts the timer
    for offset in range(0, size, page_size):
        memory[offset] = 1                # Writes one byte into the page
    end_time = time.perf_counter()        # Stops the timer
    return end_time - start_time          # Returns the running time

def main():                               # Runs the memory experiment
    print(f"ID={read_student_id()} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    file_size = read_size_mb()            # Reads the file size in MB
    half_size = file_size // 2            # Calculates half of the file size
    size = half_size * 2**20              # Converts MB to bytes
    page_count = size // page_size        # Calculates the number of pages
    print(f"S = {file_size} MB -> reserving S/2 = {half_size} MB "
          f"= {page_count} pages of {page_size} bytes")
    memory = mmap.mmap(-1, size)          # Creates anonymous memory
    faults_before, memory_before = faults_and_memory()  # Reads initial values
    first_time = one_pass(memory, size)  # Touches every page for the first time
    faults_first, memory_first = faults_and_memory()
    second_time = one_pass(memory, size) # Touches every page for the second time
    faults_second, memory_second = faults_and_memory()
    memory.close()                       # Releases the allocated memory
    first_faults = faults_first - faults_before  # Calculates new first-pass faults
    second_faults = faults_second - faults_first  # Calculates new second-pass faults
    first_ms = first_time * 1000         # Converts the first time to milliseconds
    second_ms = second_time * 1000       # Converts the second time to milliseconds
    time_ratio = first_time / second_time  # Compares both running times

    print(f"before first pass : faults={faults_before:8}  "
          f"memory={memory_before:7.1f} MB")

    print(f"after first pass  : faults={faults_first:8}  "
          f"memory={memory_first:7.1f} MB   "
          f"time={first_ms:7.1f} ms  new faults={first_faults}")

    print(f"after second pass : faults={faults_second:8}  "
          f"memory={memory_second:7.1f} MB   "
          f"time={second_ms:7.1f} ms  new faults={second_faults}")

    print(f"expected faults in first pass: {page_count}   "
          f"first/second time = {time_ratio:.1f}x")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts the memory experiment