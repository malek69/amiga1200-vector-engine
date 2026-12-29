## v2.1.0 — 2026-12-29 (True `14-bit` Paula `28 150 Hz`, Atomic VBL Swap, `UMFL 4 bpl 24-bit`, *Bad Apple!!* / *Median* Audio Fix)

* **True `14-bit` Paula audio (`<base>.p14`, `28 150 Hz`) in [`UNI_PLAY`](tools/demo_640p_src/uni_player.s):** auto-detects `<base>.p14` (hardware pairing `AUD0+AUD3` = L, `AUD1+AUD2` = R, `vol=64` + `vol=1`, `DMACON=$820f`) with full backward compatibility for `<base>.pcm` (`8-bit 14 075 Hz`).
* **Fixed Paula DMA double-buffering (`setup_paula_stream` / `poll_paula_dma`):** stopped overwriting the active queued buffer (no clicks or silent dropouts).
* **Fixed `50 FPS` A/V sync:** cleared erroneous `0x08` (`25 FPS`) header flag in `badapple.v64` (`219.5 s == 219.5 s`) and `median.v64` (`129.8 s == 129.9 s`) — music now plays cleanly all the way to the end.
* **Atomic VBL page-flip (`vbl_swap_pending`):** swaps `v_disp_bpl1..4 ↔ draw_bpl1..4` exclusively at VBL start (zero tearing during fast motion).
* **Hybrid `UMFL` engine (`4 bpl`, `16` colors, `640×480`):** merged `V64G` opcodes (`op=12` 60-band Copper gradient, `op=13/14` `SPR0`, `op=15` `pal24`, `op=16` `UMF_PAL16`, `op=17` tearing-free `24-bit` AGA Copper palette `LOCT=0/1`) and fixed `ensure_bytes` limit (`STREAM_BUF_SZ - 65536`, eliminates Guru `0000 0006`).
* **Verified on THEA1200 hardware:** *Bad Apple!!*, *Median*, *Intrinsic Gravity*, *Fluke Tribute*, *Fluke II 3D*, and *HERO* (`640×480` `16`-col `24-bit` AGA + `14-bit` audio) all pass.
* **New encoders:** `tools/build_hero_640_sharp.py` (`unsharp mask` + per-scene `24-bit` AGA palette) and `tools/build_hero_hybrid_umfl.py`.

## v2.0.9 — 2026-12-28 (Universal Player `UNI_PLAY`, Dynamic Palette `V64Q`, 32-col `R32L` Raster & `VectorPlayer_640_THEA1200.hdf`)

* **Universal player [`UNI_PLAY`](tools/demo_640p_src/uni_player.s) (`5.3 KB`):** single binary with format auto-detection combining the `640×480 @ 50 FPS` vector engine (`V64P/C/L/Q`) and `320×200 @ 25 FPS` raster engine (`R32L`, 32-color PLANAR + `LZ4` directly into Chip RAM, zero C2P), sharing Paula DMA `14.075 kHz` audio and exit debouncing (`Fire`/`LMB`/`ESC`).
* **`V64Q` format (Delta + `LZ4 -9` + dynamic Copper palette `op = -2` + motion-adaptive VFR):** `tools/vectorize_dynpal_640p.py` dynamically switches 4-color AGA palettes per scene (e.g. grayscale + red sun in *Median*, vivid ending in *Intrinsic Gravity*).
* **`R32L` format (`tools/build_r32_movie.py`):** 5-bitplane (32-color) planar frames compressed with `LZ4 -9` and inter-frame **XOR delta** (`frame ^ prev_frame`) for dramatically smaller 2D animations (*HERO — Blender Studio*).
* **`Astral Frontier v2.0.9` mode for THEA1200 (`gfx_astral_2bpl.i` / `gfx_astral_4bpl.i`):** standard PAL HIRES LACE + `LOF` (`BEAMCON0=$0020`, `FMODE=$0003`) — zero stripes on Amiberry Lite 5.8.10.
* **`DEMO_MENU` v3.0 (`tools/build_scenowy_hdf.py`):** crisp `cp850-8x8` bitmap font, 16-color `192×120` thumbnails, `INFO`/credits panel, and direct `dos.library Execute()` launching (`S/startup-sequence` = `DEMO_MENU`, zero external `C:Delete`).

## v2.0.4 — 2026-12-26 (Wiki Standard & Bare-Metal THEA1200 Alignment)

* **Docs & Wiki:** added `docs/wiki/Home.md` links to `README.md` and `README_EN.md` and refreshed Wiki for full alignment with `AuraStudio-IDE` / `Aura3D v2.0.4` / *Astral Frontier v2.0.4*.

![Logo](docs/engine_logo_v5.png)

<p align="right"><strong>Polski</strong> | <a href="CHANGELOG_EN.md">English</a> | <a href="README.md">README</a></p>

