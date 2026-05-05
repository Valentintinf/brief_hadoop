#!/usr/bin/env bash
set -euo pipefail

export MR2_REFERENCE_TS="${MR2_REFERENCE_TS:-1777982400}"
export MR2_ZERO_BIKES_THRESHOLD_SEC="${MR2_ZERO_BIKES_THRESHOLD_SEC:-7200}"

python3 jobs/mr2/mapper.py < data/samples/mr2/input.jsonl | sort | python3 jobs/mr2/reducer.py
