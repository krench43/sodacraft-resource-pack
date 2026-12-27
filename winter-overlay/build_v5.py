"""Use the supplied frosted foliage texture for every leaf block."""
from pathlib import Path
import json
import zipfile

root = Path(__file__).resolve().parent.parent
with zipfile.ZipFile(root / "sodacraft-winter-overlay-v4.zip") as base:
    files = {name: base.read(name) for name in base.namelist() if not name.endswith("/")}

leaves = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove",
          "cherry", "pale_oak", "azalea", "flowering_azalea")
model = {"parent": "minecraft:block/cube_all",
         "textures": {"all": "sodacraft_winter:block/source_spruce_leaves"}}
for leaf in leaves:
    files[f"assets/minecraft/models/block/{leaf}_leaves.json"] = (json.dumps(model, indent=2) + "\n").encode()
files["pack.mcmeta"] = (json.dumps({"pack": {
    "pack_format": 69, "min_format": [69, 0], "max_format": [69, 0],
    "description": "SODACRAFT Winter — frosted foliage all trees"
}}, indent=2) + "\n").encode()
output = root / "sodacraft-winter-overlay-v5.zip"
with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for name, data in sorted(files.items()):
        info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, data)
with zipfile.ZipFile(output) as archive:
    assert archive.testzip() is None
    for leaf in leaves:
        actual = json.loads(archive.read(f"assets/minecraft/models/block/{leaf}_leaves.json"))
        assert actual == model
    assert "assets/sodacraft_winter/textures/block/source_spruce_leaves.png" in archive.namelist()
print(output)
