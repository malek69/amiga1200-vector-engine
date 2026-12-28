# THEA1200 — Fakty techniczne (`.hdf` RDB & `.lha` WHDLoad)

Zwięzła referencja wyłącznie sprawdzonych faktów sprzętowych i konfiguracyjnych dla **THEA1200** (Amiberry Lite 5.8.10).

* **Archiwalna paczka 5 dem AGA `.lha` dla THEA1200 v1.0.5:**
  [THEA1200_Stock_v1.0.5_Demos_Pack.zip](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip)
  ([Tag `thea1200-stock-v1.0.5-pack`](https://github.com/malek69/amiga1200-vector-engine/releases/tag/thea1200-stock-v1.0.5-pack))
* **Oficjalny pakiet WHDLoad od producenta:**
  [Retro Games Ltd. — WHDLoad Package Guide](https://retrogames.biz/support/thea1200/whdload/)
* **Oficjalna baza Amiberry (`whdload_db.xml`):**
  [BlitterStudio/amiberry — `whdload_db.xml`](https://github.com/BlitterStudio/amiberry/blob/master/whdboot/game-data/whdload_db.xml)

---

## 1. Zweryfikowane fakty sprzętowe THEA1200
* **Emulator:** Amiberry Lite `5.8.10` (warstwa *Manhattan* wymusza **Kickstart 3.1 rev 40.68**).
* **Chip RAM:** **`2 MB`** (`$00040000–$001FFFFF` dostępne na bitplany AGA, Coppera i bufory audio Paula).
* **Pendrive USB:** partycja **MBR**, system plików **FAT32 / exFAT**, maks. **255 plików** w jednym katalogu.
* **Tryb `640×480` AGA (`v2.0.9`, zgodny z *Astral Frontier*):** standardowy **PAL HIRES LACE + `LOF` w VBL IRQ**:
  * `BEAMCON0 = $0020`, `FMODE = $0003`
  * `DIWSTRT = $2C81`, `DIWSTOP = $1CC1`, `DDFSTRT = $0038`, `DDFSTOP = $00C0`
  * `BPL1MOD = BPL2MOD = $0050`
  * Nie używać `VARBEAMEN` ani `SHRES` (powodują paski i ucięty obraz).
* **Tryb `320×200` AGA (`R32L`):** `FMODE = $0000`, `BPLCON0 = $5200`, `DIWSTRT = $4481`, `DIWSTOP = $0CC1`, `DDFSTRT = $0038`, `DDFSTOP = $00D0`, `BPL1MOD = BPL2MOD = $0000`.
* **Audio Paula DMA:** `8-bit signed PCM` mono, podwójny bufor w Chip RAM, bezpieczna głośność `AUDxVOL` = `#22–#28`.

---

## 2. Dwie ścieżki uruchamiania: `.hdf` RDB vs `.lha` WHDLoad

| Cecha | **`.hdf` RDB + `.cfg` (`v2.0.9`)** | **`.lha` (WHDLoad / WHDBoot)** |
| :--- | :--- | :--- |
| **Katalog `S/`** | Wymagany (`S/startup-sequence` = `DEMO_MENU`) | Zabroniony (przełącza WHDBoot na CLI) |
| **Pamięć Fast/ExpMem** | Własny `.cfg` (`fastmem_size=8`, `chipmem_size=4`) | `ws_ExpMem <= $00780000` (`7,5 MB` dla `.slave`) |
| **Uruchamianie** | `DEMO_MENU` przez `dos.library Execute()` (`-222(a6)`) bez `C:Delete`/`C:Execute` | Plik `.slave` (1 hunk, `-no-opt`, bez `HUNK_RELOC32`, bez `movec`) |
| **Aktualna paczka** | `VectorEngine_v2.0.9_Demos_THEA1200.zip` (`20,64 MB`) | `THEA1200_Stock_v1.0.5_Demos_Pack.zip` |

---

## 3. Paczka `thea1200-stock-v1.0.5-pack` (instalacja)
1. Rozpakuj oficjalny `THEA1200-WHDLoad-package-1.0.0.zip` do katalogu głównego USB.
2. Rozpakuj [THEA1200_Stock_v1.0.5_Demos_Pack.zip](https://github.com/malek69/amiga1200-vector-engine/releases/download/thea1200-stock-v1.0.5-pack/THEA1200_Stock_v1.0.5_Demos_Pack.zip): `demos/*.lha` wgraj do folderu z demami, a `whdload_db.xml` (lub wpisy z `whdload_db_append.xml` przed `</whdbooter>`) do `THEA1200/whdboot/game-data/whdload_db.xml`.
3. Dema bitmapowe `320×256` (*Fluke*, *Fluke 2*) wymagają `CPU=68020` / `JIT=FALSE`; dema `640×480` używają `CPU=68040` / `JIT=TRUE`.

---

## 4. Amiga Game Selector (AGS)
* `AGS/Amiga Game Selector.cfg` jest powiązany ze stanem `.uss` — nie zmieniać rozmiarów pamięci, modelu CPU ani `gfx_linemode=double2`.
* Pliki skopiowane do `AGS/SHARED/` są widoczne wewnątrz systemu jako **`DH9:SHARED`**.
* Kopia zapasowa fabrycznego pliku konfiguracyjnego leży w `AGS/.Backup/`.
