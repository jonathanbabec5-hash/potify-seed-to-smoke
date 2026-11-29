#!/usr/bin/env python3
"""Rebuild the Section 03 picture revision from four locally supplied assets."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess as sp
import tempfile
from concurrent.futures import ThreadPoolExecutor

FPS, WIDTH, HEIGHT = 30, 1920, 960
CUTS = (180, 122, 250, 144)
PHONE = "crop=910:454:0:28,scale=1920:960:flags=lanczos,eq=saturation=.93:contrast=1.015"
OVERHEAD = (
    "transpose=cclock,scale=1920:1080:flags=lanczos,"
    "crop=1920:960:0:60,eq=saturation=.90:contrast=1.011"
)
TURN = (
    r"setpts=(if(lt((PTS-STARTPTS)*TB\,2.13)\,"
    r"(PTS-STARTPTS)*TB/1.45\,2.13/1.45+((PTS-STARTPTS)*TB-2.13)/.52))/TB"
)
ENCODE = (
    "-c:v", "libx264", "-threads", "3", "-preset", "fast", "-crf", "18",
    "-maxrate", "4500k", "-bufsize", "5800k", "-pix_fmt", "yuv420p",
    "-color_primaries", "bt709", "-colorspace", "bt709", "-color_trc", "bt709",
    "-color_range", "tv",
)


def ff(*args, capture=False):
    command = ["ffmpeg", "-nostdin", "-xerror", "-v", "error", "-y",
               "-filter_threads", "2", *map(str, args)]
    return sp.check_output(command) if capture else sp.run(command, check=True)


def probe(p, stream):
    result = sp.check_output([
        "ffprobe", "-v", "error", "-select_streams", stream,
        "-show_streams", "-of", "json", str(p)
    ])
    return json.loads(result)["streams"][0]


def require(success, message):
    if not success:
        raise RuntimeError(message)


def frame_hashes(p, n):
    lines = ff("-i", p, "-map", "0:v:0", "-frames:v", n, "-f", "framemd5", "-",
               capture=True).decode().splitlines()
    return [line.rsplit(",", 1)[1].strip() for line in lines if not line.startswith("#")]


def audio_hash(p):
    return hashlib.sha256(ff("-i", p, "-map", "0:a:0", "-f", "f32le", "-",
                             capture=True)).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("reveal", "bench", "overhead", "locked-mix", "output"):
        ap.add_argument("--" + arg, type=Path, required=True)
    args = ap.parse_args()
    output = args.output.resolve()
    inputs = [args.reveal, args.bench, args.overhead, args.locked_mix]
    require(all(p.is_file() for p in inputs), "One or more required source files are missing")
    require(not output.exists(), "Output exists; choose a new path")
    require(output.parent.is_dir(), "Create the output directory first")
    video = probe(args.reveal, "v:0")
    sound = probe(args.locked_mix, "a:0")
    require((video["width"], video["height"], video["pix_fmt"], video["codec_name"],
             video["nb_frames"], video["avg_frame_rate"]) ==
            (WIDTH, HEIGHT, "yuv420p", "h264", str(CUTS[0]), "30/1"),
            "Use the approved 6 s 2:1 H.264 reveal at 30 fps")
    require(sound["codec_name"] == "aac" and sound["sample_rate"] == "48000"
            and abs(float(sound["duration"]) - sum(CUTS) / FPS) < 0.006,
            "Use the exact 23.2 s AAC 48 kHz section mix")
    with tempfile.TemporaryDirectory(prefix="seed-replay-", dir=output.parent) as tmp:
        work = Path(tmp)
        ff("-i", args.reveal, "-map", "0:v:0", "-an", "-c", "copy", work / "01.mp4")
        shots = [
            ("02", CUTS[1], 13.87, args.bench, "setpts=PTS-STARTPTS", PHONE),
            ("03", CUTS[2], 38.03, args.bench, TURN, PHONE),
            ("04", CUTS[3], 3.53, args.overhead, "setpts=(PTS-STARTPTS)/.54", OVERHEAD),
        ]

        def make_shot(job):
            k, n, start, src, retime, geometry = job
            p = work / (k + ".mp4")
            ff("-ss", start, "-threads", 2, "-i", src, "-map", "0:v:0", "-an",
               "-sn", "-dn", "-vf", f"{retime},fps={FPS},{geometry},setsar=1,format=yuv420p",
               "-frames:v", n, "-map_metadata", "-1", *ENCODE, p)
            require(int(probe(p, "v:0")["nb_frames"]) == n, f"Wrong frame count in shot {k}")

        with ThreadPoolExecutor(3) as pool:
            list(pool.map(make_shot, shots))
        montage = work / "shots.txt"
        montage.write_text("".join(f"file {i:02}.mp4\nduration {n / FPS:.9f}\n"
                                   for i, n in enumerate(CUTS, 1)), encoding="utf-8")
        candidate = work / "review.mp4"
        ff("-f", "concat", "-safe", 1, "-i", montage, "-i", args.locked_mix,
           "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1",
           "-c", "copy", "-movflags", "+faststart", candidate)
        cut = probe(candidate, "v:0")
        require(int(cut["nb_frames"]) == sum(CUTS) and
                abs(float(cut["duration"]) - sum(CUTS) / FPS) < .006,
                "Final frame count or duration mismatch")
        expected = frame_hashes(args.reveal, CUTS[0])
        require(len(expected) == CUTS[0] and frame_hashes(candidate, CUTS[0]) == expected,
                "The approved reveal changed")
        require(audio_hash(candidate) == audio_hash(args.locked_mix), "The locked mix changed")
        with candidate.open("rb") as fh:
            atoms = fh.read(262144)
        require(0 < atoms.find(b"moov") < atoms.find(b"mdat"), "Fast-start check failed")
        ff("-threads", "2", "-i", candidate, "-f", "null", "-")
        # Exclusive creation avoids clobbering a file created while this run was encoding.
        with output.open("xb") as target, candidate.open("rb") as source:
            import shutil
            shutil.copyfileobj(source, target)
    print(f"{sum(CUTS)} frames / {sum(CUTS) / FPS:.2f}s; approved picture and original audio match")


if __name__ == "__main__":
    main()
