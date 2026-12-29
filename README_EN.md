> **Technical Wiki Documentation:** [docs/wiki/Home.md](docs/wiki/Home.md) | [Architecture](docs/wiki/Architecture.md) | [Codecs](docs/wiki/Codecs-and-Formats.md) | [Tools](docs/wiki/Tools-and-Pipeline.md) | [API Reference](docs/wiki/API-Reference.md)

[Polski](README.md) | [**English**](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v5.png)

# Amiga 1200 / THEA1200 Unified Vector Engine `v2.1.0`

**Universal bare-metal AGA player (`UNI_PLAY` `11 KB`, `8 699 B` M68k code: `V64P/C/L/Q/G` + `UMFL 4 bpl 24-bit` `640×480` + `R32L` `320×200` 32-col + true `14-bit` Paula `28 150 Hz`) and demo pack for Amiga 1200 / THEA1200.** (*malek69 & Gemini AI, 2026*)

> **Ecosystem split:** **`aura3d-aga-engine`** is the primary real-time 3D game engine, while **`amiga1200-vector-engine`** provides the lightweight **`UNI_PLAY`** module for cutscenes, intros/outros, and demoscene packs (IPC `"VECT"` compatible).

---

## Download — Release `v2.1.0` (`.zip`, unpacks to `32 MB` Bootable RDB `.hdf`)

**[→ Download from GitHub Releases `v2.1.0`](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v2.1.0)**

* **`VectorEngine_v2.1.0_Demos_THEA1200.zip`** — contains ready-to-use **`VectorEngine_v2.1.0_Demos_THEA1200.hdf`** (`32 MB`) + **`VectorEngine_v2.1.0_Demos_THEA1200.cfg`** (`2.6 KB`)
* **What's new in `v2.1.0` (verified on THEA1200):** true **`14-bit` Paula audio (`<base>.p14`, `28 150 Hz`)**, fixed **DMA double-buffering**, fixed **`50 FPS` A/V sync** in *Bad Apple!!* and *Median*, **atomic VBL page-flip (`vbl_swap_pending`)**, and **`UMFL 4 bpl` (`16`-col, tearing-free `24-bit` Copper palette `op=17`)**.
* Display mode aligned with *Astral Frontier: Solaris AGA* and *Aura3D* (**PAL HIRES LACE + `LOF`**, `BEAMCON0=$0020`, `FMODE=$0003`).
* **`DEMO_MENU`** with crisp `cp850-8x8` bitmap font, 16-color `192×120` thumbnails, `INFO` panel, and direct `dos.library Execute()` launching (`S/startup-sequence` = `DEMO_MENU`, zero external `C:Delete`).

### Demos included (`640×480 @ 50 FPS`)

| Bad Apple!! | Median | Intrinsic Gravity | Fluke Tribute | Fluke II 3D |
| :---: | :---: | :---: | :---: | :---: |
| ![Bad Apple!!](docs/preview.png) | ![Median](docs/preview_median.png) | ![Intrinsic Gravity](docs/preview_ig.png) | ![Fluke Tribute](screenshots/fluke1.png) | ![Fluke II 3D](screenshots/fluke2.png) |

| # | Demo | Author | Format | Size |
| :---: | :--- | :--- | :--- | :---: |
| 1 | **Bad Apple!!** | ZUN / Anira (Touhou) | `V64L` (2-col + `LZ4`, `14.1 kHz`) | `2.57 MB` |
| 2 | **Median** | Haujobb (1998) | `V64Q` (4-col dyn. palette + red sun) | `3.85 MB` |
| 3 | **Intrinsic Gravity** | Still (2014) | `V64Q` (vivid colors, motion VFR) | `9.70 MB` |
| 4 | **Fluke Tribute** | malek69 & Gemini (2026) | `16` colors 24-bit, stereo | `850 KB` |
| 5 | **Fluke II 3D** | malek69 & Gemini (2026) | `16` colors 24-bit, stereo | `648 KB` |

* **Controls:** Menu: `Arrows` / `Joystick`, `Enter` / `Fire` / `1–5` launch, `ESC` / `6` exit to AmigaDOS. Inside demo: `ESC` / `Fire` / `LMB` return to menu.

---

## Universal Player **`UNI_PLAY`** (`tools/demo_640p_src/uni_player.s`)

Single binary (`11 KB`, `8 699 B` M68k code) with format auto-detection (`UNI_PLAY DH0:<name>`):
* **`V64P` / `V64C` / `V64L` / `V64Q`** — `640×480 @ 50 FPS` vector engine (`2 bpl`, `dx/dy` delta, `LZ4 -9` blocks, dynamic Copper palette `op = -2`, motion-adaptive VFR).
* **`R32L`** — `320×200 @ 25 FPS` raster engine (`5 bpl`, **32-color PLANAR**, progressive, `LZ4 -9` directly into Chip RAM + inter-frame `XOR delta` with scene-locked palette).
* **`UMFL` / `UMF2`** — hybrid engine (`640×480`, `2` or `4 bpl` = `4/16` col., `24-bit` Copper palette `op=17`, `SPR0`, optional Copper gradient, `MV 1 px`, `VQ`, `GMC`, `UMF_VEC_C`, `UMF_WORM`, `LZ4 -9`).
* **Shared resources:** single `LZ4` decoder, shared Chip RAM buffer (`307 KB`), **`14-bit` Paula audio (`<base>.p14`, `28 150 Hz`)** + backward-compatible `<base>.pcm` (`14 075 Hz`), atomic VBL swap, and exit debouncing.

---

## Tools (`tools/`)

* **`tools/auto_pack_yt.py`** — **automatic YT/MP4 → `UNI_PLAY` pipeline**: downloads video, analyzes scenes (saturation, histogram, cuts, AGA color count), auto-selects the best engine (`V64Q` vectors vs `R32L` 32-col raster), and extracts `14 075 Hz` audio.
* **`tools/build_hero_640_sharp.py`** — `640×480 @ 25 FPS` → `UMFL 4 bpl` converter (`unsharp mask` + per-scene `24-bit` AGA Copper palette `op=17`).
* **`tools/vectorize_dynpal_640p.py`** — video → `V64Q` converter (4-color AGA, dynamic palette `op = -2`, VFR).
* **`tools/build_r32_movie.py`** — video → `R32L` converter (32-color PLANAR, scene-locked palette + `XOR delta`).
* **`tools/build_scenowy_hdf.py`** — `DEMO_MENU` & bootable RDB `.hdf` builder (`xdftool` + `rdbtool`).
* **`tools/v64c_to_v64l.py`** — block compressor `V64C → V64L` (`LZ4 -9`).

## Technical Docs

* [docs/wiki/Home.md](docs/wiki/Home.md) — full project Wiki (9 pages, 485 API symbols)
* [docs/CODECS.md](docs/CODECS.md) — byte-level specification for `UNI_PLAY` formats (`V64*`, `R32L`, `UMFL`/`UMF2`)
* [THEA1200_TECHNICAL_NOTES.md](THEA1200_TECHNICAL_NOTES.md) — THEA1200 hardware & config
* [WHDLOAD_AND_EMULATORS_NOTES.md](WHDLOAD_AND_EMULATORS_NOTES.md) — WHDLoad, Amiberry, FS-UAE, WinUAE
* [docs/AMIGA_THEA1200_GURU_BOOK.md](docs/AMIGA_THEA1200_GURU_BOOK.md) — AmigaOS HUNK, WHDLoad & THEA1200 rules
