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


rng = random.Random(8921)
snow = (222, 233, 241)
soil = (105, 76, 57)
top = [[shade(snow, rng.choice([-10, -5, 0, 0, 4, 8])) for x in range(16)] for y in range(16)]
bottom = [[shade(soil, rng.choice([-17, -8, 0, 5, 13])) for x in range(16)] for y in range(16)]
edge = [rng.choice([3, 3, 4, 4, 5]) for x in range(16)]
side = [[shade(snow if y < edge[x] else soil, rng.choice([-10, -4, 0, 5, 9]))
         for x in range(16)] for y in range(16)]
# Small gaps and clustered highlights keep foliage readable at normal Minecraft scale.
leaf = [[shade((204, 220, 230), rng.choice([-22, -12, 0, 10, 20]))
         for x in range(16)] for y in range(16)]
for _ in range(19):
    x, y = rng.randrange(16), rng.randrange(16)
    leaf[y][x] = (0, 0, 0, 0)
    if rng.random() < 0.4:
        leaf[y][(x + 1) % 16] = (0, 0, 0, 0)

texture("snow_top", top)
texture("soil", bottom)
texture("snowy_soil_side", side)
texture("snow_leaves", leaf)
model("grass_block", "minecraft:block/cube_bottom_top", {
    "top": "sodacraft_winter:block/snow_top", "bottom": "sodacraft_winter:block/soil",
    "side": "sodacraft_winter:block/snowy_soil_side"})
for name in ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove",
             "cherry", "pale_oak", "azalea", "flowering_azalea"):
    model(name + "_leaves", "minecraft:block/cube_all", {"all": "sodacraft_winter:block/snow_leaves"})

json_file("pack.mcmeta", {"pack": {"pack_format": 69, "min_format": [69, 0],
                                  "max_format": [69, 0], "description": "SODACRAFT Winter overlay"}})
output = ROOT.parent / "sodacraft-winter-overlay-v1.zip"
with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for path, data in sorted(FILES.items()):
        info = zipfile.ZipInfo(path, (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, data)
print(output)
