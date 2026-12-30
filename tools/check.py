from build import *
import csv


def check(d, save=False, query=None):
    tr = translations()
    counts = collections.Counter()
    distinct = collections.defaultdict(set)
    rows = []
    with (out / track(d).name).open("rb") as f:
        layout = {p[1:]: (l, n) for p, l, n in files(f)}
        if d == 2:
            import credits

            l, n = layout["GB2END.STR"]
            f.seek(l * 2352)
            raw = f.read((n + 2047) // 2048 * 2352)
            orig = credits.source.read_bytes()
            edited = credits.dest.read_bytes()
            changed = {i for chunk in credits.chunks(orig).values() for i in chunk}
            for i in range(0, len(orig), 2352):
                if i in changed:
                    assert raw[i : i + 2352] == sector(
                        orig[i : i + 2352], edited[i + 24 : i + 2072]
                    )
                else:
                    assert orig[i : i + 2352] == raw[i : i + 2352]
        for name, b in resources(d):
            new = read(f, *layout[name])
            log = {}
            expected = rebuild(name, b, tr, log)
            assert new == expected, name
            built = {k: (a, t) for k, a, z, t in groups(new)}
            for k, a, z, (ids, o, data) in groups(b):
                aa, (newids, oo, dd) = built[k]
                assert ids == newids
                for i, (id, p, q) in enumerate(zip(ids, o, oo)):
                    key = f"{name}:{k}:{id}:{i}"
                    if not p:
                        assert not q
                        continue
                    raw = data[p]
                    edited = key in log
                    assert dd[q] == (tr[raw][0] if edited else raw), key
                    kind = (
                        "inserted"
                        if edited
                        else (
                            "separator"
                            if raw == b"\x81Ee\n"
                            else (
                                "control"
                                if not any(t for _, t in timed.sections(raw))
                                else "pending"
                            )
                        )
                    )
                    counts[kind] += 1
                    distinct[kind].add(raw)
                    en = log[key][1] if edited else ""
                    if query and (query in key or query.lower() in en.lower()):
                        print(
                            key,
                            hex(a + p),
                            hex(aa + q),
                            repr(raw.decode("cp932", "replace")),
                            en,
                            dd[q].hex(),
                        )
                    rows.append(
                        (key, a + p, aa + q, hashlib.sha256(raw).hexdigest(), kind, en)
                    )
        for name, patched in tim.textures(d):
            assert read(f, *layout[name[1:]]) == patched
        from scrolls import scrolls

        for name, patched in scrolls(d):
            assert read(f, *layout[name[1:]]) == patched, name
        for name, patched in labels(d):
            assert read(f, *layout[name[1:]]) == patched, name
    print(
        d,
        counts,
        {k: len(v) for k, v in distinct.items()},
        len(set.union(*distinct.values())),
    )
    if save:
        with Path(f"docs/coverage{d}.csv").open(
            "w", newline="", encoding="utf8"
        ) as report:
            w = csv.writer(report)
            w.writerow(
                [
                    "id",
                    "original_offset",
                    "built_offset",
                    "source_sha256",
                    "state",
                    "english",
                ]
            )
            w.writerows(rows)
        return dict(
            disc=d,
            rows=len(rows),
            states=dict(counts),
            distinct={k: len(v) for k, v in distinct.items()},
            track_sha256=hashlib.file_digest(
                (out / track(d).name).open("rb"), "sha256"
            ).hexdigest(),
        )


if __name__ == "__main__":
    entries = [
        check(d, "--save" in sys.argv, sys.argv[2] if "--find" in sys.argv else None)
        for d in (1, 2)
    ]
    if "--save" in sys.argv:
        Path("docs/coverage.json").write_text(json.dumps(entries, indent=2))
