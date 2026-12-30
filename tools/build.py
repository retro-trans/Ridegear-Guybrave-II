from strip_jp import lines as read_en
from messages import *
import timed, items, tim, vwf, shutil, subprocess

out = Path("work/output")
en = Path("work/translation/en")


def parity():
    f = []
    g = [0] * 256
    ed = []
    for i in range(256):
        j = (i << 1) ^ (0x11D if i & 128 else 0)
        f.append(j)
        g[i ^ j] = i
        for _ in range(8):
            i = (i >> 1) ^ (0xD8018001 if i & 1 else 0)
        ed.append(i)
    return f, g, ed


F, G, E = parity()


def ecc(b, n, m, mul, inc):
    v = bytearray(n * 2)
    for i in range(n):
        j = (i >> 1) * mul + (i & 1)
        a = c = 0
        for _ in range(m):
            x = b[12 + j]
            j = (j + inc) % (n * m)
            a = F[a ^ x]
            c ^= x
        a = G[F[a] ^ c]
        v[i] = a
        v[i + n] = c ^ a
    return v


def sector(old, data):
    assert len(data) == 2048 and old[15] == 2 and not old[18] & 32
    b = bytearray(old)
    b[24:2072] = data
    ed = 0
    for x in b[16:2072]:
        ed = (ed >> 8) ^ E[(ed ^ x) & 255]
    struct.pack_into("<I", b, 2072, ed)
    b[12:16] = bytes(4)
    b[2076:2248] = ecc(b, 86, 24, 2, 86)
    b[2248:] = ecc(b, 52, 43, 86, 88)
    b[12:16] = old[12:16]
    return bytes(b)


def linebytes(line):
    if line in ("@3", "@4", "@retreat"):
        x, y, n = (
            ("Retreat", "Cancel", 3)
            if line == "@retreat"
            else ("Yes", "No", int(line[1]))
        )
        return b"\x81\x40" * n + vwf.encode(x) + b"\x81\x40" * 2 + vwf.encode(y)

    def token(s):
        if not s.startswith("{"):
            return vwf.encode(s)
        t = s[1:-1]
        return b"G" + bytes.fromhex(t[1:]) if t.startswith("G") else t.encode()

    return b"".join(map(token, re.split(r"(\{[^}]+\})", line)))


def script_tokens(raw, original):
    """Compare commands before the first terminator, ignoring wrapped line breaks."""

    if original:
        raw = b"".join(x for x, t in timed.sections(raw) if not t)
    else:
        raw = raw.replace(b"\x81\x40", b"")
    raw = raw.split(b"e\n", 1)[0]
    return [
        x for x in re.findall(rb"T....|G.|D.|.", raw, re.S) if x[0] < 128 and x != b"\n"
    ]


