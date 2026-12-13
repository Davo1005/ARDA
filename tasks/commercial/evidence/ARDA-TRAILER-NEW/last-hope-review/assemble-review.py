"""Assemble the founder's 66-second private viewing cut from photographed material."""
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCES = Path(os.environ.get("ARDA_REVIEW_SOURCES", Path(tempfile.gettempdir()) / "arda-last-hope-sources"))
FFMPEG = os.environ.get("FFMPEG_PATH") or shutil.which("ffmpeg") or str(Path(tempfile.gettempdir()) / "arda-trailer-media-check/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe")
FPS = 24
FILM = SOURCES / "tears-of-steel-720p.mov"
DEPOT = SOURCES / "rail-station.webm"
TICKET = BASE.parent / "yerevan-platform-01/yerevan-station-opening-01.mp4"
MARK = BASE.parent / "yerevan-full-v1/arda-yerevan-opening-v1.mp4"
HAND = SOURCES / "knock-detail.mp4"
LIGHT = SOURCES / "lamp-return.mp4"
MIX = BASE / "last-hope-mix.wav"
OUTPUT = BASE / "arda-last-hope.mp4"

# Each boundary is the first frame of the following shot. The mix runs at 48 kHz.
# source, source in (s), timeline out (s), optional source crop, speed, grading
shots = [
    (None, 0, 0.75, "", 1, ""),
    (FILM, 69.92, 3.83, "", 1, "fade=t=in:st=0:d=0.60"),
    (FILM, 183.15, 6.88, "", 1, ""),
    (FILM, 521.55, 10.13, "", 1, ""),
    (FILM, 580.8, 14.75, "", 1, ""),
    (FILM, 74.2, 17.00, "", 1, "fade=t=out:st=1.87:d=0.38"),
    (TICKET, 1.98, 21.88, "crop=1280:534:0:118", 1, ""),
    (DEPOT, 0.47, 25.67, "", 1, "eq=saturation=0.66:contrast=1.05:brightness=-0.028"),
    (DEPOT, 6.61, 26.96, "", 1, "eq=saturation=0.66:contrast=1.05:brightness=-0.028"),
    (FILM, 141.32, 28.67, "", 1, ""),
    (FILM, 145.98, 31.13, "crop=820:344:45:0", 0.64, ""),
    (FILM, 179.60, 34.50, "crop=972:406:0:51", 1, "eq=saturation=0.83"),
    (DEPOT, 8.71, 37.17, "", 1, "eq=saturation=0.65:contrast=1.04:brightness=-0.027"),
    (DEPOT, 14.30, 39.46, "", 1, "eq=saturation=0.67:brightness=-0.03"),
    (FILM, 150.17, 42.92, "crop=860:358:45:0", 0.69, ""),
    (HAND, 0.04, 45.38, "crop=1240:518:640:360", 0.81, "eq=saturation=0.71:brightness=-0.017"),
    (FILM, 98.15, 47.87, "crop=834:348:445:35", 0.87, ""),
    (DEPOT, 39.26, 50.58, "", 0.77, "eq=saturation=0.60:contrast=1.04:brightness=-0.027"),
    (FILM, 176.1, 54.92, "crop=750:312:0:52", 0.90, "eq=saturation=0.84"),
    (FILM, 365.07, 58.08, "crop=1024:428:150:25", 0.60, "eq=saturation=0.84,fade=t=out:st=2.72:d=0.44"),
    (None, 0, 58.42, "", 1, ""),
    (LIGHT, 3.78, 60.25, "", 1, ""),
    (MARK, 48.12, 66.0, "", 1, "tpad=stop_duration=5:stop_mode=clone"),
]

def run(args):
    subprocess.run([FFMPEG, "-nostdin", "-v", "error", "-y", *args], check=True)

