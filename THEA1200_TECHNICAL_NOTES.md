# THEA1200 (v1.0.5) — Wytyczne techniczne

1. **Nośnik USB:** partycje MBR oraz system plików FAT32 lub exFAT (do 255 plików w folderze).
2. **Katalog główny:** wymaga folderu THEA1200/ z plikami ROM, .RTB oraz bazą whdload_db.xml (sumy SHA-1).
3. **Formaty wydań:** .lha (bez katalogu S/) dla THEA1200 i Amiberry WHDBoot; *_FSUAE.zip (z S/startup-sequence) dla FS-UAE i WinUAE.
4. **Nagłówek .slave:** pamięć ws_ExpMem <= $00780000 (7.5 MB), flagi $0026 lub $0036, tablica hunków >= 32 sloty, brak movec vbr.
5. **Tryb AGA 640x480:** bez przeplotu (BPLCON0 = $8210, BPL1MOD/BPL2MOD = $0050) z blokadą Fire/LMB przez pierwszą sekundę.
