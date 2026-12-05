[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v4.png)

# Amiga 1200 / THEA1200 Vector Stream Demo Engine v1.3.0

**Bare-metalowy silnik wektorowy 2D/3D w czasie rzeczywistym dla M68020+ / AGA / THEA1200 (`320x256` / `640x256` / `640x512` @ `50.00 FPS PAL`)** (*malek69 & Gemini AI, 2026*)

## Nowości w v1.3.0 — Real-Time 3D Vector Cutscene & Briefing Engine (50.00 FPS PAL)
* **Natywny potok 3D w czasie rzeczywistym (50.00 FPS PAL):** macierze obrotu 3×3 (`src/math3d.i`), obcinanie *near-plane* (`src/clipper3d.i`), sortowanie głębi (`src/depth_sort.i`), dynamiczne oświetlenie kierunkowe *dot-product* (`src/lighting3d.i`) oraz planarny rasteryzer Fast RAM → Chip RAM (`src/fast_planar.i`, zero migotania).
* **Wielobiektowe sceny 3D i pole gwiazd:** jednoczesne renderowanie stacji *Ether Core* i statków (*Vespera Interceptor* / *Leviathan*) na tle 64 gwiazd 3D (`src/planar_stars.i`).
* **Taktyczny HUD odprawy, raster Coppera i dźwięk Pauli:** wielobarwne paski Coppera przy 0% obciążenia CPU (`src/gfx_engine.i`), efekt dalekopisu 8×8 (`src/hud_text.i`) z impulsami telegrafu Paula DMA (`src/paula_sfx.i`) oraz wybór opcji `[1]` / `[2]` zwracany do **Aura 3D** przez `IPC_CHOICE_OUT`.
* **Strumieniowy loader AmigaDOS (`src/disk_loader.i`) i konwerter Blendera (`tools/blender_obj2vec.py`):** bezpieczny odczyt binarnych modeli `.vec` z dysku bez przerywania animacji.

## Pobieranie i Podgląd (v1.1.3 — 3 Obozy Wydawnicze)

| Median A1200 v1.1.1 | Bad Apple!! A1200 v1.1.0 | Intrinsic Gravity (Still) v1.1.2 |
| :---: | :---: | :---: |
| ![Median](docs/preview_median.png) | ![Bad Apple](docs/preview.png) | ![Intrinsic Gravity](docs/preview_ig.png) |
| **1. Standard `020` (`320x256` + Blitter AA):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_THEA1200_FSUAE.zip)<br>**2. THEA1200 (`640x256` AGA Hi-Res):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_HiRes640.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_HiRes640_FSUAE.zip)<br>**3. Turbo `MC68060` (`640x512` Interlace):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_060_HiRes512.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_060_HiRes512_FSUAE.zip) | **1. Standard `020` (`320x256` + Blitter AA):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_THEA1200_FSUAE.zip)<br>**2. THEA1200 (`640x256` AGA Hi-Res):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_HiRes640.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_HiRes640_FSUAE.zip)<br>**3. Turbo `MC68060` (`640x512` Interlace):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_060_HiRes512.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_060_HiRes512_FSUAE.zip) | **3. Intrinsic Gravity (Still — `pixtur` & `Hoffman`)**:<br>• **020 + Blitter AA (`320×256`)**: [.LHA](https://github.com_THEA1200.lha) · [.ZIP](https://github.com_THEA1200_FSUAE.zip)<br>• **THEA1200 HiRes (`640×256`)**: [.LHA](https://github.com_HiRes640.lha) · [.ZIP](https://github.com_HiRes640_FSUAE.zip)<br>• **060 Interlace (`640×512`)**: [.LHA](https://github.com_060_HiRes512.lha) · [.ZIP](https://github.com_060_HiRes512_FSUAE.zip) |


| Fluke Tribute v1.1.3 | FLUKE II — The Sequel v1.1.3 |
| :---: | :---: |
| ![Fluke Tribute](screenshots/fluke1.png) | ![FLUKE II](screenshots/fluke2.png) |
| **1. Standard `020` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020_FSUAE.zip)<br>**2. THEA1200 (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_THEA1200_FSUAE.zip)<br>**3. Turbo `MC68060` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060_FSUAE.zip) | **1. Standard `020` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020_FSUAE.zip)<br>**2. THEA1200 (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_THEA1200_FSUAE.zip)<br>**3. Turbo `MC68060` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060_FSUAE.zip) |

