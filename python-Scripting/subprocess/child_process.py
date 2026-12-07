import random
import subprocess
import time
processes =[
    subprocess.Popen(["sleep",str(random.randint(1,5))]) 
    for _ in range(5)
 ]
#with Popen the process does not wait for previous process to finish

# print each pricess id

for i,process in enumerate(processes,1):
    print(f"Process {i} started with PID: {process.pid}")

# monitoring Process

while processes:
    print("checking processes...")
    for i, process in enumerate(processes[:],1):
        if process.poll() is None:
            print(f"Process {i} PID:{process.pid} is still running...")
        else:
            print(f"Process {i} PID:{process.pid} is finished..\n")
            processes.remove(process)
    if processes:
        print(f"{len(processes)} are still running\n")
    time.sleep(1)

print("All process have completed.")