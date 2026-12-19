# THEA1200 (v1.0.5) — Wytyczne techniczne

1. **Pendrive USB:** partycje MBR, system plików FAT32 lub exFAT (maks. 255 pozycji w folderze).
2. **Katalog główny:** wymaga folderu THEA1200/ z plikami ROM, `.RTB` oraz bazą `whdload_db.xml` zawierającą sumy SHA-1 archiwów.
3. **Formaty wydań:** `.lha` (bez `S/`) dla THEA1200 i Amiberry WHDBoot; `*_FSUAE.zip` (z `S/startup-sequence`) dla emulatorów FS-UAE i WinUAE.
4. **Parametry WHDLoad:** limit pamięci `ws_ExpMem <= $00780000` (7.5 MB), flagi `$0026` lub `$0036`, tablica hunków na min. 32 sloty oraz brak instrukcji `movec vbr` w trybie użytkownika.
5. **Grafika AGA 640x480:** bez przeplotu (`BPLCON0 = $8210`, `BPL1MOD/BPL2MOD = $0050`), z blokadą odczytu Fire/LMB przez pierwszą sekundę.