## Trzy Obozy Wydawnicze (3 Target Profiles)
| Profil (`--profile`) | Platforma docelowa | Rozdzielczosc i potok | Audio i detale |
| :--- | :--- | :--- | :--- |
| **`standard`** | Bazowa **Amiga 1200 (`68020`)**, **RetroArch (Android)** | `320x256` AGA + 8-odcieniowy **Blitter AA** @ `50 FPS` | `8–16.5 kHz` PCM, do `550` wierzcholkow |
| **`thea1200`** | Konsola **THEA1200**, **Amiberry (PC)**, **FS-UAE** | Natywne **`640x256` AGA Hi-Res** + Fast-RAM `movem.l` @ `50 FPS` | `12.1–16.5 kHz` PCM, do `650` wierzcholkow |
| **`060`** | Karty turbo **`MC68060` (50+ MHz, Z3 Fast RAM)** | **`640x512` AGA Hi-Res Interlace** (`1:1`, 0 schodkow) | `16.5 kHz` PCM, do `1200` wierzcholkow |

## Warianty Paczek i Kompatybilność
- **`.lha` (`*_AGA_THEA1200.lha` — RetroArch PUAE / THEA1200 / Real A1200):** spakowane z naglowkami Amiga LHA Level 1 oraz 78-bajtowymi ikonami WHDLoad `WBPROJECT`. Przetestowane przez **Load Content** w **RetroArch (`PUAE`)** oraz **THEA1200 (`Amiberry`)**.
- **`.zip` (`*_AGA_THEA1200_FSUAE.zip` — FS-UAE Launcher / WinUAE):** archiwum WHDLoad ZIP obslugiwane natywnie bez zewnetrznych wtyczek `python-lhafile`. Auto-boot jednym kliknieciem przez `S/startup-sequence` — zamontuj `.zip` jako dysk twardy (`DH0`) na profilu A1200 (8 MB Fast RAM) i kliknij **Start**.

---

## Wymagania i Sterowanie
- **Sprzęt:** Amiga 1200 (68EC020+ 14 MHz, AGA, **2 MB Chip RAM + 8 MB Fast RAM**), **THEA1200**, FS-UAE lub WinUAE (WHDLoad Slave v17 bez Kickstart ROM).
- **Wyjście:** `LMB`, **Fire (Joystick Port 2 / THEA1200)** lub `ESC`.

## Możliwości silnika
- **Wielopotomowy rasteryzer wektorowy (`50.00 FPS PAL`):** 16-bitowe skanowanie krawędzi z wycinaniem otworów (*cutouts*) przez 512 KB tablicę prefiksów XOR LUT w Fast RAM oraz bezkonturowy renderer wielokątów N-gon w 256 kolorach AGA (`src/eon_poly_player.i`).
- **Potok Fast-RAM -> Chip-RAM (`Zero-Skip C2P` & `movem.l`):** renderowanie klatek w Fast RAM, rozwinięte czyszczenie bufora (`src/fast_clear.i`), konwersja Chunky-to-Planar z pomijaniem pustych bloków tła (`src/c2p_chunky.i`) oraz transfer blokowy `48 B/iter` — pełne `50 FPS` nawet na bazowym `68020`.
- **Tryby obrazu AGA i dynamiczny Copper:** obsługa trybów `320x256` AGA + 8-odcieniowy **Blitter AA** (`FMODE = $0003`, 64-bitowe DMA), natywnego `640x256` AGA Hi-Res, `640x512` Interlace oraz przełączanych w przerwaniu VBL wielobarwnych rastrów Coppera (0% narzutu CPU).
- **Sprzętowe audio Paula 4CH Stereo DMA:** strumieniowe odtwarzanie PCM z Fast RAM przez podwójne bufory w Chip RAM (IRQ Level 4) oraz wielokanałowe pętle stereo z wyłączonym filtrem dolnoprzepustowym LED.
- **Natywna obsługa `MC68060` i boot bez Kickstartu:** pełne wykorzystanie pamięci podręcznej `68060` (`CACR = $A0808000`), autorski **WHDLoad Slave v17** (`ws_KickSize=0`) uruchamiający produkcje bez plików Kickstart ROM oraz obsługa wyjścia padem **THEA1200**.

