from strip_jp import lines as read_en
import textwrap
from pathlib import Path


def items(en):
    a = read_en(en / "items-even.txt")
    assert len(a) == 130
    types = [
        (32, "Sword"),
        (36, "Axe"),
        (40, "Spear"),
        (46, "Knuckle"),
        (52, "Handgun"),
        (58, "Machine Gun"),
        (64, "Bazooka"),
        (70, "Beam"),
        (76, "Machine Gun"),
        (78, "Laser Gun"),
        (84, "Laser"),
        (94, "Homing Missile"),
        (100, "Bazooka"),
        (106, "Rocket"),
        (112, "Cannon"),
        (114, "Grenade"),
        (118, "Napalm"),
        (120, "Float Bomb"),
        (124, "Homing Laser"),
        (130, "Support"),
    ]
    out = []
    for i, s in enumerate(a):
        j = i * 2
        if j < 20:
            t = (
                "Effect/"
                + [
                    "Restore HP",
                    "Restore all HP",
                    "Restore EN",
                    "Restore all EN",
                    "Restore HP and EN",
                    "Restore all HP and EN",
                    "Fire a Bomber",
                    "Fire a powerful Bomber",
                    "Fire a powerful Bomber",
                    "Identify equipment",
                ][i]
            )
        elif j in (48, 132, 134, 136, 164, 166, 194, 196, 236, 238, 240, 242):
            t = "Effect/" + s
        elif j < 132:
            slot = "Battle" if j < 50 else "Sub" if j < 72 else "Main"
            t = slot + " Weapon/" + next(v for k, v in types if j <= k) + "/ATK: {D0}"
        elif j < 198:
            t = ("Power" if j < 168 else "Speed") + " Generator/Output: {D0}"
        elif j < 228:
            t = "Armor/DEF: {D0}"
        elif j < 236:
            t = "Upgrade Part/Effect: " + (
                "Power Title" if j < 232 else "General Title"
            )
        else:
            t = [
                "Item ??????????/Effect",
                "Main Weapon/Unknown/Attack: Unknown",
                "Sub Weapon/Unknown/Attack: Unknown",
                "Power Generator/Output: Unknown",
                "Armor/Defense: Unknown",
                "Upgrade Part",
                "Battle Weapon/Unknown/Attack: Unknown",
                "Speed Generator/Output: Unknown",
            ][(j - 244) // 2]
        lines = textwrap.wrap(s, 32, break_on_hyphens=False, break_long_words=False)
        assert len(lines) <= 3, (j, s)
        out.extend(["/".join(lines), t])
    return out + read_en(en / "items-end.txt")


def indexed(en, file, o, data):
    m = {
        int(i): s
        for i, s in (row.split(" ", 1) for row in read_en(en / (file + ".txt")))
    }
    if file == "titles":
        for a, b, kind, start in [
            (18, 25, "General", 19),
            (31, 36, "Power", 6),
            (41, 47, "Special", 5),
        ]:
            for i in range(a, b):
                m[i] = f"{kind} Title {start+i-a}"
        for i in range(26, 31):
            m[i] = f"Weapon power increased by {(i-25)*10}%."
    else:
        m[102] = "Fight with this lineup?/ /@4"
    out = []
    for i, p in enumerate(o):
        s = m[next(j for j, q in enumerate(o) if data[p] == data[q])]
        parts = textwrap.wrap(s, 32, break_on_hyphens=False)
        assert len(parts) <= 3, (i, s)
        out.append("/".join(parts) if "/" not in s else s)
    return out


def moves(en, o, data):
    desc = read_en(en / "moves.txt")
    lines = []
    for i, p in enumerate(o):
        if i % 2:
            parts = textwrap.wrap(desc[i // 2], 32, break_on_hyphens=False)
            assert len(parts) <= 3, (i, parts)
            lines.append("/".join(parts))
        else:
            kind = next(
                t
                for k, t in [
                    (24, "Sword"),
                    (48, "Knuckle"),
                    (54, "Spear"),
                    (60, "Axe"),
                    (78, "Throw"),
                ]
                if i < k
            )
            import re

            icons = ["{G%02X}" % v[0] for v in re.findall(b"G(.)", data[p], re.S)]
            if kind == "Throw":
                icons.insert(3, "(Grab)")
            lines.append(kind + " Attack/ /Input: " + "".join(icons))
    return lines
