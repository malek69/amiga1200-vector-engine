**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# Sprzęt AGA & Audio Paula

## 1. Zweryfikowane tryby graficzne THEA1200 (Amiberry Lite 5.8.10)

Wyłącznie standardowy **PAL** — bez `VARBEAMEN` i bez `SHRES` (które powodują paski i obcięty ekran na THEA1200).

| Tryb | Zastosowanie | Rejestry Coppera |
| :--- | :--- | :--- |
| **`640×480` PAL HIRES LACE + `LOF`** | `UNI_PLAY` (`V64*`, `UMF*`, `AXV1`), *Astral Frontier* | `BEAMCON0=$0020`, `FMODE=$0003`, `BPLCON0=$a205` (`2 bpl`) / `$9205` (`1 bpl`), `DIWSTRT=$2C81`, `DIWSTOP=$1CC1`, `DDFSTRT=$0038`, `DDFSTOP=$00C0`, `BPL1MOD=BPL2MOD=$0050`, `LOF` przełączane w VBL IRQ |
| **`320×200` PAL LORES** | `R32L` (`32` kol. planar) | `FMODE=$0000`, `BPLCON0=$5200` (`5 bpl`), `DIWSTRT=$4481`, `DIWSTOP=$0CC1`, `DDFSTRT=$0038`, `DDFSTOP=$00D0`, `BPL1MOD=BPL2MOD=$0000` |
| **`320×256` PAL AGA** | Klasyczne dema (`Fluke`, `Fluke 2`) | Natywny timing `CPU=68020` / `JIT=FALSE` (wyższy zegar lub `640×480` rozjeżdża Blitter/Copper) |

### Ważne zasady dla `640×480` wektorowego
* **Rozmiar `1` bitplanu:** `80 B × 480 = 38 400 B` (`38400 % 48 == 0` — w `copy_fast_to_chip` unikać nadmiarowego 16-bajtowego zapisu przed bufor!).
* **Wypełniacz scanline XOR (`bchg`):** twarde progowanie, `MORPH_OPEN` i eliminacja samoprzecięć krawędzi zapobiegają „wypływaniu” koloru tła.

---

## 2. Audio Paula DMA

### A. Strumień PCM w `UNI_PLAY` (`<nazwa>.pcm`)
* **Audio `14-bit` Paula (`<base>.p14`, `v2.1.0`):** `s16be` mono @ **`28 150 Hz`** (`AUDxPER = 126`) — parowanie sprzętowe **`AUD0` (`vol=64`) + `AUD3` (`vol=1`) = L**, **`AUD1` (`vol=64`) + `AUD2` (`vol=1`) = P** (`DMACON = $820f`).
* **Zgodność wsteczna (`<base>.pcm`):** **`8-bit signed PCM` mono**, domyślnie **`14 075 Hz`** (`AUDxPER = 252`).
* Podwójny bufor **`aud_buf_0` / `aud_buf_1`** (`16 384 B` w Chip RAM).
* Obsługa przez DMA — **`0%` obciążenia CPU** na samo odtwarzanie dźwięku.
* Bezpieczna głośność kanałów `AUDxVOL`: **`#22 – #28`** (`$0016 – $001C`), aby uniknąć przesterowania PWM/HDMI na THEA1200.

### B. ProTracker `.MOD` w `VectorEngine3D`
* `sys_takeover` rejestruje serwer przerwania `INTB_VERTB` (`_LVOAddIntServer`), wywołując `pt_music` dokładnie **`50 Hz`** (PAL VBL).
* Stałe tempo muzyki niezależnie od obciążenia sceną 3D i trybu JIT.