| Cecha | 1. Tryb Planarny + Blitter AA (`vec3d_engine.i`) | 2. Tryb Chunky-to-Planar + Copper (`eon_poly_player.i`) |
| :--- | :--- | :--- |
| **Technika renderowania** | Skanowanie krawędzi + wypełnianie **XOR LUT** bezpośrednio na bitplanach w Fast RAM (z wycinaniem otworów *cutouts*) | Rasteryzacja pełnych wielokątów do bufora *chunky* w Fast RAM + konwersja **Zero-Skip C2P** (`c2p_chunky.i`) |
| **Rozdzielczości AGA** | `320×256` (+ 8-odcieniowy **Blitter AA**), `640×256` Hi-Res, `640×512` Interlace | `320×256` AGA (do 256 kolorów palety AGA + wielobarwny **raster Coppera** w tle) |
| **Zastosowanie** | Kontrastowe animacje rotoskopowe i złożone bryły z otworami (*Median*, *Bad Apple!!*, *Intrinsic Gravity*) | Wielokolorowe sceny 3D z cieniowaniem, kalejdoskopy i efekty demoscenowe (*Fluke Tribute*, *FLUKE II*) |

## Architektura i Moduły Silnika (`src/`)

| Modul | Rola w silniku | Mechanizmy sprzetowe i algorytmy |
| :--- | :--- | :--- |
| **`main.s`** | Glowna petla 50 Hz PAL | Synchronizacja VBL (`50.00 FPS`), czyszczenie Fast RAM oraz rozwiniety transfer `movem.l` (`48 B/iter`) `Fast -> Chip` |
| **`gfx_engine.i`** | Inicjalizacja AGA i Coppera | Przejecie sprzetu (`sys_takeover`), tryb **AGA + Blitter AA `320x256`** (`BPLCON0 = $A200`, `DDFSTRT = $0028, DDFSTOP = $00B8`), 64-bitowe bitplany (`FMODE = $0003`), podwojne buforowanie VBL |
| **`vec3d_engine.i`** | Rasteryzator wielokatow N-gon | Skanowanie krawedzi 16-bitowych (`0..639 x 0..255`) do `edge_buf` i wypelnianie z wycinaniem otworow (cutouts) przez 512 KB tablice prefiksow `fill_lut` w Fast RAM |
| **`scene_player.i`** | Dekoder strumienia klatek | Odczyt tablicy klatek `vec_frame_table` i dyspozycja wielokatow na aktywne bitplany AGA |
| **`audio_player.i`** | Odtwarzacz Paula 4CH DMA | Strumieniowe audio PCM z Fast RAM przez podwojne bufory `2048 B` w Chip RAM (IRQ Level 4) z wylaczonym filtrem LED |
| **`eon_poly_player.i`** | Sceny rotoskopowe *Eon* (TBL) | Wielotonowy odtwarzacz bezkonturowych wielokątów N-gon w 256 kolorach AGA (`af_play_eon_scene`) |
| **`c2p_chunky.i`** | Konwerter Zero-Skip C2P | Błyskawiczna konwersja Chunky-to-Planar (`320x256` AGA) z pomijaniem bloków pustego tła (`beq.s`) dla `68020+` |
| **`fast_clear.i`** | Czyszczenie Fast RAM | Rozwinięte czyszczenie bufora klatki (`move.l` burst) z zerowym narzutem przed rasteryzacją |
| **`pt_mod_sfx.i`** | Odtwarzacz `.MOD` + SFX | 31-samplowy odtwarzacz ProTracker `.MOD` na Paula DMA z priorytetowym kanałem SFX (`AUD3`) oraz płynnym *fade-in/fade-out* (`pt_master_vol`) |
| **`narrator_fx.i`** | Kinowy Narrator & Letterbox | Płynny wjazd/wyjazd pasów Letterbox (`0 <-> 24 px`), animowany portret oraz tekst *typewriter* (`5x7` AGA) |
| **`engine_ipc.i`** | Komunikacja międzysilnikowa | Dwukierunkowy protokół ABI (`EngineIPCBlock` `VECT`, `64 B`) do wymiany danych, scen, audio i decyzji gracza między silnikami |
| **`math3d.i` / `clipper3d.i`** | Potok 3D czasu rzeczywistego | Macierze obrotu 3×3 (Yaw/Pitch/Roll), rzutowanie perspektywiczne i obcinanie wielokątów *near-plane* |

