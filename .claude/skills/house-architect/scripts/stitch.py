#!/usr/bin/env python3
"""Stitch video clips into one film with crossfades.

  python3 stitch.py --out output/version1/08-final/house-tour.mp4 output/version1/07-clips/s01*.mp4 output/version1/07-clips/s02*.mp4 ...
  python3 stitch.py --out film.mp4 --music track.mp3 --xfade 0.6 --res 1920x1080 clip1.mp4 clip2.mp4

Every clip is normalised (size, fps, pixel format, no audio) first, so clips from
different generators can be mixed. Order on the command line = order in the film.
"""
import argparse
import os
import subprocess
import sys
import tempfile


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:])
        sys.exit(f"ffmpeg failed: {' '.join(cmd[:6])} ...")
    return r.stdout


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("clips", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--xfade", type=float, default=0.5, help="crossfade seconds (0 = hard cuts)")
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--music", help="audio track, faded out at the end")
    ap.add_argument("--crf", type=int, default=16)
    args = ap.parse_args()

    w, h = args.res.lower().split("x")
    tmp = tempfile.mkdtemp(prefix="stitch-")
    norm = []
    for i, c in enumerate(args.clips):
        o = os.path.join(tmp, f"n{i:02d}.mp4")
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
              f"setsar=1,fps={args.fps},format=yuv420p")
        run(["ffmpeg", "-y", "-i", c, "-an", "-vf", vf, "-c:v", "libx264", "-crf", "14", "-preset", "fast", o])
        norm.append(o)
        print(f"[norm] {c} ({duration(o):.2f}s)")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    inputs = sum((["-i", n] for n in norm), [])
    if len(norm) == 1:
        graph, last = "[0:v]null[v]", "[v]"
    elif args.xfade <= 0:
        graph = "".join(f"[{i}:v]" for i in range(len(norm))) + f"concat=n={len(norm)}:v=1:a=0[v]"
        last = "[v]"
    else:
        parts, offset, prev = [], 0.0, "[0:v]"
        for i in range(1, len(norm)):
            offset += duration(norm[i - 1]) - args.xfade
            label = f"[x{i}]"
            parts.append(f"{prev}[{i}:v]xfade=transition=fade:duration={args.xfade}:offset={offset:.3f}{label}")
            prev = label
        graph, last = ";".join(parts), prev
    total = sum(duration(n) for n in norm) - max(0, args.xfade) * (len(norm) - 1)
    cmd = ["ffmpeg", "-y"] + inputs
    if args.music:
        cmd += ["-i", args.music]
        a_idx = len(norm)
        graph += f";[{a_idx}:a]atrim=0:{total:.3f},afade=t=out:st={max(0, total - 2):.3f}:d=2[a]"
        cmd += ["-filter_complex", graph, "-map", last, "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-filter_complex", graph, "-map", last]
    cmd += ["-c:v", "libx264", "-crf", str(args.crf), "-preset", "slow", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", args.out]
    run(cmd)
    print(f"[film] {args.out} ({total:.1f}s)")


if __name__ == "__main__":
    main()
