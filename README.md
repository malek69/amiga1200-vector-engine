> **Dokumentacja techniczna Wiki:** [docs/wiki/Home.md](docs/wiki/Home.md) | [Architektura](docs/wiki/Architecture.md) | [Kodeki](docs/wiki/Codecs-and-Formats.md) | [Narzędzia](docs/wiki/Tools-and-Pipeline.md) | [API Reference](docs/wiki/API-Reference.md)

[**Polski**](README.md) | [English](README_EN.md) | [Historia Zmian (PL)](CHANGELOG.md) | [Changelog (EN)](CHANGELOG_EN.md)

![Logo](docs/engine_logo_v5.png)

# Amiga 1200 / THEA1200 Unified Vector Engine `v2.1.0`

**Uniwersalny bare-metalowy odtwarzacz AGA (`UNI_PLAY` `11 KB`, `8 699 B` kodu M68k: `V64P/C/L/Q/G` + `UMFL 4 bpl 24-bit` `640×480` + `R32L` `320×200` 32 kol. + prawdziwe `14-bit` Paula `28 150 Hz`) oraz pakiet dem dla Amiga 1200 / THEA1200.** (*malek69 & Gemini AI, 2026*)

> **Podział ekosystemu:** **`aura3d-aga-engine`** to główny silnik gier 3D w czasie rzeczywistym, natomiast **`amiga1200-vector-engine`** dostarcza lekki, uniwersalny moduł **`UNI_PLAY`** do cutscenek, intra/outra oraz dem scenowych (kompatybilny z protokołem IPC `"VECT"`).

---

## Pobierz — Release `v2.1.0` (`.zip`, po rozpakowaniu `32 MB` Bootable RDB `.hdf`)

