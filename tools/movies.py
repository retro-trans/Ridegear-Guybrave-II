from disc import *
import subprocess


def movies(save=False):
    index = []
    folder = Path("work/source/movies")
    for d in (1, 2):
        with track(d).open("rb") as f:
            for name, l, n in list(files(f)):
                if not name.endswith(".STR"):
                    continue
                f.seek(l * 2352)
                raw = f.read((n + 2047) // 2048 * 2352)
                fr = {
                    u(raw, i + 32)
                    for i in range(0, len(raw), 2352)
                    if raw[i + 24 : i + 28] == bytes.fromhex("60010180")
                }
                index.append(
                    dict(
                        disc=d,
                        name=name,
                        lba=l,
                        sectors=len(raw) // 2352,
                        frames=len(fr),
                        resolution=struct.unpack_from("<HH", raw, 40),
                        sha256=hashlib.sha256(raw).hexdigest(),
                        status=(
                            "English song credits inserted, diagnostic playback tested"
                            if name == "/GB2END.STR"
                            else "Frame samples and ASR reviewed, audio unconfirmed"
                        ),
                    )
                )
                if save:
                    folder.mkdir(exist_ok=True)
                    file = folder / name[1:]
                    if file.exists():
                        assert file.read_bytes() == raw
                    else:
                        file.write_bytes(raw)
    if save:
        Path("docs/movies.json").write_text(json.dumps(index, indent=1))
    print([(x["name"], x["frames"]) for x in index])


if __name__ == "__main__":
    movies("--save" in sys.argv)
