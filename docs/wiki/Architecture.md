**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# Architektura (`UNI_PLAY` + `VectorEngine3D`)

Projekt składa się z dwóch niezależnych, uzupełniających się warstw:
1. **`UNI_PLAY`** (`tools/demo_640p_src/uni_player.s`, **`11 KB`**, `code = 8 699 B`) — lekki bare-metalowy odtwarzacz AGA dla cutscenek, dem wektorowych i strumieni wideo (`14-bit` Paula `.p14`, atomowy VBL swap, `UMFL 4 bpl 24-bit`).
2. **`VectorEngine3D`** (`src/main.s`, `v2.0.3`) — silnik grafiki 3D czasu rzeczywistego z Z-Buforem i cieniowaniem Gouraud/Phong.

*(W ekosystemie projektu gry 3D w czasie rzeczywistym realizuje `aura3d-aga-engine`, a `amiga1200-vector-engine` dostarcza lekki moduł `UNI_PLAY` do cutscenek i dem).*

---

## 1. Architektura `UNI_PLAY` (v2.0.9)

Wywołanie CLI: `UNI_PLAY DH0:<nazwa>`

1. **Autodetekcja pliku:** otwiera `<nazwa>.v64`, a jeśli brak — `<nazwa>.r32`.
2. **Audio:** otwiera opcjonalny plik `<nazwa>.pcm` (`8-bit signed PCM` mono, podwójny bufor `16 KB` w Chip RAM przez **Paula DMA**).
3. **Dyspozytor po `magic` (pierwsze `4 B` nagłówka):**
   * **`V64P` / `V64C` / `V64L` / `V64Q`** → `run_vector_engine` (`640×480 @ 50 FPS`, `2 bpl`, dynamiczna paleta Coppera `op = -2`, VFR).
   * **`R32L`** → `run_raster_engine` (`320×200 @ 25 FPS`, `5 bpl` = `32` kol. planar, `LZ4 -9`, *scene-locked palette* + `XOR delta`).
   * **`UMF1`** → `run_umf_engine` (lekki kompozytor proceduralny).
   * **`AXV1` / `UMF2` / `UMFL`** → `run_umf2_engine` (hybrydowe makrobloki `16×16` + `MV 1 px` + `VQ` + `GMC` + `UMF_VEC_C` + `UMF_WORM` + blokowy `LZ4 -9`).
4. **Synchronizacja:** wspólny zegar `hw_vbl_cnt` (`50 Hz PAL`); w razie cięższej klatki na wolniejszym CPU nadmiarowa klatka jest płynnie pomijana (*dynamic frame skip*), utrzymując synchronizację audio-wideo.
5. **Wyjście:** `ESC` / `LMB` / `Fire` z debouncem i pełnym przywróceniem Coppera oraz widoku `old_acti_view`.

---

## 2. Potok renderowania `VectorEngine3D` (`640×480×256` AGA)

1. **Czyszczenie Chunky (`307 200 B`, Fast RAM):** szybkie zerowanie 16-bajtowe bufora pikseli.
2. **Tło gwiazd 3D (`vec_draw_stars`):** projekcja `350` gwiazd `3D → 2D` z przycięciem do `640×480`.
3. **Czyszczenie 16-bitowego Z-Bufora (`614 400 B`, Fast RAM):** inicjalizacja wartością `$7fff`.
4. **Transformacja i oświetlenie (`vec_transform_hp_mesh`):** obrót macierzą `3×3` (`8.8` fixed-point), projekcja `sx = (x * 440) / z + 320`, `sy = (y * 440) / z + 240`, jasność Gourauda i składowa lustrzana Phonga.
5. **Rasteryzacja z Z-Buforem (`vec_fill_gouraud_tri`):** backface culling, scanline z testem głębi `Z`, `32`-kolorowa rampa materiałowa (`0..31`).
6. **Chunky-to-Planar (`c2p_640x480_to_aga`):** rozdzielenie `8`-bitowych pikseli na `8` ciągłych bitplanów (`38 400 B` każdy) w ukrytym buforze Chip RAM.
7. **Przełączenie buforów (`ChangeScreenBuffer` + `WaitTOF`).**

### Interfejs IPC (`"VECT"`)
Przy starcie silnik sprawdza rejestr `a0` pod kątem `IPC_MAGIC_ID` (`"VECT"`). Zewnętrzna aplikacja może przekazać własny wskaźnik procedury audio (`IPC_AUDIO_PTR`) i docelową liczbę klatek (`IPC_FRAME_CNT`).

---

## 3. Uruchamianie z `.hdf` (`DEMO_MENU`)
* Na Kickstarcie 3.1 (bez katalogu `C/`) `S/startup-sequence` zawiera wyłącznie jedną linię: `DEMO_MENU`.
* **`DEMO_MENU`** uruchamia wybrane dema bezpośrednio przez **`dos.library Execute()` (`-222(a6)`)** — zero zależności od `C:Execute` ani `C:Delete`.
