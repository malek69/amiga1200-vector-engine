# Dokumentacja koderów i dekoderów — `UNI_PLAY` (AGA / THEA1200)

Kompletna specyfikacja wszystkich formatów wideo/wektorowych obsługiwanych przez uniwersalny odtwarzacz **`UNI_PLAY`** (`tools/demo_640p_src/uni_player.s`, ~`9,1 KB`, `code = 7 259 B`) oraz narzędzi koderów po stronie PC (`tools/`).

---

## 1. Limity sprzętowe (wg `THEA1200_TECHNICAL_NOTES.md`)

| Parametr | Wartość bezpieczna (THEA1200 / A1200 AGA) |
| :--- | :--- |
| **Kickstart** | 3.1 (`rev 40.68`) — wymuszany przez warstwę Manhattan |
| **Chip RAM** | `2 MB` (`$00040000–$1FFFFF`): Copper, bitplany, audio Paula |
| **ExpMem / Fast RAM (WHDLoad)** | maks. **`7,5 MB`** (`$00780000`) |
| **Tryb `640×480` PAL** | `BEAMCON0=$0020`, `FMODE=$0003`, `DIWSTRT=$2C81`, `DIWSTOP=$1CC1`, `DDFSTRT=$0038`, `DDFSTOP=$00C0`, `BPL1MOD=BPL2MOD=$0050`, `LOF` w VBL IRQ |
| **Tryb `320×200` LORES (`R32L`)** | `FMODE=$0000`, `BPLCON0=$5200`, `DIWSTRT=$4481`, `DIWSTOP=$0CC1`, `DDFSTRT=$0038`, `DDFSTOP=$00D0` |
| **Audio Paula DMA** | `8-bit signed PCM` mono (`<nazwa>.pcm`), podwójny bufor `16 KB` w Chip RAM (`0%` obciążenia CPU) |
| **Rozmiar sekcji `UNI_PLAY`** | `code: 6 311 B`, `chip_cop: 296 B`, `chip_bpl: 153 600 B`, `audio_chip: 16 384 B`, `vec_fast: 1 058 624 B` |

---

## 2. Autodetekcja formatu w `UNI_PLAY`

Wywołanie CLI: `UNI_PLAY DH0:<nazwa>`

