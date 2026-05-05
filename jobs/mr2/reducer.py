#!/usr/bin/env python3
import os
import sys


ZERO_BIKES_THRESHOLD_SEC = int(os.environ.get("MR2_ZERO_BIKES_THRESHOLD_SEC", "7200"))
ANOMALY_PRIORITY = {
    "ZERO_BIKES": 3,
    "NO_UPDATE": 2,
    "FULL_STANDS": 1,
    "NONE": 0,
}


def select_latest_anomaly(events):
    if not events:
        return "NONE"
    latest_timestamp, latest_type = max(
        events,
        key=lambda item: (item[0], ANOMALY_PRIORITY.get(item[1], 0)),
    )
    _ = latest_timestamp
    return latest_type


def detect_zero_bikes_events(state_events):
    zero_events = []
    streak_start = None
    threshold_reached = False

    for timestamp, state_type in state_events:
        if state_type == "ZERO_STATE":
            if streak_start is None:
                streak_start = timestamp
            if not threshold_reached and timestamp - streak_start >= ZERO_BIKES_THRESHOLD_SEC:
                zero_events.append((timestamp, "ZERO_BIKES"))
                threshold_reached = True
            continue

        streak_start = None
        threshold_reached = False

    return zero_events


def emit_station(station_id, total_samples, anomaly_events, state_events):
    derived_zero_events = detect_zero_bikes_events(sorted(state_events))
    all_events = list(anomaly_events) + derived_zero_events
    anomalous_timestamps = {timestamp for timestamp, _ in all_events}

    if total_samples == 0:
        reliability = 100
    else:
        reliability = max(
            0,
            round(((total_samples - len(anomalous_timestamps)) / total_samples) * 100),
        )

    latest_anomaly = select_latest_anomaly(all_events)
    print(
        f"{station_id}\t{reliability}%\t{len(anomalous_timestamps)}\t{latest_anomaly}"
    )


def main():
    current_station = None
    total_samples = 0
    anomaly_events = []
    state_events = []

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue

        parts = line.split("\t")
        if len(parts) != 4:
            continue

        station_id, record_type, timestamp_text, _value_text = parts

        try:
            timestamp = int(timestamp_text)
        except ValueError:
            continue

        if current_station is None:
            current_station = station_id

        if station_id != current_station:
            emit_station(current_station, total_samples, anomaly_events, state_events)
            current_station = station_id
            total_samples = 0
            anomaly_events = []
            state_events = []

        if record_type == "SAMPLE":
            total_samples += 1
        elif record_type in {"NO_UPDATE", "FULL_STANDS"}:
            anomaly_events.append((timestamp, record_type))
        elif record_type in {"ZERO_STATE", "NON_ZERO_STATE"}:
            state_events.append((timestamp, record_type))

    if current_station is not None:
        emit_station(current_station, total_samples, anomaly_events, state_events)


if __name__ == "__main__":
    main()
