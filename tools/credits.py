"""Localize the scrolling GB2END credit block without touching XA audio."""

from disc import *
from PIL import Image, ImageDraw
from vwf import fusion
import subprocess, io

folder = Path("work/source/movies")
source = folder / "GB2END.STR"
dest = folder / "GB2END.en.strdata"
start, end = 3475, 3743


def chunks(raw):
    frames = {}
    for i in range(0, len(raw), 2352):
        if raw[i + 24 : i + 28] != bytes.fromhex("60010180"):
            continue
        num = u(raw, i + 32) - 1
        if start <= num <= end:
            assert raw[i + 18] & 32 == 0
            group = frames.setdefault(num, [])
            assert len(group) == int.from_bytes(raw[i + 28 : i + 30], "little")
            group.append(i)
    assert list(frames) == list(range(start, end + 1))
    return frames


def create():
    raw = bytearray(source.read_bytes())
    frames = chunks(raw)
    font = fusion()
    labels = json.loads(Path("work/translation/en/credits.en.json").read_text())
    video = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "fatal",
            "-f",
            "psxstr",
            "-i",
            str(source),
            "-an",
            "-vf",
            f"select=between(n\\,{start}\\,{end})",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    assert len(video) == 320 * 224 * len(frames)
    stream = io.BytesIO()
    for j, (n, offsets) in enumerate(frames.items()):
        frame = Image.frombytes("L", (320, 224), video[j * 71680 : (j + 1) * 71680])
        draw = ImageDraw.Draw(frame)
        for block in labels:
            top = round(block["y3600"] - (n - 3600) * 1.602)
            draw.rectangle((0, top - 3, 319, top + 79), fill=0)
            for i, line in enumerate(block["lines"]):
                assert font.getlength(line) < 237
                draw.text((80, top + round(16.4 * i) - 2), line, fill=242, font=font)
        stream.write(struct.pack(">I", u(raw, offsets[0] + 36)))
        stream.write(frame.tobytes())
    jar = next(Path("work/emulator/jpsx").rglob("jpsxdec.jar"))
    data = io.BytesIO(
        subprocess.check_output(
            ["java", "-cp", str(jar), "tools/Credits.java"],
            input=stream.getvalue() + bytes(4),
        )
    )
    for n, offsets in frames.items():
        size = struct.unpack(">I", data.read(4))[0]
        bs = data.read(size)
        assert len(bs) == size and size % 4 == 0 and size <= 2016 * len(offsets)
        assert bs[2:4] == b"\0\x38" and bs[6:8] == b"\2\0"
        for j, a in enumerate(offsets):
            struct.pack_into("<I", raw, a + 36, size)
            raw[a + 44 : a + 52] = bs[:8]
            raw[a + 56 : a + 2072] = bs[j * 2016 : j * 2016 + 2016].ljust(2016, b"\0")
    assert not data.read()
    dest.write_bytes(raw)
    print(len(frames), sum(map(len, frames.values())))


if __name__ == "__main__":
    create()
