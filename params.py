# params.py - OS Final Project, personal parameters
# usage:  python params.py <student ID>
import hashlib, sys

sid = sys.argv[1] if len(sys.argv) > 1 else input("ID: ")
sid = sid.strip().upper()
h1 = hashlib.sha256(("OSFINAL-2026:" + sid).encode()).digest()
h2 = hashlib.sha256(h1).digest()

V = h1[0] % 4 + 1                  # scheduling variant
Q = h1[1] % 4 + 2                  # RR quantum 2..5
FR = h1[2] % 3 + 3                 # frames 3..5
BUF = h1[3] % 6 + 3                # buffer slots 3..8
PROD = h1[4] % 3 + 2               # producers 2..4
CONS = h1[5] % 2 + 2               # consumers 2..3
K = 2000 + (h1[6] % 31) * 100      # items 2000..5000
SMB = 64 * (h1[7] % 4 + 1)         # file size MB
HEAD = h1[8] % 200                 # disk head start
jobs = []
for i in range(6):
    a, b, c = h1[9 + 3*i: 12 + 3*i]
    arr = 0 if i == 0 else a % 9
    jobs.append((f"P{i+1}", arr, b % 11 + 2, c % 5 + 1))
ref = [x % 8 for x in h2[:20]]
disk = [x % 200 for x in h2[20:28]]
fourth = {1: "SRTF", 2: "Priority (preemptive)",
          3: "Priority (non-preemptive)", 4: "HRRN"}

print("Student ID     :", sid)
print("Variant V      :", V, "->", fourth[V])
print("RR quantum Q   :", Q)
print("Jobs (name, arrival, burst, priority):")
for j in jobs:
    print("   ", *j)
print("Frames F       :", FR)
print("Reference str  :", " ".join(map(str, ref)))
print("Buffer slots   :", BUF, " producers:", PROD,
      " consumers:", CONS, " items K:", K)
print("File size      :", SMB, "MB")
print("Disk head      :", HEAD, " cylinders 0..199")
print("Disk requests  :", " ".join(map(str, disk)))