"""Validate the generated overlay without requiring a Minecraft client."""
from pathlib import Path
import json
import struct
import zipfile
import zlib

root = Path(__file__).resolve().parent.parent
with zipfile.ZipFile(root / "sodacraft-winter-overlay-v3.zip") as archive:
    assert archive.testzip() is None
    names = set(archive.namelist())
    assert json.loads(archive.read("pack.mcmeta"))["pack"]["pack_format"] == 69
    for path in names:
        if path.endswith(".json"):
            model = json.loads(archive.read(path))
            for value in model.get("textures", {}).values():
                namespace, resource = value.split(":", 1)
                assert f"assets/{namespace}/textures/{resource}.png" in names, value
        if path.endswith(".png"):
            data = archive.read(path)
            assert data[:8] == b"\x89PNG\r\n\x1a\n"
            assert struct.unpack(">II", data[16:24]) == (16, 16)
            pos, compressed = 8, bytearray()
            while pos < len(data):
                length = struct.unpack(">I", data[pos:pos + 4])[0]
                kind = data[pos + 4:pos + 8]
                content = data[pos + 8:pos + 8 + length]
                crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
                assert crc == zlib.crc32(kind + content) & 0xffffffff
                if kind == b"IDAT":
                    compressed.extend(content)
                pos += length + 12
            assert len(zlib.decompress(compressed)) == 16 * (1 + 16 * 4)
    assert "assets/minecraft/models/block/grass_block.json" in names
    for name in ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove",
                 "cherry", "pale_oak", "azalea", "flowering_azalea"):
        assert f"assets/minecraft/models/block/{name}_leaves.json" in names
    assert not any("carved_pumpkin" in path for path in names)
print("Winter overlay validation passed")
