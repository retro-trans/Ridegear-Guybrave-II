"""Sample local STR frames for visual subtitle triage."""

from pathlib import Path
import subprocess, json

for x in {
    x["name"]: x for x in json.loads(Path("docs/movies.json").read_text())
}.values():
    p = Path("work/source/movies") / x["name"][1:]
    if p.stem in ("GB2OP", "GB2END"):
        continue
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "fatal",
            "-y",
            "-f",
            "psxstr",
            "-i",
            str(p),
            "-an",
            "-vf",
            r"select=not(mod(n\,15)),scale=128:90,tile=5x5",
            "-frames:v",
            "1",
            str(p.with_suffix(".png")),
        ],
        check=True,
    )
