[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

# Amiga 1200 / THEA1200 Vector & 3D Cutscene Engine v1.3.0

**Bare-metalowy silnik wektorowy 2D/3D w czasie rzeczywistym dla Amigi 1200 (M68020+ / AGA) oraz THEA1200 (`50.00 FPS PAL`)** — *malek69 & Gemini AI, 2026*

---

## 1. Pobieranie i Podgląd Dem (`.LHA` / `.ZIP`)

Silnik obsługuje 5 głównych dem w wersjach `standard` (020), `thea1200` oraz `060`:
* **Median A1200 v1.1.1** — pobieranie pakietów `.LHA` oraz `.ZIP` dla standardu `020`, THEA1200 oraz turbo `060` [https://github.com]
* **Bad Apple!! A1200 v1.1.0** — wersje antywirusowo/wektorowe animacji w rozdzielczościach AA, Hi-Res i Interlace [https://github.com]
* **Intrinsic Gravity (Still) v1.1.2** — statyczne i dynamiczne sceny 3D [https://github.com]
* **Fluke Tribute v1.1.3** oraz **FLUKE II — The Sequel v1.1.3** — dwukanałowe dema stereo z obsługą AGA [https://github.com]

*Pełne tabele odnośników do plików .LHA oraz .ZIP dla każdej z platform znajdują się w oficjalnym repozytorium projektu.*

---

## 2. Co nowego w `v1.3.0` — Silnik 3D w czasie rzeczywistym

* **Natywny potok 3D (`50.00 FPS PAL`):** macierze obrotu 3×3 (`src/math3d.i`), obcinanie wielokątów *near-plane* (`src/clipper3d.i`), sortowanie głębi *Painter's Algorithm* (`src/depth_sort.i`) oraz dynamiczne oświetlenie kierunkowe *dot-product* (`src/lighting3d.i`).
* **Bezmigotaniowy rasteryzer planarny (`Fast RAM → Chip RAM`):** wypełnianie wielokątów 32-bitowymi maskami oraz transfer blokowy `movem.l` (`src/fast_planar.i`) na tle 64 gwiazd 3D (`src/planar_stars.i`).
* **Taktyczny HUD, Copper i Paula SFX:** raster Coppera (`src/gfx_engine.i`), efekt dalekopisu `8×8` (`src/hud_text.i`) z impulsami Paula DMA (`src/paula_sfx.i`) oraz obsługa wyboru opcji `IPC_CHOICE_OUT`.
* **Strumieniowy loader AmigaDOS & Blender `.obj` → `.vec`:** odczyt modeli binarnych z dysku (`src/disk_loader.i`) oraz eksport z Blendera (`tools/blender_obj2vec.py`).

---

## 3. Profile Sprzętowe i Sterowanie

| Profil (`--profile`) | Platforma docelowa | Rozdzielczość i potok | Audio i limity |
| :--- | :--- | :--- | :--- |
| **`standard`** | Bazowa **Amiga 1200 (`68020`)**, **RetroArch (Android)** | `320×256` AGA + **Blitter AA** @ `50 FPS` | `8–16.5 kHz` PCM, do `550` wierzchołków |
| **`thea1200`** | Konsola **THEA1200**, **Amiberry (PC)**, **FS-UAE** | **`640×256` AGA Hi-Res** + `movem.l` @ `50 FPS` | `12.1–16.5 kHz` PCM, do `650` wierzchołków |
| **`060`** | Karty turbo **`MC68060` (50+ MHz, Z3 Fast RAM)** | **`640×512` AGA Hi-Res Interlace** (`1:1`) | `16.5 kHz` PCM, do `1200` wierzchołków |

* **Wymagania:** Amiga 1200 (68EC020+, AGA, 2 MB Chip RAM + 8 MB Fast RAM), THEA1200, FS-UAE lub WinUAE (WHDLoad Slave v17).
* **Sterowanie w odprawie 3D:** `1` / `2` (wybór opcji misji `IPC_CHOICE_OUT`), `LMB` / `Fire` / `ESC` (zatwierdzenie lub pominięcie).

---

## 4. Architektura Silnika (`src/`)

* **Silnik 3D i przerywniki:** moduły `math3d.i`, `clipper3d.i`, `depth_sort.i`, `lighting3d.i`, `fast_planar.i`, `planar_stars.i`, `hud_text.i`, `paula_sfx.i` oraz `disk_loader.i`.
* **Silnik strumieniowy i audio (v1.0 – v1.2):** główna pętla `main.s` (50 Hz VBL), sprzęt AGA i Copper w `gfx_engine.i`, rasteryzator N-gon (`vec3d_engine.i`), odtwarzacz rotoskopowy (`eon_poly_player.i`), konwerter C2P (`c2p_chunky.i`), audio PCM (`audio_player.i`), odtwarzacz ProTracker `.MOD` (`pt_mod_sfx.i`), protokół IPC `"VECT"` (`engine_ipc.i`) oraz WHDLoad Slave v17 (`whdload_slave.s`).

---

## 5. Narzędzia Deweloperskie (`tools/`)

Zestaw skryptów i narzędzi wspomagających pipeline produkcyjny:
* `tools/blender_obj2vec.py` — konwerter modeli `.obj` z Blendera do formatu `.vec`.
* `tools/vector_studio.py` & `tools/build_eon_demo.py` — webowe studio podglądu (`http://127.0.0.1:8765`) i kompilator dem.
* `tools/proc_3d_gen.py` — generator proceduralnych obiektów 3D.
* `tools/audio_conv.py` & `tools/mod_synth.py` — konwertery i syntezatory dźwięku.
* Skrypty budowania wydań (`build_demo.py`, `build_median.py`, `build_fluke_demo.py`, `build_fluke2_demo.py`).

---

## 6. Kompilacja i Uruchamianie

```bash
# Kompilacja silnika 3D w czasie rzeczywistym (v1.3.0)
vasmm68k_mot -Fhunkexe -m68020 -Isrc -o build_stage1/VectorStage1 src/main.s

# Konwersja modelu .obj z Blendera do pliku binarnego .vec na dysk Amigi
python3 tools/blender_obj2vec.py model.obj build_stage1/scene_mesh.vec --radius 105

# Uruchomienie w FS-UAE (profil THEA1200 / A1200 + Fast RAM)
./run_fsuae.sh
```
