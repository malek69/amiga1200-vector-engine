> **Dokumentacja techniczna Wiki:** [docs/wiki/Home.md](docs/wiki/Home.md) | [Architektura](docs/wiki/Architecture.md) | [Moduły](docs/wiki/Modules.md) | [API Reference](docs/wiki/API-Reference.md)

[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v5.png)

# Amiga 1200 / THEA1200 Unified Vector Engine v2.0.9

**Uniwersalny bare-metalowy silnik wektorowo-rastrowy AGA (`UNI_PLAY` `5.3 KB`: `V64P/C/L/Q` `640×480 @ 50 FPS` + `R32L` `320×200 @ 25 FPS` 32 kol. PLANAR) oraz rdzeń 3D (Gouraud + Phong + 16-bit Z-Buffer + 3D Particles)** (*malek69 & Gemini AI, 2026*)

> **Część ekosystemu Aura3D (wraz z *AuraStudio-IDE*)** — silnik może pracować zarówno jako zintegrowany rdzeń 3D dla gier i narzędzi *Aura3D* (poprzez dwukierunkowy protokół IPC `"VECT"`), jak i **w pełni samodzielny, autonomiczny silnik wektorowy AGA**.

## Paczka Gotowych Dem dla THEA1200 (Firmware v1.0.5) & FS-UAE

* **Paczka USB na THEA1200 v1.0.5 (`.LHA`):** [`THEA1200_Stock_v1.0.5_Demos_Pack.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) — zestaw **5 zweryfikowanych dem AGA** (*Bad Apple!! 640×480*, *Median 640×480*, *Intrinsic Gravity 640×480*, *Fluke*, *Fluke 2*) + wpisy `whdload_db_append.xml` (SHA-1) dla **THEA1200 (firmware v1.0.5+)** oraz **AGS (`DH9:SHARED`)**.
* **Paczka dla emulatorów FS-UAE / WinUAE (`.ZIP`):** [`THEA1200_FSUAE_v1.0.5_Demos_Pack.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip) — gotowe archiwa dysków twardych (z `S/startup-sequence`) dla Kickstart 3.1 + AGA.
* **Wytyczne sprzętowe THEA1200 v1.0.5 i instrukcja USB:** [THEA1200_TECHNICAL_NOTES.md](THEA1200_TECHNICAL_NOTES.md)
* **Wytyczne WHDLoad (.SLAVE/.LHA) i wszystkich emulatorów (Amiberry, FS-UAE, WinUAE, RetroArch PUAE):** [WHDLOAD_AND_EMULATORS_NOTES.md](WHDLOAD_AND_EMULATORS_NOTES.md)


## Dema Pokazowe AGA (`640×480` Non-Interlaced & `320×256`)

