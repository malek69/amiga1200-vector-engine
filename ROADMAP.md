# Roadmap — Amiga 1200 / THEA1200 Unified Vector Engine (Aura3D)

## Ukończone kamienie milowe (v2.0.3 & THEA1200 v1.0.5)
- [x] **Natywny potok `640×480` Non-Interlaced AGA (256 kolorów):** podwójne buforowanie ekranu, 16-bitowy Z-Bufor oraz cieniowanie Gouraud + Phong (`v2.0.0`–`v2.0.3`).
- [x] **Bezprzerwaniowe audio Paula DMA (`28 kHz`) & ProTracker `.MOD` (`50 Hz VBL`):** odtwarzanie muzyki i efektów SFX bez konfliktów IRQ.
- [x] **Izolacja rdzenia i protokół IPC `"VECT"` (`ABI v2.0`):** współpraca z ekosystemem **Aura3D** (*AuraStudio-IDE*) oraz samodzielna praca jako autonomiczny silnik 3D.
- [x] **Paczka 5 zweryfikowanych dem AGA dla THEA1200 Firmware v1.0.5 & FS-UAE:** wydanie `thea1200-stock-v1.0.5-pack` z automatycznymi wpisami SHA-1 `whdload_db_append.xml`.
- [x] **Zamrożenie czystych źródeł `VectorEngine3D v2.0.3`:** uporządkowanie repozytorium (`src/`, `archive/`) i kompletna dokumentacja techniczna THEA1200 v1.0.5.

## Następne kroki (v2.1.0)
- [ ] **Wersja `.LHA` techdema `VectorEngine3D` pod WHDLoad:** dedykowany `.slave` z obsługą Kickstartu 3.1 (`40068.A1200`) dla THEA1200 i Amiberry.
- [ ] **Optymalizacja C2P i rasteryzatora trójkątów na MC68040:** dalsze przyspieszenie wypełniania wielokątów Gouraud/Phong oraz czyszczenia Z-Bufora w `640×480`.
- [ ] **Rozszerzenie integracji z grami Aura3D:** pełny streaming dużych scen `.hp3d` i przerywników filmowych dla projektów *Aether Falcon* oraz *Solaris / Astral Frontier*.
