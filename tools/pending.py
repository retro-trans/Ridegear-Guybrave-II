from build import *


def pending(d):
    known = translations()
    manifest = {}
    for name, b in resources(d):
        logs = {}
        new = rebuild(name, b, known, logs)
        for k, a, z, (ids, off, data) in groups(b):
            for i, (id, p) in enumerate(zip(ids, off)):
                if not p:
                    continue
                key = f"{name}:{k}:{id}:{i}"
                raw = data[p]
                if key not in logs:
                    manifest.setdefault(raw, (name, k, i))
    return manifest


if __name__ == "__main__":
    c = collections.Counter()
    for raw, (name, k, i) in pending(1).items():
        c[name, k] += 1
        if any(name.endswith(x + ".DAT") for x in sys.argv[1:]) and k == 0:
            print(
                name.split("/")[-1][:-4],
                i,
                b"".join(
                    b"|" if t.startswith(b"T") else t for t, _ in timed.sections(raw)
                )
                .decode("cp932", "replace")
                .replace("\n", "")
                .strip("Ce"),
            )
    if len(sys.argv) == 1:
        print(
            sum(c.values()),
            [(x[0].split("/")[-1][:-4], y) for x, y in c.items() if x[1] == 0],
        )
