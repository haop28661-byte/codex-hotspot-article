"""Alternate validation CLIs on one complete delivery. Includes interpreter startup."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("baseline_scripts", type=Path)
parser.add_argument("--legacy", action="store_true", help="old validator has no audit records")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
times = {"base": [], "candidate": []}
for n in range(5):
    for label, folder in (("base", args.baseline_scripts), ("candidate", root/"scripts")):
        cmd = [sys.executable, "-B", str(folder/"validate_deliverable.py"),
               str(root/"examples/apollo11"), "--status", "complete", "--min", "600", "--max", "650"]
        if not (label == "base" and args.legacy):
            cmd.extend(["--audit-dir", str(root/"evals/apollo")])
        start = time.perf_counter()
        run = subprocess.run(cmd, capture_output=True, encoding="utf8", check=True)
        ms = (time.perf_counter() - start)*1000
        if run.stdout.count("INFO: image ") != 5 or not all(
            x in run.stdout for x in ("PASS complete", "620", "613", "197")
        ):
            raise ValueError(run.stdout)
        times[label].append(round(ms, 2))
for label, samples in times.items():
    print(json.dumps(dict(label=label, ms=samples, median=statistics.median(samples),
                          low=min(samples), high=max(samples))))
