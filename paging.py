import socket                             # Gets the computer hostname
import sys                                # Reads command line arguments
from datetime import datetime             # Gets the current date and time

textbook = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]  # Stores the classic example

def read_params(path):                    # Reads parameters from the file
    student_id = None                     # Stores the student ID
    frame_count = None                    # Stores the number of frames
    reference = []                        # Stores the reference string
    with open(path, encoding="utf-8-sig") as file:
        for line in file:                 # Reads each line from the file
            if line.startswith("Student ID"):
                student_id = line.split(":", 1)[1].strip()
            elif line.startswith("Frames F"):
                frame_count = int(line.split(":", 1)[1])
            elif line.startswith("Reference str"):
                values = line.split(":", 1)[1].split()
                for value in values:
                    reference.append(int(value))
    return student_id, frame_count, reference

def show(steps, step, page, frames, hit, extra=""):  # Shows each paging step
    if steps:
        cells = []                        # Stores the frame values
        for value in frames:
            if value is None:
                cells.append(" -")        # Shows an empty frame
            else:
                cells.append(f"{value:>2}")
        frame_text = " ".join(cells)      # Combines the frame values
        if hit:
            status = "H"                  # Page hit
        else:
            status = "F"                  # Page fault
        print(f"  {step:2}  page {page}  [{frame_text} ]  {status}  {extra}")

def fifo(reference, frame_count, steps=False):  # First In First Out
    frames = [None] * frame_count         # Creates empty frames
    loaded = []                           # Stores the page loading order
    faults = 0                            # Counts page faults
    for step, page in enumerate(reference, 1):
        hit = page in frames              # Checks if the page is in memory
        if not hit:
            faults += 1                   # Increases the page fault count
            if None in frames:
                index = frames.index(None)  # Finds the first empty frame
                frames[index] = page        # Loads the new page
            else:
                victim = loaded.pop(0)      # Removes the oldest loaded page
                index = frames.index(victim)
                frames[index] = page        # Replaces the old page
            loaded.append(page)             # Saves the new loading order
        show(steps, step, page, frames, hit)
    return faults                           # Returns the total page faults

def lru(reference, frame_count, steps=False):  # Least Recently Used
    frames = [None] * frame_count         # Creates empty frames
    last_use = {}                         # Stores the last use of each page
    faults = 0                            # Counts page faults
    for step, page in enumerate(reference, 1):
        hit = page in frames              # Checks if the page is in memory
        if not hit:
            faults += 1                   # Increases the page fault count
            if None in frames:
                index = frames.index(None)
                frames[index] = page      # Loads the page into an empty frame
            else:
                victim = min(frames, key=lambda value: last_use[value])
                index = frames.index(victim)
                frames[index] = page      # Replaces the least recently used page
        last_use[page] = step             # Updates the last use of the page
        show(steps, step, page, frames, hit)
    return faults                         # Returns the total page faults

def opt(reference, frame_count, steps=False):  # Optimal Page Replacement
    frames = [None] * frame_count         # Creates empty frames
    load_step = {}                        # Stores when each page was loaded
    faults = 0                            # Counts page faults
    for step, page in enumerate(reference, 1):
        hit = page in frames              # Checks if the page is in memory
        if not hit:
            faults += 1                   # Increases the page fault count
            if None in frames:
                index = frames.index(None)
                frames[index] = page      # Loads the page into an empty frame
            else:
                future = reference[step:]  # Gets the future page references
                def distance(value):       # Checks the next use of a page
                    if value in future:
                        return 0, future.index(value)
                    return 1, -load_step[value]  # Prefers the earliest loaded page
                victim = max(frames, key=distance)  # Selects the best victim
                index = frames.index(victim)
                frames[index] = page      # Replaces the selected page
            load_step[page] = step        # Saves the loading step
        show(steps, step, page, frames, hit)
    return faults                         # Returns the total page faults

