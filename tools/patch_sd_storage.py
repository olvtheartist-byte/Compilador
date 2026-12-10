#!/usr/bin/env python3
"""Redirect Context.getExternalFilesDir calls to a removable-SD-aware helper."""
from pathlib import Path
import re
import sys

HELPER = r""".class public final Lcom/playgta5/launcher/storage/StorageHelper;
.super Ljava/lang/Object;
.source "StorageHelper.java"

.method public static getExternalFilesDir(Landroid/content/Context;Ljava/lang/String;)Ljava/io/File;
    .locals 5
    invoke-virtual {p0, p1}, Landroid/content/Context;->getExternalFilesDirs(Ljava/lang/String;)[Ljava/io/File;
    move-result-object v0
    if-eqz v0, :fallback_internal
    array-length v1, v0
    const/4 v2, 0x0
    :scan_removable
    if-ge v2, v1, :fallback_primary
    aget-object v3, v0, v2
    if-eqz v3, :next_volume
    invoke-virtual {v3}, Ljava/io/File;->mkdirs()Z
    invoke-static {v3}, Landroid/os/Environment;->isExternalStorageRemovable(Ljava/io/File;)Z
    move-result v4
    if-eqz v4, :next_volume
    invoke-virtual {v3}, Ljava/io/File;->canWrite()Z
    move-result v4
    if-eqz v4, :next_volume
    return-object v3
    :next_volume
    add-int/lit8 v2, v2, 0x1
    goto :scan_removable
    :fallback_primary
    if-eqz v0, :fallback_internal
    array-length v1, v0
    if-lez v1, :fallback_internal
    const/4 v2, 0x0
    aget-object v3, v0, v2
    if-eqz v3, :fallback_internal
    invoke-virtual {v3}, Ljava/io/File;->mkdirs()Z
    return-object v3
    :fallback_internal
    invoke-virtual {p0}, Landroid/content/Context;->getFilesDir()Ljava/io/File;
    move-result-object v3
    return-object v3
.end method
"""

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: patch_sd_storage.py <decoded-project>")
    root = Path(sys.argv[1])
    if not (root / "AndroidManifest.xml").is_file():
        raise SystemExit("Decoded project missing AndroidManifest.xml")
    pattern = re.compile(
        r"invoke-virtual (\\{[^\\n]+\\}), Landroid/content/Context;->getExternalFilesDir"
        r"(\\(Ljava/lang/String;\\)Ljava/io/File;)"
    )
    replacements = 0
    for path in root.rglob("*.smali"):
        original = path.read_text(encoding="utf-8")
        updated, count = pattern.subn(
            r"invoke-static \\1, Lcom/playgta5/launcher/storage/StorageHelper;->getExternalFilesDir\\2",
            original,
        )
        if count:
            path.write_text(updated, encoding="utf-8")
            replacements += count
    helper = root / "smali/com/playgta5/launcher/storage/StorageHelper.smali"
    helper.parent.mkdir(parents=True, exist_ok=True)
    helper.write_text(HELPER, encoding="utf-8")
    remaining = sum(
        p.read_text(encoding="utf-8").count(
            "Landroid/content/Context;->getExternalFilesDir(Ljava/lang/String;)Ljava/io/File;"
        )
        for p in root.rglob("*.smali")
    )
    refs = sum(
        p.read_text(encoding="utf-8").count(
            "Lcom/playgta5/launcher/storage/StorageHelper;->getExternalFilesDir"
        )
        for p in root.rglob("*.smali")
    )
    print(f"Redirected {replacements} calls; helper refs={refs}; original calls remaining={remaining}")
    if remaining or not refs:
        raise SystemExit("SD storage patch validation failed")

if __name__ == "__main__":
    main()
