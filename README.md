[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v4.png)

# Amiga 1200 / THEA1200 Unified 3D Vector Engine v2.0.0

**Bare-metalowy, jednopotokowy silnik wektorowy 3D AGA (Gouraud + Phong + 16-bit Z-Buffer + 3D Particles, `320×256` @ 50 FPS & `640×256` Hi-Res)** (*malek69 & Gemini AI, 2026*)

## Pobieranie Silnika `v2.0.0` (Standalone Showcase & IPC `"VECT"`)

- **Auto-boot `.ZIP` (`FS-UAE` / `THEA1200` / `Amiberry`):** [VectorEngine3D_AGA_v2.0.0_FSUAE.zip](https://github.com/VectorEngine3D_AGA_v2.0.0_FSUAE.zip) (domyślnie `320×256` @ 50 FPS; argument CLI `VectorEngine3D HIRES` lub flaga IPC bit 2 aktywuje natywne `640×256` AGA Hi-Res)
- **Archiwum `.LHA` (`RetroArch PUAE` / Real A1200):** [VectorEngine3D_AGA_v2.0.0.lha](https://github.com/VectorEngine3D_AGA_v2.0.0.lha)

## Archiwalne Dema Pokazowe (Zamrożone Wydania v1.1.0 – v1.1.3)

> Poniższe produkcje zostały wydane na wcześniejszych generacjach silnika i pozostają dostępne jako zamknięte wydania do pobrania w oryginalnej formie. Sam silnik ewoluował do architektury **v2.0.0 (Gouraud + Phong + High-Poly 3D + Cząsteczki 3D)**.

| Median A1200 v1.1.1 | Bad Apple!! A1200 v1.1.0 | Intrinsic Gravity (Still) v1.1.2 |
| :---: | :---: | :---: |
| ![Median](docs/preview_median.png) | ![Bad Apple](docs/preview.png) | ![Intrinsic Gravity](docs/preview_ig.png) |
| **1. Standard `020` (`320x256` + Blitter AA):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_THEA1200_FSUAE.zip)<br>**2. THEA1200 (`640x256` AGA Hi-Res):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_HiRes640.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_HiRes640_FSUAE.zip)<br>**3. Turbo `MC68060` (`640x512` Interlace):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_060_HiRes512.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/MedianA1200_AGA_060_HiRes512_FSUAE.zip) | **1. Standard `020` (`320x256` + Blitter AA):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_THEA1200_FSUAE.zip)<br>**2. THEA1200 (`640x256` AGA Hi-Res):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_HiRes640.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_HiRes640_FSUAE.zip)<br>**3. Turbo `MC68060` (`640x512` Interlace):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_060_HiRes512.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.2/BadappleA1200_AGA_060_HiRes512_FSUAE.zip) | **3. Intrinsic Gravity (Still — `pixtur` & `Hoffman`)**:<br>• **020 + Blitter AA (`320×256`)**: [.LHA](https://github.com_THEA1200.lha) · [.ZIP](https://github.com_THEA1200_FSUAE.zip)<br>• **THEA1200 HiRes (`640×256`)**: [.LHA](https://github.com_HiRes640.lha) · [.ZIP](https://github.com_HiRes640_FSUAE.zip)<br>• **060 Interlace (`640×512`)**: [.LHA](https://github.com_060_HiRes512.lha) · [.ZIP](https://github.com_060_HiRes512_FSUAE.zip) |


| Fluke Tribute v1.1.3 | FLUKE II — The Sequel v1.1.3 |
| :---: | :---: |
| ![Fluke Tribute](screenshots/fluke1.png) | ![FLUKE II](screenshots/fluke2.png) |
| **1. Standard `020` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020_FSUAE.zip)<br>**2. THEA1200 (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_THEA1200_FSUAE.zip)<br>**3. Turbo `MC68060` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060_FSUAE.zip) | **1. Standard `020` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020_FSUAE.zip)<br>**2. THEA1200 (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_THEA1200.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_THEA1200_FSUAE.zip)<br>**3. Turbo `MC68060` (`320x256` AGA Stereo):**<br>[.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060_FSUAE.zip) |

## Wymagania i Sterowanie
- **Sprzęt:** Amiga 1200 (68EC020+ 14 MHz, AGA, **2 MB Chip RAM + 8 MB Fast RAM**), **THEA1200**, FS-UAE lub WinUAE (WHDLoad Slave v17 bez Kickstart ROM).
- **Wyjście:** `LMB`, **Fire (Joystick Port 2 / THEA1200)** lub `ESC`.

## Możliwości zunifikowanego silnika (`v2.0.0` — `src/vector_engine_unified.i`)
- **Cieniowanie Gourauda 16.16 + Spekularny Błysk Phonga (`VEC_MODE_GOURAUD_3D`):** gładka interpolacja jasności na każdym pikselu w 32-stopniowych rampach palety AGA (256 kolorów) z 16-bitowym Z-buforem (`src/vector_engine_unified.i`).
- **Wysokopoligonowe Siatki 3D z Normalnymi Wierzchołków (`tools/build_highpoly_scenes.py`):** generator wielosegmentowych brył 3D z uśrednionymi normalnymi wierzchołków (`src/hp_meshes.i`).
- **System 64 Cząsteczek 3D, Wiązki Plazmowe i Mgławica Paralaksy:** dynamiczne eksplozje cząsteczkowe w przestrzeni 3D, wolumetryczne wiązki energetyczne oraz wielowarstwowe tło kosmiczne.
- **Zunifikowany Rasteryzer 2D N-gon i Potok Hi-Res Planarny:** obsługa wielokątów N-gon (3..16 wierzchołków, styl *Another World / Eon*), wycinania otworów (*cutouts*) oraz natywnego potoku `640×256` AGA Hi-Res + Blitter AA.
- **Protokół Między-Silnikowy IPC `"VECT"` (`src/engine_ipc.i`):** bezpośrednia integracja z grami AGA (m.in. *Aether Falcon: Vanguard*) w 50 FPS bez przerywania muzyki `.MOD`.

