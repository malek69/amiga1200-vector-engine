# Amiga 1200 / THEA1200 — Real-Time 3D Vector Cutscene & Briefing Engine

Ultraszybki silnik wektorowy 3D w czasie rzeczywistym napisany w czystym asemblerze **Motorola 68020+ (M68k)** dla **Amigi 1200 (AGA)** oraz **THEA1200**. Zaprojektowany zarówno jako samodzielne demo wektorowe **50.00 FPS PAL**, jak i moduł przerywników filmowych oraz odpraw taktycznych dla silników **Aura 3D** i **Aether Falcon Vanguard**.

## Główne cechy silnika
* **Natywny potok 3D w czasie rzeczywistym (50.00 FPS PAL):**
  * Pełne macierze obrotu 3×3 (Yaw / Pitch / Roll) w arytmetyce stałoprzecinkowej oraz szybka projekcja perspektywiczna (`src/math3d.i`).
  * Obcinanie wielokątów na bliskiej płaszczyźnie widzenia *near-plane* (`src/clipper3d.i`).
  * Sortowanie głębi *Painter's Algorithm* (`src/depth_sort.i`) oraz dynamiczne oświetlenie kierunkowe *dot-product* (`src/lighting3d.i`).
  * Ultraszybki rasteryzer planarny w **Fast RAM** (32-bitowe maski krawędzi + ostre kontury wektorowe) z transferem blokowym `movem.l` do **Chip RAM** (`src/fast_planar.i`) — zero migotania, zero narzutu C2P.
  * Planarne pole 64 gwiazd 3D z dwoma poziomami jasności (`src/planar_stars.i`).
* **Oprawa audiowizualna AGA & Paula:**
  * Wielobarwny raster **Coppera** (ramki paneli HUD oraz poświata horyzontu przy 0% obciążenia CPU, `src/gfx_engine.i`).
  * Czcionka taktyczna `8×8` z efektem dalekopisu (`src/hud_text.i`) oraz perkusyjnym impulsem telegrafu na układzie **Paula DMA** (`src/paula_sfx.i`).
* **Integracja z Aura 3D / Aether Falcon i narzędzia:**
  * **64-bajtowy protokół IPC `"VECT"` (ABI v1.2)** (`src/engine_ipc.i`) — obsługa `IPC_SCENE_PTR`, `IPC_TEXTS_PTR`, `IPC_F_KEEP_AUDIO` (brak przerywania muzyki `.MOD` z gry) oraz zwrot decyzji gracza (`[1]` / `[2]`) w `IPC_CHOICE_OUT`.
  * **Strumieniowy loader AmigaDOS** (`src/disk_loader.i`) — bezpieczny odczyt modeli `.vec` z dysku bez błędów doczytywania (`Permit` / `INTENA` / `Forbid`).
  * **Konwerter z Blendera** (`tools/blender_obj2vec.py`) — automatyczny eksport modeli `.obj` do tablic asemblerowych `.i` oraz plików binarnych `.vec` big-endian.

## Budowanie i uruchamianie
```bash
vasmm68k_mot -Fhunkexe -m68020 -Isrc -o build_stage1/VectorStage1 src/main.s
./run_fsuae.sh
```
