# Cloud and Devops Notes

![DevOps & Cloud Engineering Roadmap](./static/roadmap.png)

## Outline

- [YAML Basics](#yaml-basics) & [YAML vs. JSON Comparison](#yaml-vs-json-comparison)
- [Python Scripting with `subprocess`](#python-scripting-with-subprocess)
- [Linux File Permissions (`ls -l` & `chmod`)](#linux-file-permissions-ls--l--chmod)
- [Linux User and Group Management](#linux-user-and-group-management)
- [Bash Scripting](#bash-scripting)
- [Mini Projects](#mini-projects)
- [Networking](#networking)
- [Docker](#docker) ([Deep-Dive Notes](./docker/README.md))
- [CI/CD Pipeline (GitHub Actions)](#cicd-pipeline-github-actions) & [Advanced Git Notes](./github/note.md)
- **AWS Notes:** [IAM](./aws/iam.md) · [EC2](./aws/ec2.md)

---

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
# Linux User and Group Management

## 1. Linux Access Control Fundamentals

Linux uses three categories to determine access to files and directories:

1. **User (Owner):** The user who owns the file.
2. **Group:** Users belonging to the file's assigned group.
3. **Others:** Everyone else.

Example:

```bash
-rw-r----- 1 dada devs 2048 Dec 28 app.log
```

| Component | Meaning |
|---|---|
| `-` | Regular file |
| `rw-` | Owner permissions |
| `r--` | Group permissions |
| `---` | Others permissions |
| `dada` | File owner |
| `devs` | Assigned group |

In this example:
- `dada` can read and modify the file.
- Members of `devs` can only read it.
- Others have no access.

**Important:** Linux internally uses numerical UIDs and GIDs for ownership and permission checks.

---

## 2. Important Linux User and Group Files

| File | Purpose |
|---|---|
| `/etc/passwd` | User account information |
| `/etc/shadow` | Password hashes and password aging information |
| `/etc/group` | Group information |
| `/etc/gshadow` | Secure group administration information |

### /etc/passwd

```bash
cat /etc/passwd
```

Example:

```text
root:x:0:0:root:/root:/bin/bash
dada:x:1001:1001:Dada:/home/dada:/bin/bash
```

Structure:

```text
username:password:UID:GID:comment:home_directory:shell
```

- UID: User ID.
- GID: Primary Group ID.
- UID 0: Root user.
- Regular human users commonly start at UID 1000 on many Linux distributions.
- System users commonly have lower UIDs, depending on distribution configuration.
- `x` indicates that password information is stored in `/etc/shadow`.

### /etc/shadow

Stores password hashes and password aging information.

```bash
sudo cat /etc/shadow
```

Do not expose this file or its contents to untrusted users.

### /etc/group

```bash
cat /etc/group
```

Example:

```text
devs:x:1002:dada
```

Structure:

```text
group_name:password:GID:group_members
```

---

## 3. User Management

![Creating a user, checking /etc/passwd, setting password, and verifying id](./static/user.png)

### Create a user

```bash
sudo useradd dada
```

For a regular user with a home directory:

```bash
sudo useradd -m dada
```

The `-m` option creates `/home/dada`.

### Set a password

```bash
sudo passwd dada
```

### Inspect user information

```bash
id dada
getent passwd dada
groups dada
```

Example:

```text
uid=1001(dada) gid=1001(dada) groups=1001(dada)
```

### Delete a user

```bash
sudo userdel dada
```

Removes the account but normally leaves the home directory.

To remove the home directory too:

```bash
sudo userdel -r dada
```

**Warning:** This is destructive. Check for running processes, owned files, scheduled jobs and other dependencies before deleting production accounts.

---

## 4. Group Management

![Creating a group and managing supplementary and primary group membership](./static/group.png)

Groups allow administrators to manage permissions for multiple users together.

### Create a group

```bash
sudo groupadd devs
```

### Inspect a group

```bash
getent group devs
```

### Add a user to a group

```bash
sudo usermod -aG devs dada
```

### Verify membership

```bash
id dada
groups dada
```

### Remove a user from a group

```bash
sudo gpasswd -d dada devs
```

Alternatively, explicitly set supplementary groups:

```bash
sudo usermod -G devs,monitoring dada
```

**Warning:** This replaces the existing supplementary group list. Any omitted supplementary groups are removed.

---

## 5. Primary Groups vs Supplementary Groups

A user can belong to multiple groups.

However, each user has:

- One primary group.
- Zero or more supplementary groups.

Example:

```text
dada
├── Primary: dada
├── Supplementary: devs
├── Supplementary: docker
└── Supplementary: monitoring
```

### Change primary group

```bash
sudo usermod -g devs dada
```

### Add a supplementary group

```bash
sudo usermod -aG docker dada
```

### Important: Changing primary groups

Existing files do not automatically change their group ownership.

For example:

```text
-rw-r--r-- 1 dada dada 100 app.txt
```

Changing Dada's primary group to `devs` does not automatically change `app.txt` ownership.

Change it separately:

```bash
sudo chgrp devs app.txt
```

Or:

```bash
sudo chown dada:devs app.txt
```

### Group membership and existing sessions

When you execute:

```bash
sudo usermod -aG docker dada
```

Dada's existing login session may not immediately receive the new supplementary group membership.

Log out and log back in.

Alternatively:

```bash
newgrp docker
```

Check current session groups:

```bash
id
groups
```

---

## 6. Linux File Permissions

Linux uses three basic permission types:

| Permission | Value | File | Directory |
|---|---:|---|---|
| Read (`r`) | 4 | Read contents | List contents |
| Write (`w`) | 2 | Modify contents | Create/delete/rename entries |
| Execute (`x`) | 1 | Execute file | Enter/traverse directory |

### Numerical permissions

| Permission | Binary | Value |
|---|---|---:|
| `---` | 000 | 0 |
| `--x` | 001 | 1 |
| `-w-` | 010 | 2 |
| `-wx` | 011 | 3 |
| `r--` | 100 | 4 |
| `r-x` | 101 | 5 |
| `rw-` | 110 | 6 |
| `rwx` | 111 | 7 |

Example:

```bash
chmod 750 deploy.sh
```

- Owner: `rwx`
- Group: `r-x`
- Others: `---`

Another example:

```bash
chmod 640 app.conf
```

- Owner: `rw-`
- Group: `r--`
- Others: `---`

### Change ownership

Change owner:

```bash
sudo chown dada app.conf
```

Change group:

```bash
sudo chgrp devs app.conf
```

Change both:

```bash
sudo chown dada:devs app.conf
```

Recursive ownership change:

```bash
sudo chown -R dada:devs /opt/project
```

**Warning:** Recursive ownership changes affect every file and directory inside the target directory.

### Inspect permissions

```bash
ls -l
ls -ld /opt/project
```

---

## 7. Shared Directory Management

### Scenario

Multiple developers need access to `/opt/project`, and they belong to the `devs` group.

### Step 1: Create directory

```bash
sudo mkdir -p /opt/project
```

### Step 2: Create group

```bash
sudo groupadd devs
```

### Step 3: Add user

```bash
sudo usermod -aG devs dada
```

### Step 4: Change ownership

```bash
sudo chown root:devs /opt/project
```

### Step 5: Set permissions

```bash
sudo chmod 770 /opt/project
```

Result:

```text
drwxrwx--- root devs /opt/project
```

- Root: Full access.
- Members of devs: Full access.
- Others: No access.

### 7.1 setgid on directories

Problem: New files created inside a directory may inherit the creator's primary group rather than the directory's group.

Solution:

```bash
sudo chmod 2770 /opt/project
```

The leading `2` enables the setgid bit.

Inspect:

```bash
ls -ld /opt/project
```

Expected:

```text
drwxrws--- root devs /opt/project
```

New files and subdirectories inherit the parent directory's group ownership.

This is useful for shared project directories.

![Changing directory ownership, chmod 770, and enabling setgid 2770](./static/ownership_group.png)

---

## 8. Administrative Privileges: sudo and Root

`sudo` allows authorized users to execute commands with elevated privileges.

### Administrative groups

| Distribution | Common administrative group |
|---|---|
| Ubuntu/Debian | `sudo` |
| Arch Linux/Omarchy | `wheel` |
| Fedora | `wheel` |

### Add a user to wheel (Arch Linux)

```bash
sudo usermod -aG wheel dada
```

Group membership alone does not grant sudo privileges. The sudoers configuration must authorize the group.

### Configure sudoers

```bash
sudo visudo
```

Look for:

```text
%wheel ALL=(ALL:ALL) ALL
```

If enabled, members of `wheel` can execute commands as any user, including root, subject to sudo authentication and policy.

### Useful sudo commands

```bash
sudo command
sudo -i
sudo -u dada command
sudo -l
sudo -l -U dada
```

| Command | Purpose |
|---|---|
| `sudo command` | Execute a command with elevated privileges |
| `sudo -i` | Start a root login shell |
| `sudo -u dada command` | Execute a command as dada |
| `sudo -l` | Show your allowed sudo commands |
| `sudo -l -U dada` | Inspect dada's sudo privileges |

**Security:** Avoid giving every developer unrestricted sudo privileges on production servers.

---

## 9. Restricting Users

### 9.1 Lock a user's password

```bash
sudo passwd -l dada
```

Unlock:

```bash
sudo passwd -u dada
```

Password locking does not necessarily disable SSH public-key authentication or every other authentication method.

### 9.2 Set account expiration

```bash
sudo chage -E 2027-01-31 dada
```

Inspect password and account aging:

```bash
sudo chage -l dada
```

### 9.3 Force password change

```bash
sudo passwd -e dada
```

Forces the user to change their password at the next login.

### 9.4 Disable interactive shell login

```bash
sudo usermod -s /usr/bin/nologin dada
```

Check the actual path on your distribution:

```bash
which nologin
```

This prevents normal interactive shell login but does not automatically terminate existing processes or revoke every other form of access.

### 9.5 Delete an account

```bash
sudo userdel dada
```

Delete account and home directory:

```bash
sudo userdel -r dada
```

Delete a group (use `-f` if you need to force-delete a group that is still set as a user's primary group):

```bash
sudo groupdel devs
sudo groupdel -f devs
```

![Cleaning up users and groups with userdel -r and groupdel -f](./static/cleaning.png)

Always check for processes, owned files, cron jobs and other dependencies before account removal.

---

## 10. How Linux Checks File Access

Consider:

```text
File: /opt/project/config.env
Owner: root
Group: devs
Permissions: 640
```

Expected access:

| User | Membership | Access |
|---|---|---|
| root | root | Read/write |
| dada | devs | Read |
| Other user | Other group | None |

Linux generally evaluates:

1. If the process UID matches the file owner UID, owner permissions apply.
2. Otherwise, if an applicable group matches the file GID, group permissions apply.
3. Otherwise, others permissions apply.

Root has special privileges and is not restricted by ordinary discretionary file permissions in the same way as regular users.

### Parent directory permissions

Having permission to read a file is not enough.

A user also needs execute (`x`) permission on every parent directory in the path to traverse it.

Useful debugging commands:

```bash
id dada
namei -l /opt/project/config.env
ls -l /opt/project/config.env
```

---

## 11. umask

`umask` controls default permissions assigned to newly created files and directories.

Check:

```bash
umask
```

Example:

```text
0022
```

Typical results:

| Object | Default maximum | umask 022 | Result |
|---|---|---|---|
| File | 666 | 022 | 644 |
| Directory | 777 | 022 | 755 |

The umask removes permissions from the defaults.

For example, `022` removes write permission for group and others.

Set a temporary umask:

```bash
umask 027
```

Typical results:

- Files: `640`
- Directories: `750`

The setting applies to processes started from that shell and their descendants unless overridden.

---

## 12. Access Control Lists (ACL)

Traditional permissions provide:

- Owner
- Group
- Others

But what if you want to give another user access to one file without adding them to the `devs` group?

Use ACLs.

### Give another user read access

```bash
sudo setfacl -m u:otheruser:r-- /opt/project/app.log
```

### Inspect ACL

```bash
getfacl /opt/project/app.log
```

### Remove a user's ACL

```bash
sudo setfacl -x u:otheruser /opt/project/app.log
```

### Remove all extended ACL entries

```bash
sudo setfacl -b /opt/project/app.log
```

ACLs provide more granular access control than traditional owner/group/others permissions.

**Note:** ACL masks can limit the effective permissions of named users and groups. Always inspect `getfacl` output when troubleshooting.

---

## 13. Sticky Bit

The sticky bit is useful for shared directories.

Scenario: Multiple users can create files in a shared directory, but they should not be able to delete each other's files.

Enable sticky bit:

```bash
sudo chmod 1777 /shared
```

Inspect:

```bash
ls -ld /shared
```

Expected:

```text
drwxrwxrwt
```

The final `t` indicates the sticky bit.

It restricts deleting or renaming entries to their owners, the directory owner, or privileged users.

A familiar example is `/tmp`.

---

## 14. Real-World DevOps Applications

| Scenario | Solution |
|---|---|
| Create developer account | `useradd -m` |
| Create developer group | `groupadd devs` |
| Give developers shared directory access | Groups + `chown` + `chmod` |
| Give user Docker access | `usermod -aG docker` |
| Give administrative privileges | `sudo` / `wheel` |
| Remove group membership | `gpasswd -d` |
| Lock password authentication | `passwd -l` |
| Expire temporary contractor account | `chage -E` |
| Give one user access to a particular file | ACL |
| Ensure shared files inherit group ownership | setgid |
| Prevent users deleting each other's files | Sticky bit |
| Control default file permissions | umask |

---

## 15. Command Cheat Sheet

| Task | Command |
|---|---|
| Create user | `useradd -m username` |
| Delete user | `userdel username` |
| Delete user and home | `userdel -r username` |
| Create group | `groupadd groupname` |
| Delete group | `groupdel groupname` |
| Set password | `passwd username` |
| Modify user | `usermod` |
| Add supplementary group | `usermod -aG group user` |
| Change primary group | `usermod -g group user` |
| Replace supplementary groups | `usermod -G group1,group2 user` |
| Remove group membership | `gpasswd -d user group` |
| List user's groups | `groups username` |
| Inspect user IDs | `id username` |
| Change owner | `chown user file` |
| Change group | `chgrp group file` |
| Change owner and group | `chown user:group file` |
| Change permissions | `chmod 750 file` |
| Inspect ACL | `getfacl file` |
| Modify ACL | `setfacl` |
| Lock password | `passwd -l username` |
| Unlock password | `passwd -u username` |
| Account expiration | `chage -E date username` |
| Inspect password aging | `chage -l username` |
| Check sudo permissions | `sudo -l` |
| Change login shell | `usermod -s /path/to/shell user` |
| Check current groups | `id` |
| Change umask | `umask 027` |

---

## 16. Key Concepts to Master

### Identity
- UID and GID
- Users and groups
- Primary and supplementary groups
- System users and service accounts

### Permissions
- Ownership
- chmod and chown
- ACL
- umask
- setgid and sticky bit

### Privileges
- Root
- sudo
- sudoers
- wheel group
- Least privilege

### Authentication
- Passwords
- SSH keys
- Account expiration
- Login shells
- Password locking

**Important distinction:**

Linux file permissions, sudo privileges, and SSH authentication are three different things.

- Giving someone access to a directory doesn't automatically allow SSH login.
- Giving someone SSH access doesn't automatically grant root privileges.
- Adding someone to a group doesn't automatically update their existing login session.

---

## 17. Further Learning: Linux Server Administration

After mastering user and group management, the next relevant topics are:

1. Linux SSH authentication and key management.
2. SSH hardening and disabling root login.
3. Service accounts and system users.
4. Linux process ownership and signals.
5. systemd services and service permissions.
6. Docker socket permissions and group security.
7. Linux capabilities.
8. AppArmor and SELinux.
9. Linux server auditing and hardening.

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

---

## Networking

### 1. IPv4 – Internet Protocol version 4
An IP address identifies a network interface so devices can communicate across networks. An IPv4 address is **32 bits**, divided into four 8-bit sections called **octets** (e.g., `192.168.1.1`).

#### Private vs. Public IP Addresses

- **Private IP addresses**: Used inside internal networks (home Wi-Fi, office LAN, or an AWS VPC) and are not directly routable on the public internet.

  | Private Range | CIDR Block |
  | :--- | :--- |
  | `10.0.0.0 – 10.255.255.255` | `10.0.0.0/8` |
  | `172.16.0.0 – 172.31.255.255` | `172.16.0.0/12` |
  | `192.168.0.0 – 192.168.255.255` | `192.168.0.0/16` |

- **Public IP addresses**:
  - Globally routable on the public internet.
  - Used for internet-facing servers and services.
  - Assigned by an ISP or cloud provider (e.g., AWS Elastic IP).

> **Note:** Not every IP outside the three private ranges is publicly routable—special ranges also exist for loopback (`127.0.0.0/8`), link-local (`169.254.0.0/16`), multicast, and documentation/reserved use.

---

### 2. CIDR Notation & Subnetting

- **CIDR (Classless Inter-Domain Routing)** writes networks as `IP/prefix` (e.g., `192.168.1.0/24`), where the prefix indicates how many leading bits belong to the **network** and the remaining bits (`32 - prefix`) are for **hosts**.
- **Subnetting** divides a larger network into smaller subnetworks. For example, splitting a `/24` network (`192.168.1.0/24`, mask `255.255.255.0`, 256 IPs) into **2 equal `/25` subnets** (mask `255.255.255.128`, 128 IPs each):
  - **Subnet 1:** `192.168.1.0/25` → `192.168.1.0 – 192.168.1.127`
  - **Subnet 2:** `192.168.1.128/25` → `192.168.1.128 – 192.168.1.255`

#### 5 Reserved IP Addresses in Every AWS VPC Subnet
AWS reserves **5 IP addresses** in every subnet CIDR block (example for `10.0.0.0/24`):

| Last Octet / Offset | Example (`10.0.0.0/24`) | Purpose |
| :--- | :--- | :--- |
| First IP (`+0`) | `10.0.0.0` | **Network address** |
| Second IP (`+1`) | `10.0.0.1` | **AWS VPC Router** |
| Third IP (`+2`) | `10.0.0.2` | **DNS Server** (AmazonProvidedDNS) |
| Fourth IP (`+3`) | `10.0.0.3` | **Reserved by AWS** for future use |
| Last IP | `10.0.0.255` | **Network broadcast address** (broadcast is disabled in VPC, still reserved) |

> A `/24` subnet in AWS has `256 - 5 = 251` usable host IPs.

---

### 3. DNS Resolution

![DNS Lookup Process](./static/DNS-lookup-process.png)

**How a DNS lookup works:**
1. **User** enters a domain name in the **Browser / OS** (checks local cache first).
2. **Browser / OS** sends the query to a **Recursive DNS Resolver** (ISP or `8.8.8.8` / `1.1.1.1`).
3. Resolver queries a **Root DNS Server**, which refers it to the right TLD server.
4. Resolver queries the **TLD DNS Server** (e.g., `.com`), which refers it to the domain's nameservers.
5. Resolver queries the **Authoritative DNS Server**, which holds the domain's actual records.
6. The **Authoritative response** (the IP address) is returned to the resolver and cached/sent back to the **Browser / OS**.
7. **Browser / OS** connects directly to the **Destination Server (Website)**.

**Common DNS Record Types:**

| Record | Purpose |
| :--- | :--- |
| `A` | Maps domain → IPv4 address |
| `AAAA` | Maps domain → IPv6 address |
| `CNAME` | Alias pointing one domain to another domain |
| `MX` | Mail exchange server for email routing |
| `NS` | Authoritative nameservers for the domain |
| `TXT` | Arbitrary text (domain verification, SPF/DKIM/DMARC) |

---

### 4. TCP vs. UDP and the TCP Handshake

| Feature | TCP (Transmission Control Protocol) | UDP (User Datagram Protocol) |
| :--- | :--- | :--- |
| **Connection** | Connection-oriented | Connectionless |
| **Reliability** | Guaranteed delivery, packet ordering, retransmissions | Best-effort; no delivery guarantee or ordering |
| **Speed / Overhead** | Higher overhead, slightly slower | Low overhead, faster |
| **Use Cases** | HTTP/HTTPS, SSH, databases, file transfer | DNS queries, video streaming, VoIP, online gaming |

**TCP 3-Way Handshake** (establishes a connection before sending data):
1. **SYN**: Client → Server ("Let's connect", sends initial sequence number).
2. **SYN-ACK**: Server → Client ("Acknowledged, ready to connect").
3. **ACK**: Client → Server ("Confirmed", connection established).

---

### 5. HTTP, HTTPS, TLS, and Certificates

**What happens when you visit an HTTPS website?**
1. Browser connects to the server (over TCP).
2. Browser and server negotiate TLS version and cipher suites.
3. Server presents its SSL/TLS certificate.
4. Browser verifies the certificate against trusted Certificate Authorities (CAs) and domain name.
5. They establish shared session encryption keys.
6. Encrypted HTTP communication begins.

> **AWS Connection:** **AWS Certificate Manager (ACM)** provisions, manages, and auto-renews SSL/TLS certificates for supported AWS services such as Application Load Balancers (ALB) and CloudFront.

---

### 6. AWS VPC, Subnets, and Availability Zones

- **VPC (Virtual Private Cloud):** Your logically isolated virtual network inside an AWS Region where you define CIDR blocks, subnets, route tables, and gateways.
- **Availability Zones (AZs):** Physically separate data centers within an AWS Region. Each subnet lives inside **one** AZ; deploying across multiple AZs provides high availability and fault tolerance.
- **Public vs. Private Subnets:**
  - **Public Subnet:** Its Route Table has a route (`0.0.0.0/0`) to an **Internet Gateway (IGW)**, allowing direct inbound/outbound internet traffic (for ALBs, bastion hosts, NAT Gateways).
  - **Private Subnet:** Has no direct route to an IGW; resources inside are unreachable directly from the internet and use a **NAT Gateway** (placed in a public subnet) for outbound-only internet access (e.g., OS updates).

---

### 7. Security Groups vs. Network ACLs (NACLs)

| Feature | Security Group (SG) | Network ACL (NACL) |
| :--- | :--- | :--- |
| **Operates At** | Instance / Network Interface (ENI) level | Subnet level |
| **State** | **Stateful** (return traffic is automatically allowed) | **Stateless** (inbound & outbound rules must be allowed explicitly) |
| **Rule Types** | **Allow rules only** (implicit deny at the end) | **Allow and Deny rules** |
| **Rule Evaluation** | Evaluates **all** rules before deciding | Evaluates rules **in number order** (lowest rule number first) |

---

### 8. Linux Networking Commands

| Command | Purpose |
| :--- | :--- |
| `ip addr` | Show IP addresses and network interfaces |
| `ip link` | Show/manage network interface link state (UP/DOWN, MAC address) |
| `ip route` | View or manage the kernel routing table (including default gateway) |
| `ss -tuln` | List listening TCP (`-t`) and UDP (`-u`) sockets (`-l`) numerically (`-n`) |
| `ping <host>` | Test reachability and round-trip latency using ICMP |
| `traceroute <host>` | Trace the network hops packets take to reach a destination |
| `dig <domain>` | Query DNS records and inspect resolution details |
| `curl <url>` | Send HTTP/HTTPS requests and inspect responses/headers from the CLI |

---

## Docker

### 1. Virtualization vs. Containerization

![Virtual Machines vs Containers](./static/vm_vs_containers.png)

| Feature | Virtual Machines (VMs) | Containers (Docker) |
| :--- | :--- | :--- |
| **Layering** | App + **Guest OS** on top of a **Hypervisor** | App processes sharing the **Host OS** via **Docker Engine** |
| **Weight & Size** | Heavy (full OS per VM, GBs) | Lightweight (app + dependencies only, MBs) |
| **Startup Time** | Minutes | Seconds / milliseconds |
| **Isolation** | Hardware-level (full OS isolation) | Process-level (namespaces & cgroups) |

### 2. Docker Architecture

- **Docker Engine:** The core client-server application that builds and runs containers (CLI + REST API + Daemon).
- **Docker Client / CLI (`docker`):** The command-line interface where you type commands (`docker run`, `docker build`), which sends requests to the daemon.
- **Docker Daemon (`dockerd`):** Background service that listens for Docker API requests and manages images, containers, networks, and volumes.
- **Docker Image:** A read-only blueprint/template containing your app code, runtime, libraries, and dependencies.
- **Docker Container:** A live, runnable, isolated instance created from a Docker image.

### 3. Essential Commands & Example `Dockerfile`

| Command | When to Use |
| :--- | :--- |
| `docker build -t myapp:1.0 .` | Build an image from a `Dockerfile` in the current directory |
| `docker run -d -p 8080:80 --name web nginx` | Run in background (`-d`), map host port `8080` → container port `80` (`-p`) |
| `docker run -it ubuntu bash` | Interactive shell (`-i` keep stdin open + `-t` allocate terminal) |
| `docker exec -it <container> bash` | Open an interactive shell inside an already running container |
| `docker ps` / `docker ps -a` | List running containers / all containers (including stopped) |
| `docker stop <id> && docker rm -f <id>` | Stop and force-remove a container |
| `docker logs -f <id>` | Stream container output logs |

**Simple Python App `Dockerfile`:**
```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

### 4. Tagging & Pushing Images to Docker Hub

![Tagging and pushing an image to Docker Hub](./static/docker_hub_image_upload.png)

```bash
docker login                                                    # Authenticate with Docker Hub
docker images                                                   # View local images
docker image tag two-tier-flask-app-docker-flask:latest devmahes/two-tier-backend
docker push devmahes/two-tier-backend:latest                    # Upload image to Docker Hub
```

### 5. Docker Networking

![Docker networking commands](./static/docker_network.png)

**Single-Host Network Drivers:**
1. **`bridge` (default):** Private internal network on the host; containers talk via IP.
2. **User-defined `bridge`:** Created with `docker network create mynetwork`; provides automatic **DNS resolution by container name** (e.g., `MYSQL_HOST=dreamy_borg`).
3. **`host`:** Container shares the host's network directly (no port isolation).
4. **`none`:** Disables all networking for the container.

**Multi-Host / Advanced Drivers (Docker Swarm & L2/L3):**
5. **`overlay`:** Connects containers across multiple Docker hosts in Swarm.
6. **`macvlan`:** Assigns a MAC address so the container appears as a physical device on the LAN.
7. **`ipvlan`:** Assigns IPs on the host network without separate MAC addresses.

```bash
docker network ls
docker network create mynetwork
docker network connect mynetwork dreamy_borg
docker run -d --network mynetwork -p 5000:5000 -e MYSQL_HOST=dreamy_borg two-tier-flask-app-docker:latest
```

### 6. Docker Volumes & Docker Compose

- **Docker Volumes:** Persistent storage managed by Docker outside the container's filesystem (`docker volume create db_data` or `-v db_data:/var/lib/mysql`), so data survives when containers are stopped or removed.
- **Docker Compose (`compose.yml`):** Defines and runs multi-container applications (services, networks, volumes, environment variables, and ports) from a single YAML file:
  ```bash
  docker compose up -d      # Build/start all services in background
  docker compose down       # Stop and remove containers & default network
  ```

---

## CI/CD Pipeline (GitHub Actions)

![GitHub Actions workflow hierarchy](./static/github_action_workflow.png)

**GitHub Actions** automates build, test, and deployment pipelines using YAML files inside `.github/workflows/`.

### Pipeline Hierarchy
1. **Workflow:** The pipeline definition file (`.github/workflows/*.yml`). Top-level keys (`name:`, `on:`, `jobs:`) sit at **zero indentation**.
2. **Jobs:** Stages defined under `jobs:`. Each job runs inside a fresh **ephemeral runner** (container/VM like `ubuntu-latest`) that is destroyed after completion.
3. **Steps:** Sequential tasks listed under `steps:` inside a job.
4. **Actions / Commands:** Inside each step, either execute shell commands (`run:`) or use reusable community/official actions (`uses:`).

### Example Workflow ([`.github/workflows/hello.yml`](./.github/workflows/hello.yml))

```yaml
name: Hello                  # Workflow name (no indentation)
on:
  workflow_dispatch:         # Trigger manually from GitHub Actions tab

jobs:
  say-hello:                 # Job ID
    runs-on: ubuntu-latest   # Ephemeral runner environment
    steps:
      - name: Say hello to everyone
        run: echo "Hello World"
```
### My Project: Three-Tier Application Deployment ([GitHub Repository](https://github.com/devmahesh-5/three-tier-notes-deployment))


## Hey this line of code is added in the feature/docker branch

## Hey this is the commit in main before the rebase so new rebase if done in child that is the feature/docker branch then this commit will be before the already existing commit on the feature branch 

# now the git stash is used when u need to switch to another branch in the middle of working on the existing branch but u dont want to commit as work is not completed so u git stash switch to another branch work there and commit then come to original working branch and git stash pop and do work as u were working 