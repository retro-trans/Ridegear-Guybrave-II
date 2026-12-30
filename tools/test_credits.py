"""Diagnostic only. Map a sample of Disc 2 ending video to the opening player."""

from build import *

if __name__ == "__main__":
    root = src / "credit-test"
    root.mkdir(exist_ok=True)
    track1 = out / track(2).name
    h = json.loads(Path("docs/coverage.json").read_text())[1]["track_sha256"]
    assert hashlib.file_digest(track1.open("rb"), "sha256").hexdigest() == h
    for file in (track1, out / track(2, 2).name, next(out.glob("*Disc 2*.cue"))):
        shutil.copyfile(file, root / file.name)
    with (root / track1.name).open("r+b") as f:
        layout = {p: l for p, l, n in files(f)}
        op = layout["/GB2OP.STR"]
        end = layout["/GB2END.STR"] + 33928
        f.seek(end * 2352)
        data = f.read(4500 * 2352)
        base = u(data, 32)
        print(base)
        assert 3380 < base < 3475 and data[28:30] == bytes(2)
        for i in range(4500):
            s = data[i * 2352 : (i + 1) * 2352]
            pos = (op + i) * 2352
            f.seek(pos)
            old = f.read(2352)
            assert s[18] == old[18]
            if s[18] & 32:
                continue
            assert s[24:28] == old[24:28] == bytes.fromhex("60010180")
            b = bytearray(s[24:2072])
            struct.pack_into("<I", b, 8, u(b, 8) - base + 1)
            f.seek(pos)
            f.write(sector(old, b))

