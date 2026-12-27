"""Build the original SODACRAFT winter overlay using only Python's standard library."""
from pathlib import Path
import json
import random
import struct
import zlib
import zipfile

ROOT = Path(__file__).resolve().parent
FILES = {}


def json_file(path, data):
    FILES[path] = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def png(pixels):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    raw = b"".join(b"\0" + bytes(c for pixel in row for c in pixel) for row in pixels)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def texture(name, pixels):
    FILES[f"assets/sodacraft_winter/textures/block/{name}.png"] = png(pixels)


def model(name, parent, textures):
    json_file(f"assets/minecraft/models/block/{name}.json", {"parent": parent, "textures": textures})


def shade(rgb, n):
    return tuple(max(0, min(255, v + n)) for v in rgb) + (255,)


rng = random.Random(19283)
snow_colors = [(226, 241, 240), (235, 246, 245), (242, 249, 248), (248, 252, 251)]
soil_colors = [(77, 54, 41), (92, 63, 45), (107, 75, 52), (122, 87, 62), (137, 102, 74)]
top = [[shade(rng.choices(snow_colors, [1, 3, 5, 2])[0], 0) for x in range(16)] for y in range(16)]
bottom = [[shade(rng.choice(soil_colors), 0) for x in range(16)] for y in range(16)]
edge = [rng.choice([3, 4, 4, 5]) for x in range(16)]
side = [[(top[y][x] if y < edge[x] else shade(rng.choice(soil_colors), 0))
         for x in range(16)] for y in range(16)]
# Fine frost and open gaps resemble snow-dusted needles at vanilla resolution.
leaf = []
for y in range(16):
    row = []
    for x in range(16):
        value = rng.random()
        if value < 0.23:
            row.append((0, 0, 0, 0))
        elif value < 0.34:
            row.append(shade((141, 160, 151), rng.choice([-9, 0, 9])))
        elif value < 0.53:
            row.append(shade((195, 207, 199), rng.choice([-8, 0, 8])))
        else:
            row.append(shade(rng.choice(snow_colors), rng.choice([-4, 0, 4])))
    leaf.append(row)

texture("snow_top", top)
texture("soil", bottom)
texture("snowy_soil_side", side)
texture("snow_leaves", leaf)
FILES["assets/minecraft/textures/block/snow.png"] = png(top)
model("grass_block", "minecraft:block/cube_bottom_top", {
    "top": "sodacraft_winter:block/snow_top", "bottom": "sodacraft_winter:block/soil",
    "side": "sodacraft_winter:block/snowy_soil_side"})
model("grass_block_snow", "minecraft:block/cube_bottom_top", {
    "top": "sodacraft_winter:block/snow_top", "bottom": "sodacraft_winter:block/soil",
    "side": "sodacraft_winter:block/snowy_soil_side"})

def face_set(texture_name, faces, uv):
    return {face: {"texture": texture_name, "uv": uv, "cullface": face} for face in faces}

horizontal = ("north", "south", "east", "west")
leaf_model = {
    "parent": "minecraft:block/block",
    "textures": {"leaf": "sodacraft_winter:block/snow_leaves",
                 "snow": "sodacraft_winter:block/snow_top",
                 "particle": "sodacraft_winter:block/snow_leaves"},
    "elements": [
        {"from": [0, 0, 0], "to": [16, 15, 16],
         "faces": {**face_set("#leaf", horizontal, [0, 1, 16, 16]),
                   **face_set("#leaf", ("down",), [0, 0, 16, 16]),
                   "up": {"texture": "#leaf", "uv": [0, 0, 16, 16]}}},
        {"from": [0, 15, 0], "to": [16, 16, 16],
         "faces": {**face_set("#snow", horizontal, [0, 0, 16, 1]),
                   **face_set("#snow", ("up",), [0, 0, 16, 16])}}
    ]
}
for name in ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove",
             "cherry", "pale_oak", "azalea", "flowering_azalea"):
    json_file(f"assets/minecraft/models/block/{name}_leaves.json", leaf_model)

def plant_canvas():
    return [[(0, 0, 0, 0) for _ in range(16)] for _ in range(16)]

def stroke(canvas, x0, y0, x1, y1, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x, y = round(x0 + (x1 - x0) * i / steps), round(y0 + (y1 - y0) * i / steps)
        if 0 <= x < 16 and 0 <= y < 16:
            canvas[y][x] = color

def frosted_grass(fern=False):
    canvas = plant_canvas()
    blades = [(3, 7), (5, 3), (7, 5), (9, 1), (11, 4), (13, 7)]
    for index, (tip_x, tip_y) in enumerate(blades):
        base_x = 5 + index
        stroke(canvas, base_x, 15, tip_x, tip_y, shade((73, 113, 89), 0))
        if fern:
            for y in range(tip_y + 2, 14, 3):
                x = round(tip_x + (base_x - tip_x) * (y - tip_y) / (15 - tip_y))
                stroke(canvas, x - 2, y - 1, x + 1, y, shade((134, 168, 143), 0))
        stroke(canvas, tip_x, tip_y, round((tip_x + base_x) / 2),
               round((tip_y + 15) / 2), shade((221, 236, 226), 0))
        stroke(canvas, tip_x, tip_y, min(15, tip_x + 1), tip_y + 1, shade((242, 249, 241), 0))
    return canvas

for name, fern in (("short_grass", False), ("fern", True)):
    texture("frost_" + name, frosted_grass(fern))
    model(name, "minecraft:block/cross", {"cross": "sodacraft_winter:block/frost_" + name})

for age in range(4):
    canvas = plant_canvas()
    branches = [(3, 9), (5, 5), (8, 3), (11, 5), (13, 9)][:2 + age]
    for x, y in branches:
        stroke(canvas, 8, 15, x, y, shade((67, 102, 72), 0))
        for dy in (1, 3):
            stroke(canvas, x - 2, y + dy, x + 2, y + dy - 1, shade((102, 143, 104), 0))
            stroke(canvas, x - 1, y + dy - 1, x + 1, y + dy - 2, shade((217, 234, 216), 0))
    if age >= 2:
        for x, y in [(4, 10), (7, 7), (10, 9), (12, 11), (8, 12), (11, 6)][:3 if age == 2 else 6]:
            stroke(canvas, x, y, x + 1, y + 1, shade((175, 39, 43), 0))
            canvas[y][x] = shade((229, 75, 65), 0)
    texture(f"frost_berry_{age}", canvas)
    model(f"sweet_berry_bush_stage{age}", "minecraft:block/cross",
          {"cross": f"sodacraft_winter:block/frost_berry_{age}"})

json_file("pack.mcmeta", {"pack": {"pack_format": 69, "min_format": [69, 0],
                                  "max_format": [69, 0], "description": "SODACRAFT Frosted Forest"}})
output = ROOT.parent / "sodacraft-winter-overlay-v3.zip"
with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for path, data in sorted(FILES.items()):
        info = zipfile.ZipInfo(path, (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, data)
print(output)