**[→ Pobierz z GitHub Releases `v2.1.0`](https://github.com/malek69/amiga1200-vector-engine/releases/tag/v2.1.0)**

* **`VectorEngine_v2.1.0_Demos_THEA1200.zip`** — zawiera gotowe **`VectorEngine_v2.1.0_Demos_THEA1200.hdf`** (`32 MB`) + **`VectorEngine_v2.1.0_Demos_THEA1200.cfg`** (`2.6 KB`)
* **Nowości w `v2.1.0` (zweryfikowane na THEA1200):** prawdziwe **`14-bit` audio Paula (`<base>.p14`, `28 150 Hz`)**, naprawiony **double-buffer DMA**, naprawiona **synchronizacja `50 FPS` audio/wideo** w *Bad Apple!!* i *Median*, **atomowa podmiana ekranu w VBL (`vbl_swap_pending`)**, oraz rozszerzenie `UMFL` o **`4 bpl` (`16` kol., `24-bit` Copper paleta `op=17`)**.
* Tryb graficzny zgodny z *Astral Frontier: Solaris AGA* i *Aura3D* (**PAL HIRES LACE + `LOF`**, `BEAMCON0=$0020`, `FMODE=$0003`).
* Menu **`DEMO_MENU`** z ostrą czcionką `cp850-8x8`, 16-kolorowymi miniaturkami `192×120`, panelem `INFO` i bezpośrednim `dos.library Execute()` (`S/startup-sequence` = `DEMO_MENU`, bez zewnętrznego `C:Delete`).

### Dema w paczce (`640×480 @ 50 FPS`)

| Bad Apple!! | Median | Intrinsic Gravity | Fluke Tribute | Fluke II 3D |
| :---: | :---: | :---: | :---: | :---: |
| ![Bad Apple!!](docs/preview.png) | ![Median](docs/preview_median.png) | ![Intrinsic Gravity](docs/preview_ig.png) | ![Fluke Tribute](screenshots/fluke1.png) | ![Fluke II 3D](screenshots/fluke2.png) |

| # | Demo | Autor | Format | Rozmiar |
| :---: | :--- | :--- | :--- | :---: |
| 1 | **Bad Apple!!** | ZUN / Anira (Touhou) | `V64L` (2 kol. + `LZ4`, `14.1 kHz`) | `2.57 MB` |
| 2 | **Median** | Haujobb (1998) | `V64Q` (4 kol. dyn. paleta + czerwone słońce) | `3.85 MB` |
| 3 | **Intrinsic Gravity** | Still (2014) | `V64Q` (max żywe kolory, VFR) | `9.70 MB` |
| 4 | **Fluke Tribute** | malek69 & Gemini (2026) | `16` kolorów 24-bit, stereo | `850 KB` |
| 5 | **Fluke II 3D** | malek69 & Gemini (2026) | `16` kolorów 24-bit, stereo | `648 KB` |

* **Sterowanie:** w menu `Strzałki` / `Joystick`, `Enter` / `Fire` / `1–5` start, `ESC` / `6` wyjście do AmigaDOS. W demie: `ESC` / `Fire` / `LMB` powrót do menu.

---

## Uniwersalny odtwarzacz **`UNI_PLAY`** (`tools/demo_640p_src/uni_player.s`)

Jedna binarka (`11 KB`, `8 699 B` kodu M68k) z autodetekcją formatu (`UNI_PLAY DH0:<nazwa>`):
* **`V64P` / `V64C` / `V64L` / `V64Q`** — sprawdzony silnik wektorowy `640×480 @ 50 FPS` (`2 bpl`, Delta `dx/dy`, blokowe `LZ4 -9`, dynamiczna paleta Coppera `op = -2`, VFR według ruchu).
* **`R32L`** — sprawdzony silnik rastrowy `320×200 @ 25 FPS` (`5 bpl`, **32 kolory PLANAR** bez przeplotu, `LZ4 -9` wprost do Chip RAM + `XOR delta` z zamrożoną paletą per scena).
* **`UMFL` / `UMF2`** — silnik hybrydowy (`640×480`, `2` lub `4 bpl` = `4/16` kol., `24-bit` Copper paleta `op=17`, `SPR0`, opcjonalny Copper gradient, `MV 1 px`, `VQ`, `GMC`, `UMF_VEC_C`, `UMF_WORM`, `LZ4 -9`).
* **Wspólne zasoby:** jeden dekoder `LZ4`, współdzielony bufor Chip RAM (`307 KB`), **`14-bit` audio Paula (`<base>.p14`, `28 150 Hz`)** + zgodność wsteczna `<base>.pcm` (`14 075 Hz`), atomowy VBL swap oraz debounce wyjścia.

---

## Narzędzia (`tools/`)

* **`tools/auto_pack_yt.py`** — **automat YT/MP4 → `UNI_PLAY`**: pobiera film, analizuje sceny (nasycenie, histogram, cięcia, kolory AGA) i sam wybiera najlepszy silnik (`V64Q` wektory vs `R32L` 32-kol. raster) + generuje audio `14 075 Hz`.
* **`tools/build_hero_640_sharp.py`** — konwerter `640×480 @ 25 FPS` → `UMFL 4 bpl` (`unsharp mask` + `24-bit` paleta AGA w Copper liście `op=17`).
* **`tools/vectorize_dynpal_640p.py`** — konwerter wideo → `V64Q` (4 kolory AGA, dynamiczna paleta `op = -2`, VFR).
* **`tools/build_r32_movie.py`** — konwerter wideo → `R32L` (32 kolory PLANAR, zamrożona paleta per scena + `XOR delta`).
* **`tools/build_scenowy_hdf.py`** — generator `DEMO_MENU` i bootowalnych obrazów RDB `.hdf` (`xdftool` + `rdbtool`).
* **`tools/v64c_to_v64l.py`** — pakowanie blokowe `V64C → V64L` (`LZ4 -9`).

## Dokumentacja techniczna

* [docs/wiki/Home.md](docs/wiki/Home.md) — kompletna Wiki projektu (9 stron, 485 procedur API)
* [docs/CODECS.md](docs/CODECS.md) — pełna specyfikacja bajtowa formatów `UMFL` / `UMF2` (`VQ`, `GMC`, `MV`), `AXV1`, `UMF1`, `V64*` i `R32L`
* [THEA1200_TECHNICAL_NOTES.md](THEA1200_TECHNICAL_NOTES.md) — sprzęt i konfiguracja THEA1200
* [WHDLOAD_AND_EMULATORS_NOTES.md](WHDLOAD_AND_EMULATORS_NOTES.md) — WHDLoad, Amiberry, FS-UAE, WinUAE
* [docs/AMIGA_THEA1200_GURU_BOOK.md](docs/AMIGA_THEA1200_GURU_BOOK.md) — złote zasady AmigaOS HUNK, WHDLoad i THEA1200
