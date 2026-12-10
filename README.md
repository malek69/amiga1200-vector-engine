# Amiga 1200 / THE A1200 — Modular 3D Vector Engine (`v2.0.0`)

Ultraszybki, czysto asemblerowy (**MC68040 / AGA**) silnik wektorowy 3D stworzony dla **Commodore Amiga 1200 (z akceleratorem 040/060)** oraz **THE A1200** (premiera: 15 grudnia 2026).

## Kluczowe cechy architektury v2.0.0
* **Natywna rozdzielczość `640×480 Non-Interlaced` (256 kolorów AGA):** Brak migotania przeplotu, pełna zgodność z wyjściem HDMI w THE A1200 oraz monitorem DblPAL / Productivity.
* **Systemowy HAL bez blokowania AmigaDOS (`src/gfx_engine.i`):** Otwiera ekran przez `intuition.library` (`OpenScreenTagList`) i `AllocScreenBuffer`, zachowując wielozadaniowość i doczytywanie zasobów z dysku (`disk_loader.i`).
* **Cieniowanie Gourauda + Specular Phong + 16-bitowy Z-Buffer:** Interpolacja jasności na wierzchołkach, dynamiczne oświetlenie kierunkowe 3D, system 64 cząsteczek 3D oraz 16 wirujących wielościanów odłamków.
* **Zunifikowany kontrakt `EngineIPCBlock v2.0` (`src/engine_ipc.i`):** 64-bajtowa struktura ABI wyrównana do linii cache MC68040 (`CNOP 0,16`) umożliwiająca bezpośrednie osadzanie silnika (`IPC_F_EMBEDDED`) wewnątrz innych silników i gier (np. *Aether Falcon: Vanguard*).
* **Wbudowany odtwarzacz ProTracker `.MOD` (`src/pt_player.i`):** 4-kanałowe audio Paula odtwarzane w przerwaniu VBL 50 Hz.

## Budowanie i synchronizacja modułów
```bash
# Kompilacja binarki, paczki FS-UAE (.zip) oraz archiwum USB (.lha) dla THE A1200:
python3 tools/vec_cli.py build

# Synchronizacja 7 wspólnych modułów rdzenia z aura3d-aga-engine i aether-falcon-vanguard:
python3 tools/vec_cli.py sync
```