def clock(reference, frame_count, steps=False):  # Clock Page Replacement
    frames = [None] * frame_count        # Creates empty frames
    reference_bits = [0] * frame_count   # Creates reference bits
    hand = 0                             # Starts the clock hand at frame 0
    faults = 0                           # Counts page faults
    for step, page in enumerate(reference, 1):
        hit = page in frames             # Checks if the page is in memory
        if hit:
            index = frames.index(page)
            reference_bits[index] = 1    # Sets the reference bit to 1
        else:
            faults += 1                  # Increases the page fault count
            if None in frames:
                index = frames.index(None)  # Finds the first empty frame
            else:
                while reference_bits[hand] == 1:
                    reference_bits[hand] = 0  # Gives the page a second chance
                    hand = (hand + 1) % frame_count  # Moves the clock hand
                index = hand             # Selects the frame with reference bit 0
            frames[index] = page         # Loads the new page
            reference_bits[index] = 1    # Sets the reference bit to 1
            hand = (index + 1) % frame_count  # Moves to the next frame
        extra = f"R={reference_bits} hand={hand}"
        show(steps, step, page, frames, hit, extra)
    return faults                        # Returns the total page faults

def same_pattern(first, second):         # Checks if two strings have the same pattern
    if len(first) != len(second):
        return False                     # Checks if the lengths are different
    rename = {}                          # Stores the page mapping
    for first_page, second_page in zip(first, second):
        if first_page not in rename:
            rename[first_page] = second_page  # Creates a new mapping
        elif rename[first_page] != second_page:
            return False                 # Checks if the mapping is different
    if len(set(rename.values())) != len(rename):
        return False                     # Checks for duplicate mappings
    return True                          # Returns True for the same pattern

def find_belady(length=12, max_pages=7): # Searches for Belady's anomaly
    tried = 0                            # Counts the tested reference strings
    def search(prefix, highest):          # Searches possible reference strings
        nonlocal tried
        if len(prefix) == length:
            tried += 1                    # Counts the completed string
            faults_3 = fifo(prefix, 3)    # Calculates FIFO faults with 3 frames
            faults_4 = fifo(prefix, 4)    # Calculates FIFO faults with 4 frames
            if faults_4 > faults_3:       # Checks for Belady's anomaly
                if not same_pattern(textbook, prefix):
                    return prefix         # Returns a non-textbook example
            return None                   # Continues searching
        page_limit = min(highest + 2, max_pages)
        for page in range(page_limit):   # Tries existing and new pages
            new_prefix = prefix + [page]
            new_highest = max(highest, page)
            found = search(new_prefix, new_highest)
            if found:
                return found             # Returns the discovered example
        return None                      # No example was found
    result = search([0], 0)              # Starts the search with page 0
    return result, tried                 # Returns the example and search count

def main():                               # Runs the paging simulator
    arguments = sys.argv[1:]              # Reads command line arguments
    path = "params.txt"                   # Sets the default parameter file

    if "--file" in arguments:
        index = arguments.index("--file")
        path = arguments[index + 1]       # Uses another parameter file
    student_id, frame_count, reference = read_params(path)

    if "--frames" in arguments:
        index = arguments.index("--frames")
        frame_count = int(arguments[index + 1])  # Changes the frame count
    steps = "--steps" in arguments        # Checks if steps should be shown
    print(f"ID={student_id} HOST={socket.gethostname()} "
          f"TIME={datetime.now():%Y-%m-%d %H:%M:%S}")
    reference_text = " ".join(map(str, reference))
    print(f"Reference string: {reference_text}   F={frame_count}")
    algorithms = {"FIFO": fifo, "LRU": lru, "OPT": opt, "CLOCK": clock}   # Stores all paging algorithms

    for number in (frame_count, frame_count + 1):
        for name, function in algorithms.items():
            if steps:
                print(f"\n{name} with {number} frames:")
            faults = function(reference, number, steps)
            print(f"FAULTS {name} F={number} {faults}")
    result, tried = find_belady()         # Searches for Belady's anomaly
    print(f"\nBelady search: tried {tried} strings "
          f"(the textbook string is skipped)")
    belady_text = " ".join(map(str, result))
    faults_3 = fifo(result, 3)            # Calculates FIFO faults with 3 frames
    faults_4 = fifo(result, 4)            # Calculates FIFO faults with 4 frames
    print(f"BELADY {belady_text}  "
          f"FIFO F=3: {faults_3}  FIFO F=4: {faults_4}")

if __name__ == "__main__":                # Runs only when started directly
    main()                                # Starts the paging simulator