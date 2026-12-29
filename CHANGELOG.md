## v2.1.0 — 2026-12-29 (Prawdziwe `14-bit` Paula `28 150 Hz`, Atomowy VBL Swap, `UMFL 4 bpl 24-bit`, Fix Audio *Bad Apple!!* / *Median*)

* **Audio `14-bit` Paula (`<base>.p14`, `28 150 Hz`) w [`UNI_PLAY`](tools/demo_640p_src/uni_player.s):** autodetekcja `<base>.p14` (parowanie sprzętowe `AUD0+AUD3` = L, `AUD1+AUD2` = P, `vol=64` + `vol=1`, `DMACON=$820f`) z pełną kompatybilnością wsteczną dla `<base>.pcm` (`8-bit 14 075 Hz`).
* **Naprawiony double-buffering Paula DMA (`setup_paula_stream` / `poll_paula_dma`):** wyeliminowano nadpisywanie aktywnego bufora DMA (zero trzasków i wyciszeń).
* **Naprawiona synchronizacja audio/wideo `50 FPS`:** zdjęto błędny bit `0x08` (`25 FPS`) w nagłówkach `badapple.v64` (`219.5 s == 219.5 s`) oraz `median.v64` (`129.8 s == 129.9 s`) — muzyka gra teraz do samego końca obu dem.
* **Atomowa podmiana buforów w VBL (`vbl_swap_pending`):** `v_disp_bpl1..4 ↔ draw_bpl1..4` przełącza się wyłącznie na początku VBL (zero rozrywania obrazu przy szybkim ruchu).
* **Hybrydowy silnik `UMFL` (`4 bpl`, `16` kolorów, `640×480`):** scalono opcode'y `V64G` (`op=12` Copper gradient `60` pasków, `op=13/14` sprite `SPR0`, `op=15` `pal24`, `op=16` `UMF_PAL16`, `op=17` `24-bit` paleta AGA w Copper liście `LOCT=0/1` bez tearingu) oraz naprawiono limit `ensure_bytes` (`STREAM_BUF_SZ - 65536`, zero Guru `0000 0006`).
* **Zweryfikowane na THEA1200:** *Bad Apple!!*, *Median*, *Intrinsic Gravity*, *Fluke Tribute*, *Fluke II 3D* oraz *HERO* (`640×480` `16` kol. `24-bit` AGA + `14-bit` audio) — wszystko działa poprawnie.
* **Nowe kodery:** `tools/build_hero_640_sharp.py` (`unsharp mask` + `24-bit` paleta AGA per scena) oraz `tools/build_hero_hybrid_umfl.py`.

## v2.0.9 — 2026-12-28 (Uniwersalny Player `UNI_PLAY`, Dynamiczna Paleta `V64Q`, Raster `R32L` 32-kol. & `VectorPlayer_640_THEA1200.hdf`)

* **Uniwersalny odtwarzacz [`UNI_PLAY`](tools/demo_640p_src/uni_player.s) (`5.3 KB`):** jedna binarka z autodetekcją formatu łącząca silnik wektorowy `640×480 @ 50 FPS` (`V64P/C/L/Q`) oraz rastrowy `320×200 @ 25 FPS` (`R32L`, 32 kolory PLANAR + `LZ4` wprost do Chip RAM, zero C2P), ze wspólnym audio Paula DMA `14.075 kHz` i wspólnym debounce wyjścia (`Fire`/`LMB`/`ESC`).
* **Format `V64Q` (Delta + `LZ4 -9` + dynamiczna paleta Coppera `op = -2` + VFR według ruchu):** `tools/vectorize_dynpal_640p.py` automatycznie przełącza 4-kolorową paletę AGA per scena (np. szarości + czerwone słońce w *Median*, żywa kolorowa końcówka w *Intrinsic Gravity*).
* **Format `R32L` (`tools/build_r32_movie.py`):** 5-bitplanowe (32 kolory) klatki planarne kompresowane `LZ4 -9` z opcją **XOR delta** między klatkami (`frame ^ prev_frame`) dla radykalnie mniejszych plików animacji 2D (*HERO — Blender Studio*).
* **Tryb `Astral Frontier v2.0.9` na THEA1200 (`gfx_astral_2bpl.i` / `gfx_astral_4bpl.i`):** standardowy PAL HIRES LACE + `LOF` (`BEAMCON0=$0020`, `FMODE=$0003`) — zero pasków na Amiberry Lite 5.8.10.
* **`DEMO_MENU` v3.0 (`tools/build_scenowy_hdf.py`):** ostra czcionka bitmapowa `cp850-8x8`, 16-kolorowe miniaturki `192×120`, panel `INFO`/credits oraz bezpośrednie uruchamianie przez `dos.library Execute()` (`S/startup-sequence` = `DEMO_MENU`, zero zewnętrznego `C:Delete`).

## v2.0.4 — 2026-12-26 (Standard Wiki & Gotowość pod Bare-Metal THEA1200)

