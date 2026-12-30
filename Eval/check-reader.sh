#!/bin/bash
# Build a temporary test application. It has no library roots and cannot activate.
set -euo pipefail
cd "$(dirname "$0")"
python3 -B check_reader.py
