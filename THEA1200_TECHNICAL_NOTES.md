# Notatki techniczne: THEA1200 (Firmware v1.0.0 – v1.0.5), WHDLoad & AGS

Zebrane i zweryfikowane zasady działania fabrycznego oprogramowania **THEA1200 (v1.0.0 – v1.0.5 (Amiberry Lite 5.8.10 na Allwinner H6))**, emulatora **Amiberry Lite 5.8.10** oraz paczki **Amiga Game Selector (AGS)**.

---

## 1. Architektura sprzętowa i limity pamięci THEA1200 (Stock v1.0.0)
* **Chip RAM:** `2 MB` (`$00000000 – $001FFFFF`).
* **Fast RAM (ExpMem dla WHDLoad):** maksymalnie **`7.5 MB`** (`$00780000`). Próba zadeklarowania większego `ExpMem` (np. `16 MB` / `32 MB` Zorro III) powoduje błąd alokacji WHDLoad na fabrycznym firmware.
* **Zasada bezkolizyjnego rozkładu hunków WHDLoad:**
  * Całkowity rozmiar pliku wykonywalnego musi mieścić się w limicie `7.5 MB` z zapasem na bufor rozpakowywania (`resload_LoadFile`).
  * Sekcję audio (`Hunk 3`, próbki PCM `12 105 Hz`) należy ładować powyżej końca danych klatek (`Hunk 0`), tak aby rozpakowywanie wektorów nie nadpisywało bufora dźwięku (inaczej w drugiej połowie dema pojawiają się trzaski i zawieszenia).
  * Bezpieczna głośność kanałów Pauli w `audio_player.i`: **`#22` (`$0016`) – `#28` (`$001c`)** (wartość `#64` / `$0040` powoduje przester i „pierdzenie” dźwięku).

---

## 2. Budowanie poprawnych plików `.slave` i archiwów `.lha`
* **Kompilacja `.slave` w `vasmm68k_mot`:** zawsze używać flag **`-m68020 -Fhunkexe -kick1hunks -no-opt -nosym`**. Brak `-no-opt` powoduje wygenerowanie sekcji `HUNK_RELOC32` (`$03EC`), przez co WHDLoad odrzuca plik `.slave`.
* **Brak `movec` w `.slave`:** kod `.slave` pod WHDLoad wykonuje się w trybie użytkownika (*User Mode*) — użycie uprzywilejowanej instrukcji `movec cacr,d0` wyrzuca wyjątek `Illegal Instruction ($10)` na 68040.
* **Struktura `.lha` dla WHDBoot:** paczka `.lha` **nie może** zawierać katalogu `S/startup-sequence`, w przeciwnym razie THEA1200 uruchomi CLI zamiast WHDLoad.
* **Baza `whdload_db.xml`:** opcjonalnie: aby wymusić flagi sprzętowe bez ręcznej konfiguracji w Media Access, dodaj wpis w `THEA1200/whdboot/game-data/whdload_db.xml` z dokładną sumą kontrolną **SHA-1** (`CHIPSET=AGA`, `CPU=68040`, `JIT=TRUE`, `FAST_RAM=8`).

---

## 3. Tryby graficzne AGA (`640×480` vs `320×256`) i wypełniacz wektorowy
* **Dema bitmapowe / copperowe (`Fluke`, `Fluke 2`):** muszą działać w natywnym **`320×256` AGA** (skalowanie ich do `640×480` rozjeżdża blitter i listy Coppera).
* **Dema wektorowe `640×480` Non-Interlaced AGA (`Bad Apple!!`, `Median`, `Intrinsic Gravity`):**
  * Pod WHDLoad (bez `intuition.library`) ekran 15 kHz PAL ma `256` widocznych linii. Aby wyświetlić wszystkie `480` linii bez przeplotu i bez ucinania dołu, używamy `BPL1MOD = $0050` i `BPL2MOD = $0050` wraz z `DIWSTOP = $1cc1` (`240 × 160 B = 38 400 B` — dokładnie tyle, ile wynosi rozmiar 1 bitplanu `80 × 480`, co zapobiega wyjściu poza bufor i czerwonym pasom u dołu ekranu).
  * W `copy_fast_to_chip` przy `38 400 B` (`38400 % 48 == 0`) należy usunąć nadmiarowy 16-bajtowy zapis przed początek bufora, aby uniknąć „duchów” na krawędziach.
  * Wektoryzacja czarno-białych dem (`Median`): twarde progowanie binarne + otwarcie morfologiczne `MORPH_OPEN` oraz eliminacja samoprzecięć krawędzi po zaokrągleniu do siatki pikseli zapobiegają „wypływaniu” czerni w wypełniaczu scanline XOR (`bchg`).

---

## 4. Amiga Game Selector (AGS) na THEA1200 — zasady bezpiecznej konfiguracji
* Plik `AGS/Amiga Game Selector.cfg` (`Redquark Six state resume config`) jest powiązany z zapisanym stanem pamięci (`.uss`).
* **Nie wolno zmieniać:** rozmiarów pamięci (`chipmem_size=4`, `fastmem_size=0`, `z3mem_size=16`, `mbresmem_size=128`), modelu CPU (`68020/68881`) ani `gfx_linemode=double2` — zmiana tych wartości powoduje niezgodność z plikiem `.uss` i natychmiastowy powrót do karuzeli.
* **Bezpieczne przyspieszenie AGS (zweryfikowane na sprzęcie):**
  * `cpu_throttle=0.0` (zamiast `5.0` — zdejmuje kaganiec prędkości JIT)
  * `amiberry.cpu_idle=0` (zamiast `165` — procesor nie usypia między ramkami)
  * Zalecane zabezpieczenie: `amiberry.save_state_on_exit=false` (chroni plik `.uss` przed przypadkowym nadpisaniem przy otwarciu menu `F12`).
* **Kopia zapasowa:** fabryczny plik konfiguracyjny AGS znajduje się w ukrytym folderze `AGS/.Backup/`.
* **Współdzielenie plików:** wszystko wrzucone na USB do `AGS/SHARED` jest widoczne wewnątrz AGS jako dysk **`DH9:SHARED`**.

---

## 5. Wydanie na GitHubie
* **Tag:** `thea1200-stock-v1.0.0-pack`
* **Archiwum:** `THEA1200_Stock_v1.0.0_Demos_Pack.zip` (zawiera wszystkie 5 gotowych dem `.lha`, konfigurację `whdload_db_append.xml` oraz instrukcję instalacji).

## 6. Zmiany w Firmware v1.0.5 (Grudzień 2026) — Amiberry Lite 5.8.10

- **Silnik emulacji:** Amiberry Lite 5.8.10 (okrojony bez automatycznych per-game configów WHDLoad; globalna konfiguracja dla pakietów typu AGS).
- **Nośniki USB i foldery:** Pełna obsługa systemu plików **exFAT**, wielu pendrive'ów jednocześnie oraz brak wymogu trzymania `.lha` wyłącznie w `Games/` / `Demos/` / `Programs/`.
- **Workbench & CPU:** Naprawiony spadek zegara CPU do `7 MHz` przy otwieraniu *Workbench Settings*.
- **Struktura `.lha`:** Nadal wymaga pary `Katalog/Gra.slave` + `Katalog/Gra.info` (z `SLAVE=...`), **bez `S/startup-sequence`** oraz `ExpMem <= 7.5 MB`.
