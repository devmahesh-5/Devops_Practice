# CLOUD ENGNEERING NOTES

## YAML Basics

YAML (**YAML Ain't Markup Language**) is a human-readable data serialization format commonly used for configuration files (e.g., Kubernetes, Docker Compose, CI/CD pipelines, Ansible).

### 1. Key-Value Pairs
Data in YAML is structured as `key: value` pairs (note the space after the colon):

```yaml
name: Cloud Engineering
version: 1.0
active: true
```

### 2. Lists (Sequences)
A list in YAML is represented using a hyphen followed by a space (`- item`). Each item should appear on its own line:

```yaml
fruits:
- item1
- item2
- item3
```

> **Note:** Make sure to include a space after `-` (`- item1`, not `-item1`), and place each list element on a separate line (or use inline bracket syntax `[item1, item2, item3]`).

### 3. Nested Lists and Dictionaries
Nested lists and dictionaries (mappings) are represented using consistent **indentation** (spaces only—never tabs):

```yaml
# Nested dictionary with a nested list
service:
  name: api-gateway
  port: 8080
  endpoints:
    - /health
    - /metrics
    - /users
  nested_list:
    - - subitem1
      - subitem2
    - - subitem3
```
## or

```yaml
# Nested dictionary with a nested list
service:
  api-gateway:
    port:8080
    endpoints:
      - /health
      - /metrics
      - /users
    nested_list:
      - - subitem1
        - subitem2
      - - subitem3
```
---

## YAML vs. JSON Comparison

YAML (1.2) is a superset of JSON—almost any valid JSON document is also valid YAML, though YAML offers cleaner syntax for human editing.

### Side-by-Side Example

**YAML:**
```yaml
# Application configuration
app:
  name: web-service
  port: 8080
  enabled: true
  tags:
    - cloud
    - backend
  database:
    host: localhost
    replicas:
      - host: db-1
        role: primary
      - host: db-2
        role: replica
```

**JSON:**
```json
{
  "app": {
    "name": "web-service",
    "port": 8080,
    "enabled": true,
    "tags": [
      "cloud",
      "backend"
    ],
    "database": {
      "host": "localhost",
      "replicas": [
        {
          "host": "db-1",
          "role": "primary"
        },
        {
          "host": "db-2",
          "role": "replica"
        }
      ]
    }
  }
}
```

### Key Differences

| Feature | YAML | JSON |
| :--- | :--- | :--- |
| **Syntax & Delimiters** | Uses indentation (spaces) and newlines | Uses curly braces `{}`, square brackets `[]`, and commas `,` |
| **Readability** | High; minimal punctuation | Moderate; verbose for deeply nested configs |
| **Comments** | Supported (`# comment`) | Not natively supported |
| **Quotes on Strings** | Optional in most cases | Mandatory (`"string"`) |
| **Whitespace Sensitivity** | Strictly indentation-sensitive (no tabs) | Whitespace-insensitive |
| **Multi-line Strings** | Native support (`\|` literal, `>` folded) | Requires `\n` escape sequences |
| **Anchors & Aliases** | Supports reusing values (`&anchor`, `*alias`) | Not supported |
| **Parsing Speed** | Slower and more complex parser | Very fast and lightweight parser |
| **Common Use Cases** | DevOps configs (Kubernetes, GitHub Actions, Ansible) | APIs, data interchange, web storage |

---

## Python Scripting with `subprocess`

Python's `subprocess` module lets you run shell commands and external programs from Python scripts. Examples are in [`python-Scripting/subprocess/`](./python-Scripting/subprocess/):

- **`subprocess.run()` (Wait for completion):**
  - Run a command and check its `returncode` ([`git_status.py`](./python-Scripting/subprocess/git_status.py)).
  - Capture output as text using `capture_output=True, text=True` ([`log_search.py`](./python-Scripting/subprocess/log_search.py)).
  - Use `shell=True` when shell features like redirection (`>>`) are needed ([`add_line.py`](./python-Scripting/subprocess/add_line.py)).
- **`subprocess.Popen()` (Non-blocking & piping):**
  - Launch multiple processes in parallel and track them with `.poll()` ([`child_process.py`](./python-Scripting/subprocess/child_process.py)).
  - Connect commands with pipes (`stdout=subprocess.PIPE`, `stdin=...`) and read output with `.communicate()` ([`uv_pipe.py`](./python-Scripting/subprocess/uv_pipe.py)).

```python
import subprocess

# Run a command and capture output
result = subprocess.run(["git", "status"], capture_output=True, text=True)
print(result.returncode, result.stdout)
```

---

## Linux File Permissions (`ls -l` & `chmod`)

### Reading `ls -l` Output

![File permissions breakdown](./static/permission.png)

A permission string like `drwxr-xr-x` breaks down into 4 parts:

| Position | Example | Meaning |
| :--- | :--- | :--- |
| **1st char** | `d` / `-` | File type (`d` = directory, `-` = regular file) |
| **Chars 2–4** | `rwx` | **Owner** permissions (read, write, execute) |
| **Chars 5–7** | `r-x` | **Group** permissions (read, execute) |
| **Chars 8–10** | `r-x` | **Others** permissions (read, execute) |

### Changing Permissions with `chmod` (Octal Notation)

![Octal chmod permissions](./static/chmod.png)

We can set permissions numerically using octal values:
- **Read (`r`)** = `4`
- **Write (`w`)** = `2`
- **Execute (`x`)** = `1`

Add them up for each group (**Owner**, **Group**, **Others**):

```bash
chmod +x hello.sh      # Add execute permission so you can run ./hello.sh
chmod 000 hello.sh     # ---------- (no permissions for anyone)
chmod 001 hello.sh     # ---------x (execute only for others)
chmod 760 hello.sh     # -rwxrw---- (7=4+2+1 owner rwx, 6=4+2 group rw, 0 others none)
```

---

## Bash Scripting

Scripts and practice files are in [`bash_scripting/`](./bash_scripting/).

![Bash variables, conditions, loops, and functions](./static/bash_var_function_condition.png)

### 1. Shebang & Running Scripts ([`hello.sh`](./bash_scripting/hello.sh))
Always add `#!/usr/bin/env bash` at the very top of a script so Bash executes it properly when run directly (`./hello.sh` after `chmod +x`).

### 2. Variables & Command Substitution ([`variable_practice.sh`](./bash_scripting/variable_practice.sh))
- **No spaces around `=`**: write `name="Mahesh"`, **not** `name = "Mahesh"` (otherwise Bash treats `name` as a command and throws `command not found`).
- Capture command output using `$(...)`:
  ```bash
  current_user=$(whoami)
  current_directory=$(pwd)
  current_date=$(date)
  ```

### 3. Conditionals ([`conditions.sh`](./bash_scripting/conditions.sh))
- **Spaces inside `[ ... ]` / `[[ ... ]]` are required**: write `[ "$disk_usage" -gt 80 ]`, **not** `["$disk_usage" -gt 80]` (missing spaces cause `[75: command not found`).
- Use `-gt`, `-eq`, `-lt` for numeric comparisons.

### 4. Loops ([`loops.sh`](./bash_scripting/loops.sh))
Loop over lists (`for name in Mahesh Ram Sita`), ranges (`{1..5}`), or file globs (`*.py`).

### 5. Functions ([`functions.sh`](./bash_scripting/functions.sh))
- Use `return 0` (success) or `return 1` (failure) to check conditions directly with `if check_file "hello.sh"; then ...`.
- To return text from a function, `echo` it inside the function and capture with `$(...)`:
  ```bash
  user=$(get_username)
  ```

![Bash arguments, exit codes, and pipefail](./static/bash_arg_pipes.png)

### 6. Arguments ([`bash_argument.sh`](./bash_scripting/bash_argument.sh))
- `$0` — script name
- `$1`, `$2` — 1st and 2nd arguments
- `$#` — total number of arguments
- `"$@"` — all arguments

### 7. Exit Codes (`$?`) ([`exit_code.sh`](./bash_scripting/exit_code.sh))
- `$?` stores the exit code of the previous command (`0` = success, non-zero = failure).
- Don't run `ls /not_exist echo $?` on one line (that passes `echo` and `$?` as arguments to `ls`).
- Better yet, check command success directly with `if ...; then ... fi` inside a `.sh` script:
  ```bash
  if git status; then
      echo "Git command succeeded"
  else
      echo "Git command failed"
  fi
  ```

### 8. Pipes & `pipefail` ([`pipes.sh`](./bash_scripting/pipes.sh))
- Pipe output between commands with `|` (e.g., `ls -la | grep ".py"`, `ps aux | wc -l`).
- Add `set -euo pipefail` at the top of scripts so piped commands (like `false | true`) don't hide failures and scripts stop on errors or unset variables.

---

## Mini Projects

- **System Monitor (Python)**: [`project1-system-monitor/main.py`](./project1-system-monitor/main.py) — Checks uptime, CPU load (`os.getloadavg()`), disk usage (`df`), and memory (`free`) using `subprocess.run()` with `check=True`, `timeout=10`, and error handling.
- **Service Monitor (Bash)**: [`service-monitor/service-check.sh`](./service-monitor/service-check.sh) — Uses a `check_service` function with `local` variables and `systemctl is-active --quiet` to verify `docker`, `ssh`, and `postgresql`.


