from messages import *
from strip_jp import lines
import textwrap, unicodedata


def insert(d, en, encode):
    weapons = "Gear Knife|Battle Knife|Blade|Heavy Blade|Masamune Soul|Beam Blade|Plasma Blade|Burn Tomahawk|Damascus Axe|Partisan|Damascus Lance|Plasma Claw|Spike Knuckle|Drill Ram|Drill Ram|Radi Revolver|Royce Auto P13|Rish Model F|Orion Assault|Riza Mini|Centipede|Scorpion|Tarantula|Pegasus Rifle|Ray Hand Cannon|Mach Collider|Royce|Rish|Riza|Orion|Pegasus|Sirius|Ray Cannon|Search Fly|Search Bee|Search Wasp|Triton|Poseidon|Cobra|Python|Anaconda|Dragon|Wyvern|Salamander|Mons Meg|Killmany|S Cannon|Grenade|Napalm|Wall|Float Bomb|Cepheus|Procyon|HP Reserve|EN Shield|Auto Repair".split(
        "|"
    )
    moves = lines(en / "moves.txt")
    desc = lines(en / "items-even.txt")

    def item(i):
        if i < 20:
            return "Heal HP|Full HP|Heal EN|Full EN|Heal HP and EN|Full HP and EN|Fire Bomber|Heavy Bomber|Identify Gear|Heavy Bomber".split(
                "|"
            )[
                i // 2
            ]
        if i < 132:
            return weapons[(i - 20) // 2]
        for a, t in [(228, "Part"), (198, "Armor"), (168, "SPD Gen"), (138, "ATK Gen")]:
            if i >= a:
                return t + " " + str((i - a) // 2 + 1)
        raise ValueError(i)

    def put(x, s):
        if "|" not in s:
            s = "|".join(textwrap.wrap(s, 32, break_on_hyphens=False))
        body = b"\n".join(map(encode, s.split("|")))
        assert len(s.split("|")) <= 3 and max(map(len, body.split(b"\n"))) <= 32, (i, s)
        tail = (
            b"e\n"
            if x.endswith(b"e\n")
            else b"e\x81\x40\n" if x.endswith(b"e\x81\x40\n") else b"\n"
        )
        if x.endswith(b"\ne\n"):
            body += b"\n"
        d[x] = (b"C" + body + tail, s)

    for name in ["MSG/M0/INTMSG45", "MSG/M0/INTMSG00", "STA_MSG"]:
        for k, a, z, (_, o, data) in groups(
            (src / f"1/SELECT/{name}.DAT").read_bytes()
        ):
            for i, p in enumerate(o):
                x = data[p]
                if x in d or not x.startswith(b"C") or x == b"Ce\n":
                    continue
                jp = unicodedata.normalize("NFKC", x.decode("cp932")[1:]).split("e")[0]
                if name == "STA_MSG":
                    if k == 0:
                        s = {
                            10: "Item 9",
                            13: "Normal Blade",
                            19: "Beam Claw",
                            20: "Gear Knuckle",
                            26: "Royce Auto P9",
                            27: "Rish Model B",
                            30: "Riot Gun",
                            41: "Ray Cannon",
                            47: "Bazooka",
                            48: "Shotgun",
                            52: "Cannon",
                            56: "F Wall",
                            57: "F Mine",
                            115: "??????????",
                            120: "Upgrade which weapon?",
                        }[i]
                    elif jp.startswith("\u7a2e"):
                        kind = next(
                            v
                            for j, v in [
                                (23, "Sword"),
                                (47, "Knuckle"),
                                (53, "Spear"),
                                (59, "Axe"),
                                (77, "Throw"),
                            ]
                            if i < j
                        )
                        rank = re.search(r"[ABC+S]+", jp)[0]
                        icons = ["{G%02X}" % ord(v) for v in re.findall("G(.)", jp)]
                        if kind == "Throw":
                            icons.insert(3, "(Grab)")
                        s = kind + " " + rank + "|Input: " + "".join(icons)
                    else:
                        s = {
                            12: "Flip forward and slash in midair.",
                            20: "Spin around and unleash a flurry of lightning thrusts.",
                            22: "Spin like a tornado and slash away. A rare, silly but powerful move.",
                            74: "Leap and drop your foe onto your back to wreck armor and joints.",
                        }.get(i, moves[i // 2])
                    put(x, s)
                    if k == 1 and i == 7:
                        v, t = d[x]
                        d[x] = (
                            v
                            + b"108\x81\x40\n"
                            + encode("Sword S")
                            + b"\n"
                            + encode("Input: ")
                            + b"G\0"
                            + b"G\7" * 4
                            + b"e\n",
                            t + "|Sword S",
                        )
                    continue
                if k == 1:
                    if i < 246:
                        if i % 2:
                            s = "Stats|" + item(i)
                        elif len(x) > 50:
                            s = desc[i // 2]
                        else:
                            s = item(i)
                    elif i < 256:
                        s = (
                            ["Main", "Sub", "Generator", "Armor", "Upgrade"][
                                (i - 246) // 2
                            ]
                            + "|??????????"
                            + ("|Stats" if i % 2 else "")
                        )
                    else:
                        s = "Retreat|Stereo|Option 2|At max level.|Upgrade which weapon?|Upgraded.|Equip where?|Change gear.|Gear changed.|Appraise item.|Storage full.|New item recovered. Select Items at the lab to use it.|Store all loot.|Choose loot to store.|Finish and discard all remaining loot.|||Stored.|Store which item?|Store where?".split(
                            "|"
                        )[
                            i - 256
                        ]
                elif k == 2:
                    s = jp.replace("MISSON", "Mission").title()
                elif k in (3, 4):
                    s = ["Card message", "Select message"][k - 3]
                elif k == 5:
                    if name.endswith("45"):
                        s = (
                            ("Title" if i < 27 else "Power" if i < 38 else "Special")
                            + " "
                            + re.search(r"\d+", jp)[0]
                        )
                    else:
                        s = {
                            2: "Cursed! Each shot costs HP. Get rid of it soon.",
                            6: "Drains HP from your target and restores your HP.",
                            7: "Drains EN from your target and restores your EN.",
                            13: "Fine-tuned sights extend lock-on range.",
                            17: "Tuned for wider area damage.",
                        }[i]
                else:
                    raise ValueError(name, k, i)
                put(x, s)
