# THEA1200 (Firmware v1.0.5) — Wytyczne techniczne i tworzenie paczek .LHA

Kompletny przewodnik tworzenia i uruchamiania własnych dem oraz gier AGA w formacie `.lha` na konsoli **THEA1200** (Amiberry Lite 5.8.10, firmware v1.0.5+).

---

## 1. Wymagania sprzętowe i nośnik USB (THEA1200 v1.0.5)
* **Procesor i pamięć:** emulowany MC68020/68040 + FPU, **2 MB Chip RAM** oraz maksymalnie **7.5 MB ExpMem** (`$00780000`). Próba alokacji pełnych `8 MB` (`$00800000`) lub większego bufora powoduje błąd pamięci przy starcie WHDLoad.
* **System plików USB:** tablica partycji **MBR** (`dos`), format **FAT32** lub **exFAT**, maks. **255 pozycji** w jednym katalogu.
* **Katalogi na pendrive:** w firmware **v1.0.5** pliki `.lha` można umieścić w dowolnym folderze na nośniku (np. `Demos/`, `Games/` lub katalogu głównym) i uruchamiać bezpośrednio przez **Media Access** — nie ma już wymogu trzymania ich wyłącznie w `Games/` ani ręcznego dopisywania każdego pliku do `whdload_db.xml` (wpis w `whdload_db.xml` z sumą **SHA-1** jest opcjonalny i służy jedynie do wymuszenia konkretnych parametrów, np. `CPU=68040`, `JIT=TRUE`).
* **Kickstart i WHDBoot:** konsola posiada wbudowany pakiet WHDBoot (`WHDLoad`, `boot-data.zip`, pliki `.RTB` oraz obrazy ROM).

---

## 2. Struktura archiwum `.lha` i pliku `.slave` (jak odpalić własną paczkę)
Aby THEA1200 automatycznie rozpoznał i uruchomił archiwum `.lha` przez WHDBoot:
* **Brak katalogu `S/`:** archiwum `.lha` **nie może** zawierać pliku `S/startup-sequence` — w przeciwnym razie emulacja przełączy się w tryb zwykłego dysku AmigaDOS/CLI zamiast WHDLoad.
* **Układ plików wewnątrz `.lha`:**
  * `NazwaKatalogu/` (katalog główny wewnątrz archiwum)
  * `NazwaKatalogu/NazwaPliku.slave` (plik ładujący WHDLoad)
  * `NazwaKatalogu/NazwaPliku.info` oraz opcjonalnie `NazwaKatalogu.info` na poziomie głównym (ikona typu `WBPROJECT`, `Default Tool=WHDLoad`, ToolTypes: `SLAVE=NazwaPliku.slave`, `NoMMU`).
* **Kompilacja `.slave` w `vasmm68k_mot`:** zawsze kompilować z flagami **`-m68020 -Fhunkexe -kick1hunks -no-opt -nosym`**. Pominięcie `-no-opt` tworzy sekcję `HUNK_RELOC32` (`$03EC`), przez co WHDLoad odrzuca plik `.slave`.
* **Nagłówek i kod `.slave`:**
  * `ws_Flags = $0026` lub `$0036`, `ws_ExpMem <= $00780000` (`7.5 MB`).
  * **Zakaz instrukcji `movec`:** kod `.slave` działa w trybie użytkownika (*User Mode*) — wywołanie uprzywilejowanego `movec vbr` lub `movec cacr` powoduje wyjątek `Illegal Instruction ($10)` na 68040 (wektor VBL należy wpisywać bezpośrednio pod `$6c.w`).
  * Tablica adresów hunków (`hb`) powinna mieć min. **32 sloty** (`dcb.l 32,0`), a wyjście do menu realizuje `pea 0.w` (`TDREASON_OK`).

---

## 3. Tryby graficzne AGA (`640×480` vs `320×256`) i wypełniacz wektorowy
* **Dema bitmapowe / copperowe (`Fluke`, `Fluke 2`):** muszą działać w natywnym **`320×256` AGA** (skalowanie ich do `640×480` rozjeżdża blitter i listy Coppera).
* **Dema wektorowe `640×480` Non-Interlaced AGA (`Bad Apple!!`, `Median`, `Intrinsic Gravity`):**
  * Pod WHDLoad (bez `intuition.library`) ekran 15 kHz PAL ma `256` widocznych linii. Aby wyświetlić wszystkie `480` linii bez przeplotu i bez ucinania dołu, używamy `BPL1MOD = $0050` i `BPL2MOD = $0050` wraz z `DIWSTOP = $1cc1` (`240 × 160 B = 38 400 B` — dokładnie tyle, ile wynosi rozmiar 1 bitplanu `80 × 480`, co zapobiega wyjściu poza bufor i artefaktom u dołu ekranu).
  * W procedurze kopiującej `copy_fast_to_chip` przy rozmiarze `38 400 B` (`38400 % 48 == 0`) należy unikać nadmiarowego 16-bajtowego zapisu przed początek bufora.
  * Wektoryzacja czarno-białych dem (`Median`): twarde progowanie binarne, otwarcie morfologiczne `MORPH_OPEN` oraz eliminacja samoprzecięć krawędzi po zaokrągleniu do siatki pikseli zapobiegają „wypływaniu” czerni w wypełniaczu scanline XOR (`bchg`).

---

## 4. Amiga Game Selector (AGS) na THEA1200 — bezpieczna konfiguracja
* Plik `AGS/Amiga Game Selector.cfg` (*Redquark Six state resume config*) jest powiązany z zapisanym stanem pamięci (`.uss`).
* **Nie wolno zmieniać:** rozmiarów pamięci (`chipmem_size=4`, `fastmem_size=0`, `z3mem_size=16`, `mbresmem_size=128`), modelu CPU (`68020/68881`) ani `gfx_linemode=double2` — zmiana tych parametrów powoduje niezgodność ze stanem `.uss` i natychmiastowy powrót do menu.
* **Bezpieczne przyspieszenie AGS (zweryfikowane sprzętowo):**
  * `cpu_throttle=0.0` (zamiast `5.0` — zdejmuje ograniczenie prędkości JIT)
  * `amiberry.cpu_idle=0` (zamiast `165` — procesor nie usypia między klatkami)
  * Zalecane zabezpieczenie: `amiberry.save_state_on_exit=false` (chroni plik `.uss` przed nadpisaniem przy otwarciu menu `F12`).
* **Kopia zapasowa i wymiana plików:** fabryczny plik konfiguracyjny AGS znajduje się w ukrytym katalogu `AGS/.Backup/`, a pliki wrzucone na USB do `AGS/SHARED` są widoczne w systemie jako dysk **`DH9:SHARED`**.

---

## 5. Wydanie na GitHubie (THEA1200 Firmware v1.0.5)
* **Tag wydania:** `thea1200-stock-v1.0.5-pack`
* **Archiwum:** `THEA1200_Stock_v1.0.5_Demos_Pack.zip` (zawiera 5 zweryfikowanych dem AGA `.lha` gotowych do skopiowania na pendrive USB THEA1200 v1.0.5: *Bad Apple!! 640×480*, *Median 640×480*, *Intrinsic Gravity 640×480*, *Fluke* oraz *Fluke 2*).
