from pathlib import Path
import json
import zipfile

root = Path(__file__).resolve().parent
manifest = json.loads((root / "plugin.json").read_text(encoding="utf8"))
version = json.loads((root / "package.json").read_text(encoding="utf8"))["version"]
out = root / "out" / f"KONKR.Back.Buttons-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w") as archive:
    for name in ("plugin.json", "package.json", "main.py", "dist/index.js", "dist/index.js.map"):
        entry = zipfile.ZipInfo(manifest["name"] + "/" + name)
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        archive.writestr(entry, (root / name).read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
print(out)
