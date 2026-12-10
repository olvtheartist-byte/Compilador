# GTA V Android 10 / microSD build pipeline

This repository contains the GitHub Actions build pipeline. It expects a decoded Apktool project with `AndroidManifest.xml` and Smali sources.

## Build
Run **Actions → Build GTA V Android APK → Run workflow**.

Provide a direct download URL for the source ZIP in the `source_url` input, or place the decoded project in `app-source/` (or its ZIP as `app-source.zip`) before running.

The workflow:
- patches the app-specific external-files directory selection to prefer a writable removable SD volume;
- generates standard `apktool.yml` metadata from the Apktool M `apktool.json` export when needed;
- rebuilds, aligns, signs with a temporary CI test key, and uploads the APK as a 7-day artifact.

## Important limitations
The SD change uses Android's app-specific external-files directory on the SD card when Android exposes it. It does not turn an arbitrary SAF-picked folder into a native filesystem path. The existing SAF folder-import flow remains in place.

A successful CI build only proves that Apktool assembled and signed an APK. It does not prove that the app launches or that GTA V runs on a physical Android 10 / Snapdragon 845 device. The CI key is temporary, so this APK will not update an installation signed with the original developer key.
