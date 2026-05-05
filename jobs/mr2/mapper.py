#!/usr/bin/env python3
import json
import os
import sys
import time


NO_UPDATE_THRESHOLD_SEC = 30 * 60


def as_int(value):
    return int(value)


def normalize_timestamp(raw_timestamp):
    timestamp = as_int(raw_timestamp)
    if timestamp > 10**12:
        return timestamp // 1000
    return timestamp


def reference_timestamp():
    raw = os.environ.get("MR2_REFERENCE_TS")
    if raw:
        return as_int(raw)
    return int(time.time())


def emit(station_id, record_type, timestamp, value):
    print(f"{station_id}\t{record_type}\t{timestamp}\t{value}")


def main():
    now_ts = reference_timestamp()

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

        age_last_update = max(0, now_ts - timestamp)

        emit(station_id, "SAMPLE", timestamp, age_last_update)

        if age_last_update > NO_UPDATE_THRESHOLD_SEC:
            emit(station_id, "NO_UPDATE", timestamp, age_last_update)

        if available_bike_stands == bike_stands:
            emit(station_id, "FULL_STANDS", timestamp, age_last_update)

        if status == "OPEN" and available_bikes == 0:
            emit(station_id, "ZERO_STATE", timestamp, age_last_update)
        else:
            emit(station_id, "NON_ZERO_STATE", timestamp, age_last_update)


if __name__ == "__main__":
    main()
