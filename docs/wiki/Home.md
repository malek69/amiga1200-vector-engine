**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# `amiga1200-vector-engine` — Wiki Projektu (`v2.0.9`)

Kompleksowa baza wiedzy o **uniwersalnym odtwarzaczu AGA `UNI_PLAY`** (`7,6 KB`), **silniku 3D `VectorEngine3D`**, narzędziach konwersji po stronie PC oraz budowie paczek `.hdf` / `.lha` dla **Amiga 1200** i **THEA1200**.

## Najważniejsze wydania na GitHubie
| Tag | Zawartość | Uwagi |
| :--- | :--- | :--- |
| **`v2.0.9`** *(Latest)* | `VectorEngine_v2.0.9_Demos_THEA1200.hdf` (`32 MB`) + `.cfg` | **5 dem w `640×480 @ 50 FPS`:** *Bad Apple!!*, *Median*, *Intrinsic Gravity*, *Fluke Tribute*, *Fluke II 3D* |
| **`v2.0.3.1`** | `VectorEngine3D_AGA_v2.0.3.1.{lha,zip}` | Milestone silnika 3D pod WHDLoad |
| **`thea1200-stock-v1.0.5-pack`** | `THEA1200_Stock_v1.0.5_Demos_Pack.zip` + wersja FS-UAE | 5 zweryfikowanych dem AGA `.lha` + `whdload_db_append.xml` (linkowane z `THEA1200_TECHNICAL_NOTES.md`) |

## Spis rozdziałów Wiki
1. **[Architektura (`UNI_PLAY` + `VectorEngine3D`)](Architecture.md)** — potok renderowania, tryby AGA i IPC `"VECT"`.
2. **[Kodeki i formaty (`V64*`, `R32L`, `UMFL`/`UMF2`)](Codecs-and-Formats.md)** — porównanie rozmiarów, zastosowań i link do [pełnej specyfikacji bajtowej](../CODECS.md).
3. **[Mapa pamięci Amiga 1200 / THEA1200](Memory-Map.md)** — Chip RAM `2 MB`, ExpMem `7,5 MB` (WHDLoad) vs `.hdf`, format `HUNK_EXE`.
4. **[Sprzęt AGA & Audio Paula](Hardware-AGA-Paula.md)** — rejestry PAL HIRES LACE / LORES, Copper, `LOF`, audio PCM DMA i `.MOD`.
5. **[WHDLoad, THEA1200 i Emulatory](WHDLoad-and-THEA1200.md)** — kompilacja `.slave`, pakowanie `.lha`, AGS, Manhattan, Amiberry, FS-UAE, WinUAE, RetroArch `PUAE`.
6. **[Narzędzia PC i Pipeline](Tools-and-Pipeline.md)** — opis skryptów `tools/` i poleceń kompilacji `vasmm68k_mot`.
7. **[Struktura repozytorium](Structure.md)** — aktualne drzewo plików.
8. **[Indeks funkcji API](API-Reference.md)** — automatycznie wygenerowany indeks symboli `.s` / `.i` / `.py`.

## Dokumenty źródłowe w repozytorium
* [README.md](../../README.md) / [README_EN.md](../../README_EN.md)
* [THEA1200_TECHNICAL_NOTES.md](../../THEA1200_TECHNICAL_NOTES.md)
* [WHDLOAD_AND_EMULATORS_NOTES.md](../../WHDLOAD_AND_EMULATORS_NOTES.md)
* [docs/AMIGA_THEA1200_GURU_BOOK.md](../AMIGA_THEA1200_GURU_BOOK.md)
* [docs/CODECS.md](../CODECS.md)
* [CHANGELOG.md](../../CHANGELOG.md) / [ROADMAP.md](../../ROADMAP.md)