1. Otwiera `<nazwa>.v64`; jeśli brak → otwiera `<nazwa>.r32`.
2. Otwiera opcjonalne `<nazwa>.pcm` (audio Paula DMA).
3. Odczytuje pierwsze `4` bajty nagłówka (`magic`) i wybiera silnik:
   - **`'UMF2'`** → `run_umf2_engine` (**główny zunifikowany silnik hybrydowy AGA**)
   - **`'AXV1'`** → `run_axv_engine` (wspólna ścieżka z `UMF2`)
   - **`'UMF1'`** → `run_umf_engine` (modularne opcode'y wektorowe + `UMF_WORM`)
   - **`'V64P'` / `'V64C'` / `'V64L'` / `'V64Q'`** → `run_vector_engine`
   - **`'R32L'`** → `run_raster_engine`

---

## 3. Główny format: **`UMF2`** (*Universal Modular Frame v2 — Hybryda AGA*)

Łączy w **jednej klatce `640×480 @ 50 FPS`** wszystkie moduły: makrobloki `16×16` z kompensacją ruchu `MV` (`1 px`), wielokąty wektorowe XOR, szybkie prostokąty, proceduralne „robaczki”, dynamiczną paletę Coppera i przełączanie `BPLCON0`.

### Nagłówek (`16 B`, big-endian)
```
+0x00  4 B   magic = 'UMF2'
+0x04  u32   frame_count
+0x08  u32   audio_hz (informacyjne; 0 = brak)
+0x0C  u32   flags    (zarezerwowane = 0)
```

### Ramka klatki
```
frame_len.u16 BE   (parzysta długość payloadu; 0 = klatka identyczna jak poprzednia)
payload[frame_len] (strumień opcode'ów u16 BE)
```

### Tablica opcode'ów `UMF2`
| Opcode | Nazwa | Parametry | Działanie |
| :---: | :--- | :--- | :--- |
| `0` | `UMF_END` | — | Koniec klatki → zapis `fast_bpl1/2` do `axv_ref1/2`, kopiowanie do Chip RAM i podmiana bufora (`swap`) |
| `1` | `UMF_PAL4` | `c0, c1, c2, c3` (`4× u16` RGB12) | Aktualizacja rejestrów Coppera `cop_v_c0..c3` |
| `2` | `UMF_CLEAR` | — | Wyczyszczenie buforów roboczych `fast_bpl1` + `fast_bpl2` |
| `3` | `UMF_AXV_PLANE` | `plane.u16` (`0`/`1`) + strumień bajtowy | Dekoduje `1200` makrobloków `16×16` (`40×30`) z `axv_ref` (wyrównuje `a0` do słowa na końcu) |
| `4` | `UMF_VEC` | `op.i16, cnt.u16, x0.i16, y0.i16, ...` | Wielokąt XOR fill przez `draw_polygon_mode` (`op=0/1` → `bpl1`, `op=2/3` → `bpl2`) |
| `5` | `UMF_RECT` | `op.u16, x1.u16, y1.u16, x2.u16, y2.u16` | Prostokąt XOR fill przez `draw_polygon_mode` |
| `6` | `UMF_WORM` | `op.u16, x.i16, y.i16, dx.i16, dy.i16, steps.u16, size.u16` | Proceduralny „robaczek” (`14 B` → `steps` kwadratów XOR `size×size` co `(dx, dy)`) |
| `7` | `UMF_BPLCON` | `val.u16` | Dynamiczna zmiana `BPLCON0` w Copper liście (np. `$9205` = `1 bpl` / `$a205` = `2 bpl`) |
| `8` | `UMF_PAL_ENTRY` | `idx.u16 (0..3), rgb12.u16` | Zmiana pojedynczego koloru w Copperze |
| `9` | `UMF_VQ_LOAD` | `count.u16, start_idx.u16, count × 32 B` | Ładuje wzorce `16×16` do słownika **Vector Quantization (`vq_codebook`, `256 × 32 B = 8 KB`)** |
| `10` | `UMF_GMC` | `dx.i8, dy.i8` | Ustawia **1-punktowy globalny wektor ruchu** (`gmc_dx`, `gmc_dy`) dla całej klatki |

### Tagi bajtowe makrobloków wewnątrz `UMF_AXV_PLANE` (`AXV1` / `UMF2`)
Każda płaszczyzna `640×480` = `40 × 30 = 1200` makrobloków `16×16` (`1` słowo `u16` × `16` linii, `stride = 80 B`):

| Tag | Nazwa | Dodatkowe bajty | Działanie |
| :---: | :--- | :--- | :--- |
| `0x00..0x7F` | `SKIP` | — | Kopiuje `tag + 1` bloków (`1..128`) z `axv_ref` w to samo miejsce |
| `0x80` | `FILL_ZERO` | — | Wypełnia `1` blok wartością `$0000` |
| `0x81` | `FILL_ONE` | — | Wypełnia `1` blok wartością `$FFFF` |
| `0x82` | `FILL_RUN_ZERO` | `cnt.u8` | Wypełnia `cnt + 1` bloków wartością `$0000` |
| `0x83` | `FILL_RUN_ONE` | `cnt.u8` | Wypełnia `cnt + 1` bloków wartością `$FFFF` |
| `0x84` | `MV` | `dx.i8, dy.i8` | Kopiuje `1` blok z `axv_ref` z przesunięciem `(dx, dy)` — **precyzja `1 px`** (`lsl.l` + `swap` na 68020) |
| `0x85` | `MV_XOR` | `dx.i8, dy.i8, raw[32]` | Najpierw `MV(dx, dy)`, potem `eor.w` z `16` słowami resztki |
| `0x86` | `RAW` | `raw[32]` | Zapisuje `16` słów wprost do `fast_bpl` |
| `0x87` | `XOR_REF` | `raw[32]` | `axv_ref ^ raw` bez przesunięcia |
| `0x88` | `MV_FAST_RUN` | `dx.i8, dy.i8, cnt.u8` | Ten sam wektor ruchu `(dx, dy)` dla `cnt + 1` kolejnych bloków |
| `0x89` | `VQ` | `idx.u8` | Kopiuje `1` blok `16×16` ze słownika `vq_codebook[idx]` (**1 B zamiast 32 B!**) |
| `0x8A` | `VQ_RUN` | `idx.u8, cnt.u8` | Powtarza kafelek `vq_codebook[idx]` dla `cnt + 1` bloków |
| `0x8B` | `GMC_SKIP` | `cnt.u8` | Kopiuje `cnt + 1` bloków z `axv_ref` przesuniętych o globalny wektor `(gmc_dx, gmc_dy)` |

### Rozszerzenia `UMFL` w `v2.1.0` (`4 bpl`, `16` kol. `24-bit` AGA + warstwy `V64G`)
- **Flagi nagłówka (`hdr_buf+15`):**
  - `bit 3` (`0x08`) = `25 FPS` (połowa `50 Hz`)
  - `bit 4` (`0x10`) = włącz `60`-paskowy Copper gradient `COLOR0` (`init_vec_copper_grad`)
  - `bit 5` (`0x20`) = tryb **`4 bpl` (`16` kolorów, `BPLCON0 = $c205`)** + długość klatki `u32 BE` + `cur_frame_buf = 192 KB`
- **Nowe opcode'y klatki (`exec_axv_frame`):**
  - `12 = UMF_GRAD60` (`120 B`): `60 × u16 RGB12` → `cop_v_grad_ptrs`
  - `13 = UMF_SPR0_POS` (`4 B`): `HSTART.u16, VSTART.u16` → `v_set_spr0_pos`
  - `14 = UMF_SPR0_DATA` (`70 B`): `3 × u16 RGB12` + `64 B` obrazu `SPR0` `16×16`
  - `15 = UMF_PAL24` (`12 B`): `4 × [R, G, B]` → `v_apply_pal24`
  - `16 = UMF_PAL16` (`32 B`): `16 × u16 RGB12` → `cop_v_c0..c15` (w VBL, zero tearingu)
  - `17 = UMF_PAL16_24` (`48 B`): `16 × [R, G, B]` → **bezszwowa `24-bit` paleta AGA w Copper liście (`BPLCON3 LOCT=0/1`)**, zero tearingu
- **Audio `<base>.p14` (`14-bit` Paula `28 150 Hz`):** `UNI_PLAY` sprawdza najpierw `<base>.p14` (`s16be` mono @ `28 150 Hz` → `AUD0+AUD3` L, `AUD1+AUD2` P, `vol=64+1`, `DMACON=$820f`), a przy braku pliku używa `<base>.pcm` (`8-bit 14 075 Hz`).

---

## 4. Pozostałe obsługiwane formaty (zgodność wsteczna)

### `V64P` / `V64C` / `V64L` / `V64Q` / `V64G` (`640×480 @ 25/50 FPS`, wektory + AGA)
- **`V64P`** — surowe wielokąty (`op.i16`, `cnt.u16`, współrzędne `i16`).
- **`V64C`** — kompresja delta wierzchołków (`int8 dx, dy`, escape `$80` dla pełnych `i16`).
- **`V64L`** — `V64C` w blokach skompresowanych **LZ4**.
- **`V64Q`** — jak `V64L` + `8 B` nagłówka palety RGB12 + dynamiczna zmiana palety w środku strumienia przez opcode **`op = -2`** (`4× u16` RGB12).
- **`V64G`** — jak `V64L` (bez `8 B` nagłówka palety) + flaga `25 FPS` (`flags bit 3 = 0x08`) + **sprzętowe rozszerzenia AGA**:
  - **`op = -2`** (`8 B`): paleta `COLOR0..COLOR3` RGB12.
  - **`op = -3`** (`120 B`): **`60`-paskowy gradient Coppera `COLOR0`** co `4` linie (`0%` bitplanów, `0%` CPU).
  - **`op = -4`** (`4 B`): pozycja sprzętowego sprita **`SPR0`** (`HSTART.u16, VSTART.u16`).
  - **`op = -5`** (`70 B`): paleta (`COLOR17..19`, `3× u16`) + obraz **`SPR0` `16×16`** (`64 B`).
  - **`op = -6`** (`12 B`): **`24-bit` paleta AGA** (`4 × [R, G, B]`, zapisywana przez `BPLCON3` `LOCT=0/1`).
- Najlepszy dla: ostrych konturów i demosceny (*Bad Apple!!*: `2,57 MB`, *Median*: `3,85 MB`, *Intrinsic Gravity*: `9,70 MB`).

### `R32L` (`320×200 @ 25 FPS`, 32 kolory PLANAR + LZ4)
- `5` bitplanów planarnych `320×200` (`40 000 B` surowo na klatkę), blokowe **LZ4**, **scene-locked palette** + **XOR delta** między klatkami.
- Najlepszy dla: kolorowych animacji 3D i filmów (*HERO*: `22,86 MB` za `148 s`).

### `UMF1` (`640×480 @ 50 FPS`, lekki kompozytor proceduralny)
- Podzbiór `UMF2` bez bufora referencyjnego `axv_ref` (`UMF_END=0`, `UMF_PAL4=1`, `UMF_CLEAR=2`, `UMF_RECT=3`, `UMF_VEC=4`, `UMF_WORM=5`).
- Demo testowe: **`200,1 B / klatkę`** (`49 KB` za `250` klatek).

---

## 5. Koderzy i narzędzia PC (`tools/`)

| Skrypt | Przeznaczenie |
| :--- | :--- |
| `tools/auto_pack_yt.py` | Automatyczny analizator i paker filmów YouTube/MP4 (`V64Q` vs `R32L`) |
| `tools/vectorize_dynpal_640p.py` | Konwerter wideo `640×480` → `V64Q` (dynamiczna paleta `op = -2`, VFR) |
| `tools/build_r32_movie.py` | Konwerter wideo `320×200` → `R32L` (32 kolory planar, *scene-locked palette* + `XOR delta`) |
| `tools/v64c_to_v64l.py` | Pakowanie blokowe `V64C → V64L` (`LZ4 -9`) |
| `tools/build_hero_640_sharp.py` | Konwerter `640×480 @ 25 FPS` → `UMFL 4 bpl` (`unsharp mask` + `24-bit` Copper paleta `op=17` per scena) |
| `tools/build_hero_hybrid_umfl.py` | Koder hybrydowy `UMFL` (bloki `16×16` + `SPR0` + opcjonalny Copper gradient / cel-shading *XIII*) |
| `tools/demo_640p_src/uni_player.s` | Źródło asemblerowe **`UNI_PLAY`** (`vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -nosym`) |

*(Eksperymentalne skrypty `encode_umf2.py`, `encode_axv.py`, `encode_rdo_umf.py`, `build_umf_demo.py`, `build_r256_movie.py` oraz `r256_player.s` zostały usunięte z `tools/` — ich historia pozostaje w gicie).*

---

## 6. Kompilacja `UNI_PLAY`

```bash
SRC=tools/demo_640p_src
vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -nosym -I"$SRC" "$SRC/uni_player.s" -o UNI_PLAY
```
