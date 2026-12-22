#!/usr/bin/env bash
# Print the 16 ANSI colors of the current terminal theme.
set -euo pipefail

names=(black red green yellow blue magenta cyan white)

for i in "${!names[@]}"; do
  printf '\033[3%dm██████ %-8s\033[0m \033[9%dm██████ bright %s\033[0m\n' \
    "$i" "${names[$i]}" "$i" "${names[$i]}"
done