# Changelog — A1200 Vector Engine

## THEA1200 Firmware v1.0.5 Pack & Clean v2.0.3 Engine Freeze (2026-12-20)
* **5 Verified AGA Demos Pack (`thea1200-stock-v1.0.5-pack`):** published `THEA1200_Stock_v1.0.5_Demos_Pack.zip` (*Bad Apple!! 640×480*, *Median 640×480*, *Intrinsic Gravity 640×480*, *Fluke*, *Fluke 2*) with SHA-1 `whdload_db_append.xml` entries (`68040 JIT` / `68020` profiles) plus `THEA1200_FSUAE_v1.0.5_Demos_Pack.zip` for emulators.
* **Clean `VectorEngine3D v2.0.3` Source Freeze:** restored and locked production 3D engine sources (`src/` + `build/VectorEngine3D`) as part of the **Aura3D** ecosystem (3D tech demo `.lha` marked as WIP).
* **THEA1200 v1.0.5 Technical Documentation:** updated `THEA1200_TECHNICAL_NOTES.md`, `README.md`, and `README_EN.md` with step-by-step USB setup notes and direct links to Retro Games Ltd. and Amiberry resources.

## THEA1200 Stock v1.0.0 Pack & v2.0.3 (2026-12-18)
- Added 6-demo AGA USB pack for stock THEA1200 v1.0.0 and AGS.
- Updated VectorEngine3D v2.0.3 WHDLoad slave and hardware notes.

## v2.0.3 — Clean Vector Core (0 Game Symbols), Shared HAL/IPC & Interrupt-Free Paula DMA Audio (2026-12-15)
* **100% Vector Core Isolation (`src/vector_engine_unified.i`):** separated all game-specific meshes and cutscenes into the application layer (`0` `fs2_*` symbols in the engine core).
* **Shared HAL/IPC with `aura3d-aga-engine` (`ABI v2.0`):** full hardware layer compatibility for `640×480 Non-Interlaced AGA` (`gfx_engine.i`, `c2p_chunky.i`, `fast_clear.i`, `thea1200_hw.i`, `engine_ipc.i`, `disk_loader.i`).
* **Interrupt-Free Paula DMA Audio Subsystem (`src/paula_hal.i` + `src/paula_mixer.i`):** `28 kHz` double-buffered DMA with `INTREQR` hardware polling (`8192 B` per half-buffer) without Level 4 IRQ conflicts.

## v2.0.0 — Native 3D AGA Vector Engine: 640×480 Non-Interlaced (256 Colors), 16-bit Z-Buffer & Paula Audio (2026-12-09)

* **Native AGA `640×480` Non-Interlaced Mode (8 bitplanes = 256 colors):** hardware double-buffering (`AllocScreenBuffer` / `ChangeScreenBuffer` + `WaitTOF`), 24-bit `LoadRGB32()` palette, and 32-bit `c2p_640x480_to_aga` converter.
* **4-Act 3D Tech Demo Showcase:** 3D Cyber-Space Tunnel with *Aether Falcon Mk.II* escort, 3-ship squadron formation flyby, *SD Lucifer* battleship (Gouraud + Phong), and 3D explosion with 64 particles & 16 spinning debris shards in 16-bit Z-Buffer (`zbuf_3d`).
* **Universal Paula DMA Audio (`50 Hz VBL`):** MP3 / OGG / WAV / FLAC → 8-bit PCM converter (`tools/audio_conv.py`), streaming PCM + SFX, and 31-sample ProTracker `.MOD` (`M.K.`) player running in `INTB_VERTB` interrupt.

| 1. 3D Cyber-Space Tunnel | 2. 3-Ship Squadron | 3. *SD Lucifer* Battleship | 4. 3D Explosion (Z-Buffer) |
| :---: | :---: | :---: | :---: |
| <img src="docs/v2_01.png" width="180"> | <img src="docs/v2_02.png" width="180"> | <img src="docs/v2_03.png" width="180"> | <img src="docs/v2_04.png" width="180"> |

| Bad Apple!! | Median | Intrinsic Gravity | Fluke 1 & 2 |
| :---: | :---: | :---: | :---: |
| ![](docs/preview.png) | ![](docs/preview_median.png) | ![](docs/preview_ig.png) | ![](screenshots/fluke1.png) ![](screenshots/fluke2.png) |

## v1.3.0 — Natywny Silnik Wektorowy 3D w Czasie Rzeczywistym, HUD Odprawy, Paula SFX i Blender OBJ2VEC (2026-12-05)

