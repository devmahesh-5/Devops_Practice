#!/usr/bin/env bash

check_file() {
    if [ -f "$1" ]; then #$1 means first argument
        return 0
    else
        return 1
    fi
}

if check_file "hello.sh"; then
    echo "File found"
else
    echo "File not found"
fi

#to returm text from function use echo 
get_username() {
    echo "$(whoami)"
}

user=$(get_username) #calling and storing the call value so we use $
echo "$user"