def translations():
    d = {}
    dialogue = set()
    for name, k, file in [
        ("SELECT/MSG/STA_MSG.DAT", 1, "moves"),
        ("MSG/M00/M00.DAT", 3, "arena"),
        ("SELECT/MSG/MINIGTXT.DAT", 0, "minigame"),
        ("SELECT/MSG/OMAKETXT.DAT", 0, "bonus"),
        ("SELECT/MSG/TOP_MSG.DAT", 4, "gears"),
        ("SELECT/MSG/INTMSG00.DAT", 5, "titles"),
        ("SELECT/MSG/M0/INTMSG01.DAT", 0, "scene01"),
        ("SELECT/MSG/TOP_MSG.DAT", 0, "items"),
        ("SELECT/MSG/MAP_MSG.DAT", 0, "map"),
        ("SELECT/MSG/TOP_MSG.DAT", 2, "card"),
        ("MSG/M00/DISK.DAT", 0, "disc"),
        ("SELECT/MSG/TOP_MSG.DAT", 1, "versus"),
        ("SELECT/MSG/TOP_MSG.DAT", 3, "options"),
        ("SELECT/MSG/INTMSG00.DAT", 4, "base"),
        ("SELECT/MSG/SHOP_MSG.DAT", 1, "shop"),
        ("MSG/M00/M00.DAT", 0, "opening"),
        ("MSG/M00/M00.DAT", 1, "battle"),
    ]:
        ids, off, data = dict(
            (i, t) for i, a, z, t in groups((src / "1" / name).read_bytes())
        )[k]
        lines = (
            items.moves(en, off, data)
            if file == "moves"
            else (
                items.indexed(en, file, off, data)
                if file in ("gears", "titles")
                else (
                    items.items(en)
                    if file == "items"
                    else read_en(en / (file + ".txt"))
                )
            )
        )
        for id, p, s in zip(ids, off, lines, strict=True):
            if s == "-":
                continue
            raw = data[p]
            assert raw.startswith(b"C") and raw.endswith(b"\n")
            parts = []
            for line in s.split("/"):
                b = linebytes(line)
                assert len(b) <= 32, (file, id, line, len(b))
                parts.append(b)
            new = b"C" + b"\n".join(parts) + (b"e\n" if raw.endswith(b"e\n") else b"\n")
            if raw.endswith(b"e\x81\x40\n"):
                new = new[:-1] + b"e\x81\x40\n"
            if raw.endswith(b"e\ne\n"):
                new += b"e\n"
            controls = lambda a: bytes(x for x in a if x < 128 and x != 10)
            old = bytes(ord(x) for x in raw.decode("cp932") if ord(x) < 128)
            assert controls(old) == controls(new.replace(bytes([129, 64]), bytes())), (
                file,
                id,
                old,
                new,
            )
            assert raw not in d or d[raw][0] == new
            d[raw] = (new, s)
            if file == "scene01":
                dialogue.add(raw)

    timed.missions(d, en, linebytes, dialogue)
    timed.scenes(d, en, linebytes, dialogue)
    timed.later(d, en, linebytes, dialogue)
    import legacy

    legacy.insert(d, en, linebytes)
    # Reflow only plain dialogue spans. Preserve controls, UI and timing.
    for raw in dialogue:
        v, s = d[raw]

        def reflow(match):
            chunk = match[0]
            if b"\n" not in chunk:
                return chunk
            plain = " ".join(
                bytes(c - 128 for c in part if c != 255).decode("ascii")
                for part in chunk.split(b"\n")
            )
            if len(plain) <= 32 or "  " in plain:
                return chunk
            lines, packed = vwf.dialogue(plain)
            return b"\n".join(packed)

        updated = re.sub(rb"[\xa0-\xff]+(?:\n[\xa0-\xff]+)+", reflow, v)
        if (
            updated != v
            and s.count("/")
            and "|" not in s
            and "{" not in s
            and "<end>" not in s
        ):
            s = "/".join(vwf.dialogue(s.replace("/", " "))[0])
        d[raw] = updated, s
    for x, (v, s) in d.items():
        assert script_tokens(x, True) == script_tokens(v, False), s
        assert b"".join(c for c, t in timed.sections(x) if not t).count(
            b"e\n"
        ) == v.replace(b"\x81\x40", b"").count(b"e\n"), s
    return d


def rebuild(name, b, d, log):
    out = bytearray(b)
    for k, a, z, (ids, off, data) in groups(b):
        if a == u(out, 4 + 4 * k) and not any(x in d for x in data.values()):
            continue
        buf = bytearray(b[a : a + min(data)])
        loc = {}
        for j, raw in data.items():
            loc[j] = len(buf)
            buf += d.get(raw, (raw,))[0]
        a = u(out, 4 + 4 * k)
        if a + len(buf) > z or (
            name
            in (
                "SELECT/MSG/M0/INTMSG45.DAT",
                "SELECT/STA_MSG.DAT",
                "SELECT/MSG/M0/INTMSG00.DAT",
            )
            and k + 1 < u(b, 0)
            and any(v[1] for v in d.values())
        ):
            assert k + 1 < u(b, 0) and table(
                b, z, u(b, 12 + 4 * k) if k + 2 < u(b, 0) else len(b)
            )
            z = (a + len(buf) + 3) & ~3
            struct.pack_into("<I", out, 8 + 4 * k, z)
        for i, (id, j) in enumerate(zip(ids, off)):
            if not j:
                continue
            struct.pack_into("<I", buf, 8 + 2 * len(ids) + 4 * i, loc[j])
            if data[j] in d:
                log[f"{name}:{k}:{id}:{i}"] = [
                    hashlib.sha256(data[j]).hexdigest(),
                    d[data[j]][1],
                ]
        out[a:z] = buf.ljust(z - a, b"\0")
        ids2, off2, data2 = table(out, a, z)
        assert ids == ids2 and all(
            data2[q] == d.get(data[p], (data[p],))[0] for p, q in zip(off, off2) if p
        )
    assert len(out) == len(b)
    assert [x[0] for x in groups(out)] == [x[0] for x in groups(b)], (
        name,
        [(x[0], x[1]) for x in groups(out)],
    )
    return bytes(out)


