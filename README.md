<p align="center">
  <img src="obrazy/logo_silnika.png" alt="Amiga 1200 Vector Engine 3D Logo" width="520">
</p>

# Amiga 1200 / THEA1200 Unified 3D Vector Engine (`v2.0.0`)

**Natywny, wieloobiektowy silnik wektorowy 3D czasu rzeczywistego napisany w czystym asemblerze Motorola 68020/68040 dla układu graficznego AGA (`640×480` non-interlaced, 8 bitplanów = 256 kolorów, 16-bitowy Z-Bufor) z 4-kanałową muzyką ProTracker `.MOD` na układzie Paula (`50 Hz VBL`).**

---

## Zrzuty ekranu (`obrazy/zrzuty ekranu/`)

| 1. Przelot przez Tunel Cyber-Przestrzeni 3D | 2. Eskadra 3 myśliwców *Aether Falcon Mk.II* |
| :---: | :---: |
| ![Tunel 3D](obrazy/zrzuty%20ekranu/01_tunel_3d.png) | ![Eskadra 3D](obrazy/zrzuty%20ekranu/02_eskadra_3d.png) |
| **3. Pancernik *SD Lucifer* (Gouraud + Phong)** | **4. Eksplozja 3D i odłamki w 16-bitowym Z-Buforze** |
| ![Pancernik SD Lucifer](obrazy/zrzuty%20ekranu/03_pancernik_lucifer.png) | ![Eksplozja 3D](obrazy/zrzuty%20ekranu/04_eksplozja_zbuffer.png) |

---

## Architektura i możliwości techniczne

### 1. Tryb graficzny AGA (`640×480` Non-Interlaced, 256 kolorów)
* **Rozdzielczość i głębia barw:** Natywny ekran AmigaOS 3.1 **`640×480` bez przeplotu (`Non-Interlaced`)** w pełnym trybie **8 bitplanów (`256` kolorów z 24-bitowej palety AGA `16,7 mln` barw)** ładowanej przez `LoadRGB32()`.
* **Podwójne buforowanie ekranu (`AllocScreenBuffer` / `ChangeScreenBuffer` + `WaitTOF`):** Dwa sprzętowe bufory obrazu w pamięci Chip RAM przełączane podczas wygaszania pionowego (`VBLANK`), gwarantujące 100% stabilny obraz bez rozrywania klatek i migotania.
* **Szybki konwerter Chunky-to-Planar (`C2P`):** 32-bitowy konwerter `640×480` rozdzielający bufor bajtowy (`307 200 B` w Fast RAM) na 8 ciągłych bitplanów układu Alice.

### 2. Silnik wektorowy 3D (`MC68020 / MC68040`)
* **16-bitowy Z-Bufor (`640×480`, `614 400 B` w Fast RAM):** Precyzyjne sortowanie głębi pikseli wielu obiektów 3D naraz (tunel, eskadra 3 statków, pancernik, cząsteczki oraz wirujące trójkątne odłamki pancerza) bez przenikania się ścian.
* **Cieniowanie Gourauda + odbicia lustrzane Phonga (`Gouraud + Phong`):** Interpolacja jasności wierzchołków w obrębie 32-stopniowych ramp barwnych dla wielomateriałowych kadłubów (kobalt, złoto, karmazyn, turkus, chrom) z zaciśnięciem zakresu wewnątrz pętli scanline’a.
* **4-aktowa choreografia pokazu technologicznego:**
  1. **Akt 1 — Tunel Cyber-Przestrzeni 3D:** Nieprzerwany lot przez nieskończony, wielokolorowy tunel 3D razem z myśliwcem eskorty *Aether Falcon Mk.II*.
  2. **Akt 2 — Formacja bojowa 3D:** Przelot klucza 3 myśliwców *Aether Falcon Mk.II* w ciasnej formacji na tle 350 gwiazd 3D.
  3. **Akt 3 — Pancernik *SD Lucifer*:** Bliski przelot kamery nad wielomateriałowym krążownikiem z dynamicznym cieniowaniem Gourauda.
  4. **Akt 4 — Eksplozja w Z-Buforze:** 64 cząsteczki 3D oraz 16 wirujących trójkątnych odłamków pancerza sortowanych sprzętowo z kadłubem.

### 3. Dźwięk i muzyka `.MOD` (Paula DMA, `50 Hz VBL`)
* **Sprzętowy serwer przerwania `INTB_VERTB` (`50,00 Hz`):** Odtwarzacz ProTracker `.MOD` (`src/pt_mod_sfx.i`) pracuje w przerwaniu pionowym `Exec AddIntServer`, zachowując idealnie równe tempo niezależnie od obciążenia sceny 3D i trybu turbo CPU/JIT.
* **4-kanałowa ścieżka dźwiękowa (`assets/demo_track.mod`):** Głęboki bas syntezatorowy, ciepły pad akordowy, melodia prowadząca oraz perkusja (stopa + filtrowany werbel) na 4 kanałach układu Paula.

### 4. Obsługa sprzętu Amiga 1200, THEA1200 i FS-UAE
* **Kompatybilność:** Prawdziwa **Amiga 1200 (AGA + Fast RAM / karta turbo 68020–68060)**, **THEA1200 / THEA500 Mini (HDMI 720p/1080p, Kickstart 3.1 rev 40.68, CPU Turbo JIT, Z3 Fast RAM)** oraz emulator **FS-UAE**.
* **Sterowanie:** Naciśnięcie **`ESC`** lub **lewego przycisku myszy / przycisku Fire na joysticku** czysto zamyka ekran, zwalnia bufory i przywraca system AmigaOS.
* **Gotowy interfejs IPC (`"VECT"`):** Silnik może działać zarówno samodzielnie jako pokaz technologiczny, jak i jako zewnętrzny akcelerator 3D wywoływany z innych gier i produkcji AmigaOS (`src/engine_ipc.i`).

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
