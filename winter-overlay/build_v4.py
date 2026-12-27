"""Adapt textures from a user-supplied OptiFine pack to the SODACRAFT winter overlay.

Usage: python build_v4.py path/to/White-Leaves-Grass-Snow-Biomes-v1.0.2.zip
The base overlay must be the adjacent sodacraft-winter-overlay-v3.zip.
"""
from pathlib import Path
import json
import sys
import zipfile

root = Path(__file__).resolve().parent.parent
with zipfile.ZipFile(root / "sodacraft-winter-overlay-v3.zip") as base:
    files = {name: base.read(name) for name in base.namelist() if not name.endswith("/")}

prefix = "assets/minecraft/optifine/ctm/"
with zipfile.ZipFile(sys.argv[1]) as source:
    def copy_texture(source_name, target_name):
        data = source.read(prefix + source_name + ".png")
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Invalid PNG: {source_name}")
        files[f"assets/sodacraft_winter/textures/block/{target_name}.png"] = data

    def write_json(path, value):
        files[path] = (json.dumps(value, indent=2) + "\n").encode()

    def cross_model(name, texture):
        write_json(f"assets/sodacraft_winter/models/block/{name}.json",
                   {"parent": "minecraft:block/cross",
                    "textures": {"cross": f"sodacraft_winter:block/{texture}"}})

    def plant_variants(block, sources):
        models = []
        for index, source_name in enumerate(sources):
            name = f"source_{block}_{index}"
            copy_texture(source_name, name)
            cross_model(name, name)
            models.append({"model": f"sodacraft_winter:block/{name}"})
        write_json(f"assets/minecraft/blockstates/{block}.json",
                   {"variants": {"": models if len(models) > 1 else models[0]}})

    copy_texture("spruce_leaves/white3", "source_spruce_leaves")
    write_json("assets/minecraft/models/block/spruce_leaves.json",
               {"parent": "minecraft:block/cube_all",
                "textures": {"all": "sodacraft_winter:block/source_spruce_leaves"}})

    copy_texture("grass_block/1", "source_grass_top")
    for model in ("grass_block", "grass_block_snow"):
        write_json(f"assets/minecraft/models/block/{model}.json",
                   {"parent": "minecraft:block/cube_bottom_top",
                    "textures": {"top": "sodacraft_winter:block/source_grass_top",
                                 "bottom": "sodacraft_winter:block/soil",
                                 "side": "sodacraft_winter:block/snowy_soil_side"}})

    plant_variants("short_grass", ["grass/1", "grass/2"])
    plant_variants("fern", ["fern/1", "fern/2", "fern/3"])
    plant_variants("poppy", ["flowers/poppy/1"])
    plant_variants("dandelion", ["flowers/dandelion/1"])
    for block, texture in (("large_fern_bottom", "large_fern_bottom/lfb"),
                           ("large_fern_top", "large_fern_top/1")):
        copy_texture(texture, "source_" + block)
        write_json(f"assets/minecraft/models/block/{block}.json",
                   {"parent": "minecraft:block/cross",
                    "textures": {"cross": f"sodacraft_winter:block/source_{block}"}})
    for age in range(4):
        copy_texture(f"sweet_berry/{age}", f"source_berry_{age}")
        write_json(f"assets/minecraft/models/block/sweet_berry_bush_stage{age}.json",
                   {"parent": "minecraft:block/cross",
                    "textures": {"cross": f"sodacraft_winter:block/source_berry_{age}"}})

write_json("pack.mcmeta", {"pack": {"pack_format": 69, "min_format": [69, 0],
                                   "max_format": [69, 0],
                                   "description": "SODACRAFT Winter — adapted snowy foliage"}})
output = root / "sodacraft-winter-overlay-v4.zip"
with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for name, data in sorted(files.items()):
        info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, data)
print(output)
