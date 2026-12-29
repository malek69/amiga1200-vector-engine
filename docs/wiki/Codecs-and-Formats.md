**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# Kodeki i formaty wideo (`UNI_PLAY`)

Pełna specyfikacja bajtowa wszystkich nagłówków, opcode'ów i tagów makrobloków znajduje się w **[docs/CODECS.md](../CODECS.md)**.

## Przegląd formatów w `UNI_PLAY` (`7,6 KB`)

| Format | Rozdzielczość / FPS | Kolory | Technika kompresji | Najlepsze zastosowanie |
| :--- | :---: | :---: | :--- | :--- |
| **`V64P`** | `640×480 @ 50` | `2–4` (`2 bpl`) | Surowe wielokąty XOR | Debugowanie i testy |
| **`V64C`** | `640×480 @ 50` | `2–4` (`2 bpl`) | Delta wierzchołków `int8` (esc `$80`) | Proste wektory |
| **`V64L`** | `640×480 @ 50` | `2` (`2 bpl`) | `V64C` + blokowe **`LZ4 -9`** | Ostre czarno-białe dema (*Bad Apple!!*: **`2,57 MB`**) |
| **`V64Q`** | `640×480 @ 50` | `4` (`2 bpl`) | `V64L` + dyn. paleta **`op = -2`** + VFR | Kolorowa demoscena (*Median*: **`3,85 MB`**, *Intrinsic Gravity*: **`9,70 MB`**) |
| **`R32L`** | `320×200 @ 25` | **`32`** (`5 bpl`) | Planar + *scene-locked palette* + `XOR delta` + **`LZ4 -9`** | Animacje 3D i kolorowe filmy (*HERO*: **`22,86 MB`**) |
| **`UMF1`** | `640×480 @ 50` | `4` (`2 bpl`) | Modularne opcode'y (`PAL4`, `CLEAR`, `RECT`, `VEC`, `WORM`) | Lekkie sceny proceduralne |
| **`AXV1` / `UMF2` / `UMFL`** | `640×480 @ 25/50` | `2–4` (`1–2 bpl`) | Hybryda: makrobloki `16×16` (`MV 1 px`, `VQ 8 KB`, `GMC`) + `UMF_VEC_C` + `LZ4 -9` | Eksperymentalne strumienie hybrydowe |

## Wnioski z benchmarków (uczciwie)
* **Wektory `V64L / V64Q` miażdżą formaty blokowe** na klasycznej demoscenie (*Bad Apple!!*, *Median*, *Intrinsic Gravity*) — są **4×–20× mniejsze** od czystych bloków `16×16`.
* **`R32L` (`32` kol. `320×200`)** daje najlepszy stosunek jakości kolorów do rozmiaru na animacjach 3D (*HERO*: zamrożenie palety per scena obniżyło rozmiar z `28,81 MB` do **`22,86 MB`**).
* **Eksperyment `R256` (`640×480×256` `8 bpl`)** został usunięty z `tools/` — dawał zbyt duże pliki (`~105 MB` za `2:43`) i wymagał ładowania palety `BPLCON3` w VBL.

## Nowości w `v2.1.0` (`UMFL 4 bpl 24-bit` + `14-bit` Paula `.p14`)

* **`UMFL 4 bpl` (`640×480 @ 25 FPS`, `16` kolorów, `flags = 0x28`):** długość klatki `u32 BE`, `cur_frame_buf = 192 KB`, bezszwowa `24-bit` paleta AGA w Copper liście (**`op = 17`**, `BPLCON3 LOCT=0/1`).
* **Scalone warstwy `V64G` w `UMFL`:** `op = 12` (Copper gradient `60` pasków), `op = 13/14` (`SPR0`), `op = 15` (`pal24`), `op = 16` (`UMF_PAL16`).
* **Audio `<base>.p14` (`14-bit` Paula `28 150 Hz`):** `s16be` mono → `AUD0+AUD3` (L) i `AUD1+AUD2` (P) z `vol=64+1` (`DMACON=$820f`), pełna zgodność wsteczna z `<base>.pcm` (`8-bit 14 075 Hz`).
* **Atomowy VBL swap (`vbl_swap_pending`):** podmiana `v_disp_bpl1..4 ↔ draw_bpl1..4` wyłącznie na początku VBL.
* **Koder `tools/build_hero_640_sharp.py`:** naturalny obraz `640×480` + `unsharp mask` + `24-bit` paleta AGA per scena (*HERO*: `~71 MB` wideo za `160 s`, zweryfikowane na THEA1200).
* Pełna specyfikacja opcode'ów: [`docs/CODECS.md`](../CODECS.md).
