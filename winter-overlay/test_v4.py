from pathlib import Path
import json
import sys
import zipfile

root = Path(__file__).resolve().parent.parent
with zipfile.ZipFile(root / "sodacraft-winter-overlay-v4.zip") as pack, zipfile.ZipFile(sys.argv[1]) as source:
    assert pack.testzip() is None
    names = set(pack.namelist())
    assert json.loads(pack.read("pack.mcmeta"))["pack"]["pack_format"] == 69
    for path in names:
        if not path.endswith(".json"):
            continue
        data = json.loads(pack.read(path))
        for texture in data.get("textures", {}).values():
            if texture.startswith("sodacraft_winter:"):
                name = texture.split(":", 1)[1]
                assert f"assets/sodacraft_winter/textures/{name}.png" in names, texture
        for variant in data.get("variants", {}).values():
            for entry in variant if isinstance(variant, list) else [variant]:
                model = entry["model"]
                if model.startswith("sodacraft_winter:"):
                    name = model.split(":", 1)[1]
                    assert f"assets/sodacraft_winter/models/{name}.json" in names, model
    assert pack.read("assets/sodacraft_winter/textures/block/source_spruce_leaves.png") == source.read(
        "assets/minecraft/optifine/ctm/spruce_leaves/white3.png")
    assert pack.read("assets/sodacraft_winter/textures/block/source_grass_top.png") == source.read(
        "assets/minecraft/optifine/ctm/grass_block/1.png")
print("V4 validation passed")
