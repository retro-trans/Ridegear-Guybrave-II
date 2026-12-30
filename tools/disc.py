from pathlib import Path
import sys, json, hashlib, struct


def u(b, i):
    return struct.unpack_from("<I", b, i)[0]


def track(d, t=1):
    return next(Path(".").glob(f"*Disc {d}) (Track {t}).bin"))


def read(f, l, n):
    f.seek(l * 2352)
    raw = f.read((n + 2047) // 2048 * 2352)
    return b"".join(raw[i + 24 : i + 2072] for i in range(0, len(raw), 2352))[:n]


def files(f):
    def walk(entry, path):
        l, n = u(entry, 2), u(entry, 10)
        if entry[25] & 2:
            b = read(f, l, n)
            i = 0
            while i < n:
                if not b[i]:
                    i += 2048 - i % 2048
                    continue
                e = b[i : i + b[i]]
                i += b[i]
                if e[33] > 1:
                    yield from walk(
                        e, path + "/" + e[33 : 33 + e[32]].decode().split(";")[0]
                    )
        else:
            yield path, l, n

    yield from walk(read(f, 16, 2048)[156:], "")


if __name__ == "__main__":
    lock = Path("docs/source.json")
    if "--save" in sys.argv and lock.exists():
        for name, h in json.loads(lock.read_text()).items():
            with Path(name).open("rb") as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == h, name
    for d in (1, 2):
        with track(d).open("rb") as f:
            rows = list(files(f))
            print(d, read(f, 16, 2048)[40:72], len(rows), rows[:12], rows[-6:])
            if "--save" in sys.argv:
                for path, l, n in rows:
                    if path == "/DUMMY.DA":
                        continue
                    out = Path(f"work/source/{d}" + path)
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(read(f, l, n))
                Path(f"docs/disc{d}.json").write_text(json.dumps(rows, indent=1))
    if "--save" in sys.argv and not lock.exists():
        Path("docs/source.json").write_text(
            json.dumps(
                {
                    p.name: hashlib.file_digest(p.open("rb"), "sha256").hexdigest()
                    for p in Path(".").glob("*.bin")
                },
                indent=2,
            )
        )