* **Dokumentacja & Wiki:** dodano linki do `docs/wiki/Home.md` w `README.md` i `README_EN.md` oraz odświeżono Wiki dla pełnej spójności z ekosystemem `AuraStudio-IDE` / `Aura3D v2.0.4` / *Astral Frontier v2.0.4*.

![Logo](docs/engine_logo_v5.png)

<p align="right"><strong>Polski</strong> | <a href="CHANGELOG_EN.md">English</a> | <a href="README.md">README</a></p>

# Historia Zmian — A1200 Vector Engine

## THEA1200 Firmware v1.0.5 Pack & Zamrożenie Silnika v2.0.3 (2026-12-20)
* **Paczka 5 zweryfikowanych dem AGA (`thea1200-stock-v1.0.5-pack`):** wydano archiwum `THEA1200_Stock_v1.0.5_Demos_Pack.zip` (*Bad Apple!! 640×480*, *Median 640×480*, *Intrinsic Gravity 640×480*, *Fluke*, *Fluke 2*) z wpisami `whdload_db_append.xml` (SHA-1 oraz profile `68040 JIT` / `68020`) oraz osobną paczkę `THEA1200_FSUAE_v1.0.5_Demos_Pack.zip` dla emulatorów.
* **Zamrożenie czystych źródeł `VectorEngine3D v2.0.3`:** przywrócono i zamrożono produkcyjne źródła rdzenia 3D (`src/` + `build/VectorEngine3D`) jako element ekosystemu **Aura3D** (wariant `.lha` techdema 3D oznaczony jako WIP).
* **Dokumentacja techniczna THEA1200 v1.0.5:** zaktualizowano `THEA1200_TECHNICAL_NOTES.md`, `README.md` oraz `README_EN.md` o pełną instrukcję konfiguracji USB i bezpośrednie odnośniki do zasobów Retro Games Ltd. oraz Amiberry.

## THEA1200 Stock v1.0.0 Pack (2026-12-18)
- Paczka 6 dem AGA (640x480 & 320x256) dla fabrycznego THEA1200 v1.0.0 i AGS.
- Czysty slave WHDLoad v2.0.3 oraz notatki techniczne THEA1200.

## v2.0.3 — Czysty Rdzeń Wektorowy (0 Symboli Gier), Współdzielony HAL/IPC & Bezprzerwaniowe Audio Paula DMA (2026-12-15)

- **100% izolacja rdzenia wektorowego (`src/vector_engine_unified.i`):** Wydzielono wszystkie siatki i przerywniki specyficzne dla konkretnych gier do warstwy aplikacji (`0` symboli `fs2_*` w rdzeniu silnika).
- **Współdzielony HAL/IPC z `aura3d-aga-engine` (`ABI v2.0`):** Pełna kompatybilność warstwy sprzętowej `640×480 Non-Interlaced AGA` (`gfx_engine.i`, `c2p_chunky.i`, `fast_clear.i`, `thea1200_hw.i`, `engine_ipc.i`, `disk_loader.i`).
- **Bezprzerwaniowy podsystem audio Paula DMA (`src/paula_hal.i` + `src/paula_mixer.i`):** Podwójne buforowanie DMA `28 kHz` z synchronizacją sprzętową `INTREQR` (`8192 B` na półbufor) bez konfliktów Level 4 IRQ.

## v2.0.0 — Natywny Silnik Wektorowy 3D AGA: 640×480 Non-Interlaced (256 Kolorów), 16-bit Z-Buffer & Paula Audio (2026-12-09)

* **Natywny tryb AGA `640×480` Non-Interlaced (8 bitplanów = 256 kolorów):** podwójne buforowanie ekranu (`AllocScreenBuffer` / `ChangeScreenBuffer` + `WaitTOF`), 24-bitowa paleta `LoadRGB32()` oraz 32-bitowy konwerter `c2p_640x480_to_aga`.
* **4-aktowy pokaz technologiczny 3D:** Tunel Cyber-Przestrzeni 3D z myśliwcem eskorty *Aether Falcon Mk.II*, przelot eskadry 3 myśliwców w formacji, pancernik *SD Lucifer* (Gouraud + Phong) oraz eksplozja 3D z 64 cząsteczkami i 16 wirującymi odłamkami w 16-bitowym Z-Buforze (`zbuf_3d`).
* **Uniwersalne audio Paula DMA (`50 Hz VBL`):** konwerter MP3 / OGG / WAV / FLAC → 8-bit PCM (`tools/audio_conv.py`), strumieniowe PCM + SFX oraz 31-samplowy odtwarzacz ProTracker `.MOD` (`M.K.`) działający w przerwaniu `INTB_VERTB`.

| 1. Tunel Cyber-Przestrzeni 3D | 2. Eskadra 3 myśliwców | 3. Pancernik *SD Lucifer* | 4. Eksplozja 3D (Z-Bufor) |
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