| Median A1200 v1.1.1 | Bad Apple!! A1200 v1.1.0 | Intrinsic Gravity (Still) v1.1.2 |
| :---: | :---: | :---: |
| ![Median](docs/preview_median.png) | ![Bad Apple](docs/preview.png) | ![Intrinsic Gravity](docs/preview_ig.png) |
| **THEA1200 (`640×480` Non-Interlaced AGA):** [Paczka THEA1200 v1.0.5 (.LHA)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [FS-UAE (.ZIP)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**Archiwum v1.1.0 (`320x256` / `640x256` / `640x512`):** [Releases v1.1.0](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v1.1.0) | **THEA1200 (`640×480` Non-Interlaced AGA):** [Paczka THEA1200 v1.0.5 (.LHA)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [FS-UAE (.ZIP)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**Archiwum v1.1.0 (`320x256` / `640x256` / `640x512`):** [Releases v1.1.0](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v1.1.0) | **THEA1200 (`640×480` Non-Interlaced AGA):** [Paczka THEA1200 v1.0.5 (.LHA)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [FS-UAE (.ZIP)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**Archiwum v1.1.0 (`320x256` / `640x256` / `640x512`):** [Releases v1.1.0](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v1.1.0) |

| Fluke Tribute v1.1.3 | FLUKE II — The Sequel v1.1.3 |
| :---: | :---: |
| ![Fluke Tribute](screenshots/fluke1.png) | ![FLUKE II](screenshots/fluke2.png) |
| **Standard `020`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020.zip)<br>**THEA1200 / FS-UAE (v1.0.5):** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**`MC68060`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060.zip) | **Standard `020`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020.zip)<br>**THEA1200 / FS-UAE (v1.0.5):** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**`MC68060`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060.zip) |

## Pokaz Technologiczny i Pobieranie Silnika v2.0.4

**Natywny tryb AGA `640×480` Non-Interlaced (8 bitplanów = 256 kolorów)** • **Podwójne buforowanie (`AllocScreenBuffer` / `ChangeScreenBuffer`)** • **16-bitowy Z-Bufor** • **Bezprzerwaniowe audio Paula DMA (`28 kHz`) oraz 31-samplowe `.MOD` (`50 Hz VBL`)**

* **THEA1200 / Amiga 1200 (`.LHA`):** `VectorEngine3D_AGA_v2.0.4.lha` *(w przygotowaniu — wkrótce)*
* **FS-UAE / WinUAE Auto-Boot (`.ZIP`):** [`VectorEngine3D_AGA_v2.0.3_FSUAE.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/v2.0.3/VectorEngine3D_AGA_v2.0.3_FSUAE.zip)

| 1. Tunel Cyber-Przestrzeni 3D | 2. Eskadra 3 myśliwców *Aether Falcon* | 3. Pancernik *SD Lucifer* (Gouraud + Phong) | 4. Eksplozja 3D w 16-bitowym Z-Buforze |
| :---: | :---: | :---: | :---: |
| <img src="docs/v2_01.png" width="210"> | <img src="docs/v2_02.png" width="210"> | <img src="docs/v2_03.png" width="210"> | <img src="docs/v2_04.png" width="210"> |

## Architektura i Moduły Silnika `v2.0.4` (`src/`)

| Moduł | Rola w silniku | Mechanizmy sprzętowe i algorytmy |
| :--- | :--- | :--- |
| **`main.s`** | Główna pętla 50 Hz PAL & CLI | Synchronizacja VBL (`swap_ready`), obsługa trybu `640×480` Non-Interlaced AGA, czyszczenie Z-Bufora i obsługa IPC `"VECT"` |
| **`vector_engine_unified.i`** | Zunifikowany rdzeń 3D AGA | Cieniowanie Gourauda `16.16` + spekularny błysk Phonga, 16-bitowy Z-Buffer (`zbuf_3d`), obcinanie *Z-near*, kamera 3D, system 64 cząsteczek 3D oraz odtwarzacz przerywników (`vec_play_cutscene`) |
| **`hp_meshes.i`** | Wysokopoligonowe bryły 3D | Wielosegmentowe modele 3D z uśrednionymi normalnymi wierzchołków (*Coriolis*, *SD Lucifer*, *Aether Falcon Mk.II*) |
| **`gfx_engine.i`** | Sprzęt AGA, Copper & Fade | Przejęcie układu (`sys_takeover`), podwójne buforowanie w VBL oraz płynny *Fade-In / Fade-Out* 256-kolorowej palety 24-bit |
| **`c2p_chunky.i` & `fast_clear.i`** | Superskalarny C2P AGA | Konwersja Chunky-to-Planar w 256 kolorach (`c2p_640x480_to_aga`) i szybkie czyszczenie bufora klatki |
| **`paula_hal.i` / `paula_mixer.i`** | Audio Paula DMA (`28 kHz`) | Podwójne buforowanie DMA `28 kHz` w Chip RAM z synchronizacją `INTREQR`, odtwarzacz `.MOD` oraz kanały SFX |
| **`engine_ipc.i` & `disk_loader.i`** | IPC `"VECT"` & Loader | Dwukierunkowy protokół ABI `v2.0` do integracji z grami oraz strumieniowy odczyt modeli `.hp3d` / `.vec` |
| **`whdload_slave.s`** | Loader WHDLoad v17 | Uruchamianie bez Kickstart ROM (`ws_KickSize=0`, `resload_FlushCache`, `-no-opt`) |

## Narzędzia CLI (`tools/`)

* **`tools/vec_cli.py`** — kompilacja silnika (`build`), konwersja modeli `.obj` z Blendera na siatki Gourauda `.i` / `.hp3d` (`obj`) oraz regeneracja brył (`gen-meshes`).
* **`tools/build_v203.py` & `tools/publish_thea1200_pack.py`** — automatyczne budowanie wydań `.lha` / `.zip` oraz paczki USB dla fabrycznego **THEA1200 (v1.0.5)**.
* **`tools/audio_conv.py` & `tools/mod_synth.py`** — konwersja audio PCM oraz synteza utworów ProTracker `.MOD` i efektów SFX.

- **Amiga & THEA1200 Guru Book (Złote Zasady AmigaOS HUNK, WHDLoad & THEA1200):** [docs/AMIGA_THEA1200_GURU_BOOK.md](docs/AMIGA_THEA1200_GURU_BOOK.md)
