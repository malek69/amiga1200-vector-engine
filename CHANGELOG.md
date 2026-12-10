# Changelog — Amiga 1200 Vector Engine 3D

## — 2026-12-10
### Added
* Natywna obsługa trybu **640×480 Non-Interlaced AGA** (256 kolorów, `307 200 B` bufora Chunky + `614 400 B` 16-bitowego Z-Bufora).
* Zaktualizowany kontrakt binarny **`EngineIPCBlock v2.0`** (`64 B`, wyrównanie `CNOP 0,16` pod MC68040) ze współdzielonymi wskaźnikami buforów (`IPC_CHUNKY_PTR`, `IPC_BPL0_PTR`, `IPC_BPL1_PTR`) i flagą `IPC_F_EMBEDDED`.
* Pełna synchronizacja 7 modułów rdzenia z `aura3d-aga-engine` oraz `aether-falcon-vanguard` przez `python3 tools/vec_cli.py sync`.

### Fixed
* Wyeliminowano podwójne przypisywanie wektora przerwania VBL (`_LVOAddIntServer`) oraz wycieki pamięci przy przełączaniu `AllocScreenBuffer`.
* Naprawiono obsługę osi Y oświetlenia (`vec_light_y`) oraz kod powrotu z trybu CLI vs IPC.
* Odchudzono `c2p_chunky.i` (usunięto przestarzałe ścieżki `160×128` i `320×256`, pozostawiając superskalarny potok `c2p_640x480_to_aga`).
