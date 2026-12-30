"""Optional per-edition timeline. Stores counts only, outside the delivery."""
import argparse
import json
import time
from pathlib import Path

STAGES = ("start", "research", "draft", "review", "compact", "images", "complete", "partial", "blocked")
COUNTERS = ("pages", "calls", "input_tokens", "output_tokens", "cost_micros", "candidates", "retries", "issues")


def mark(path, stage, counts, now):
    records = []
    if path.exists():
        records = [json.loads(line) for line in path.read_text("utf8").splitlines()]
    if (not records) != (stage == "start"):
        raise ValueError("start each edition once in a new file")
    if records and (records[-1]["stage"] in STAGES[-3:] or records[-1]["time"] > now):
        raise ValueError("closed run or clock moved backwards")
    if any(value < 0 for value in counts.values()):
        raise ValueError("counts cannot be negative")
    event = dict(stage=stage, time=now, counts=counts)
    with path.open("a" if records else "x", encoding="utf8") as stream:
        stream.write(json.dumps(event) + "\n")
    records.append(event)
    elapsed = {}
    for prev, curr in zip(records, records[1:]):
        key = curr["stage"]
        elapsed[key] = elapsed.get(key, 0) + curr["time"] - prev["time"]
    return {"status": stage, "wall_seconds": now - records[0]["time"], "seconds": elapsed,
            "reported_counts": {key: sum(row["counts"].get(key, 0) for row in records)
                                for key in COUNTERS if any(key in row["counts"] for row in records)}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("stage", choices=STAGES)
    for counter in COUNTERS:
        parser.add_argument("--"+counter.replace("_", "-"), type=int)
    args = parser.parse_args()
    counts = {k: vars(args)[k] for k in COUNTERS if vars(args)[k] is not None}
    try:
        print(json.dumps(mark(args.path, args.stage, counts, time.time()), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
