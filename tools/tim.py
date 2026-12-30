from messages import *
from PIL import Image, ImageDraw


def tims(b):
    for i in range(u(b, 0)):
        a = u(b, 4 + 4 * i)
        if u(b, a) != 16 or u(b, a + 4) != 8:
            continue
        p = a + 8 + u(b, a + 8)
        x, y, w, h = struct.unpack_from("<4H", b, p + 4)
        yield i, a, p + 12, w * 4, h


def show(name):
    b = (src / "1/SELECT" / name).read_bytes()
    sheet = Image.new("RGB", (720, 1800))
    draw = ImageDraw.Draw(sheet)
    x = y = h0 = 0
    for i, a, p, w, h in tims(b):
        if h > 64:
            continue
        if x + w + 28 > 720:
            x = 0
            y += h0 + 2
            h0 = 0
        pal = struct.unpack_from("<16H", b, a + 20)
        rgb = [tuple(((c >> s) & 31) * 8 for s in (0, 5, 10)) for c in pal]
        im = Image.new("RGB", (w, h))
        im.putdata([rgb[j] for c in b[p : p + w * h // 2] for j in (c % 16, c >> 4)])
        draw.text((x, y), str(i))
        sheet.paste(im, (x + 26, y))
        x += w + 28
        h0 = max(h0, h, 12)
    sheet.crop((0, 0, 720, y + h0)).save("work/ui/" + name + ".png")


if __name__ == "__main__" and sys.argv[1] != "--preview":
    show(sys.argv[1])
slots = ["Card Slot 1", "Card Slot 2"]
rooms = [
    "Bridge",
    "Computer",
    "Gear Bay",
    "Lab",
    "Room",
    "Ken",
    "Sculy",
    "Raiden",
    "Jonny",
    "Momolita",
    "Start Mission",
    "Mission Map",
    "Equip",
    "Items",
    "Save",
    "Simulator",
    "Options",
    "Leave Room",
    "Upgrade",
    "Simulator",
    "View Titles",
    "Storage",
]
labels = {
    "TOPMODE": {40: slots},
    "TOP_DEMO": {40: slots},
    "ENDSAVE": {2: slots},
    "SHOP": {5: ["Leave", "Buy", "Sell"]},
    "STATUS": {6: ["Use", "Equip", "Discard", "Back"]},
}
for n in ("SHIP00", "SHIP01"):
    labels[n] = {
        0: rooms if n == "SHIP00" else ["Command", *rooms[1:4], "Hall", *rooms[5:]],
        43: ["Store All", "Select", "Done"],
        47: ["Ken", "Sculy", "Raiden", "Jonny", "Momolita", "Nayulita", "Dr. Kemoo"],
        70: slots,
    }


def textures(d, save=False):
    import vwf

    preview = Image.new("RGB", (640, 600), (28, 31, 46))
    pos = 0
    for name, blocks in labels.items():
        path = "SELECT/" + name + ".DAT"
        b = bytearray((src / str(d) / path).read_bytes())
        todo = {i + j: s for i, block in blocks.items() for j, s in enumerate(block)}
        for i, a, p, w, h in tims(b):
            if i not in todo:
                continue
            label = todo.pop(i)
            # Use only the bright face and shadow indices. Keep panel shading.
            struct.pack_into(
                "<H",
                b,
                a + 20,
                0x7FFF | (struct.unpack_from("<H", b, a + 20)[0] & 0x8000),
            )
            s = vwf.encode(label)
            length = vwf.width(s)
            assert length <= w, (name, i, label, length, w)
            pix = [15] * (w * h)
            if h == 24:
                for y in range(2, 23):
                    for x in range(w):
                        pix[y * w + x] = 5 + abs(y - 11) // 2
            x = (w - length) // 2 if i not in range(47, 54) else w - length - 8
            if name in ("SHIP00", "SHIP01") and i < len(rooms):
                x = 4
            for c in s:
                off = (c - 160) * 16
                for y, row in enumerate(vwf.F[off + 1 : off + 16]):
                    for j in range(7):
                        if row >> j & 1:
                            z = (y + (h - 16) // 2) * w + x + j
                            assert 0 <= x + j < w - 1 and z + w + 1 < len(pix)
                            pix[z] = 0
                            pix[z + w + 1] = 14
                x += vwf.F[off]
            b[p : p + len(pix) // 2] = bytes(
                l + 16 * r for l, r in zip(pix[::2], pix[1::2])
            )
            pal = struct.unpack_from("<16H", b, a + 20)
            im = Image.new("RGB", (w, h))
            im.putdata(
                [tuple(((pal[j] >> s) & 31) * 8 for s in (0, 5, 10)) for j in pix]
            )
            preview.paste(im, (pos % 4 * 160, pos // 4 * 28))
            pos += 1
        assert not todo
        yield "/" + path, bytes(b)
    if save:
        preview.save("work/ui/tiles.png")


if __name__ == "__main__" and sys.argv[1] == "--preview":
    list(textures(1, True))
