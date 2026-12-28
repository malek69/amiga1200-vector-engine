> **Technical Wiki Documentation:** [docs/wiki/Home.md](docs/wiki/Home.md) | [Architecture](docs/wiki/Architecture.md) | [Modules](docs/wiki/Modules.md) | [API Reference](docs/wiki/API-Reference.md)

[Polski](README.md) | [**English**](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v5.png)

# Amiga 1200 / THEA1200 Unified Vector Engine v2.0.9

**Universal bare-metal AGA vector + raster engine (`UNI_PLAY` `5.3 KB`: `V64P/C/L/Q` `640×480 @ 50 FPS` + `R32L` `320×200 @ 25 FPS` 32-col PLANAR) and 3D core (Gouraud + Phong + 16-bit Z-Buffer + 3D Particles)** (*malek69 & Gemini AI, 2026*)

> **Part of the Aura3D ecosystem (together with *AuraStudio-IDE*)** — works both as an integrated 3D backend for *Aura3D* games and tools (via the bidirectional `"VECT"` IPC protocol) and as a **fully standalone, self-contained AGA vector engine**.

## Ready-to-Run AGA Demos Pack for THEA1200 (Firmware v1.0.5) & FS-UAE

* **THEA1200 v1.0.5 USB Pack (`.LHA`):** [`THEA1200_Stock_v1.0.5_Demos_Pack.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) — **5 hardware-verified AGA demos** (*Bad Apple!! 640×480*, *Median 640×480*, *Intrinsic Gravity 640×480*, *Fluke*, *Fluke 2*) + `whdload_db_append.xml` (SHA-1) for **THEA1200 (firmware v1.0.5+)** and **AGS (`DH9:SHARED`)**.
* **FS-UAE / WinUAE Pack (`.ZIP`):** [`THEA1200_FSUAE_v1.0.5_Demos_Pack.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip) — auto-booting hard-drive archives (with `S/startup-sequence`) for Kickstart 3.1 + AGA.
* **THEA1200 v1.0.5 Technical Notes & USB Setup:** [THEA1200_TECHNICAL_NOTES.md](THEA1200_TECHNICAL_NOTES.md)
* **WHDLoad (.SLAVE/.LHA) & Emulators Guide (Amiberry, FS-UAE, WinUAE, RetroArch PUAE):** [WHDLOAD_AND_EMULATORS_NOTES.md](WHDLOAD_AND_EMULATORS_NOTES.md)


## AGA Showcase Demos (`640×480` Non-Interlaced & `320×256`)

