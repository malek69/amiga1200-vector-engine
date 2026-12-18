[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v5.png)

# Amiga 1200 / THEA1200 Unified Vector Engine v2.0.3

**Bare-metalowy, jednopotokowy silnik wektorowy 3D AGA (Gouraud + Phong + 16-bit Z-Buffer + 3D Particles, `640×480` Non-Interlaced AGA @ 50 FPS (MC68040))** (*malek69 & Gemini AI, 2026*)

## Paczka Gotowych Dem dla Fabrycznego THEA1200 (Stock Firmware v1.0.0)

* **Pobierz gotową paczkę USB (`.ZIP`):** [`THEA1200_Stock_v1.0.0_Demos_Pack.zip`](https://github.com) — zestaw 6 przetestowanych dem AGA (*Bad Apple!!*, *Median*, *Intrinsic Gravity*, *Fluke*, *Fluke 2*, *VectorEngine3D v2.0.3*) + wpisy `whdload_db_append.xml` dla **THEA1200 prosto z pudełka (firmware v1.0.0 bez aktualizacji)** oraz **AGS (`DH9:SHARED`)**.
* **Notatki sprzętowe i bezpieczna konfiguracja AGS:** [THEA1200_TECHNICAL_NOTES.md](THEA1200_TECHNICAL_NOTES.md)

## Pokaz Technologiczny i Pobieranie Silnika v2.0.3

**Natywny tryb AGA `640×480` Non-Interlaced (8 bitplanów = 256 kolorów)** • **Podwójne buforowanie (`AllocScreenBuffer` / `ChangeScreenBuffer`)** • **16-bitowy Z-Bufor** • **Bezprzerwaniowe audio Paula DMA (`28 kHz`) oraz 31-samplowe `.MOD` (`50 Hz VBL`)**

* **THEA1200 / Amiga 1200 (`.LHA`):** [`VectorEngine3D_AGA_v2.0.3.lha`](https://github.com)
* **FS-UAE / WinUAE Auto-Boot (`.ZIP`):** [`VectorEngine3D_AGA_v2.0.3_FSUAE.zip`](https://github.com)

| 1. Tunel Cyber-Przestrzeni 3D | 2. Eskadra 3 myśliwców *Aether Falcon* | 3. Pancernik *SD Lucifer* (Gouraud + Phong) | 4. Eksplozja 3D w 16-bitowym Z-Buforze |
| :---: | :---: | :---: | :---: |
| <img src="docs/v2_01.png" width="210"> | <img src="docs/v2_02.png" width="210"> | <img src="docs/v2_03.png" width="210"> | <img src="docs/v2_04.png" width="210"> |

## Archiwalne Dema Pokazowe (Wydania v1.1.0 – v1.1.3)

| Median A1200 v1.1.1 | Bad Apple!! A1200 v1.1.0 | Intrinsic Gravity (Still) v1.1.2 |
| :---: | :---: | :---: |
| ![Median](docs/preview_median.png) | ![Bad Apple](docs/preview.png) | ![Intrinsic Gravity](docs/preview_ig.png) |
| **Standard `020` (`320x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**Hi-Res (`640x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060` (`640x512`):** [.LHA](https://github.com) · [.ZIP](https://github.com) | **Standard `020` (`320x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**Hi-Res (`640x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060` (`640x512`):** [.LHA](https://github.com) · [.ZIP](https://github.com) | **Standard `020` (`320x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**Hi-Res (`640x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060` (`640x512`):** [.LHA](https://github.com) · [.ZIP](https://github.com) |

| Fluke Tribute v1.1.3 | FLUKE II — The Sequel v1.1.3 |
| :---: | :---: |
| ![Fluke Tribute](screenshots/fluke1.png) | ![FLUKE II](screenshots/fluke2.png) |
| **Standard `020`:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**THEA1200:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060`:** [.LHA](https://github.com) · [.ZIP](https://github.com) | **Standard `020`:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**THEA1200:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060`:** [.LHA](https://github.com) · [.ZIP](https://github.com) |

## Architektura i Moduły Silnika `v2.0.3` (`src/`)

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
* **`tools/build_v203.py` & `tools/publish_thea1200_pack.py`** — automatyczne budowanie wydań `.lha` / `.zip` oraz paczki USB dla fabrycznego **THEA1200 (v1.0.0)**.
* **`tools/audio_conv.py` & `tools/mod_synth.py`** — konwersja audio PCM oraz synteza utworów ProTracker `.MOD` i efektów SFX.
