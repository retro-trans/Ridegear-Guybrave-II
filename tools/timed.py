from strip_jp import lines as read_en
from messages import *

# Greedy Shift-JIS runs with internal line breaks. Read T operands atomically.
pair = rb"[\x81-\x9f\xe0-\xef][\x40-\xfc]"
token = re.compile(rb"T....|" + pair + rb"(?:\n?" + pair + rb")*|.", re.S)


def sections(raw):
    for m in token.finditer(raw):
        b = m[0]
        yield b, b[0] >= 128 and len(b) > 1


def missions(d, en, linebytes, dialogue):
    for num in ("01", "02"):
        b = (src / f"1/MSG/M01/M{num}.DAT").read_bytes()
        ids, o, data = next(groups(b))[3]
        lines = read_en(en / f"mission{num}.txt")
        for i, p in enumerate(o):
            if i >= len(lines):
                break
            s = lines[i]
            parts = iter(s.split("|"))
            raw = data[p]
            body, tail = raw.split(b"e\n", 1)
            new = bytearray()
            for chunk, text in sections(body):
                if not text:
                    new += chunk
                    continue
                sub = next(parts).split("/")
                assert len(sub) <= 3 and max(map(len, sub)) <= 32, (num, i, sub)
                new += b"\n".join(map(linebytes, sub))
            assert next(parts, None) is None
            dialogue.add(raw)
            d[raw] = (bytes(new) + b"e\n" + tail, s)


def scenes(d, en, linebytes, dialogue):
    import textwrap

    for file in sorted(
        set(en.glob("s[0-9AFB][0-9F].txt"))
        | {
            p.with_suffix("").with_suffix(".txt")
            for p in en.glob("s[0-9AFB][0-9F].en.json")
        }
    ):
        n = file.stem[1:]
        name = {
            "A5": "SELECT/MSG/M0/INTMSG45.DAT",
            "B0": "SELECT/MSG/INTMSG00.DAT",
        }.get(n, f"SELECT/MSG/M{int(n>'20')}/INTMSG{n}.DAT")
        ids, o, data = next(groups((src / "1" / name).read_bytes()))[3]
        for row in read_en(file):
            index, s = row.split(" ", 1)
            raw = data[o[int(index)]]
            assert raw.startswith(b"C") and b"e\n" in raw, (file, index)
            body, tail = raw.split(b"e\n", 1)
            assert all(
                c >= 128 or c == 10
                for c in map(
                    ord, re.sub(rb"G[\x04\x07]", b"", body[1:]).decode("cp932")
                )
            ), (file, index)
            parts = (
                s.split("|")
                if "|" in s
                else textwrap.wrap(
                    s, 32, break_on_hyphens=False, break_long_words=False
                )
            )
            assert len(parts) <= 3 and max(map(len, parts)) <= 32, (file, index, parts)
            assert re.findall(r"G.", body.decode("cp932")) == re.findall(
                r"G.", linebytes(s).decode("latin1")
            )
            if tail.endswith(b"e\n") and len(tail) > 10:
                more = {
                    "20": "All is as it was again, I hope.",
                    "32": "They say its Vanishing Motor took it all the way to the heart of the galaxy.",
                }[n]
                extra = textwrap.wrap(more, 32)
                assert len(extra) <= 3
                tail = b"\n".join(map(linebytes, extra)) + b"e\n"
                parts_log = parts + ["<end>"] + extra
            else:
                parts_log = parts
            new = b"C" + b"\n".join(map(linebytes, parts)) + b"e\n" + tail
            assert raw not in d or d[raw][0] == new, (file, index, d.get(raw))
            dialogue.add(raw)
            d[raw] = (new, "/".join(parts_log))


def later(d, en, linebytes, dialogue):
    import textwrap

    for row in read_en(en / "timed.txt"):
        num, index, s = row.split(" ", 2)
        b = (src / f"1/MSG/M01/M{num}.DAT").read_bytes()
        ids, o, data = next(groups(b))[3]
        raw = data[o[int(index)]]
        parts = iter(s.split("|"))
        body, tail = raw.split(b"e\n", 1)
        new = bytearray()
        for chunk, text in sections(body):
            if not text:
                new += chunk
                continue
            sub = textwrap.wrap(next(parts), 32, break_on_hyphens=False)
            assert len(sub) <= 3 and max(map(len, sub)) <= 32, (num, index, sub)
            new += b"\n".join(map(linebytes, sub))
        assert next(parts, None) is None
        dialogue.add(raw)
        d[raw] = (bytes(new) + b"e\n" + tail, s)
