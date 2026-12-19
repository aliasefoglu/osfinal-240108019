import socket                             # Gets the computer hostname
import sys                                # Reads command line arguments
from datetime import datetime             # Gets the current date and time

algorithm_names = {"SRTF": "SRTF", "Priority (preemptive)": "PRIO-P", "Priority (non-preemptive)": "PRIO-NP", "HRRN": "HRRN"}

def read_params(path):                    # Reads parameters from the file
    student_id = None                     # Stores the student ID
    variant = None                        # Stores the assigned algorithm
    quantum = None                        # Stores the RR quantum
    jobs = []                             # Stores all processes

    with open(path, encoding="utf-8-sig") as file:
        lines = file.read().splitlines()  # Reads all lines from the file
    reading_jobs = False                  # Checks if the job section starts

    for line in lines:
        if line.startswith("Student ID"):
            student_id = line.split(":", 1)[1].strip()
        elif line.startswith("Variant V"):
            variant = line.split("->", 1)[1].strip()
        elif line.startswith("RR quantum Q"):
            quantum = int(line.split(":", 1)[1])
        elif line.startswith("Jobs"):
            reading_jobs = True           # Starts reading processes
        elif reading_jobs and line.strip().startswith("P"):
            name, arrival, burst, priority = line.split()
            jobs.append({"name": name, "arr": int(arrival), "burst": int(burst), "prio": int(priority)})
        else:
            reading_jobs = False          # Stops reading processes
    return student_id, variant, quantum, jobs

def job_number(job):                      # Gets the process number
    return int(job["name"][1:])

def tie_break(job):                       # Resolves equal process values
    return job["arr"], job_number(job)    # Earlier arrival, then smaller ID

def non_preemptive(jobs, choose):         # Runs non-preemptive scheduling
    current_time = 0                      # Stores the current CPU time
    gantt = []                            # Stores the execution blocks
    remaining_jobs = list(jobs)           # Copies all processes

    while remaining_jobs:
        ready = []                        # Stores available processes
        for job in remaining_jobs:
            if job["arr"] <= current_time:
                ready.append(job)
        if not ready:                     # Checks if the CPU is idle
            current_time = min(job["arr"] for job in remaining_jobs)
            continue
        job = choose(ready, current_time)  # Selects the next process
        end_time = current_time + job["burst"]
        gantt.append((job["name"], current_time, end_time))
        current_time = end_time           # Updates the current time
        remaining_jobs.remove(job)        # Removes the completed process
    return gantt

def fcfs(jobs):                           # First Come First Served
    def choose(ready, current_time):
        return min(ready, key=tie_break)   # Selects the earliest arrival
    return non_preemptive(jobs, choose)

def sjf(jobs):                            # Shortest Job First
    def choose(ready, current_time):
        return min(ready, key=lambda job: (job["burst"], job["arr"], job_number(job)))
    return non_preemptive(jobs, choose)

def prio_np(jobs):                        # Non-preemptive Priority
    def choose(ready, current_time):
        return min(ready, key=lambda job: (
            job["prio"],                  # Smaller number means higher priority
            job["arr"],
            job_number(job)
        ))
    return non_preemptive(jobs, choose)

def hrrn(jobs):                           # Highest Response Ratio Next
    def response_ratio(job, current_time):
        waiting = current_time - job["arr"]
        return (waiting + job["burst"]) / job["burst"]
    def choose(ready, current_time):
        return min(ready, key=lambda job: (
            -response_ratio(job, current_time),
            job["arr"],
            job_number(job)
        ))
    return non_preemptive(jobs, choose)

def rr(jobs, quantum):                   # Round Robin scheduling
    ordered_jobs = sorted(jobs, key=tie_break)
    remaining = {}                       # Stores remaining burst times
    for job in jobs:
        remaining[job["name"]] = job["burst"]
    queue = []                           # Stores processes in FIFO order
    gantt = []                           # Stores the execution blocks
    current_time = 0                     # Stores the current CPU time
    index = 0                            # Tracks the next arriving process
    def admit(now):                      # Adds newly arrived processes
        nonlocal index
        while index < len(ordered_jobs):
            if ordered_jobs[index]["arr"] > now:
                break
            queue.append(ordered_jobs[index])
            index += 1
    admit(current_time)                  # Adds processes arriving at time 0
    while queue or index < len(ordered_jobs):
        if not queue:                    # Checks if the CPU is idle
            current_time = ordered_jobs[index]["arr"]
            admit(current_time)
            continue
        job = queue.pop(0)               # Gets the first process
        name = job["name"]
        run_time = min(quantum, remaining[name])
        end_time = current_time + run_time
        gantt.append((name, current_time, end_time))
        current_time = end_time          # Updates the current CPU time
        remaining[name] -= run_time      # Updates the remaining burst time
        admit(current_time)              # Adds new arrivals first
        if remaining[name] > 0:
            queue.append(job)            # Returns unfinished process to queue
    return gantt

