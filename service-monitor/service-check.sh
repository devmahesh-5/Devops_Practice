#!/usr/bin/env bash


check_service(){
  local service="$1"

  echo "checking ${service}..."
 
  if systemctl is-active --quiet "$service"; then
    echo "$service is active"
  else
    echo "$service is not active."
  fi

}

check_service "docker"
check_service "ssh"
check_service "postgresql"
