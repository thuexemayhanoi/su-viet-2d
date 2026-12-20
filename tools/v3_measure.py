"""Measure a CPU preview on Linux. Usage: python tools/v3_measure.py log.json command args...
Requires psutil. Peak RSS is sampled across the process tree and can include shared pages.
"""

import argparse
import json
import resource
import subprocess
import time
from pathlib import Path

import psutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command:
        parser.error("Missing command")
    start = time.monotonic()
    process = subprocess.Popen(args.command)
    peak = 0
    while process.poll() is None:
        try:
            root = psutil.Process(process.pid)
            processes = [root] + root.children(recursive=True)
            peak = max(peak, sum(p.memory_info().rss for p in processes))
        except psutil.Error:
            pass  # A worker may exit between enumeration and sampling.
        time.sleep(0.05)
    wall = time.monotonic() - start
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = usage.ru_utime + usage.ru_stime
    result = {
        "wall": round(wall, 2),
        "cpu": round(cpu, 2),
        "percent": round(cpu * 100 / wall, 1),
        "rssMiB": round(peak / 2**20, 1),
        "exit": process.returncode,
    }
    print(result)
    args.output.write_text(json.dumps(result) + "\n")
    return process.returncode


if __name__ == "__main__":
    raise SystemExit(main())
