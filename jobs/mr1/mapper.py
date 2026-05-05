#!/usr/bin/env python3
import json
import sys


def as_int(value):
    return int(value)


def normalize_timestamp(raw_timestamp):
    timestamp = as_int(raw_timestamp)
    if timestamp > 10**12:
        return timestamp // 1000
    return timestamp


def main():
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        try:
            station = json.loads(line)
            station_id = as_int(station["number"])
            timestamp = normalize_timestamp(station["last_update"])
            available_bikes = as_int(station["available_bikes"])
            available_bike_stands = as_int(station["available_bike_stands"])
            bike_stands = as_int(station["bike_stands"])
            status = str(station["status"]).upper()
        except (KeyError, TypeError, ValueError, json.JSONDecodeError):
            continue

        capacity = available_bikes + available_bike_stands
        load_factor = 0.0 if capacity <= 0 else available_bikes / capacity
        is_valid = int(
            status == "OPEN"
            and 0 <= available_bikes <= bike_stands
            and capacity > 0
        )

        print(f"{station_id}\t{timestamp}\t{load_factor:.3f}\t{is_valid}")


if __name__ == "__main__":
    main()
