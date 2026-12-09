# Architektura techniczna — Amiga 1200 Vector Engine 3D (`v2.0.0`)

## 1. Potok renderowania klatki (`640×480` AGA, 256 kolorów)

1. **Czyszczenie bufora Chunky (`307 200 B`, Fast RAM):** Szybkie zerowanie 16-bajtowe bufora pikseli w pamięci Fast RAM.
2. **Tło gwiazd 3D (`vec_draw_stars`):** Projekcja perspektywiczna 350 gwiazd w przestrzeni `3D -> 2D` z przycięciem do okna `640×480`.
3. **Czyszczenie 16-bitowego Z-Bufora (`614 400 B`, Fast RAM):** Inicjalizacja wszystkich `307 200` słów wartością maksymalnej głębi `$7fff`.
4. **Transformacja i oświetlenie wierzchołków (`vec_transform_hp_mesh`):**
   * Obrót macierzą `3×3` w arytmetyce stałoprzecinkowej `8.8`.
   * Projekcja perspektywiczna `sx = (x * 440) / z + 320`, `sy = (y * 440) / z + 240`.
   * Wyliczenie jasności Gourauda oraz składowej lustrzanej Phonga względem wektora światła 3D.
5. **Rasteryzacja trójkątów z Z-Buforem (`vec_fill_gouraud_tri`):**
   * Backface culling w przestrzeni ekranu.
   * Interpolacja krawędzi i wypełnianie linii poziomych (`scanline`) z testem głębi `Z` oraz zaciśnięciem indeksu odcienia w obrębie 32-kolorowej rampy materiałowej (`0..31`).
6. **Konwersja Chunky-to-Planar (`c2p_640x480_to_aga`):** Rozdzielenie 8-bitowych pikseli na 8 ciągłych bitplanów (`38 400 B` na bitplan) w ukrytym buforze `ScreenBuffer` w pamięci Chip RAM.
7. **Przełączenie buforów (`ChangeScreenBuffer` + `WaitTOF`):** Sprzętowa zamiana wyświetlanego bufora podczas wygaszania pionowego (`VBLANK`).

## 2. Synchronizacja audio Paula `.MOD` (`50 Hz VBL`)

* W `src/gfx_engine.i` funkcja `sys_takeover` rejestruje serwer przerwania systemowego `INTB_VERTB` (`_LVOAddIntServer`), który wywołuje `pt_music` dokładnie **50 razy na sekundę** (PAL VBL).
* Dzięki temu odtwarzanie 4-kanałowego modułu ProTracker `.MOD` (`assets/demo_track.mod`) zachowuje stałe tempo niezależnie od aktualnego obciążenia procesora przez scenę 3D oraz trybu JIT.

## 3. Interfejs międzyprocesowy IPC (`"VECT"`)

Silnik sprawdza przy starcie rejestr `a0` pod kątem nagłówka `IPC_MAGIC_ID` (`"VECT"`). W trybie IPC zewnętrzna aplikacja może przekazać własny wskaźnik procedury audio (`IPC_AUDIO_PTR`) oraz docelową liczbę klatek (`IPC_FRAME_CNT`).
