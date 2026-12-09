<p align="center">
  <img src="obrazy/logo_silnika.png" alt="Amiga 1200 Vector Engine 3D Logo" width="640">
</p>

# Amiga 1200 / THEA1200 Unified 3D Vector Engine (`v2.0.0`)

**Natywny, wieloobiektowy silnik wektorowy 3D czasu rzeczywistego napisany w czystym asemblerze Motorola 68020/68040 dla układu graficznego AGA (`640×480` Non-Interlaced, 8 bitplanów = 256 kolorów, 16-bitowy Z-Bufor) z 4-kanałową muzyką ProTracker `.MOD` na układzie Paula (`50 Hz VBL`).**

---

## Zrzuty ekranu (`obrazy/zrzuty ekranu/`)

| 1. Przelot przez Tunel Cyber-Przestrzeni 3D | 2. Eskadra 3 myśliwców *Aether Falcon Mk.II* |
| :---: | :---: |
| ![Tunel 3D](obrazy/zrzuty%20ekranu/01_tunel_3d.png) | ![Eskadra 3D](obrazy/zrzuty%20ekranu/02_eskadra_3d.png) |
| **3. Pancernik *SD Lucifer* (Gouraud + Phong)** | **4. Eksplozja 3D i odłamki w 16-bitowym Z-Buforze** |
| ![Pancernik SD Lucifer](obrazy/zrzuty%20ekranu/03_pancernik_lucifer.png) | ![Eksplozja 3D](obrazy/zrzuty%20ekranu/04_eksplozja_zbuffer.png) |

---

## Dema i produkcje napędzane silnikiem (do pobrania)

Silnik **`amiga1200-vector-engine`** powstał z myślą o produkcjach demoscenowych i grach 3D na **Amigę 1200 (AGA)** oraz **THEA1200** — napędza m.in. poniższe projekty i dema wektorowo-rotoskopowe:

