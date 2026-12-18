[Polski](README.md) | [**English**](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v5.png)

# Amiga 1200 / THEA1200 Unified Vector Engine v2.0.3

**Bare-metal unified 3D AGA vector engine (Gouraud + Phong + 16-bit Z-Buffer + 3D Particles, `640×480` Non-Interlaced AGA @ 50 FPS (MC68040))** (*malek69 & Gemini AI, 2026*)

## Ready-to-Run Pack for Stock THEA1200 (Factory Firmware v1.0.0)

* **Download USB Pack (`.ZIP`):** [`THEA1200_Stock_v1.0.0_Demos_Pack.zip`](https://github.com) — 6 verified AGA demos (*Bad Apple!!*, *Median*, *Intrinsic Gravity*, *Fluke*, *Fluke 2*, *VectorEngine3D v2.0.3*) + `whdload_db_append.xml` entries for **out-of-the-box THEA1200 (factory firmware v1.0.0, no upgrade required)** and **AGS (`DH9:SHARED`)**.
* **Hardware Notes & Safe AGS Tuning:** [THEA1200_TECHNICAL_NOTES.md](THEA1200_TECHNICAL_NOTES.md)

## v2.0.3 Tech Demo Showcase & Download

**Native AGA `640×480` Non-Interlaced Mode (8 Bitplanes = 256 Colors)** • **Double Buffering (`AllocScreenBuffer` / `ChangeScreenBuffer`)** • **16-bit Z-Buffer** • **Interrupt-Free Paula DMA Audio (`28 kHz`) & 31-Sample `.MOD` (`50 Hz VBL`)**

* **THEA1200 / Amiga 1200 (`.LHA`):** [`VectorEngine3D_AGA_v2.0.3.lha`](https://github.com)
* **FS-UAE / WinUAE Auto-Boot (`.ZIP`):** [`VectorEngine3D_AGA_v2.0.3_FSUAE.zip`](https://github.com)

| 1. 3D Cyberspace Tunnel | 2. *Aether Falcon* 3-Ship Squadron | 3. *SD Lucifer* Destroyer (Gouraud + Phong) | 4. 3D Explosion in 16-bit Z-Buffer |
| :---: | :---: | :---: | :---: |
| <img src="docs/v2_01.png" width="210"> | <img src="docs/v2_02.png" width="210"> | <img src="docs/v2_03.png" width="210"> | <img src="docs/v2_04.png" width="210"> |

## Archived Showcase Demos (Releases v1.1.0 – v1.1.3)

| Median A1200 v1.1.1 | Bad Apple!! A1200 v1.1.0 | Intrinsic Gravity (Still) v1.1.2 |
| :---: | :---: | :---: |
| ![Median](docs/preview_median.png) | ![Bad Apple](docs/preview.png) | ![Intrinsic Gravity](docs/preview_ig.png) |
| **Standard `020` (`320x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**Hi-Res (`640x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060` (`640x512`):** [.LHA](https://github.com) · [.ZIP](https://github.com) | **Standard `020` (`320x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**Hi-Res (`640x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060` (`640x512`):** [.LHA](https://github.com) · [.ZIP](https://github.com) | **Standard `020` (`320x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**Hi-Res (`640x256`):** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060` (`640x512`):** [.LHA](https://github.com) · [.ZIP](https://github.com) |

| Fluke Tribute v1.1.3 | FLUKE II — The Sequel v1.1.3 |
| :---: | :---: |
| ![Fluke Tribute](screenshots/fluke1.png) | ![FLUKE II](screenshots/fluke2.png) |
| **Standard `020`:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**THEA1200:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060`:** [.LHA](https://github.com) · [.ZIP](https://github.com) | **Standard `020`:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**THEA1200:** [.LHA](https://github.com) · [.ZIP](https://github.com)<br>**`MC68060`:** [.LHA](https://github.com) · [.ZIP](https://github.com) |

## Engine Architecture & Modules `v2.0.3` (`src/`)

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
* **`tools/build_v203.py` & `tools/publish_thea1200_pack.py`** — automated `.lha` / `.zip` release builder and stock **THEA1200 (v1.0.0)** USB packager.
* **`tools/audio_conv.py` & `tools/mod_synth.py`** — PCM audio converter and 4-channel ProTracker `.MOD` / SFX synthesizer.
