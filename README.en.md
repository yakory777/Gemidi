# CHIMERA educational modular synthesizer

**v0.2.0** · [B5 5 V breadboard circuits](hardware/bench5/README.md) include 16 editable KiCad projects with BOMs and wiring lists. No PCB or hardware validation. Do not mix the B5 bench series with the proposed bipolar system.

A Russian-first starter repository for a physically modular sound-physics and
electronics laboratory. Independent VCO, VCF, VCA, ADSR, LFO and utility cassettes;
ESP32-C6 is the planned platform for digital modules and control.

This is a design baseline with executable software, **not validated hardware**.
There are no production PCB files or approved board pin assignments.

- Start with `README.md`, `docs/01-architecture.md`, `docs/02-module-map.md`.
- Run `python3 tools/check_repo.py` and `python3 tools/run_native.py --render`.
- Open `demo/index.html` for a dependency-free Web Audio teaching model.
- ESP-IDF target: v5.4.4, esp32c6. Hardware I2S output is disabled by default.
- Read `VALIDATION.md` before using or describing prototype readiness.
- GitHub publishing instructions: `docs/12-github.md`.

MIT licensed. Concept: Andrey Sutyagin. Generated concept images are illustrative.
