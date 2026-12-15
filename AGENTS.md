# Working on CHIMERA

Read README and VALIDATION before making claims about hardware readiness.
Keep documentation in Russian; code identifiers and serial commands in English.
ESP target is ESP32-C6, not C3/S3. GPIO assignments require the exact board schematic.
Do not silently enable I2S or assign pins in defaults. Do not equate GPIO levels
with the modular Audio/CV contract. Do not add fabricated schematics or measurements.

Checks: `python3 tools/check_repo.py`, `python3 tools/run_native.py --render`,
`python3 tools/test_audio.py`, `node --check demo/app.js`.
ESP-IDF firmware must also be built with 5.4.4 when that SDK is available.
Record limitations and validation in VALIDATION. Update related module briefs
when changing port names, signal ranges or mechanical interfaces.
