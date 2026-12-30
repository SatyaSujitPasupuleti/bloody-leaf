#!/bin/bash
# No GUI, network, live benchmarks, account access or personal library scans.
set -euo pipefail
cd "$(dirname "$0")"
bash ../build.sh --test
python3 -B -m unittest -v test_eval
