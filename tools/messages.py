from disc import *
import re, collections

src = Path("work/source")


def table(b, a, z):
    n = u(b, a)
    if not 0 < n < 2000 or a + 8 + 6 * n > z:
        return
    ids = struct.unpack_from(f"<{n}H", b, a + 8)
    off = struct.unpack_from(f"<{n}I", b, a + 8 + 2 * n)
    if not any(off) or min(filter(bool, off)) < 8 + 6 * n or a + max(off) >= z:
        return
    stops = sorted(set(off) - {0}) + [z - a]
    data = {}
    for i, j in zip(stops, stops[1:]):
        raw = b[a + i : a + j]
        if not raw.endswith(b"e\n") and j == z - a:
            raw = raw.rstrip(b"\0")
        if not raw.endswith(b"\n") or (b"e" not in raw and not raw.startswith(b"C")):
            return
        data[i] = raw
    return ids, off, data


def groups(b):
    if len(b) < 8 or not 0 < u(b, 0) < 250 or u(b, 4) != 4 + 4 * u(b, 0):
        return
    starts = [*struct.unpack_from(f"<{u(b,0)}I", b, 4), len(b)]
    for k, (a, z) in enumerate(zip(starts, starts[1:])):
        if a + 8 <= z <= len(b):
            t = table(b, a, z)
            if t:
                yield k, a, z, t


def resources(d):
    for p in sorted((src / str(d)).rglob("*.DAT")):
        if p.stat().st_size > 3000000:
            continue
        b = p.read_bytes()
        if list(groups(b)):
            yield p.relative_to(src / str(d)).as_posix(), b


def records(d):
    for name, b in resources(d):
        for k, a, z, (ids, off, data) in groups(b):
            for i, (id, j) in enumerate(zip(ids, off)):
                if not j:
                    continue
                raw = data[j]
                yield dict(
                    key=f"{d}/{name}:{k}:{id}:{i}",
                    offset=a + j,
                    sha=hashlib.sha256(raw).hexdigest(),
                    jp=raw.decode("cp932", "surrogateescape"),
                    hex=raw.hex(),
                )


if __name__ == "__main__":
    for d in (1, 2):
        allrows = list(records(d))
        print(d, len(allrows), len(set(x["sha"] for x in allrows)), allrows[0]["key"])
        print(
            collections.Counter(
                (name.split("/")[0], tuple(i for i, *_ in groups(b)))
                for name, b in resources(d)
            )
        )
        if "--save" in sys.argv:
            (src / f"rows{d}.json").write_text(json.dumps(allrows))