def render_shot(index, shot, first, past, directory):
    source, source_in, _, crop, speed, grade = shot
    count = past - first
    if source is None:
        inputs = ["-f", "lavfi", "-i", "color=black:s=1280x534:r=24"]
    else:
        inputs = ["-threads", "2", "-ss", str(source_in), "-i", str(source)]
    filters = []
    if crop:
        filters.append(crop)
    if speed != 1:
        filters.append(f"setpts=(PTS-STARTPTS)/{speed}")
    filters += ["fps=24", "scale=1280:534:force_original_aspect_ratio=increase:in_range=auto:out_range=tv:flags=lanczos", "crop=1280:534", "setsar=1"]
    if grade:
        filters.append(grade)
    filters += ["format=yuv420p", "pad=1280:720:0:92:color=black"]
    if index == len(shots) - 1:
        font = "fontfile='C\\:/Windows/Fonts/arial.ttf'"
        for line, y in [
            ("Adapted footage from Tears of Steel  |  (CC) Blender Foundation  |  mango.blender.org  |  CC BY 3.0", 651),
            ("Railway footage by John Owens / VOA  |  Additional footage by RDNE Stock project and Coverr", 675)
        ]:
            filters.append(f"drawtext={font}:text='{line}':fontsize=16:fontcolor=0xB3AD9F:x=(w-tw)/2:y={y}:alpha='clip((t-1.5)/0.4,0,1)'")
    target = directory / f"shot-{index:02}.mp4"
    run([*inputs, "-map", "0:v:0", "-an", "-sn", "-vf", ",".join(filters),
         "-frames:v", str(count), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "17", "-threads", "2", "-filter_threads", "1", "-pix_fmt", "yuv420p",
         "-color_primaries", "bt709", "-colorspace", "bt709", "-color_trc", "bt709",
         "-video_track_timescale", "24000", str(target)])
    print(f"Shot {index + 1}/{len(shots)} encoded", flush=True)
    return target

def make_captions(directory):
    def stamp(time):
        ms = round(time * 1000)
        return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
    cues = json.loads((BASE / "audio-cues.json").read_text(encoding="utf-8-sig"))["dialogue"]
    content = [f"{i}\n{stamp(cue['start'])} --> {stamp(cue['end'])}\n{cue['text']}\n" for i, cue in enumerate(cues, 1)]
    path = directory / "dialogue.srt"
    path.write_text("\n".join(content), encoding="utf-8")
    return path

def main():
    if not all(p.is_file() for p in (FILM, DEPOT, TICKET, HAND, LIGHT, MARK, MIX)):
        raise FileNotFoundError("A listed source file or the Studio audio mix is missing")
    with tempfile.TemporaryDirectory(prefix="arda-last-hope-edit-") as work:
        directory = Path(work)
        jobs = []
        first = 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            for index, shot in enumerate(shots):
                past = round(shot[2] * FPS)
                jobs.append(pool.submit(render_shot, index, shot, first, past, directory))
                first = past
            files = [job.result() for job in jobs]
        concat = directory / "order.txt"
        concat.write_text("".join(f"file '{path.name}'\n" for path in files), encoding="ascii")
        captions = make_captions(directory)
        ready = directory / "review.mp4"
        run(["-f", "concat", "-safe", "1", "-i", str(concat), "-i", str(MIX), "-i", str(captions),
             "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0", "-c:v", "copy", "-c:a", "aac",
             "-b:a", "192k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-disposition:s:0", "0",
             "-metadata", "title=ARDA — Last Hope", "-metadata", "comment=Private founder review. Adapted footage from Tears of Steel (CC) Blender Foundation, mango.blender.org, CC BY 3.0. John Owens / VOA, RDNE Stock project, Coverr. ARDA Studio mix and synthetic performances.",
             "-movflags", "+faststart", str(ready)])
        if OUTPUT.exists():
            raise FileExistsError(f"Choose a new path to preserve the existing {OUTPUT.name}")
        shutil.copyfile(ready, OUTPUT)
        print(OUTPUT, OUTPUT.stat().st_size, hashlib.sha256(OUTPUT.read_bytes()).hexdigest(), flush=True)

if __name__ == "__main__":
    main()
