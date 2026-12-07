[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v4.png)

# Amiga 1200 / THEA1200 Unified Vector Engine v2.0.0

**Bare-metalowy silnik wektorowy M68020+ / AGA + Blitter AA 320x256 @ 50.00 FPS PAL** (*malek69 & Gemini AI, 2026*)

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

## Możliwości zunifikowanego silnika (`v2.0.0` — `src/vector_engine_unified.i`)
- **Cieniowanie Gourauda 16.16 + Spekularny Błysk Phonga (`VEC_MODE_GOURAUD_3D`):** gładka interpolacja jasności na każdym pikselu w 32-stopniowych rampach palety AGA (256 kolorów) z 16-bitowym Z-buforem (`src/vector_engine_unified.i`).
- **Wysokopoligonowe Siatki 3D z Normalnymi Wierzchołków (`tools/build_highpoly_scenes.py`):** generator wielosegmentowych brył 3D z uśrednionymi normalnymi wierzchołków (`src/hp_meshes.i`).
- **System 64 Cząsteczek 3D, Wiązki Plazmowe i Mgławica Paralaksy:** dynamiczne eksplozje cząsteczkowe w przestrzeni 3D, wolumetryczne wiązki energetyczne oraz wielowarstwowe tło kosmiczne.
- **Zunifikowany Rasteryzer 2D N-gon i Potok Hi-Res Planarny:** obsługa wielokątów N-gon (3..16 wierzchołków, styl *Another World / Eon*), wycinania otworów (*cutouts*) oraz natywnego potoku `640×256` AGA Hi-Res + Blitter AA.
- **Protokół Między-Silnikowy IPC `"VECT"` (`src/engine_ipc.i`):** bezpośrednia integracja z grami AGA (m.in. *Aether Falcon: Vanguard*) w 50 FPS bez przerywania muzyki `.MOD`.

### Wcześniejsze warstwy potoku (`v1.0 – v1.3`)
- **Wielopotomowy rasteryzer wektorowy (`50.00 FPS PAL`):** 16-bitowe skanowanie krawędzi z wycinaniem otworów (*cutouts*) przez 512 KB tablicę prefiksów XOR LUT w Fast RAM oraz bezkonturowy renderer wielokątów N-gon w 256 kolorach AGA (`src/eon_poly_player.i`).
- **Potok Fast-RAM -> Chip-RAM (`Zero-Skip C2P` & `movem.l`):** renderowanie klatek w Fast RAM, rozwinięte czyszczenie bufora (`src/fast_clear.i`), konwersja Chunky-to-Planar z pomijaniem pustych bloków tła (`src/c2p_chunky.i`) oraz transfer blokowy `48 B/iter` — pełne `50 FPS` nawet na bazowym `68020`.
- **Tryby obrazu AGA i dynamiczny Copper:** obsługa trybów `320x256` AGA + 8-odcieniowy **Blitter AA** (`FMODE = $0003`, 64-bitowe DMA), natywnego `640x256` AGA Hi-Res, `640x512` Interlace oraz przełączanych w przerwaniu VBL wielobarwnych rastrów Coppera (0% narzutu CPU).
- **Sprzętowe audio Paula 4CH Stereo DMA:** strumieniowe odtwarzanie PCM z Fast RAM przez podwójne bufory w Chip RAM (IRQ Level 4) oraz wielokanałowe pętle stereo z wyłączonym filtrem dolnoprzepustowym LED.
- **Natywny potok 3D w czasie rzeczywistym (`50.00 FPS PAL`, `v1.3.0`):** macierze obrotu 3×3 (`src/math3d.i`), obcinanie wielokątów *near-plane* (`src/clipper3d.i`), sortowanie głębi *Painter's Algorithm* (`src/depth_sort.i`), dynamiczne oświetlenie kierunkowe *dot-product* (`src/lighting3d.i`), wielobiektowe sceny 3D z ostrymi konturami wektorowymi oraz pole 64 gwiazd 3D (`src/planar_stars.i`).
- **Taktyczny HUD odprawy, telemetria Paula SFX i IPC `"VECT"`:** czcionka `8×8` z efektem dalekopisu (`src/hud_text.i`), impulsy telegrafu Paula DMA (`src/paula_sfx.i`), wybór opcji misji `[1]` / `[2]` zwracany do **Aura 3D** / **Aether Falcon** (`src/engine_ipc.i`) oraz bezpieczny odczyt modeli `.vec` z dysku AmigaDOS (`src/disk_loader.i`).
- **Natywna obsługa `MC68060` i boot bez Kickstartu:** pełne wykorzystanie pamięci podręcznej `68060` (`CACR = $A0808000`), autorski **WHDLoad Slave v17** (`ws_KickSize=0`) uruchamiający produkcje bez plików Kickstart ROM oraz obsługa wyjścia padem **THEA1200**.

