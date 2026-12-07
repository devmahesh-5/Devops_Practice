#!/usr/bin/env bash

echo "Script: $0"
echo "First argument: $1"
echo "Second argument: $2"
echo "Total arguments: $#"

echo "All arguments:"
for arg in "$@"; do
    echo "$arg"
done