| Produkcja / Demo | Opis i wykorzystanie silnika | Pobieranie i repozytorium |
| :--- | :--- | :--- |
| **Vector Engine 3D Showcase (`v2.0.0`)** *(obecne)* | Pokaz technologiczny `640×480` Non-Interlaced AGA (256 kolorów), 16-bitowy Z-Bufor, Tunel 3D, Eskadra 3D i muzyka Paula `.MOD` (`50 Hz VBL`) | [Pobierz `.LHA` (THEA1200 / A1200)](https://github.com) · [Pobierz `.ZIP` (FS-UAE)](https://github.com) |
| **Bad Apple!! AGA** | Rotoskopowa animacja wektorowa N-Gon w 50 FPS PAL na układzie Blitter + wielokanałowa muzyka `.MOD` (zbudowana na potoku wektorowo-rotoskopowym `v1.0–v1.1`) | [Archiwum wydania `v1.1.0` (`releases/v1.1.0/`)](https://github.com) · [Wszystkie wydania](https://github.com) |
| **Median** | Demoscenowa produkcja wektorowa 3D (wielokąty N-Gon XOR/Blitter, synchronizacja z muzyką Paula `.MOD`) | [Archiwum wydania `v1.1.0` (`releases/v1.1.0/`)](https://github.com) · [Wszystkie wydania](https://github.com) |
| **Gravity** | Demo fizyczno-wektorowe 3D (transformacje macierzowe M68k, odbicia i dynamika brył w czasie rzeczywistym) | [Archiwum wydania `v1.1.0` (`releases/v1.1.0/`)](https://github.com) · [Wszystkie wydania](https://github.com) |
| **Aether Falcon: Vanguard (`v0.4.1`)** | Kosmiczny symulator akcji 3D w asemblerze MC68040 (wykorzystuje silnik wektorowy poprzez protokół IPC `"VECT"` do 3-aktowych przerywników filmowych 3D) | [Repozytorium GitHub](https://github.com/malek69/aether-falcon-vanguard) · [Releases](https://github.com) |
| **Astral Frontier AGA (`v1.0.0`)** | Kosmiczny symulator bojowy 3D na Amigę 1200 AGA / THEA1200 z wykorzystaniem potoku 3D M68k | [Repozytorium GitHub](https://github.com/malek69/astral-frontier-aga) · [Releases](https://github.com) |
| **AURA-3D AGA Engine (`v1.16.1`)** | Bliźniaczy silnik terenu wokselowego 3D, map wysokości i cieniowanych siatek Gourauda z mostem IPC do `amiga1200-vector-engine` | [Repozytorium GitHub](https://github.com/malek69/aura3d-aga-engine) · [Releases](https://github.com) |

### Archiwum starszych wersji silnika (`v1.0.0` – `v1.2.0`)
* **Wydanie `v1.1.0` (PAL 320×256 Blitter N-Gon XOR & Rotoscope Engine):** gotowe paczki `.LHA` i `_FSUAE.zip` zachowane w katalogu [`releases/v1.1.0/`](releases/v1.1.0) oraz w zakładce [GitHub Releases](https://github.com).
* **Wydanie `v1.2.0` (IPC `"VECT"` + High-Poly Gouraud):** pełna historia zmian w [`CHANGELOG.md`](CHANGELOG.md).

---

## Ewolucja projektu (`v1.0.0` → `v2.0.0`)

Silnik rozwinął się z klasycznego rasteryzera PAL opartego na układzie Blitter w pełnoprawny potok 3D wysokiej rozdzielczości dla chipsetu AGA (szczegóły w pliku [`CHANGELOG.md`](CHANGELOG.md)):

| Wersja | Tryb graficzny i kolory | Technologia renderowania 3D | Dźwięk i system |
| :--- | :--- | :--- | :--- |
| **`v1.0.0`** | PAL `320×256`, 4 bitplany (16 kolorów) | Wypełnianie wielokątów N-Gon przez **Blitter (Line + Area XOR)**, własny Copper | Bare-metal takeover, 16-bitowe macierze rotacji |
| **`v1.1.0`** | PAL `320×256` / `640×256` AGA | **16-bitowy Z-Bufor**, cieniowanie **Gourauda + Phong**, cząsteczki i odłamki 3D | Obsługa wielu materiałów (32-stopniowe rampy) |
| **`v1.2.0`** | AGA Hi-Res + narzędzia CLI | Wielomateriałowe siatki 3D (`build_highpoly_scenes.py`) + **protokół IPC `"VECT"`** | Eksport paczek `.lha` (THEA1200) i `.zip` (FS-UAE) |
| **`v2.0.0`** *(obecna)* | **`640×480` Non-Interlaced AGA, 8 bitplanów (256 kolorów)** | **Podwójne buforowanie (`AllocScreenBuffer` / `ChangeScreenBuffer`)**, szybki **32-bitowy C2P**, 4-aktowy pokaz 3D z tunelem i eskadrą | **4-kanałowy odtwarzacz Paula `.MOD` w przerwaniu `50 Hz VBL` (`INTB_VERTB`)** |

---

## Najważniejsze cechy obecnej wersji (`v2.0.0`)

### 1. Tryb graficzny AGA (`640×480` Non-Interlaced, 256 kolorów)
* **Rozdzielczość i głębia barw:** Natywny ekran AmigaOS 3.1 **`640×480` bez przeplotu (`Non-Interlaced`)** w pełnym trybie **8 bitplanów (`256` kolorów z 24-bitowej palety AGA `16,7 mln` barw)** ładowanej przez `LoadRGB32()` po odblokowaniu układu AGA (`_LVOSetChipRev(SETCHIPREV_AA)`).
* **Podwójne buforowanie ekranu (`AllocScreenBuffer` / `ChangeScreenBuffer` + `WaitTOF`):** Dwa sprzętowe bufory obrazu w pamięci Chip RAM przełączane podczas wygaszania pionowego (`VBLANK`), gwarantujące 100% stabilny obraz bez rozrywania klatek i migotania.
* **32-bitowy konwerter Chunky-to-Planar (`C2P`):** Rozdzielenie bufora bajtowego (`307 200 B` w Fast RAM) na 8 ciągłych bitplanów układu Alice.

### 2. Silnik wektorowy 3D (`MC68020 / MC68040`)
* **16-bitowy Z-Bufor (`640×480`, `614 400 B` w Fast RAM):** Precyzyjne sortowanie głębi pikseli wielu obiektów 3D jednocześnie (tunel cyber-przestrzeni, eskadra 3 statków, pancernik, 64 cząsteczki oraz 16 wirujących trójkątnych odłamków pancerza).
* **Cieniowanie Gourauda + odbicia lustrzane Phonga (`Gouraud + Phong`):** Interpolacja jasności wierzchołków w obrębie 32-stopniowych ramp barwnych dla wielomateriałowych kadłubów (kobalt, złoto, karmazyn, turkus, chrom).
* **4-aktowa choreografia pokazu technologicznego:**
  1. **Akt 1 — Tunel Cyber-Przestrzeni 3D:** Nieprzerwany lot przez nieskończony, wielokolorowy tunel 3D razem z myśliwcem eskorty *Aether Falcon Mk.II*.
  2. **Akt 2 — Formacja bojowa 3D:** Przelot klucza 3 myśliwców *Aether Falcon Mk.II* w ciasnej formacji na tle 350 gwiazd 3D.
  3. **Akt 3 — Pancernik *SD Lucifer*:** Bliski przelot kamery nad wielomateriałowym krążownikiem z dynamicznym cieniowaniem Gourauda.
  4. **Akt 4 — Eksplozja w Z-Buforze:** 64 cząsteczki 3D oraz 16 wirujących trójkątnych odłamków pancerza sortowanych sprzętowo z kadłubem.

### 3. Dźwięk i muzyka `.MOD` (Paula DMA, `50 Hz VBL`)
* **Sprzętowy serwer przerwania `INTB_VERTB` (`50,00 Hz`):** Odtwarzacz ProTracker `.MOD` (`src/pt_mod_sfx.i`) pracuje w przerwaniu pionowym `Exec AddIntServer`, zachowując idealnie równe tempo niezależnie od obciążenia sceny 3D i trybu turbo CPU/JIT.
* **4-kanałowa ścieżka dźwiękowa (`assets/demo_track.mod`):** Głęboki bas syntezatorowy, ciepły pad akordowy, melodia prowadząca oraz perkusja (stopa 808 + filtrowany werbel) na 4 kanałach układu Paula.

### 4. Obsługa sprzętu Amiga 1200, THEA1200 i FS-UAE
* **Kompatybilność:** Prawdziwa **Amiga 1200 (AGA + Fast RAM / karta turbo 68020–68060)**, **THEA1200 / THEA500 Mini (HDMI 720p/1080p, Kickstart 3.1 rev 40.68, CPU Turbo JIT, Z3 Fast RAM)** oraz emulator **FS-UAE**.
* **Sterowanie:** Naciśnięcie **`ESC`** lub **lewego przycisku myszy / przycisku Fire na joysticku** czysto zamyka ekran, zwalnia bufory i przywraca system AmigaOS.

---

## Struktura projektu

* `src/main.s` — pętla główna dema 3D, reżyseria 4 aktów, konfiguracja palety i podpięcie modułów.
* `src/gfx_engine.i` — otwieranie ekranu AGA `640×480` (256 kolorów), podwójne buforowanie `ScreenBuffer` oraz serwer przerwania audio `50 Hz VBL`.
* `src/c2p_chunky.i` — 32-bitowy konwerter `Chunky-to-Planar` dla 8 bitplanów AGA.
* `src/vector_engine_unified.i` — transformacje macierzowe 3D, rzutowanie perspektywiczne, cieniowanie Gourauda + Phong, 16-bitowy Z-Bufor, gwiazdy 3D i cząsteczki.
* `src/pt_mod_sfx.i` — odtwarzacz modułów 4-kanałowych ProTracker `.MOD` na układzie Paula.
* `src/engine_ipc.i` — międzyprocesowy protokół komunikacyjny `"VECT"` dla zewnętrznych produkcji.
* `tools/build_highpoly_scenes.py` — generator wielomateriałowych siatek 3D (tunel, *Aether Falcon Mk.II*, *SD Lucifer*, *Coriolis*).
* `tools/pro_mod_gen.py` — syntezator 4-kanałowej ścieżki dźwiękowej `assets/demo_track.mod`.
* `tools/vec_cli.py` — skrypt budujący plik wykonywalny (`vasmm68k_mot`) oraz archiwa `.lha` i `.zip`.
* `docs/ARCHITECTURE.md` i `CHANGELOG.md` — szczegółowa dokumentacja techniczna oraz pełna historia zmian od `v1.0.0`.

---

## Uruchomienie i kompilacja

### Na THEA1200 / Amiga 1200 (z pendrive'a USB lub dysku twardego)
1. Pobierz gotowe archiwum **`VectorEngine3D_AGA_v2.0.0.lha`** (lub **`VectorEngine3D_AGA_v2.0.0_FSUAE.zip`**) z zakładki **Releases**.
2. Na **THEA1200** wybierz plik `.lha` z menu USB (model **A1200 AGA**, **Kickstart 3.1**, **CPU Turbo**, **8 MB Fast RAM**) — demo uruchomi się automatycznie przez `S/startup-sequence`.

### W emulatorze FS-UAE (Linux / Windows / macOS)
```bash
fs-uae --amiga_model=A1200/020 --cpu=68040 --jit_compiler=1 --floppy_drive_volume=0 --fast_memory=8192 --hard_drive_0=build/VectorEngine3D_AGA_v2.0.0_FSUAE.zip
```

### Kompilacja ze źródeł (`vasmm68k_mot` + Python 3)
```bash
python3 tools/vec_cli.py build
```
