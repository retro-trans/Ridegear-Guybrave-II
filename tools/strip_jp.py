"""Export English-only build inputs and stable source hashes."""

from messages import *

en = Path("work/translation/en")


def lines(p):
    if p.exists():
        return p.read_text(encoding="utf8").splitlines()
    return json.loads(p.with_suffix(".en.json").read_text(encoding="utf8"))


if __name__ == "__main__":
    for path in sorted(en.glob("*.txt")):
        rows = lines(path)
        assert all(s.isascii() for s in rows), path
        print(path.stem, len(rows), rows[0][:40])
        if "--save" in sys.argv:
            path.with_suffix(".en.json").write_text(json.dumps(rows, indent=1))
