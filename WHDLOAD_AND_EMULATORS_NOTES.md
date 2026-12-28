# WHDLoad oraz Emulatory Amigi — Fakty konfiguracyjne

Krótka referencja sprawdzonych ustawień dla **WHDLoad**, **Amiberry**, **FS-UAE**, **WinUAE** i **RetroArch (`PUAE`)**.

---

## 1. WHDLoad (`.slave` i `.lha`)
* **Kompilacja `.slave`:** `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym slave.s -o Nazwa.slave`
  * Flaga **`-no-opt`** jest obowiązkowa (brak generuje `HUNK_RELOC32`, odrzucany przez WHDLoad).
* **Nagłówek `WHDLOADS` v17 (`54 B`):** `ws_Version = 17`, `ws_ExpMem <= $00780000`, obowiązkowe `ws_config = 0` na `+$32`.
* **Zakaz `movec`** w `.slave` (`Illegal Instruction` na 68040).
* **Wyjście z `.slave`:** `pea 0.w` (`TDREASON_OK`) + **`jmp 4(a0)`** (`resload_Abort`, nigdy `jsr`).
* **Archiwum `.lha`:** brak katalogu `S/`; ikony `WBPROJECT` (`Default Tool=WHDLoad`, `SLAVE=<plik>.slave`, `NoMMU`).

---

## 2. Bootowalne `.hdf` RDB (`v2.0.9`)
* `S/startup-sequence` zawiera wyłącznie `DEMO_MENU` (uruchamianie przez `dos.library Execute()`, bez `C:Delete`/`C:Execute`).
* W trybie `.hdf` z własnym `.cfg` nie obowiązują limity `ws_ExpMem` ani wymogi `.slave` z WHDLoad.
* Tryb `640×480` w `UNI_PLAY`: standardowy **PAL HIRES LACE + `LOF`** (`BEAMCON0=$0020`, `FMODE=$0003`, `BPL1MOD=BPL2MOD=$0050`, bez `VARBEAMEN`/`SHRES`).

---

## 3. Emulatory

| Emulator | Profil `640×480` / 3D | Profil klasyczny `320×256` (*Fluke*) |
| :--- | :--- | :--- |
| **Amiberry (Flatpak)** | `-s cpu_model=68040 -s cpu_speed=max -s cachesize=8192 -s immediate_blits=true` | `cpu_model=68020`, `JIT=FALSE` |
| **FS-UAE / WinUAE** | `--amiga_model=A1200 --cpu=68040 --jit_compiler=1 --chip_memory=2048 --fast_memory=8192` | `--cpu=68020 --jit_compiler=0` (Cycle-Exact) |
| **RetroArch (`PUAE`)** | `puae_cpu_compatibility="normal"`, `puae_cpu_throttle="1000.0"`, `puae_gfx_autoresize="enabled"` | `puae_cpu_compatibility="cycle-exact"`, `puae_cpu_throttle="0.0"` |

* **Amiberry Flatpak Kickstarts:** `~/.var/app/com.blitterstudio.amiberry/data/amiberry/WHDBoot/save-data/Kickstarts/` (prawdziwe pliki ROM + `.RTB`, nie symlinki poza sandbox).
* **Zasada ogólna:** nie łączyć MMU 68040 z włączonym JIT.
