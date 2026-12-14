TriSlice Studio - XY only / Z detection patch
Extract the patch to a separate folder. Open CMD in that folder.
Run: python apply_patch.py "C:\path\to\TriSlice_Studio"
The script checks both engine files against the exact original v0.3.0 source before changing anything; it refuses if they differ. It preserves other YAML settings and creates a backup.
In config.yaml, gcode.z_mode: detect enables XY-only mode; fixed restores nominal XYZ export. gcode.z_detect_command must match the installed Klipper macro (default Z_DETECT). Disable wire_feed.enabled, adaptive_control.enabled and continuous_spiral.enabled for detect mode.
Before starting, manually establish correct first-layer Z. Macro must stop on failed detection, maintain safe Z clearance, set next-layer working height and return in a safe position. No automatic Z hop is emitted for XY travel between contours. Verify clearance, machine limits and macro behavior on hardware with arc and wire disabled. No hardware test has been performed.