- **Pełny potok wektorowy 3D w czasie rzeczywistym (`50.00 FPS PAL`):** macierze obrotu 3×3 (`src/math3d.i`), obcinanie wielokątów *near-plane* (`src/clipper3d.i`), sortowanie głębi *Painter's Algorithm* (`src/depth_sort.i`), dynamiczne oświetlenie kierunkowe *dot-product* (`src/lighting3d.i`) oraz bezmigotaniowy rasteryzer planarny Fast RAM → Chip RAM (`src/fast_planar.i`).
- **Wielobiektowe sceny 3D i pole gwiazd (`src/planar_stars.i`):** jednoczesne renderowanie stacji *Ether Core* i statków (*Vespera Interceptor* / *Leviathan*) na tle 64 gwiazd 3D z dwustopniową jasnością.
- **Taktyczny HUD odprawy, Copper i Paula SFX (`src/hud_text.i`, `src/paula_sfx.i`, `src/gfx_engine.i`):** wielobarwne paski Coppera przy 0% obciążenia CPU, czcionka `8×8` z efektem dalekopisu, impulsy telegrafu Paula DMA oraz wybór opcji `[1]` / `[2]` zwracany do **Aura 3D** przez `IPC_CHOICE_OUT`.
- **Strumieniowy loader AmigaDOS (`src/disk_loader.i`) i konwerter Blendera (`tools/blender_obj2vec.py`):** bezpieczny odczyt binarnych modeli `.vec` z dysku bez przerywania animacji oraz eksport modeli `.obj` do tablic `.i` i plików binarnych `.vec` (`--bin`).

## v1.2.0 — Uniwersalne Narzędzia, Proceduralne 3D, Audio `.MOD`/PCM + SFX oraz IPC (2026-11-29)

| <img src="screenshots/vector_studio.png" width="540"> |
|:---:|
| **Amiga 1200 Vector Studio (`HI` + `COLOR`) — Generator 3D, Narrator & Audio `.MOD`/SFX (`v1.2.0`)** |

- **Proceduralne generatory obiektów 3D (`tools/proc_3d_gen.py`):** synteza własnych bryłowych napisów 3D, węzłów `Torus Knot (p,q)`, kryształów z twistem, falującego terenu 3D oraz palet AGA z ziarna.

- **Dwukierunkowy protokół komunikacji międzysilnikowej (`src/engine_ipc.i`):** standardowy 64-bajtowy blok `EngineIPCBlock` (`VECT`) w Fast RAM umożliwiający wywoływanie silnika wektorowego (w trybie **`hi`** lub **`color`**) z dowolnego zewnętrznego silnika z bezszwowym przekazaniem buforów, muzyki i zwrotem decyzji gracza (`IPC_CHOICE_OUT`).
- **Odtwarzacz ProTracker `.MOD` + priorytetowy SFX (`src/pt_mod_sfx.i`) oraz uniwersalny router audio (`tools/audio_conv.py`, `tools/mod_synth.py`):** obsługa dowolnych plików dźwiękowych (`.mod`, `.mp3`, `.wav`, `.ogg`, `.flac`, `.iff`, `.raw`), kanału SFX na `AUD3`, płynnego *fade-in/fade-out* oraz wbudowanego generatora `.MOD` i sampli SFX.
- **Kinowy Narrator & Uniwersalne Studio (`src/narrator_fx.i`, `tools/vector_studio.py`, `tools/build_eon_demo.py`):** płynny wjazd/wyjazd pasów Letterbox (`0 <-> 24 px`), animowany portret, tekst *typewriter* oraz webowe studio podglądu i eksportu (`.lha`, `_FSUAE.zip`, `.i`).

---

## v1.1.3 — Nowy tryb graficzny *Eon* C2P + Copper, Fluke Tribute & FLUKE II (2026-11-28)

| <img src="screenshots/fluke1.png" width="280"> | <img src="screenshots/fluke2.png" width="280"> |
|:---:|:---:|
| **Fluke Tribute — 50 FPS PAL AGA Stereo** | **FLUKE II — The Sequel — 50 FPS PAL AGA Stereo** |

- **Nowy tryb graficzny Chunky-to-Planar (*Eon* C2P + dynamiczny Copper, `src/c2p_chunky.i`, `src/fast_clear.i`, `src/eon_poly_player.i`):** drugi, obok trybu planarnego z Blitter AA, potok renderowania bezkonturowych wielokątów N-gon w 256 kolorach AGA z pomijaniem bloków pustego tła (`Zero-Skip C2P`) oraz przełączanym w VBL wielobarwnym rastrem Coppera w tle (0% narzutu CPU), utrzymujący `50.00 FPS PAL` również na bazowym `68020` i `THEA1200`.
- **Nowe dema pokazowe: *Fluke Tribute* (`tools/build_fluke_demo.py`) oraz *FLUKE II — The Sequel* (`tools/build_fluke2_demo.py`):** dwie wieloaktowe produkcje demoscenowe wykorzystujące nowy tryb graficzny i sprzętowe **Stereo Paula DMA** dla wszystkich 3 obozów (`020`, `THEA1200`, `060`).
- *Uwaga: Wcześniejsze produkcje (**Intrinsic Gravity** `v1.1.2`, **Median A1200** `v1.1.1`, **Bad Apple!! A1200** `v1.1.0`) korzystają z trybu planarnego z Blitter AA.*

