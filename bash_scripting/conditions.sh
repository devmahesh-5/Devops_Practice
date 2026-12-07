#!/usr/bin/env bash

disk_usage=75

if ["$disk_usage" -gt 80]; then
    echo "Warning: Disk usage is high"
elif [[ "$disk_usage" -eq 60 ]]; then
    echo "normal"
else
  echo "low"
fi