## Architektura i Moduły Silnika `v2.0.0` (`src/`)

| Moduł | Rola w silniku | Mechanizmy sprzętowe i algorytmy |
| :--- | :--- | :--- |
| **`main.s`** | Główna pętla 50 Hz PAL & CLI | Synchronizacja VBL (`swap_ready`), obsługa parametru CLI `HIRES` (`320×256` @ 50 FPS vs `640×256` Hi-Res), czyszczenie Z-Bufora i obsługa IPC `"VECT"` |
| **`vector_engine_unified.i`** | Zunifikowany rdzeń 3D AGA | Cieniowanie Gourauda `16.16` + spekularny błysk Phonga, 16-bitowy Z-Buffer (`zbuf_3d`), obcinanie *Z-near*, obrót 3 osi Euler XYZ, kamera 3D, system 64 cząsteczek 3D, wirujące odłamki pancerza oraz odtwarzacz osi czasu przerywników (`vec_play_cutscene`) |
| **`hp_meshes.i`** | Wysokopoligonowe bryły 3D | Wielosegmentowe modele 3D z uśrednionymi normalnymi wierzchołków (*Coriolis*, *SD Lucifer*, *Aether Falcon Mk.II*) |
| **`gfx_engine.i`** | Sprzęt AGA, Copper & Fade | Przejęcie układu (`sys_takeover`), dynamiczny przełącznik `set_aga_hires_mode` (`320×256` / `640×256` Hi-Res, `FMODE = $0003`), podwójne buforowanie w VBL, płynny *Fade-In / Fade-Out* 256-kolorowej palety 24-bit (`vec_set_fade_level`) |
| **`c2p_chunky.i`** | Superskalarny C2P AGA | Błyskawiczna konwersja Chunky-to-Planar w 256 kolorach (`c2p_160x128_to_aga` dla `320×256` oraz `c2p_640x256_to_aga` dla `640×256` Hi-Res) |
| **`fast_clear.i`** | Czyszczenie Fast RAM | Rozwinięte czyszczenie bufora klatki (`move.l` burst) przed rasteryzacją |
| **`engine_ipc.i`** | Komunikacja międzysilnikowa | Dwukierunkowy protokół ABI (`EngineIPCBlock` `"VECT"`, `64 B`) do współdzielenia bufora `chunky_buf`, trybu Hi-Res i ciągłej muzyki `.MOD` z grami (m.in. *Aether Falcon: Vanguard*) |
| **`disk_loader.i`** | Loader AmigaDOS (32 KB) | Strumieniowy odczyt binarnych modeli `.hp3d` / `.vec` z dysku bez przerywania animacji |
| **`audio_player.i` / `pt_mod_sfx.i` / `paula_sfx.i`** | Audio Paula 4CH DMA | Odtwarzanie ProTracker `.MOD`, strumieniowe PCM oraz efekty SFX na kanałach Paula DMA |
| **`whdload_slave.s`** | Loader bez Kickstart ROM | Autorski WHDLoad Slave v17 (`ws_KickSize=0`) uruchamiający silnik bez plików Kickstart |

---

## Architektura Narzędzi (`tools/`)

Cały potok produkcyjny `v2.0.0` jest sterowany przez główny router **`tools/vec_cli.py`** oraz moduły pomocnicze:

| Narzędzie | Rola w potoku `v2.0.0` |
| :--- | :--- |
| **`tools/vec_cli.py`** | **Główny punkt wejścia CLI** (`build`, `obj`, `gen-meshes`, `sync`) — spina kompilację, konwersję modeli 3D, pakowanie `.lha`/`.zip` oraz synchronizację z grą |
| **`tools/build_engine.py`** | Kompilator bare-metalowej binarki `build/VectorEngine3D` (`vasmm68k_mot`) oraz auto-bootowalnej paczki `VectorEngine3D_AGA_v2.0.0_FSUAE.zip` |
| **`tools/build_highpoly_scenes.py`** | Proceduralny generator wbudowanych wysokopoligonowych brył 3D (*Coriolis*, *SD Lucifer*, *Aether Falcon Mk.II*) z automatyczną weryfikacją orientacji ścian (*outward winding*) i uśrednionymi normalnymi wierzchołków (`src/hp_meshes.i`) |
| **`tools/obj_to_hp_mesh.py`** | Konwerter dowolnych modeli `.OBJ` z Blendera na w pełni domknięte siatki Gourauda `.i` oraz binarne pliki `.hp3d` (do 32 KB) ładowane z dysku przez `src/disk_loader.i` |
| **`tools/png_to_aga.py`** | Generator 256-kolorowych, 24-bitowych palet AGA (`assets/pal256.bin`) z 32-stopniowymi rampami cieniowania |
| **`tools/audio_conv.py` & `tools/mod_synth.py`** | Konwerter próbek audio oraz syntezator 4-kanałowych utworów ProTracker `.MOD` i efektów SFX dla układu Paula |
| **`tools/gen_phong_lut.py` & `tools/gen_recip_table.py`** | Generatory tablic look-up (odbicia spekularne Phonga oraz tablice odwrotności dzielenia stałoprzecinkowego) |
