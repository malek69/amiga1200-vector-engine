[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v4.png)

# Amiga 1200 / THEA1200 Vector & 3D Cutscene Engine v1.3.0

**Bare-metalowy silnik wektorowy 2D/3D w czasie rzeczywistym dla Amigi 1200 (M68020+ / AGA) oraz THEA1200 (`50.00 FPS PAL`)** — *malek69 & Gemini AI, 2026*

---

## 1. Dema Scenowe — Podgląd i Pobieranie (`.LHA` / `.ZIP`)

Pełna galeria dem (Median A1200, Bad Apple!!, Intrinsic Gravity, Fluke Tribute oraz FLUKE II) z podziałem na profile sprzętowe `020`, `THEA1200` i `MC68060` dostępna jest w formacie archiwów WHDLoad `.lha` oraz FS-UAE/WinUAE `.zip`. Pełne zestawienie wizualne oraz odnośniki znajdują się bezpośrednio w repozytorium źródłowym.

---

## 2. Co nowego w `v1.3.0` — Silnik 3D w czasie rzeczywistym

* **Natywny potok 3D (`50.00 FPS PAL`):** macierze obrotu 3×3, obcinanie wielokątów *near-plane*, sortowanie głębi *Painter's Algorithm* oraz oświetlenie kierunkowe *dot-product*.
* **Bezmigotaniowy rasteryzer planarny (`Fast RAM → Chip RAM`):** wypełnianie wielokątów 32-bitowymi maskami oraz transfer blokowy `movem.l` na tle gwiazd 3D.
* **Taktyczny HUD, Copper i Paula SFX:** wielobarwny raster Coppera przy 0% obciążenia CPU, efekt dalekopisu `8×8` z impulsami Paula DMA oraz obsługa wyborów `[1]` / `[2]`.
* **Strumieniowy loader AmigaDOS & Blender `.obj` → `.vec`:** odczyt binarnych modeli z dysku oraz narzędzia eksportu z Blendera.

---

## 3. Profile Sprzętowe i Sterowanie

* **`standard` (`68020`):** `320×256` AGA + Blitter AA @ `50 FPS` (`8–16.5 kHz` PCM, do `550` wierzchołków).
* **`thea1200` (THEA1200 / Amiberry / FS-UAE):** `640×256` AGA Hi-Res @ `50 FPS` (`12.1–16.5 kHz` PCM, do `650` wierzchołków).
* **`060` (`MC68060` 50+ MHz):** `640×512` AGA Hi-Res Interlace (`1:1`) (`16.5 kHz` PCM, do `1200` wierzchołków).
* **Sterowanie:** `1` / `2` (wybór opcji misji), `LMB` / `Fire` / `ESC` (zatwierdzenie lub wyjście).

---

## 4. Architektura Silnika (`src/`) oraz Narzędzia (`tools/`)

Silnik opiera się na modułach asemblerowych (`main.s`, `math3d.i`, `gfx_engine.i`, `audio_player.i`, `engine_ipc.i`) oraz zestawie skryptów Pythona w katalogu `tools/` służących do konwersji modeli `.obj` z Blendera, generowania grafik 3D i tworzenia paczek dystrybucyjnych. Pełny opis modułów znajduje się w dokumentacji projektu.

---

## 5. Kompilacja i Uruchamianie

```bash
# Kompilacja silnika 3D w czasie rzeczywistym (v1.3.0)
vasmm68k_mot -Fhunkexe -m68020 -Isrc -o build_stage1/VectorStage1 src/main.s

# Konwersja modelu .obj z Blendera do pliku binarnego .vec na dysk Amigi
python3 tools/blender_obj2vec.py model.obj build_stage1/scene_mesh.vec --radius 105

# Uruchomienie w FS-UAE (profil THEA1200 / A1200 + Fast RAM)
./run_fsuae.sh
```
