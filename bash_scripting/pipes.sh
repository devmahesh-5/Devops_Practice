#!/usr/bin/env bash
set -euo pipefail


# Find Python files
ls -la | grep ".py"

# Count running processes
ps aux | wc -l

false | true
echo $?
#reports the failure of the first command in the pipe, which is false, and returns 1 as the exit status.


# Find Docker containers
docker ps | grep backend

# Find errors in a log file
cat app.log | grep ERROR
