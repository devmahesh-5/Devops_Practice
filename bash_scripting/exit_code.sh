#!/usr/bin/env bash

if git status; then
    echo "Git command succeeded"
else
    echo "Git command failed"
fi