| Cecha | 1. Tryb Planarny + Blitter AA (`vec3d_engine.i`) | 2. Tryb Chunky-to-Planar + Copper (`eon_poly_player.i`) |
| :--- | :--- | :--- |
| **Technika renderowania** | Skanowanie krawędzi + wypełnianie **XOR LUT** bezpośrednio na bitplanach w Fast RAM (z wycinaniem otworów *cutouts*) | Rasteryzacja pełnych wielokątów do bufora *chunky* w Fast RAM + konwersja **Zero-Skip C2P** (`c2p_chunky.i`) |
| **Rozdzielczości AGA** | `320×256` (+ 8-odcieniowy **Blitter AA**), `640×256` Hi-Res, `640×512` Interlace | `320×256` AGA (do 256 kolorów palety AGA + wielobarwny **raster Coppera** w tle) |
| **Zastosowanie** | Kontrastowe animacje rotoskopowe i złożone bryły z otworami (*Median*, *Bad Apple!!*, *Intrinsic Gravity*) | Wielokolorowe sceny 3D z cieniowaniem, kalejdoskopy i efekty demoscenowe (*Fluke Tribute*, *FLUKE II*) |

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

## Zintegrowane Narzędzia CLI (`tools/`)

- **`tools/vec_cli.py`** — główny panel CLI silnika `v2.0.0`:
  - `python3 tools/vec_cli.py build` — kompiluje binarkę `build/VectorEngine3D` (`vasmm68k_mot`) oraz pakuje archiwa `VectorEngine3D_AGA_v2.0.0_FSUAE.zip` i `VectorEngine3D_AGA_v2.0.0.lha`.
  - `python3 tools/vec_cli.py obj model.obj wyjscie.i [nazwa]` — konwertuje dowolny model `.obj` z Blendera na wysokopoligonową siatkę Gourauda `.i` (z weryfikacją orientacji ścian i uśrednionymi normalnymi wierzchołków) oraz binarny plik `.hp3d` (do 32 KB) do ładowania z dysku przez `src/disk_loader.i`.
  - `python3 tools/vec_cli.py gen-meshes` — regeneruje wbudowane wysokopoligonowe bryły 3D w `data/hp_meshes.i` i `src/hp_meshes.i`.
  - `python3 tools/vec_cli.py sync` — synchronizuje rdzeń `vector_engine_unified.i` i siatki `hp_meshes.i` bezpośrednio z repozytorium gry *Aether Falcon: Vanguard*.
- **`tools/build_highpoly_scenes.py` & `tools/obj_to_hp_mesh.py`** — generatory wysokopoligonowych siatek 3D z automatyczną korekcją kierunku normalnych (*outward winding*) dla w pełni domkniętych brył.
- **`tools/build_engine.py`** — samodzielny skrypt kompilacji binarki `VectorEngine3D` oraz auto-bootowalnej paczki `.zip`.
- **`tools/audio_conv.py` & `tools/mod_synth.py`** — narzędzia konwersji audio oraz syntezy 4-kanałowych utworów ProTracker `.MOD` i efektów SFX.
