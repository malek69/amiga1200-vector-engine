# THEA1200 (Firmware v1.0.5) — Wytyczne techniczne i tworzenie paczek .LHA

Kompletny przewodnik tworzenia i uruchamiania własnych dem oraz gier AGA w formacie `.lha` na konsoli **THEA1200** (Amiberry Lite 5.8.10, firmware v1.0.5+).

* **Gotowa paczka 5 zweryfikowanych dem AGA (.LHA) dla THEA1200 v1.0.5:**
  [Pobierz THEA1200_Stock_v1.0.5_Demos_Pack.zip](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip)

---

## 1. Przygotowanie pendrive'a USB — skąd wziąć pliki i kolejność rozpakowania

Aby uruchomić paczki `.lha` na **THEA1200 (Firmware v1.0.5)**, pendrive (partycja **MBR**, system plików **FAT32** lub **exFAT**, maks. **255 plików** w katalogu) wymaga bazy WHDBoot oraz obrazów Kickstart ROM:

1. **Krok 1 — Bazowy pakiet WHDBoot (`THEA1200/`):**
   * Pobierz oficjalny pakiet **THEA1200 WHDLoad Package** ze strony producenta [**Retro Games Ltd. — WHDLoad Package Guide**](https://retrogames.biz/support/thea1200/whdload/) (`THEA1200-WHDLoad-package-1.0.0.zip`, 4.25 MB) i rozpakuj jego zawartość bezpośrednio do **katalogu głównego pendrive'a USB** (powstanie folder `THEA1200/whdboot/` zawierający `WHDLoad`, `boot-data.zip`, `save-data/Kickstarts/*.RTB` oraz `game-data/whdload_db.xml`).
2. **Krok 2 — Obrazy Kickstart ROM (automatyczne w THEA1200):**
   * Konsola **THEA1200 sama dostarcza/generuje obrazy Kickstart ROM** przy pierwszym uruchomieniu WHDBoot na bazie plików `.RTB` z oficjalnego pakietu — nie trzeba ręcznie wgrywać zewnętrznych plików ROM (wymagane są jedynie w emulatorze Amiberry na PC).
3. **Krok 3 — Rozpakowanie i podmiana paczki dem AGA (`v1.0.5`):**
   * Pobierz archiwum [`THEA1200_Stock_v1.0.5_Demos_Pack.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) i rozpakuj je:
     * Zawartość folderu `demos/` (`*.lha`) skopiuj do katalogu `Demos/` (lub innego dowolnego folderu) na pendrive USB.
     * Skopiuj gotowy, scalony plik `THEA1200/whdboot/game-data/whdload_db.xml` na pendrive USB (lub wklej wpisy z `whdload_db_append.xml` na końcu pliku `THEA1200/whdboot/game-data/whdload_db.xml` na pendrive USB tuż przed znacznikiem `</whdbooter>` (wymusza to `CHIPSET=AGA`, `FAST_RAM=8` oraz `CPU=68040` / `JIT=TRUE` dla dem 640×480 lub `CPU=68020` / `JIT=FALSE` dla *Fluke* i *Fluke 2*).
4. **Krok 4 — Opcjonalnie Amiga Game Selector (AGS):**
   * Jeśli korzystasz z AGS, skopiuj folder `AGS/` do katalogu głównego USB **przed** wgraniem dem (nie nadpisuj pliku `AGS/Amiga Game Selector.cfg`), a dodatkowe pliki wrzucaj do `AGS/SHARED/` (widoczne wewnątrz systemu jako dysk `DH9:SHARED`).

* **Aktualizacja WHDBoot vs oficjalna paczka Retro Games Ltd.:** Zaleca się pozostawić oryginalne pliki `boot-data.zip` oraz `AmiQuit` z oficjalnego pakietu Retro Games Ltd., ponieważ odpowiadają one za prawidłowy powrót do menu/karuzeli THEA1200. Jeśli chcesz zaktualizować bazę kompatybilności WHDLoad, podmień z [oficjalnego repozytorium Amiberry (`whdload_db.xml`)](https://github.com/BlitterStudio/amiberry/blob/master/whdboot/game-data/whdload_db.xml) **wyłącznie sam plik `whdload_db.xml`** (a następnie ponownie dopisz na jego końcu wpisy z `whdload_db_append.xml`).
* **Uwaga dotycząca różnic konfiguracji:** W zależności od użytego nośnika USB, wersji firmware'u konsoli, posiadanego pakietu WHDBoot lub dodatkowych nakładek (np. AGS), struktura katalogów na pendrive oraz zachowanie poszczególnych produkcji u innego użytkownika mogą wyglądać nieco inaczej.
* **Limity sprzętowe THEA1200 v1.0.5:** **2 MB Chip RAM** oraz maks. **7.5 MB ExpMem** (`$00780000`). Próba alokacji pełnych `8 MB` (`$00800000`) lub większego bufora powoduje błąd pamięci WHDLoad.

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
* **Dema bitmapowe / copperowe (`Fluke`, `Fluke 2`):** muszą działać w natywnym **`320×256` AGA** oraz z profilem **`CPU=68020` / `JIT=FALSE`** w `whdload_db.xml` (skalowanie ich do `640×480` lub zbyt szybki zegar `68040 JIT` rozjeżdża blitter i listy Coppera).
* **Dema wektorowe i strumienie `640×480` AGA (`v2.0.9` — `UNI_PLAY`):**
  * **Zalecany tryb na THEA1200 (zgodny z *Astral Frontier: Solaris AGA v2.0.9*):** standardowy **PAL HIRES LACE + `LOF` w VBL IRQ** (`BEAMCON0=$0020`, `FMODE=$0003`, `DIWSTRT=$2C81`, `DIWSTOP=$1CC1`, `DDFSTRT=$0038`, `DDFSTOP=$00C0`, `BPL1MOD=BPL2MOD=$0050`) — **bez `VARBEAMEN` i bez `SHRES`**, które na THEA1200 (Amiberry Lite 5.8.10) dają paski i obcięty ekran.
  * **Starsze paczki `.lha` (`v1.0.5` WHDLoad, `Bad Apple!!`, `Median`, `Intrinsic Gravity`):** używały `640×480` z `BPL1MOD = BPL2MOD = $0050`, `DIWSTOP = $1CC1` (`240 × 160 B = 38 400 B` na bitplan).
  * W procedurze kopiującej `copy_fast_to_chip` przy rozmiarze `38 400 B` (`38400 % 48 == 0`) należy unikać nadmiarowego 16-bajtowego zapisu przed początek bufora.
  * Wektoryzacja czarno-białych dem (`Median`): twarde progowanie binarne, otwarcie morfologiczne `MORPH_OPEN` oraz eliminacja samoprzecięć krawędzi po zaokrągleniu do siatki pikseli zapobiegają „wypływaniu” czerni w wypełniaczu scanline XOR (`bchg`).
* **Tryb bootowalny RDB `.hdf` (`v2.0.9`, obok `.lha` WHDLoad):**
  * Paczka `v2.0.9` (`VectorEngine_v2.0.9_Demos_THEA1200.zip`, `20.64 MB`) używa **bootowalnego obrazu `.hdf` RDB** z własnym `.cfg` (`fastmem_size=8`, `chipmem_size=4`, `68040` JIT) — **nie obowiązują tu limity `.slave` ani `ws_ExpMem <= 7.5 MB` z WHDLoad** (wymagany jest nadal Kickstart 3.1 `40.68`, `2 MB` Chip RAM oraz standardowy PAL).
  * Na Kickstarcie 3.1 bez katalogu `C/` plik `S/startup-sequence` zawiera wyłącznie `DEMO_MENU`, a wybór dema uruchamia **`UNI_PLAY` (`7.6 KB`)** bezpośrednio przez **`dos.library Execute()` (`-222(a6)`)** (zero zależności od `C:Execute` czy `C:Delete`).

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
* **Tag wydania:** [`thea1200-stock-v1.0.5-pack`](https://github.com/malek69/amiga1200-vector-engine/releases/tag/thea1200-stock-v1.0.5-pack)
* **Archiwum .LHA dla THEA1200:** [`THEA1200_Stock_v1.0.5_Demos_Pack.zip`](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip) (zawiera 5 zweryfikowanych dem AGA `.lha` oraz gotowy plik `whdload_db_append.xml` z sumami SHA-1).
---

## 6. Wewnętrzna architektura THEA1200 (warstwa Manhattan, Workbench `.vhd`/`.uae`, `CD0:` i peryferia)
* **Warstwa Manhattan (Retro Games Ltd.):** nadzoruje okrojony emulator Amiberry i przy każdym uruchomieniu twardo wymusza wbudowany **Kickstart 3.1 (rev 40.68)** — nadpisanie ROM-ów w pliku `.uae` lub `Kickstarts/` jest automatycznie cofane przez Manhattan, dlatego wszystkie produkcje i pliki `.slave` muszą być w 100% kompatybilne z Kickstartem 3.1.
* **Tryb Workbench (`thea1200_system.uae` + `.vhd` na USB, analiza firmware v1.0.3/v1.0.5):** przy pierwszym starcie Workbench warstwa Manhattan rozpakowuje z `/usr/share/manhattan/resources.bod` szablon `thea1200_system.uae` (1 699 B) oraz dwa dynamiczne dyski VHD z tablicą RDB: `thea1200_system.vhd` (`DH0:`, `System:`, 250 MiB, C=16000/H=1/S=32) i `thea1200_work.vhd` (`DH1:`, `Work:`, 1 GiB, C=65536/H=1/S=32), montując też pendrive jako wolumin `USB Fixed:` (`-m "USB Fixed:/tmp/mnt/usb0"`).
* **Ograniczenia fabrycznego `thea1200_system.uae`:** szablon Workbench ustawia `cpu_model=68020`, `fpu_model=68881`, **`fastmem_size=2` (tylko 2 MiB Fast RAM!)**, `gfxcard_type=ZorroIII` (4 MiB RTG), `cpu_throttle=5` oraz `amiberry.ignore_gui=yes`. Z tego powodu duże produkcje (> 2 MiB Fast RAM) muszą być uruchamiane z menu USB przez **WHDBoot (`.lha` + wpis w `whdload_db.xml`)**, gdzie wymuszamy `FAST_RAM=8` (limit `<= 7.5 MB` / `$00780000` dla `ws_ExpMem`) oraz `CPU=68040` / `JIT=TRUE` (lub przez własny plik `.uae` obok `.vhd` w trybie Carousel).
* **Obrazy CD-ROM (`CD0:`) i dyskietek (`.adf`):** zewnętrzne napędy CD-ROM USB oraz stacje dyskietek USB nie są obsługiwane (z wyjątkiem *Greaseweazle* przy zegarze `14 MHz`), ale **obrazy płyt CD (`.iso`/`.cue`)** można montować w `CD0:` (po skopiowaniu sterownika `CD0` z `Storage/DOSDrivers` do `Devs/DOSDrivers`), a obrazy **`.adf`** montować przez *System Manager* (uruchamiane resetem `Ctrl + Amiga + Amiga`).
* **Peryferia i sieć:** oryginalna mysz Amigi 9-pin przez adapter USB działa w Workbenchu poprawnie; joysticki 9-pin przez adapter USB wymagają mapowania przycisku Fire; połączenie sieciowe jest możliwe przez port szeregowy USB-Serial (*Roadshow* / *Miami* na `serial.device`) — zarówno z komputerem PC, jak i autonomicznie przez wirtualny modem Wi-Fi SLIP/PPP na mikrokontrolerze **ESP32 / ESP8266** (np. projekt `thea1200_esp_wifi`).


## 7. Dodatkowe reguły techniczne `.slave` (WHDLoad v17) i zarządzanie plikami roboczymi
* **Dokładny układ nagłówka `WHDLOADS` v17 (`54 B` / `$36`):**
  * `+$00`: `moveq #-1,d0; rts` (`4 B`, `ws_Security = $70ff4e75`)
  * `+$04`: `"WHDLOADS"` (`8 B`), `+$0c`: `ws_Version = 17` (`2 B`), `+$0e`: `ws_Flags = $0026` lub `$0036` (`2 B`)
  * `+$10`: `ws_BaseMemSize = $00200000` (`4 B`), `+$20`: `ws_ExpMem = $00780000` (`4 B`, maks. `7.5 MB` na THEA1200)
  * `+$32`: `ws_config = 0` (`2 B` — **obowiązkowe** dla `ws_Version >= 17`; brak tych 2 bajtów powoduje błąd `Slave is illegal.`).
* **Wyjście do menu WHDLoad (`resload_Abort`):** wywoływać wyłącznie przez **`jmp 4(a2)`** (nigdy `jsr 4(a2)`) z kodem przyczyny na stosie (`pea TDREASON_OK.w` / `pea -1.w` z `a0 = resload`).
* **Rozmieszczenie hunków AGA w pamięci:** wszystkie sekcje zawierające listy Coppera (`cop_chip`), bufory bitplanów (`bpl_chip`) oraz próbki audio Paula (`mod_chip`) muszą trafić do **Chip RAM (`$00040000–$1FFFFF`)**; w `ExpMem` (Fast RAM) mogą znajdować się wyłącznie sekcje `CODE`, tablice obliczeniowe, bufor `chunky` oraz `Z-Buffer`.
* **Izolacja plików roboczych:** wszystkie tymczasowe kompilacje `.slave` i paczki testowe `.lha` należy trzymać w katalogu `build/test_lha/` i nigdy nie nadpisywać plików w `releases/` ani `releases/FROZEN/`.
