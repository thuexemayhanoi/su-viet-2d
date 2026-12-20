"""Decode T21 deliverables and report container, picture and final AAC measurements.

For the 6 x 2.5-second silent settings reel, pass --reel. No media is written.
"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(path, reel=False):
    details = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    video, *rest = details["streams"]
    duration = 15 if reel else 20
    width, height = video["width"], video["height"]
    sizes = {(854, 480)} if reel else {(854, 480), (1280, 720), (864, 1100)}
    check((width, height) in sizes, "Unexpected dimensions")
    check(
        video["codec_name"] == "h264" and video["pix_fmt"] == "yuv420p",
        "Expected H.264 4:2:0",
    )
    check(
        video["avg_frame_rate"] == "24/1" and int(video["nb_frames"]) == 24 * duration,
        "Invalid frame rate or count",
    )
    check(
        abs(float(details["format"]["duration"]) - duration) < 0.001,
        "Unexpected duration",
    )
    data = path.read_bytes()
    check(0 <= data.find(b"moov") < data.find(b"mdat"), "Missing faststart")
    result = {
        "name": path.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "width": width,
        "height": height,
        "duration": duration,
        "frames": 24 * duration,
    }
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-xerror", "-i", str(path)]
    if reel:
        check(not rest, "Expected a silent test reel")
    else:
        check(len(rest) == 1, "Missing or unexpected streams")
        audio = rest[0]
        check(
            audio["codec_name"] == "aac"
            and audio["sample_rate"] == "48000"
            and audio["channels"] == 2,
            "Expected stereo AAC at 48 kHz",
        )
        check(abs(float(audio["duration"]) - duration) < 0.025, "Truncated audio")
        cmd += ["-af", "loudnorm=I=-14:TP=-1.5:print_format=json"]
    log = subprocess.run(
        [*cmd, "-f", "null", "-"], capture_output=True, text=True, check=True
    ).stderr
    if not reel:
        meter = json.loads(log[log.rindex("{") : log.rindex("}") + 1])
        result.update(lufs=float(meter["input_i"]), dbtp=float(meter["input_tp"]))
        check(
            abs(result["lufs"] + 14) <= 0.5 and result["dbtp"] <= -1.5,
            "Check AAC loudness and peaks",
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reel", action="store_true")
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.paths:
        print(json.dumps(verify(path, args.reel), ensure_ascii=False), flush=True)
