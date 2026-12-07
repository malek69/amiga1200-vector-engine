<p align="right"><a href="CHANGELOG.md">Polski</a> | <strong>English</strong> | <a href="README_EN.md">README</a></p>

# Changelog — A1200 Vector Engine

## v2.0.0 — Unified 3D AGA Vector Engine: Gouraud + Phong, Z-Buffer, 3D Particles & Hi-Res (2026-12-07)
- **Unified 3D Core (`src/vector_engine_unified.i`):** consolidated legacy 2D rasterizers into a single 3D AGA pipeline featuring `16.16` smooth Gouraud shading, Phong specular highlights, 16-bit Z-buffering (`zbuf_3d`), and *Z-near* clipping.
- **Full 3D Kinematics & Effects:** 3-axis Euler XYZ rotation (`Pitch/Yaw/Roll`), 3D camera transforms, dynamic explosion point-light boost, 64 3D Z-buffered particles, and spinning 3D armor debris (`vec_draw_3d_debris`).
- **Data-Driven Cutscene Timeline (`vec_play_cutscene`) & Palette Fade (`vec_set_fade_level`):** shot-table cutscene sequencer with smooth 24-bit 256-color AGA palette fade-in/out and VBL-locked buffer swapping (`swap_ready`).
- **`320×256` @ 50 FPS & `640×256` AGA Hi-Res Modes:** defaults to `320×256` @ 50.00 FPS PAL and switches to native `640×256` AGA Hi-Res via CLI argument (`VectorEngine3D HIRES`) or `"VECT"` IPC flag.
- **Unified CLI Tooling (`tools/vec_cli.py`) & Repository Cleanup:** Blender `.OBJ` to watertight Gouraud `.i` and binary `.hp3d` (32 KB `disk_loader.i`) converter, automated `.lha` / `_FSUAE.zip` packaging, and preservation of all released demos (*Median*, *Bad Apple!!*, *Intrinsic Gravity*, *Fluke Tribute*, *FLUKE II*) as frozen legacy releases.

## v1.3.0 — Real-Time 3D Vector Pipeline, Tactical Briefing HUD, Paula SFX & Blender OBJ2VEC (2026-12-05)

- **Native Real-Time 3D Vector Pipeline (`50.00 FPS PAL`):** 3×3 fixed-point rotation matrices (`src/math3d.i`), 3D near-plane polygon clipping (`src/clipper3d.i`), Painter's Algorithm depth sorting (`src/depth_sort.i`), directional dot-product shading (`src/lighting3d.i`), and flicker-free Fast-RAM to Chip-RAM planar rasterizer (`src/fast_planar.i`).
- **Multi-Object 3D Scenes & 3D Starfield (`src/planar_stars.i`):** simultaneous rendering of *Ether Core* station and ships (*Vespera Interceptor* / *Leviathan*) over a 64-star 3D field.
- **Tactical Briefing HUD, Copper Raster & Paula SFX (`src/hud_text.i`, `src/paula_sfx.i`, `src/gfx_engine.i`):** zero-CPU multi-color Copper bars, `8×8` teleprinter text effect with Paula DMA telemetry clicks, and `[1]` / `[2]` mission choice returned to **Aura 3D** via `IPC_CHOICE_OUT`.
- **AmigaDOS Streaming Loader (`src/disk_loader.i`) & Blender Converter (`tools/blender_obj2vec.py`):** safe disk loading of binary `.vec` meshes without interrupting playback and OBJ-to-VEC export (`--bin`).

## v1.2.0 — Universal Toolchain, Procedural 3D, `.MOD`/PCM + SFX Audio & IPC (2026-11-29)

| <img src="screenshots/vector_studio.png" width="540"> |
|:---:|
| **Amiga 1200 Vector Studio (`HI` + `COLOR`) — 3D Generator, Narrator & `.MOD`/SFX Audio (`v1.2.0`)** |

- **Procedural 3D Object Generators (`tools/proc_3d_gen.py`):** on-the-fly synthesis of custom 3D extruded text, `Torus Knot (p,q)` sculptures, twisted crystals, wave terrain meshes, and seeded AGA palettes.

- **Bidirectional Inter-Engine IPC Protocol (`src/engine_ipc.i`):** standardized 64-byte `EngineIPCBlock` (`VECT`) in Fast RAM enabling external engines to invoke either the **`hi`** or **`color`** vector pipeline with shared buffers, continuous `.MOD` handoff, and returned player choices (`IPC_CHOICE_OUT`).
- **ProTracker `.MOD` + Priority SFX (`src/pt_mod_sfx.i`) & Universal Audio Router (`tools/audio_conv.py`, `tools/mod_synth.py`):** supports any input audio file (`.mod`, `.mp3`, `.wav`, `.ogg`, `.flac`, `.iff`, `.raw`), priority SFX on `AUD3`, smooth volume fades, and a built-in procedural `.MOD` + SFX synthesizer.
- **Cinematic Narrator & Universal Vector Studio (`src/narrator_fx.i`, `tools/vector_studio.py`, `tools/build_eon_demo.py`):** smooth sliding Letterbox bars (`0 <-> 24 px`), animated portrait, typewriter dialogue, and local web studio for live preview and `.lha` / `_FSUAE.zip` / `.i` export.