def labels(d):
    base = src / str(d)
    for name, rows in json.loads((en / "labels.en.json").read_text()).items():
        p = next(base.glob("SLPS*")) if name == "main" else base / name
        buf = bytearray(p.read_bytes())
        for a, n, h, t in rows:
            assert (
                hashlib.sha256(buf[a : a + n]).hexdigest() == h and buf[a + n] == 0
            ), (name, a)
            # The two fixed selection boxes are 72 pixels apart.
            if t == " Yes    No":
                space = b"\x81\x40"
                text = space + vwf.encode("Yes") + space * 4 + vwf.encode("No")
            else:
                text = vwf.encode(t)
            assert len(text) <= n
            buf[a : a + n] = text.ljust(n, b"\0")
        yield "/" + p.relative_to(base).as_posix(), (
            vwf.patch(bytes(buf)) if name == "main" else bytes(buf)
        )


def build(d, write):
    changes = dict(tim.textures(d))
    log = {}
    tr = translations()
    for name, b in resources(d):
        assert (
            rebuild(
                name,
                b,
                {x: (x, "") for _, a, z, t in groups(b) for x in t[2].values()},
                {},
            )
            == b
        ), name
        new = rebuild(name, b, tr, log)
        if new != b:
            changes["/" + name] = new
    changes.update(labels(d))
    from scrolls import scrolls

    changes.update(scrolls(d))
    print(d, len(changes), len(log), list(log.items())[:1])
    if not write:
        return
    base = track(d)
    target = out / base.name
    hashes = json.loads(Path("docs/source.json").read_text())
    assert (
        hashlib.file_digest(base.open("rb"), "sha256").hexdigest() == hashes[base.name]
    )
    assert base.resolve() != target.resolve()
    shutil.copyfile("tools/font/fusion12/OFL.txt", out / "OFL.txt")
    for size in (10, 12):
        shutil.copytree(
            f"tools/font/fusion{size}/LICENSES",
            out / f"LICENSES/fusion{size}",
            dirs_exist_ok=True,
        )
    shutil.copyfile(base, target)
    layout = {
        p: (l, n) for p, l, n in json.loads(Path(f"docs/disc{d}.json").read_text())
    }
    dirty = set()
    with target.open("r+b") as f:
        if d == 2:
            import credits

            l, n = layout["/GB2END.STR"]
            f.seek(l * 2352)
            original = f.read((n + 2047) // 2048 * 2352)
            assert original == credits.source.read_bytes()
            credits.create()
            localized = credits.dest.read_bytes()
            assert len(localized) == len(original)
            for offsets in credits.chunks(original).values():
                for off in offsets:
                    pos = l * 2352 + off
                    old = original[off : off + 2352]
                    assert sector(old, old[24:2072]) == old
                    f.seek(pos)
                    f.write(sector(old, localized[off + 24 : off + 2072]))
                    dirty.add(pos)
        for p, b in changes.items():
            l, n = layout[p]
            old = read(f, l, n)
            assert old == (src / str(d) / p[1:]).read_bytes() and len(b) == n
            for i in range(0, n, 2048):
                part = b[i : i + 2048]
                if part == old[i : i + 2048]:
                    continue
                pos = (l + i // 2048) * 2352
                f.seek(pos)
                s = f.read(2352)
                assert sector(s, s[24:2072]) == s
                f.seek(pos)
                f.write(sector(s, part + s[24 + len(part) : 2072]))
                dirty.add(pos)
            assert read(f, l, n) == b
    with base.open("rb") as f, target.open("rb") as g:
        for i in range(0, base.stat().st_size, 2352):
            x = f.read(2352)
            y = g.read(2352)
            assert x == y if i not in dirty else sector(x, y[24:2072]) == y
    print("verified sectors", len(dirty))
    cue = next(Path(".").glob(f"*Disc {d}*.cue"))
    shutil.copyfile(cue, out / cue.name)
    if not (out / track(d, 2).name).exists():
        shutil.copyfile(track(d, 2), out / track(d, 2).name)
    (src / f"inserted{d}.json").write_text(json.dumps(log, indent=1))
    assert (
        hashlib.file_digest((out / track(d, 2).name).open("rb"), "sha256").hexdigest()
        == hashes[track(d, 2).name]
    )
    if "--delta" in sys.argv:
        patch = out / f"Guybrave-II-0.1.6-D{d}.xdelta"
        tmp = src / f"check{d}.bin"
        for args in [("-e", base, target, patch), ("-d", base, patch, tmp)]:
            subprocess.run(
                ["work/emulator/xdelta3.exe", "-f", args[0], "-s", *args[1:]],
                check=True,
            )
        assert (
            hashlib.file_digest(tmp.open("rb"), "sha256").digest()
            == hashlib.file_digest(target.open("rb"), "sha256").digest()
        )
        tmp.unlink()


if __name__ == "__main__":
    for d in (1, 2):
        build(d, "--write" in sys.argv)