def preemptive(jobs, key):               # Runs preemptive scheduling
    remaining = {}                       # Stores remaining burst times
    for job in jobs:
        remaining[job["name"]] = job["burst"]
    current_time = 0                     # Stores the current CPU time
    gantt = []                           # Stores the execution blocks
    running = None                       # Stores the running process
    while any(remaining.values()):
        ready = []                       # Stores available processes
        for job in jobs:
            if job["arr"] <= current_time and remaining[job["name"]] > 0:
                ready.append(job)
        if not ready:                    # Checks if the CPU is idle
            current_time += 1
            continue
        best = min(ready, key=lambda job: (key(job, remaining), job["arr"], job_number(job)))

        if running in ready:             # Checks the current process
            if key(running, remaining) == key(best, remaining):
                best = running           # Keeps the current process on a tie
        running = best                   # Updates the running process
        name = best["name"]
        if gantt and gantt[-1][0] == name and gantt[-1][2] == current_time:
            start_time = gantt[-1][1]
            gantt[-1] = (name, start_time, current_time + 1)
        else:
            gantt.append((name, current_time, current_time + 1))
        remaining[name] -= 1             # Runs the process for one time unit
        current_time += 1                # Moves to the next time unit
    return gantt

def srtf(jobs):                          # Shortest Remaining Time First
    def key(job, remaining):
        return remaining[job["name"]]    # Selects the shortest remaining time
    return preemptive(jobs, key)

def prio_p(jobs):                        # Preemptive Priority scheduling
    def key(job, remaining):
        return job["prio"]               # Selects the highest priority
    return preemptive(jobs, key)

def report(algorithm, jobs, gantt):      # Prints scheduling results
    print(f"\n{algorithm}")
    gantt_text = ""                      # Stores the Gantt chart text
    for name, start, end in gantt:
        gantt_text += f"|{name} {start}-{end} "
    print(gantt_text + "|")
    waiting_times = []                   # Stores waiting times
    turnaround_times = []                # Stores turnaround times
    response_times = []                  # Stores response times
    for job in sorted(jobs, key=job_number):
        name = job["name"]
        arrival = job["arr"]
        burst = job["burst"]
        first = min(start for process, start, end in gantt if process == name)
        completion = max(end for process, start, end in gantt if process == name)
        turnaround = completion - arrival
        waiting = turnaround - burst
        response = first - arrival
        waiting_times.append(waiting)    # Saves the waiting time
        turnaround_times.append(turnaround)
        response_times.append(response)  # Saves the response time
        print(f"  {name}: arrival={arrival:2} burst={burst:2} "
              f"completion={completion:2} TAT={turnaround:2} "
              f"W={waiting:2} R={response:2}")
    job_count = len(jobs)                # Gets the number of processes
    average_waiting = sum(waiting_times) / job_count
    average_turnaround = sum(turnaround_times) / job_count
    average_response = sum(response_times) / job_count
    print(f"AVG {algorithm} W={average_waiting:.2f} "
          f"TAT={average_turnaround:.2f} R={average_response:.2f}")

def main():                              # Runs the scheduling simulator
    arguments = sys.argv[1:]             # Reads command line arguments
    path = "params.txt"                  # Sets the default parameter file
    if "--file" in arguments:            # Checks for another parameter file
        index = arguments.index("--file")
        path = arguments[index + 1]
    student_id, variant, quantum, jobs = read_params(path)

    if "--q" in arguments:               # Checks for another RR quantum
        index = arguments.index("--q")
        quantum = int(arguments[index + 1])

    print(f"ID={student_id} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    print(f"Jobs: {len(jobs)}  RR quantum Q={quantum}  Variant: {variant}")

    def run_rr(processes):               # Runs RR with the selected quantum
        return rr(processes, quantum)

    algorithms = {"FCFS": fcfs, "SJF": sjf, "RR": run_rr, "SRTF": srtf, "PRIO-P": prio_p, "PRIO-NP": prio_np, "HRRN": hrrn}

    if "--all" in arguments:             # Runs all seven algorithms
        selected = list(algorithms)
    else:                                # Runs required algorithms
        selected = ["FCFS", "SJF", "RR", algorithm_names[variant]]
    for algorithm in selected:
        gantt = algorithms[algorithm](jobs)
        report(algorithm, jobs, gantt)   # Prints the algorithm results

if __name__ == "__main__":               # Runs only when started directly
    main()