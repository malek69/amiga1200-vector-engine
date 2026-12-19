# THEA1200 (v1.0.5) — Zweryfikowane wytyczne techniczne (100% Hardware-Tested)

1. **Struktura pendrive'a USB (obowiązkowa):**
   - Tablica partycji **MBR** (`dos`), system plików **FAT32** lub **exFAT**, maks. **255 pozycji** w jednym katalogu.
   - Katalog główny USB musi zawierać kompletny folder `THEA1200/` (w tym `Kickstarts/` z 16 plikami ROM + `.RTB`, `whdboot/boot-data.zip`, `whdboot/WHDLoad` oraz `whdboot/game-data/whdload_db.xml` z dopisanym **SHA-1** pliku `.lha`).

2. **Struktura archiwum `.lha` (zweryfikowana z działającymi `Bad Apple!!` i `Median`):**
   - Brak katalogu `S/` (`startup-sequence`) wewnątrz archiwum.
   - Podwójna ikona `WBPROJECT` (typ `4`, `Default Tool=WHDLoad`, ToolTypes: `SLAVE=<nazwa>.slave`, `NoMMU`): zarówno `Nazwa.info` na poziomie głównym, jak i `Nazwa/Nazwa.info` w podkatalogu.

3. **Nagłówek i kod `.slave` WHDLoad:**
   - Kompilacja bez relokacji: `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym`.
   - `ws_Flags = $0026` (flaga `$0036` blokuje start części dem na THEA1200).
   - `ws_ExpMem <= $00780000` (**7.5 MB / 7680 KB** — wartość `8 MB` `$00800000` powoduje błąd `ExpMem`).
   - Zakaz instrukcji `movec vbr` w trybie User Mode (wektor VBL wpisywać w `$6c.w`), tablica hunków `hb` >= 32 sloty (`dcb.l 32,0`), wyjście przez `pea 0.w` (`TDREASON_OK`).

4. **Tryb graficzny AGA 640x480 pod WHDLoad:**
   - Bez przeplotu (`BPLCON0 = $8210`, `DIWSTOP = $1cc1`, `BPL1MOD = $0050`, `BPL2MOD = $0050`).
   - Ignorować odczyt `CIAAPRA` (Fire/LMB) przez pierwsze 50 klatek (1 s) po starcie z karuzeli.

5. **Paczki FS-UAE / WinUAE (`*_FSUAE.zip`):** zawierają `S/startup-sequence` do uruchomienia bezpośrednio z dysku twardego w emulatorach (w przeciwieństwie do archiwów `.lha` pod WHDBoot, które nie mogą mieć katalogu `S/`).
