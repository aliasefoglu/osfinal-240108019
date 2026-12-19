import os                                 # Gets the process ID
import subprocess                         # Runs PowerShell commands
import sys                                # Checks the operating system

def context_switches():                   # Counts context switches
    process_id = os.getpid()              # Gets the current process ID
    if sys.platform == "win32":           # Checks if the system is Windows
        command = (
            "(Get-CimInstance Win32_PerfRawData_PerfProc_Thread | "
            f"Where-Object IDProcess -eq {process_id} | "
            "Measure-Object ContextSwitchesPersec -Sum).Sum"
        )                                 # Gets context switches of all threads
        result = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, text=True)  # Runs the PowerShell command
        output = result.stdout.strip()    # Reads the command output
        if not output.isdigit():          # Checks if the output is valid
            raise RuntimeError(f"could not read context switches: {output!r}")
        return int(output)                # Returns the total context switches
    voluntary = 0                         # Stores voluntary context switches
    involuntary = 0                       # Stores involuntary context switches
    with open(f"/proc/{process_id}/status") as file:
        for line in file:                 # Reads the Linux process information
            if line.startswith("voluntary_ctxt_switches"):
                voluntary = int(line.split()[1])
            elif line.startswith("nonvoluntary_ctxt_switches"):
                involuntary = int(line.split()[1])
    return voluntary, involuntary         # Returns both context switch counts

def difference(before, after):            # Calculates context switch differences
    if isinstance(before, tuple):         # Checks if the result is from Linux
        voluntary = after[0] - before[0]  # Calculates voluntary switches
        involuntary = after[1] - before[1]  # Calculates involuntary switches
        return f"voluntary={voluntary} involuntary={involuntary}"
    total = after - before                # Calculates total switches on Windows
    return f"context_switches={total}"     # Returns the formatted result