import argparse
import glob
import os
import subprocess

parser = argparse.ArgumentParser(description="Validate RE3 Studio render outputs.")
parser.add_argument("target", help="PNG frame directory or rendered video file")
parser.add_argument("--expected-frames", type=int, default=None)
args = parser.parse_args()

if os.path.isdir(args.target):
    frames = sorted(glob.glob(os.path.join(args.target, "*.png")))
    count = len(frames)
    print(f"PNG frames: {count}")
    if not frames:
        raise SystemExit("FAIL: no PNG frames found")
    if any(os.path.getsize(frame) <= 0 for frame in frames):
        raise SystemExit("FAIL: one or more PNG frames are empty")
    if args.expected_frames is not None and count != args.expected_frames:
        raise SystemExit(f"FAIL: expected {args.expected_frames} frames, found {count}")
    print("PASS: frame directory validated")
elif os.path.isfile(args.target):
    if os.path.getsize(args.target) <= 0:
        raise SystemExit("FAIL: video file is empty")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
         "-of", "default=noprint_wrappers=1", args.target],
        check=True, capture_output=True, text=True
    )
    print(probe.stdout.strip())
    print("PASS: video file is readable by ffprobe")
else:
    raise SystemExit("FAIL: target not found")
