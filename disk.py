import socket                             # Gets the computer hostname
import sys                                # Reads command line arguments
from datetime import datetime             # Gets the current date and time

max_cylinder = 199                        # Maximum cylinder number

def read_params(path):                    # Reads parameters from the file
    student_id = None
    head = None
    requests = []
    with open(path, encoding="utf-8-sig") as file:
        for line in file:
            if line.startswith("Student ID"):
                student_id = line.split(":", 1)[1].strip()
            elif line.startswith("Disk head"):
                head = int(line.split(":", 1)[1].split()[0])
            elif line.startswith("Disk requests"):
                values = line.split(":", 1)[1].split()
                for value in values:
                    requests.append(int(value))
    return student_id, head, requests

def total_movement(head, order):          # Calculates the total head movement
    total = 0
    position = head
    for cylinder in order:
        distance = abs(cylinder - position)  # Calculates the distance
        total += distance                    # Adds the distance to the total
        position = cylinder                  # Updates the head position
    return total

def fcfs(head, requests):                 # First Come First Served
    remaining = list(requests)            # Requests in their original order
    order = []
    position = head
    while remaining:
        if position in remaining:         # Exact rule 11: a request at the head
            nearest = position            # position is served at once (0 movement)
        else:
            nearest = remaining[0]        # Otherwise the oldest waiting request
        order.append(nearest)
        remaining.remove(nearest)
        position = nearest                # Updates the head position
    return order

def sstf(head, requests):                 # Shortest Seek Time First
    remaining = list(requests)
    order = []
    position = head
    while remaining:
        nearest = min(remaining, key=lambda cylinder: (abs(cylinder - position), cylinder))
        order.append(nearest)             # Adds the nearest request
        remaining.remove(nearest)         # Removes the completed request
        position = nearest                # Updates the head position
    return order

def scan(head, requests):                 # SCAN disk scheduling
    up = []                               # Stores higher requests
    down = []                             # Stores lower requests
    for cylinder in requests:
        if cylinder >= head:
            up.append(cylinder)
        else:
            down.append(cylinder)
    up.sort()                             # Sorts in ascending order
    down.sort(reverse=True)               # Sorts in descending order
    if up and up[-1] == max_cylinder:
        return up + down                  # Avoids adding cylinder 199 twice
    return up + [max_cylinder] + down      # Reaches the edge before turning

def clook(head, requests):                # Circular LOOK disk scheduling
    up = []
    low = []
    for cylinder in requests:
        if cylinder >= head:
            up.append(cylinder)
        else:
            low.append(cylinder)
    up.sort()                             # Sorts the higher requests
    low.sort()                            # Sorts the lower requests
    return up + low                       # Jumps back to the lowest request

def main():                               # Runs all disk scheduling algorithms
    path = "params.txt"
    if "--file" in sys.argv:
        index = sys.argv.index("--file")
        path = sys.argv[index + 1]         # Uses another parameter file
    student_id, head, requests = read_params(path)
    if "--head" in sys.argv:
        index = sys.argv.index("--head")
        head = int(sys.argv[index + 1])    # Uses another head position

    print(f"ID={student_id} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    request_text = " ".join(map(str, requests))
    print(f"head={head}  requests={request_text}")
    algorithms = {"FCFS": fcfs, "SSTF": sstf, "SCAN": scan, "CLOOK": clook}  # Stores all scheduling algorithms
    for name, function in algorithms.items():
        order = function(head, requests)  # Gets the processing order
        full_path = [head] + order        # Includes the initial head position
        path_text = " -> ".join(map(str, full_path))
        movement = total_movement(head, order)
        print(f"\n{name}: {path_text}")
        print(f"TOTAL {name} {movement}")

    print("\n(SCAN goes to the edge 199 before it turns. "
          "CLOOK: the jump back to the lowest "
          "request counts as head movement, Exact rule 10.)")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts the experiment