**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# WHDLoad, THEA1200 i Emulatory

Źródła: [THEA1200_TECHNICAL_NOTES.md](../../THEA1200_TECHNICAL_NOTES.md), [WHDLOAD_AND_EMULATORS_NOTES.md](../../WHDLOAD_AND_EMULATORS_NOTES.md) oraz [AMIGA_THEA1200_GURU_BOOK.md](../AMIGA_THEA1200_GURU_BOOK.md).

---

## 1. Dwie ścieżki uruchamiania na THEA1200

| Cecha | Paczka `.lha` (WHDLoad / WHDBoot) | Dysk `.hdf` RDB (z własnym `.cfg`) |
| :--- | :--- | :--- |
| **Katalog `S/`** | **ZABRONIONY** (przełącza WHDBoot na CLI!) | **Wymagany** (`S/startup-sequence` = jedna linia `DEMO_MENU`) |
| **Limit Fast/ExpMem** | **`<= 7,5 MB`** (`$00780000`) | Pełne **`8 MB`** (`fastmem_size=8`) |
| **Relokacje `HUNK_RELOC32`** | **Zabronione w `.slave`** (wymagane `-no-opt`) | Dozwolone normalnie (AmigaDOS) |
| **Kickstart** | Wymuszony **3.1 (`rev 40.68`)** przez Manhattan | Wymuszony **3.1 (`rev 40.68`)** przez Manhattan |

---

## 2. Złote zasady `.slave` (WHDLoad v17)
* Kompilacja: `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym slave.s -o Nazwa.slave`
* Nagłówek `WHDLOADS`: `ws_Version = 17`, `ws_ExpMem <= $00780000`, obowiązkowe `ws_config = 0` na offsecie `+$32`.
* **Zakaz `movec`** (tryb użytkownika / prywatne rejestry WHDLoad — rzuca `Illegal Instruction ($10)` na 68040).
* Czyszczenie cache: wyłącznie **`resload_FlushCache`** (`jsr 116(a2)`).
* Wyjście do menu: **`jmp 4(a2)`** (nigdy `jsr`) z `pea 0.w` (`TDREASON_OK`) na stosie.
* Tablica hunków `hb`: min. **32 sloty** (`dcb.l 32,0`).

---

## 3. THEA1200 — pendrive USB, Manhattan i AGS
* Pendrive: **MBR**, **FAT32 / exFAT**, maks. **255 plików** w katalogu.
* Warstwa **Manhattan** przy każdym starcie przywraca wbudowany **Kickstart 3.1 (`40.68`)**.
* Fabryczny Workbench (`thea1200_system.uae`): tylko `2 MB` Fast RAM (`fastmem_size=2`) — duże produkcje odpalać przez WHDBoot (`.lha` + wpis `whdload_db.xml`) albo własny `.hdf` + `.cfg`.
* **AGS (Amiga Game Selector):** nie zmieniać rozmiarów pamięci, modelu CPU ani `gfx_linemode=double2` w `AGS/Amiga Game Selector.cfg` (powiązane z `.uss`). Bezpieczne przyspieszenie: `cpu_throttle=0.0`, `amiberry.cpu_idle=0`, `amiberry.save_state_on_exit=false`. Pliki w `AGS/SHARED/` są widoczne jako **`DH9:SHARED`**.

---

## 4. Profile emulatorów

| Emulator | Profil `640×480` / 3D (`UNI_PLAY`, `VectorEngine3D`) | Profil klasyczny (`Fluke`, `Fluke 2`) |
| :--- | :--- | :--- |
| **Amiberry (Flatpak)** | `-s cpu_model=68040 -s cpu_speed=max -s cachesize=8192 -s immediate_blits=true` | `cpu_model=68020`, `JIT=FALSE` |
| **FS-UAE / WinUAE** | `--amiga_model=A1200 --cpu=68040 --jit_compiler=1 --chip_memory=2048 --fast_memory=8192` | `--cpu=68020 --jit_compiler=0` (Cycle-Exact) |
| **RetroArch (`PUAE`)** | `puae_cpu_compatibility="normal"`, `puae_cpu_throttle="1000.0"`, `puae_gfx_autoresize="enabled"` | `puae_cpu_compatibility="cycle-exact"`, `puae_cpu_throttle="0.0"` |

*(Uwaga: nigdy nie łączyć MMU 68040 z włączonym JIT!)*