---

## v1.1.3 — New *Eon* C2P + Copper Graphics Mode, Fluke Tribute & FLUKE II (2026-11-28)

| <img src="screenshots/fluke1.png" width="280"> | <img src="screenshots/fluke2.png" width="280"> |
|:---:|:---:|
| **Fluke Tribute — 50 FPS PAL AGA Stereo** | **FLUKE II — The Sequel — 50 FPS PAL AGA Stereo** |

- **New Chunky-to-Planar Graphics Mode (*Eon* C2P + Dynamic Copper, `src/c2p_chunky.i`, `src/fast_clear.i`, `src/eon_poly_player.i`):** a second full rendering pipeline alongside Planar + Blitter AA, rendering contour-free 256-color AGA N-gon polygons via background-skipping `Zero-Skip C2P` paired with VBL-switched multi-band Copper raster gradients (0% CPU overhead), locking `50.00 FPS PAL` even on stock `68020` and `THEA1200`.
- **New Showcase Demos: *Fluke Tribute* (`tools/build_fluke_demo.py`) & *FLUKE II — The Sequel* (`tools/build_fluke2_demo.py`):** two multi-act demoscene productions built on the new graphics mode with hardware **Paula DMA Stereo** across all 3 target profiles (`020`, `THEA1200`, `060`).
- *Note: Earlier releases (**Intrinsic Gravity** `v1.1.2`, **Median A1200** `v1.1.1`, **Bad Apple!! A1200** `v1.1.0`) use the Planar + Blitter AA graphics mode.*

---

## v1.1.2 — Intrinsic Gravity (Still), `--crisp-opart` & `--anti-flicker` (2026-11-27)

| <img src="docs/preview_ig.png" width="280"> |
|:---:|
| **Intrinsic Gravity (Still — `pixtur` & `Hoffman`) — 50 FPS PAL (`--crisp-opart`)** |

- **New Showcase Demo: *Intrinsic Gravity* (Still — `pixtur` & `Hoffman`, 2014):** full 50 FPS PAL op-art vector port across all 3 hardware profiles (`020 + Blitter AA`, `THEA1200 HiRes 640×256`, `060 Interlace 640×512`).
- **`--crisp-opart` Mode & `--anti-flicker` Filter (`tools/build_demo.py`, `tools/profile_patch.py`):** raised vertex budget to `2,400` (`THEA1200`) / `3,200` (`060`), disabled median blur for razor-sharp geometry, and filtered 1- and 2-frame strobe flashes.
- *Note: **Median A1200** (`v1.1.1`) and **Bad Apple!! A1200** (`v1.1.0`) remain on their original engine releases.*

---

## v1.1.1 — Eon (TBL) Cutscenes & Native MC68060 (2026-11-25)

- ***Eon* (TBL) Rotoscoped Scene Module (`src/eon_poly_player.i`):** contour-free multi-tone 256-color AGA N-gon polygon player (`af_play_eon_scene`) ported from *Aether Falcon: Vanguard*.
- **Native MC68060 Support (`src/whdload_slave.s`, `tools/build_demo.py`, `tools/build_median.py`):** `$0026` WHDLoad flags, **7.5 MB Fast RAM** (`$00780000`), 32-bit **`CACR = $A0808000`**, and `-DM68060` compilation flag for `060` profiles.
- ***Median A1200 v1.1.1* Release:** 3 hardware profiles (`020 + Blitter AA`, `THEA1200 HiRes 640×256`, `060 Interlace 640×512`).

---

## v1.1.0 — Three Target Profiles & AGA Blitter AA 320×256 (2026-11-24)

- **Three Target Profiles (`--profile`):** `standard` (`320×256 AGA + Blitter AA` for stock A1200 and RetroArch Android), `thea1200` (`640×256 AGA Hi-Res + Fast-RAM movem.l`), `060` (`640×512 AGA Interlace 1:1` + `14.6–16.5 kHz` PCM).
- **Native AGA + Blitter AA `320×256` (`BPLCON0 = $A200`, `DDFSTRT = $0028`, `DDFSTOP = $00B8`, `FMODE = $0003`):** 2× horizontal vector sharpness at `50.00 FPS PAL` with unrolled `movem.l` (`48 B/iter`) Fast-to-Chip RAM bursts.
- **WHDLoad / Amiberry / THEA1200 Compatibility:** fallback `S/startup-sequence` in `.lha`, `$0026` flags, full `LOF` field sync, and exit via Fire on Joystick Port 2 (`$BFE001` bit 7) alongside LMB and `ESC`.
- ***Bad Apple!! A1200 v1.1.0* Release:** pre-compiled `320×256` / `640×256` / `640×512` vector streams across all 3 profiles.

---

## v1.0.1 (2026-11-23)

- Added auto-booting `*_FSUAE.zip` archives with `S/startup-sequence` and hardware compatibility matrix.

---

## v1.0.0 (2026-11-22)

- Initial release of the bare-metal M68020+ / AGA vector engine (`320×256 @ 50 FPS`) with WHDLoad Slave v17.
