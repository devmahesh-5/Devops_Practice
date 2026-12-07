#!/usr/bin/env bash
set -euo pipefail

false | true
echo $?

# Find Python files
ls -la | grep ".py"

# Count running processes
ps aux | wc -l

# Find Docker containers
docker ps | grep backend

# Find errors in a log file
cat app.log | grep ERROR
