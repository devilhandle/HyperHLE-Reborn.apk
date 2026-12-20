#!/usr/bin/env python3
"""Apply Android window-level fullscreen settings to a decoded APK.

This removes system bars at the window/theme level. It deliberately does not
change the emulator's internal game viewport or stretch game frames.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1])
manifest = root / "AndroidManifest.xml"
if not manifest.exists():
    raise SystemExit("Decoded APK has no AndroidManifest.xml")

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
A = "{http://schemas.android.com/apk/res/android}"
tree = ET.parse(manifest)
m = tree.getroot()
app = m.find("application")
if app is None:
    raise SystemExit("Manifest has no application element")

# Request edge-to-edge compatibility and avoid forced compatibility letterboxing.
app.set(A + "resizeableActivity", "true")
app.set(A + "supportsRtl", app.get(A + "supportsRtl", "true"))

# Apply a fullscreen no-action-bar platform theme to the launcher activity.
# Preserve all existing app components and intent filters.
launchers = []
for activity_tag in ("activity", "activity-alias"):
    for activity in app.findall(activity_tag):
        for filt in activity.findall("intent-filter"):
            actions = {x.get(A + "name") for x in filt.findall("action")}
            cats = {x.get(A + "name") for x in filt.findall("category")}
            if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
                launchers.append(activity)

if not launchers:
    raise SystemExit("Could not identify launcher activity; refusing unsafe manifest edit")

for activity in launchers:
    activity.set(A + "theme", "@android:style/Theme.Material.Light.NoActionBar.Fullscreen")
    activity.set(A + "configChanges",
                 "orientation|screenSize|smallestScreenSize|keyboardHidden|uiMode")

tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Fullscreen launcher theme and resizable activity configured.")
