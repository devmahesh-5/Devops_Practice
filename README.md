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

