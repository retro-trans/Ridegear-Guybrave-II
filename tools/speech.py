from pathlib import Path
import json, subprocess
from faster_whisper import WhisperModel

model = WhisperModel(
    "small", device="cpu", compute_type="int8", cpu_threads=4, local_files_only=True
)
for p in sorted(
    Path("work/source/movies").glob("*.STR"), key=lambda x: x.stat().st_size
):
    wav = p.with_suffix(".wav")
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
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            str(wav),
        ],
        check=True,
    )
    segments, info = model.transcribe(
        str(wav), language="ja", vad_filter=True, condition_on_previous_text=False
    )
    cues = [
        dict(start=s.start, end=s.end, text=s.text, confidence=s.avg_logprob)
        for s in segments
    ]
    p.with_suffix(".json").write_text(json.dumps(cues))
    print(p.name, len(cues), flush=True)
