#!/usr/bin/env bash
set -euo pipefail

python3 jobs/mr1/mapper.py < data/samples/mr1/input.jsonl | sort | python3 jobs/mr1/reducer.py
