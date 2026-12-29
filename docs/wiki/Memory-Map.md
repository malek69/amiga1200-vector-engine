**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# Mapa Pamięci Amiga 1200 & THEA1200

## 1. Przestrzeń adresowa (WHDLoad vs `.hdf`)

| Obszar | Zakres | Rozmiar | Przeznaczenie |
| :--- | :--- | :---: | :--- |
| **Wektory CPU** | `$00000000 – $00000FFF` | `4 KB` | Wektory wyjątków (nie nadpisywać bez potrzeby) |
| **Copper WHDLoad** | `$00001000` | — | Pusta instrukcja `$FFFFFFFE` |
| **Chip RAM (bezpieczny)** | `$00040000 – $001F0000` | ~`1,7 MB` | Bitplany AGA, listy Coppera, próbki audio Paula (sekcje `_c`) |
| **Stos WHDLoad** | `$001FFC00 – $00200000` | `1 KB` | Domyślny `USP` / `SSP` przy starcie `.slave` |
| **ExpMem (WHDLoad THEA1200)** | dynamiczny | **maks. `7,5 MB` (`$00780000`)** | Kod (`code`) i bufory CPU (`data_p`, `bss_p`). Żądanie pełnych `8 MB` (`$00800000`) powoduje błąd alokacji WHDLoad! |
| **Fast RAM (`.hdf` RDB)** | dynamiczny | **`8 MB` (`fastmem_size=8`)** | W trybie `.hdf` z własnym `.cfg` nie obowiązują limity `ws_ExpMem` z WHDLoad |

*(Uwaga: fabryczny szablon Workbencha `thea1200_system.uae` ustawia `fastmem_size=2` — tylko `2 MiB` Fast RAM).*

---

## 2. Rozkład sekcji **`UNI_PLAY`** (`7,6 KB` na dysku)

| Sekcja | Typ pamięci | Rozmiar | Rola |
| :--- | :--- | :---: | :--- |
| `code` | Fast / Public | **`8 699 B`** | Kod wszystkich silników + dekoder `LZ4` + `14-bit` Paula DMA |
| `chip_cop` | `MEMF_CHIP` | `296 B` | Listy Coppera (`vec_copper` + `ras_copper`) |
| `chip_bpl` | `MEMF_CHIP` | `153 600 B` | Współdzielony podwójny bufor (`2×76 800 B` dla `640×480` `2 bpl` lub `2×40 000 B` dla `R32L`) |
| `audio_chip` | `MEMF_CHIP` | `16 384 B` | Podwójny bufor Paula DMA (`aud_buf_0` + `aud_buf_1`) |
| `vec_fast` | Fast / Public | `1 058 624 B` | `stream_buf`, `lz_comp_buf`, `cur_frame_buf`, `dec_frame_buf`, `edge_buf`, `fast_bpl1/2`, `axv_ref1/2`, `vq_codebook (8 KB)`, `fill_lut` |

---

## 3. Format `HUNK_EXE` — typy pamięci

| Kod | Nazwa | Znaczenie |
| :--- | :--- | :--- |
| `$000003F3` | `HUNK_HEADER` | Liczba hunków, zakres i tablica rozmiarów (bity 31..30: `$40000000` = `MEMF_CHIP`, `$80000000` = `MEMF_FAST`) |
| `$000003E9` | `HUNK_CODE` | Kod maszynowy M68k |
| `$000003EA` | `HUNK_DATA` | Zainicjalizowane dane |
| `$000003EB` | `HUNK_BSS` | Niezainicjalizowane bufory (`0 B` w pliku) |
| `$000003EC` | `HUNK_RELOC32` | Tabela relokacji 32-bit (**zabroniona w `.slave`!**) |
| `$000003F2` | `HUNK_END` | Koniec hunku |
