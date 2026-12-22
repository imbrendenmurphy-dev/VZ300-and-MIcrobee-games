#!/bin/sh
# Same as: python3 build.py   (kept for Linux/Mac habits)
exec python3 "$(dirname "$0")/build.py" "$@"
