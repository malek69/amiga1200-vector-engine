# Changelog — Amiga 1200 / THEA1200 Unified 3D Vector Engine

Wszystkie istotne zmiany i kamienie milowe rozwoju silnika od pierwszej wersji wektorowej PAL do natywnego silnika 3D AGA `640×480` (256 kolorów).

---

## [v2.0.0] — 2026-12-09 (AGA 640×480 Non-Interlaced, 256 Colors, Z-Buffer & Paula .MOD)

### Dodano
* **Natywny tryb graficzny AGA `640×480` Non-Interlaced (8 bitplanów = 256 kolorów):** Otwarcie ekranu systemowego AmigaOS 3.1 po odblokowaniu układu AGA przez `_LVOSetChipRev(SETCHIPREV_AA)` i załadowaniu 24-bitowej palety przez `LoadRGB32()`.
* **Podwójne buforowanie ekranu (`AllocScreenBuffer` / `ChangeScreenBuffer` + `WaitTOF`):** Dwa sprzętowe bufory w Chip RAM przełączane podczas wygaszania pionowego (`VBLANK`), eliminujące rozrywanie klatek oraz migotanie.
* **32-bitowy konwerter Chunky-to-Planar (`c2p_640x480_to_aga`):** Szybka konwersja bufora `307 200 B` z Fast RAM na 8 ciągłych bitplanów układu Alice.
* **16-bitowy Z-Bufor (`640×480`, `614 400 B`):** Precyzyjne sortowanie głębi pikseli wielu obiektów 3D jednocześnie (tunel cyber-przestrzeni, eskadra myśliwców, pancernik *SD Lucifer*, cząsteczki oraz wirujące trójkątne odłamki pancerza).
* **4-aktowy pokaz technologiczny 3D:**
  1. Lot przez nieskończony, wielokolorowy Tunel Cyber-Przestrzeni 3D z myśliwcem eskorty *Aether Falcon Mk.II*.
  2. Przelot eskadry 3 myśliwców w ciasnej formacji 3D na tle 350 gwiazd.
  3. Bliski przelot nad wielomateriałowym pancernikiem *SD Lucifer* (cieniowanie Gourauda + odbicia lustrzane Phonga).
  4. Dezintegracja rdzenia z 64 cząsteczkami 3D i 16 wirującymi trójkątnymi odłamkami w Z-Buforze.
* **4-kanałowa muzyka ProTracker `.MOD` na układzie Paula (`50 Hz VBL`):** Sprzętowy serwer przerwania `INTB_VERTB` (`Exec AddIntServer`) odtwarzający syntetyzowany utwór scenowy (`tools/pro_mod_gen.py` -> `assets/demo_track.mod`) w stałym tempie 50 Hz niezależnie od obciążenia 3D.
* **Galeria i dokumentacja:** Dodano 4 zrzuty ekranu z FS-UAE w `obrazy/zrzuty ekranu/`, zaktualizowano baner `obrazy/logo_silnika.png` oraz pełny opis projektu.

### Naprawiono
* Wyeliminowano przepełnienia 16-bitowe w rasteryzerze trójkątów Gourauda (`vec_fill_gouraud_tri`) poprzez zaciśnięcie odcienia `0..31` wewnątrz pętli scanline'a oraz odrzucanie rozpiętości przekraczających bezpieczny zakres ekranu.
* Naprawiono błąd starszego słowa po `divs.w` (`ext.l d0`) w projekcji 350 gwiazd 3D.
* Ukryto sprzętowy kursor myszy (`DMACON = $0020`) na czas trwania prezentacji.

---

## [v1.2.0] — Międzyprocesowy protokół IPC `"VECT"` i wysokopoligonalne siatki 3D

### Dodano
* **Protokół IPC `"VECT"` (`src/engine_ipc.i`):** Możliwość wywoływania silnika z zewnętrznych gier i programów AmigaOS jako akceleratora scen 3D z przekazaniem wskaźnika audio, limitu klatek i kodu powrotu (`OK` / `SKIPPED`).
* **Generator wielomateriałowych brył 3D (`tools/build_highpoly_scenes.py`):** Automatyczne wyliczanie wektorów normalnych wierzchołków oraz przypisywanie 32-kolorowych ramp materiałowych (kobalt, złoto, karmazyn, turkus, chrom).
* **Narzędzie CLI (`tools/vec_cli.py`):** Jedno polecenie `build` generujące siatki 3D, kompilujące kod przez `vasmm68k_mot` i tworzące gotowe paczki `.lha` (THEA1200 / Amiga 1200) oraz `.zip` (FS-UAE).

---

## [v1.1.0] — Cieniowanie Gourauda, odbicia Phonga i Z-Bufor w PAL

### Dodano
* Wprowadzenie 16-bitowego Z-Bufora oraz interpolacji jasności wierzchołków (cieniowanie Gourauda + składowa lustrzana Phonga).
* Dodanie efektów cząsteczkowych 3D (`vec_draw_particles`) i wirujących odłamków wielokątnych (`vec_draw_3d_debris`).

---

## [v1.0.0] — Pierwsze wydanie silnika (Bare-Metal PAL Blitter N-Gon XOR & Rotoscope)

### Dodano
* Pierwsza wersja silnika wektorowego napisana w czystym asemblerze M68k dla standardowego trybu PAL `320×256` (4 bitplany = 16 kolorów).
* Sprzętowe wypełnianie wielokątów N-Gon z wykorzystaniem układu **Blitter (Line-Draw + Area Fill XOR)** oraz przejmowanie układu przez własną listę Coppera (`COP1LC`).
* Podstawowe transformacje macierzowe 3D (`Pitch / Yaw / Roll`) w arytmetyce stałoprzecinkowej `8.8` i `16.16`.
