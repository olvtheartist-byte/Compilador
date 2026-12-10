#!/usr/bin/env python3
"""Convert Apktool M apktool.json metadata to a standard apktool.yml."""
from pathlib import Path
import json
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "app-source")
src = root / "apktool.json"
dst = root / "apktool.yml"
if dst.exists():
    print("apktool.yml already exists; leaving it unchanged")
    raise SystemExit(0)
if not src.exists():
    raise SystemExit("Neither apktool.yml nor apktool.json metadata was found")
data = json.loads(src.read_text(encoding="utf-8"))
out = {
    "version": "2.9.3",
    "apkFileName": data.get("apkFileName", "source.apk"),
    "isFrameworkApk": data.get("isFrameworkApk", False),
    "usesFramework": data.get("UsesFramework", {"ids": [1], "tag": None}),
    "sdkInfo": data.get("sdkInfo", {}),
    "packageInfo": data.get("PackageInfo", {}),
    "versionInfo": data.get("VersionInfo", {}),
    "unknownFiles": data.get("unknownFiles", {}),
    "doNotCompress": data.get("doNotCompress", []),
}
# JSON is a valid YAML 1.2 document and avoids a separate YAML dependency.
dst.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
print(f"Wrote {dst}")
