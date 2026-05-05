#!/usr/bin/env python3
import math
import sys


def emit_station(station_id, valid_loads, total_samples):
    valid_count = len(valid_loads)
    if valid_count == 0:
        avg_load = 0.0
        std_load = 0.0
    else:
        avg_load = sum(valid_loads) / valid_count
        variance = sum((value - avg_load) ** 2 for value in valid_loads) / valid_count
        std_load = math.sqrt(variance)

    print(
        f"{station_id}\t{avg_load:.3f}\t{std_load:.3f}\t{valid_count}\t{total_samples}"
    )


def main():
    current_station = None
    valid_loads = []
    total_samples = 0

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        parts = line.split("\t")
        if len(parts) != 4:
            continue

        station_id, _timestamp, load_factor_text, status_text = parts

        try:
            load_factor = float(load_factor_text)
            is_valid = int(status_text)
        except ValueError:
            continue

        if current_station is None:
            current_station = station_id

        if station_id != current_station:
            emit_station(current_station, valid_loads, total_samples)
            current_station = station_id
            valid_loads = []
            total_samples = 0

        total_samples += 1
        if is_valid == 1:
            valid_loads.append(load_factor)

    if current_station is not None:
        emit_station(current_station, valid_loads, total_samples)


if __name__ == "__main__":
    main()
