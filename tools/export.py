from messages import *


def fields(raw):
    from timed import sections

    i = 0
    out = []
    while i < len(raw):
        c = raw[i]
        if c >= 128:
            j = i
            while i < len(raw) and raw[i] >= 128:
                i += 1 if 0xA1 <= raw[i] <= 0xDF else 2
            out.append(dict(text=raw[j:i].decode("cp932", "surrogateescape")))
        else:
            n = {84: 5, 71: 2, 68: 2}.get(c, 1)
            out.append(dict(control=raw[i : i + n].hex()))
            i += n
    return out


if __name__ == "__main__":
    for d in (1, 2):
        rows = list(records(d))
        for row in rows:
            row["tokens"] = fields(bytes.fromhex(row["hex"]))
            assert b"".join(
                (
                    bytes.fromhex(t["control"])
                    if "control" in t
                    else t["text"].encode("cp932", "surrogateescape")
                )
                for t in row["tokens"]
            ) == bytes.fromhex(row["hex"]), row["key"]
        print(rows[0]["key"], [t.get("control", "text") for t in rows[0]["tokens"]])
        if "--save" in sys.argv:
            (src / f"rows{d}.json").write_text(json.dumps(rows))
