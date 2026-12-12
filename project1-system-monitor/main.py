import subprocess
import os 
# import shutil

def run_command(command):
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )

        return result.stdout
    
    except FileNotFoundError:
        return f"command not found:{command[0]}"

    except subprocess.CalledProcessError as err:
        return f"subprocess error: {err.stderr}"

    except subprocess.TimeoutExpired:
        return f"command timed out:{command[0]}"


def check_uptime():
    print("checking system uptime...")
    print(run_command(["uptime","-p"]))

def check_disk_usage():
    print("checking disk usage...")
    output_lines = run_command(["df", "-B1", "/"]).splitlines()
    total = int(output_lines[1].split()[1])
    used = int(output_lines[1].split()[2])
    percentage = used*100/total

    if percentage >=80:
            print(f"disk usage is high that is {percentage}")
    else:
            print(f"disk usage is healthy with {percentage} usages") 

def check_cpu():
    print("\nCpu load")
    load = os.getloadavg()
    print(f"1-minute load:  {load[0]:.2f}")
    print(f"5-minute load:  {load[1]:.2f}")
    print(f"15-minute load: {load[2]:.2f}")


def check_memory():
    print("\nchecking memory...")
    output = run_command(["free", "-b"])

    if not output or output.startswith(("Command not found", "Subprocess error", "Command timed out")):
        print(output)
        return
    
    output_lines = output.splitlines()
    memory_values = output_lines[1].split()

    total = int(memory_values[1])
    used = int(memory_values[2])

    percentage = used*100/total

    if percentage >=80:
        print("memory usage is high")
    else:
        print(f"Memory usage is healthy with {percentage} usages")

def main():
    check_uptime()
    check_cpu()
    check_disk_usage()
    check_memory()
    print("finished monitoring the system")


if __name__ == "__main__":
    main()