---

## v1.1.2 — Intrinsic Gravity (Still), `--crisp-opart` & `--anti-flicker` (2026-11-27)

| <img src="docs/preview_ig.png" width="280"> |
|:---:|
| **Intrinsic Gravity (Still — `pixtur` & `Hoffman`) — 50 FPS PAL (`--crisp-opart`)** |

- **Nowe demo pokazowe: *Intrinsic Gravity* (Still — `pixtur` & `Hoffman`, 2014):** pełna adaptacja op-art wektorowego w 50 FPS PAL dla wszystkich 3 obozów (`020 + Blitter AA`, `THEA1200 HiRes 640×256`, `060 Interlace 640×512`).
- **Tryb `--crisp-opart` i filtr `--anti-flicker` (`tools/build_demo.py`, `tools/profile_patch.py`):** zwiększono limit wierzchołków na klatkę do `2400` (`THEA1200`) / `3200` (`060`), wyłączono rozmywanie krawędzi dla czystej geometrii oraz odfiltrowano 1- i 2-klatkowe błyski stroboskopowe.
- *Uwaga: Dema **Median A1200** (`v1.1.1`) oraz **Bad Apple!! A1200** (`v1.1.0`) pozostają na swoich oryginalnych wydaniach silnika.*

---

## v1.1.1 — Eon (TBL) Cutscenes & Native MC68060 (2026-11-25)

- **Moduł scen rotoskopowych *Eon* (TBL) (`src/eon_poly_player.i`):** bezkonturowy odtwarzacz wielotonowych wielokątów N-gon w 256 kolorach AGA (`af_play_eon_scene`) przeniesiony z gry *Aether Falcon: Vanguard*.
- **Natywna obsługa MC68060 (`src/whdload_slave.s`, `tools/build_demo.py`, `tools/build_median.py`):** flaga WHDLoad `$0026`, **7.5 MB Fast RAM** (`$00780000`), 32-bitowy rejestr **`CACR = $A0808000`** oraz flaga kompilacji `-DM68060` dla profili `060`.
- **Wydanie *Median A1200 v1.1.1*:** 3 profile sprzętowe (`020 + Blitter AA`, `THEA1200 HiRes 640×256`, `060 Interlace 640×512`).

---

## v1.1.0 — Three Target Profiles & AGA Blitter AA 320×256 (2026-11-24)

- **Trzy obozy wydawnicze (`--profile`):** `standard` (`320×256 AGA + Blitter AA` dla bazowej A1200 i RetroArch Android), `thea1200` (`640×256 AGA Hi-Res + Fast-RAM movem.l`), `060` (`640×512 AGA Interlace 1:1` + `14.6–16.5 kHz` PCM).
- **Natywny tryb AGA + Blitter AA `320×256` (`BPLCON0 = $A200`, `DDFSTRT = $0028`, `DDFSTOP = $00B8`, `FMODE = $0003`):** 2× wyższa ostrość pozioma wektorów przy `50.00 FPS PAL` oraz szybki transfer `movem.l` (`48 B/iter`) z Fast RAM do Chip RAM.
- **Kompatybilność WHDLoad / Amiberry / THEA1200:** zapasowy `S/startup-sequence` w `.lha`, flaga `$0026`, pełna synchronizacja pól `LOF` oraz wyjście przyciskiem Fire na Joystick Port 2 (`$BFE001` bit 7) obok LPM i `ESC`.
- **Wydanie *Bad Apple!! A1200 v1.1.0*:** przeliczone wektory `320×256` / `640×256` / `640×512` dla wszystkich 3 obozów.

---

## v1.0.1 (2026-11-23)

- Dodanie archiwów `*_FSUAE.zip` z auto-bootem `S/startup-sequence` oraz matrycy kompatybilności.

---

## v1.0.0 (2026-11-22)

- Pierwsze wydanie silnika wektorowego M68020+ / AGA (`320×256 @ 50 FPS`) z WHDLoad Slave v17.

---


| Bad Apple!! AGA (`v1.1.0`) | Median A1200 (`v1.1.1`) | Intrinsic Gravity (`v1.1.0`) | Fluke 1 & 2 (`v1.1.3`) |
| :---: | :---: | :---: | :---: |
| <img src="docs/preview.png" width="180"> | <img src="docs/preview_median.png" width="180"> | <img src="docs/preview_ig.png" width="180"> | <img src="screenshots/fluke1.png" width="180"><br><img src="screenshots/fluke2.png" width="180"> |
