# Roadmap — Amiga 1200 / THEA1200 Unified Vector Engine

## Aktualny stan (`v2.0.9`)
- [x] **Uniwersalny bare-metalowy odtwarzacz AGA `UNI_PLAY` (`11 KB`, `code = 8 699 B`):** autodetekcja `V64P/C/L/Q/G` (`640×480 @ 50 FPS`), `UMFL 4 bpl` (`16` kol. `24-bit` Copper paleta `op=17`), `R32L` (`320×200 @ 25 FPS`, 32 kol. planar) + atomowy VBL swap + **`14-bit` audio Paula (`<base>.p14`, `28 150 Hz`)**.
- [x] **Bootowalny obraz RDB `.hdf` z `DEMO_MENU` (spakowany release `v2.1.0` `.zip`, `20.65 MB`):** 5 pełnych dem w `640×480 @ 50 FPS` z naprawionym audio `1:1`, tryb PAL HIRES LACE + `LOF` (`BEAMCON0 = $0020`), bezpośrednie `dos.library Execute()`.
- [x] **Kompletna polska Wiki (`docs/wiki/`, 9 stron, 0 martwych linków, `485` procedur API)** oraz specyfikacja bajtowa **[docs/CODECS.md](docs/CODECS.md)**.
- [x] **Porządek w repozytorium:** usunięte nieudane eksperymenty z `tools/`, odrzucone `.mp4` z `demos/`, stare playery przeniesione do `archive/legacy_players/`.

## Ukończone wcześniejsze kamienie milowe (`v2.0.3` & THEA1200 `v1.0.5`)
- [x] **Natywny potok `640×480` AGA (`256` kolorów):** podwójne buforowanie ekranu, 16-bitowy Z-Bufor oraz cieniowanie Gouraud + Phong (`v2.0.0`–`v2.0.3`).
- [x] **Bezprzerwaniowe audio Paula DMA & ProTracker `.MOD` (`50 Hz VBL`).**
- [x] **Izolacja rdzenia i protokół IPC `"VECT"` (`ABI v2.0`)** dla współpracy z `aura3d-aga-engine`.
- [x] **Paczka 5 zweryfikowanych dem AGA dla THEA1200 Firmware `v1.0.5` & FS-UAE** (`thea1200-stock-v1.0.5-pack`, linkowana z `THEA1200_TECHNICAL_NOTES.md`).

## Następne kroki (`v2.1.0`)
- [ ] **Wersja `.LHA` techdema `VectorEngine3D` pod WHDLoad:** separacja `bpl_chip` jako dedykowanego hunku `MEMF_CHIP` (`$00040000+`) oraz czyste wyjście `resload_Abort` (`jmp 4(a2)`).
- [ ] **Optymalizacja C2P i rasteryzatora trójkątów na MC68040.**
- [ ] **Rozszerzenie integracji `UNI_PLAY` z grami `aura3d-aga-engine`** (streaming cutscenek `.v64` / `.r32`).