| Median A1200 v1.1.1 | Bad Apple!! A1200 v1.1.0 | Intrinsic Gravity (Still) v1.1.2 |
| :---: | :---: | :---: |
| ![Median](docs/preview_median.png) | ![Bad Apple](docs/preview.png) | ![Intrinsic Gravity](docs/preview_ig.png) |
| **THEA1200 (`640×480` Non-Interlaced AGA):** [THEA1200 v1.0.5 Pack (.LHA)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [FS-UAE (.ZIP)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**Archive v1.1.0 (`320x256` / `640x256` / `640x512`):** [Releases v1.1.0](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v1.1.0) | **THEA1200 (`640×480` Non-Interlaced AGA):** [THEA1200 v1.0.5 Pack (.LHA)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [FS-UAE (.ZIP)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**Archive v1.1.0 (`320x256` / `640x256` / `640x512`):** [Releases v1.1.0](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v1.1.0) | **THEA1200 (`640×480` Non-Interlaced AGA):** [THEA1200 v1.0.5 Pack (.LHA)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [FS-UAE (.ZIP)](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**Archive v1.1.0 (`320x256` / `640x256` / `640x512`):** [Releases v1.1.0](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v1.1.0) |

| Fluke Tribute v1.1.3 | FLUKE II — The Sequel v1.1.3 |
| :---: | :---: |
| ![Fluke Tribute](screenshots/fluke1.png) | ![FLUKE II](screenshots/fluke2.png) |
| **Standard `020`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_020.zip)<br>**THEA1200 / FS-UAE (v1.0.5):** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**`MC68060`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/FlukeA1200_AGA_060.zip) | **Standard `020`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_020.zip)<br>**THEA1200 / FS-UAE (v1.0.5):** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_FSUAE_v1.0.5_Demos_Pack.zip)<br>**`MC68060`:** [.LHA](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060.lha) · [.ZIP](https://github.com/malek69/amiga1200-vector-engine/releases/download/v1.1.3/Fluke2_AGA_060.zip) |

## v2.0.4 Tech Demo Showcase & Download

**Native AGA `640×480` Non-Interlaced Mode (8 Bitplanes = 256 Colors)** • **Double Buffering (`AllocScreenBuffer` / `ChangeScreenBuffer`)** • **16-bit Z-Buffer** • **Interrupt-Free Paula DMA Audio (`28 kHz`) & 31-Sample `.MOD` (`50 Hz VBL`)**

* **THEA1200 / Amiga 1200 (`.LHA`):** `VectorEngine3D_AGA_v2.0.4.lha` *(WIP — coming soon)*
* **FS-UAE / WinUAE Auto-Boot (`.ZIP`):** [`VectorEngine3D_AGA_v2.0.3_FSUAE.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/v2.0.3/VectorEngine3D_AGA_v2.0.3_FSUAE.zip)

| 1. 3D Cyberspace Tunnel | 2. *Aether Falcon* 3-Ship Squadron | 3. *SD Lucifer* Destroyer (Gouraud + Phong) | 4. 3D Explosion in 16-bit Z-Buffer |
| :---: | :---: | :---: | :---: |
| <img src="docs/v2_01.png" width="210"> | <img src="docs/v2_02.png" width="210"> | <img src="docs/v2_03.png" width="210"> | <img src="docs/v2_04.png" width="210"> |

## Engine Architecture & Modules `v2.0.4` (`src/`)

| Module | Role | Hardware Mechanisms & Algorithms |
| :--- | :--- | :--- |
| **`main.s`** | Main 50 Hz PAL Loop & CLI | VBL sync (`swap_ready`), `640×480` Non-Interlaced AGA setup, Z-Buffer clear, and `"VECT"` IPC handler |
| **`vector_engine_unified.i`** | Unified 3D AGA Core | `16.16` Gouraud shading + Phong specular highlights, 16-bit Z-Buffer (`zbuf_3d`), Z-near clipping, 3D camera, 64 3D particles, and cutscene timeline player (`vec_play_cutscene`) |
| **`hp_meshes.i`** | High-Poly 3D Meshes | Multi-segment 3D models with averaged vertex normals (*Coriolis*, *SD Lucifer*, *Aether Falcon Mk.II*) |
| **`gfx_engine.i`** | AGA Hardware, Copper & Fade | System takeover (`sys_takeover`), VBL double-buffering, and smooth 24-bit 256-color palette fade |
| **`c2p_chunky.i` & `fast_clear.i`** | Superscalar AGA C2P | 256-color Chunky-to-Planar conversion (`c2p_640x480_to_aga`) and unrolled Fast RAM frame clearing |
| **`paula_hal.i` / `paula_mixer.i`** | Paula DMA Audio (`28 kHz`) | Double-buffered `28 kHz` Chip RAM DMA synced via `INTREQR`, `.MOD` player, and SFX channels |
| **`engine_ipc.i` & `disk_loader.i`** | IPC `"VECT"` & Loader | Bidirectional `ABI v2.0` game integration protocol and streaming `.hp3d` / `.vec` disk loader |
| **`whdload_slave.s`** | WHDLoad v17 Slave | Kickstart-free boot (`ws_KickSize=0`, `resload_FlushCache`, `-no-opt`) |

## CLI Tools (`tools/`)

* **`tools/vec_cli.py`** — engine build CLI (`build`), Blender `.obj` to Gouraud `.i` / `.hp3d` converter (`obj`), and mesh generator (`gen-meshes`).
* **`tools/build_v203.py` & `tools/publish_thea1200_pack.py`** — automated `.lha` / `.zip` release builder and stock **THEA1200 (v1.0.5)** USB packager.
* **`tools/audio_conv.py` & `tools/mod_synth.py`** — PCM audio converter and 4-channel ProTracker `.MOD` / SFX synthesizer.