| **`depth_sort.i` / `lighting3d.i`** | Sortowanie i cieniowanie 3D | Sortowanie głębi *Painter's Algorithm* oraz dynamiczne oświetlenie kierunkowe *dot-product* |
| **`fast_planar.i` / `planar_stars.i`** | Rasteryzer 3D Fast → Chip | Wypełnianie wielokątów w Fast RAM (maski 32-bit + kontury wektorowe), 64 gwiazdy 3D i transfer `movem.l` (50 FPS) |
| **`hud_text.i` / `paula_sfx.i`** | HUD odprawy i telemetria audio | Czcionka 8×8 z efektem dalekopisu, wielobarwny raster Coppera oraz impulsy Paula DMA (`IPC_CHOICE_OUT` `[1]`/`[2]`) |
| **`disk_loader.i`** | Strumieniowy loader AmigaDOS | Bezpieczny odczyt binarnych modeli `.vec` z dysku bez przerywania animacji (`Permit` / `INTENA` / `Forbid`) |
| **`whdload_slave.s`** | Loader bez Kickstart ROM | Autorski WHDLoad Slave v17 (`ws_KickSize=0`) alokujacy Chip/Fast RAM i uruchamiajacy demo bez plikow Kickstart |

---

## Narzędzia Deweloperskie (`tools/`)

| <img src="screenshots/vector_studio.png" width="540"> |
|:---:|
| **Amiga 1200 Vector Studio (`HI` + `COLOR`)** |

- **`tools/blender_obj2vec.py`** — konwerter modeli `.obj` z Blendera do tablic asemblerowych `.i` oraz binarnych plików dyskowych `.vec` big-endian (obsługa eksportu `--bin` i automatyczne wyliczanie wektorów normalnych).
- **`tools/proc_3d_gen.py`** — proceduralny generator obiektów 3D (własne napisy 3D, węzły `Torus Knot (p,q)`, kryształy `Super-Crystal`, falujący teren 3D oraz ziarna palet AGA).
- **`tools/vector_studio.py` & `tools/build_eon_demo.py`** — webowe studio podglądu (`http://127.0.0.1:8765`) i kompilator obsługujący oba silniki (**`hi`** oraz **`color`**), tryb pełnoekranowy i nakładkę narratora, paczki `.lha`/`_FSUAE.zip` oraz eksport `.i`.
- **`tools/audio_conv.py` & `tools/mod_synth.py`** — uniwersalny router audio dla dowolnego formatu (`.mod`, `.mp3`, `.wav`, `.ogg`, `.flac`, `.iff`, `.raw`) oraz wbudowany generator 4-kanałowych utworów ProTracker `.MOD` i sampli SFX.

- **`tools/build_fluke_demo.py` & `tools/build_fluke2_demo.py`** — generatory dwuczęściowego dema *Fluke Tribute* oraz *FLUKE II — The Sequel* (`320x256` AGA @ `50 FPS`, Paula Stereo DMA, dynamiczny Copper, budowa paczek `.lha` + `*_FSUAE.zip` dla profili `standard`, `thea1200`, `060`).

- **`tools/build_median.py`** — dedykowany potok przetwarzajacy material *Median* (`624x496` -> `320x256` AGA + Blitter AA @ `50 FPS`, separacja warstw czerni i czerwieni, upraszczanie wielokatow i budowa paczek `.lha` + `*_FSUAE.zip`).
- **`tools/build_demo.py`** — uniwersalny konwerter wideo na strumien wektorowy `320x256` AGA + Blitter AA AGA (`--video`, `--fps`, `--threshold`, `--crop-43`, `--thin-lines`) automatycznie kompilujacy binarke `vasmm68k_mot`, WHDLoad Slave oraz archiwa `.lha` i `*_FSUAE.zip`.

---
