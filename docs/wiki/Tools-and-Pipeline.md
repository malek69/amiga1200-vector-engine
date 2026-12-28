**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# Narzędzia PC (`tools/`) i Pipeline

## 1. Aktywne narzędzia `UNI_PLAY` / `v2.0.9`

| Skrypt | Rola |
| :--- | :--- |
| **`tools/auto_pack_yt.py`** | Automatyczny konwerter YT/MP4 → `UNI_PLAY` (analizuje sceny i sam wybiera `V64Q` vs `R32L` + generuje `.pcm` `14 075 Hz`) |
| **`tools/vectorize_dynpal_640p.py`** | Wektoryzacja wideo `640×480` → **`V64Q`** (4 kolory AGA, dynamiczna paleta `op = -2`, VFR) |
| **`tools/vectorize_4col_640p.py`** | Wektoryzacja 4-kolorowa `640×480` |
| **`tools/vectorize_stream_640p.py`** | Wektoryzacja strumieniowa `640×480` |
| **`tools/v64c_to_v64l.py`** | Pakowanie blokowe `V64C → V64L` (`lz4 -9 -B4 -c`) |
| **`tools/build_r32_movie.py`** | Konwerter wideo → **`R32L`** (`320×200 @ 25 FPS`, 32 kol. planar, *scene-locked palette* + `XOR delta` + `LZ4 -9`) |
| **`tools/build_scenowy_hdf.py`** | Generator `DEMO_MENU` i bootowalnych obrazów RDB `.hdf` (`xdftool` + `rdbtool`) |
| **`tools/build_astral_hdf.py`** / **`build_640p_demos.py`** / **`build_flukes_640p.py`** | Skrypty budujące paczki dem `640×480` |

## 2. Narzędzia silnika 3D & dokumentacji

| Skrypt | Rola |
| :--- | :--- |
| **`tools/build_engine.py`** / **`build_v203.py`** | Kompilacja i pakowanie `VectorEngine3D` |
| **`tools/rebuild_105_pack.py`** / **`publish_thea1200_pack.py`** | Budowa i publikacja paczki `thea1200-stock-v1.0.5-pack` |
| **`tools/gen_phong_lut.py`** / **`gen_recip_table.py`** | Generatory tablic LUT dla cieniowania i projekcji 3D |
| **`tools/obj_to_hp_mesh.py`** | Konwerter modeli `.obj` → siatki `.hp3d` |
| **`tools/audio_conv.py`** / **`mod_synth.py`** / **`pro_mod_gen.py`** | Konwersja i synteza audio Paula / `.MOD` |
| **`tools/png_to_aga.py`** | Konwersja obrazów PNG do formatów planarnych AGA |
| **`tools/gen_wiki.py`** | Automatyczne generowanie [API-Reference.md](API-Reference.md) |

---

## 3. Polecenia kompilacji (`vasmm68k_mot`)

```bash
# Uniwersalny odtwarzacz UNI_PLAY (7,6 KB)
SRC=tools/demo_640p_src
vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -nosym -I"$SRC" "$SRC/uni_player.s" -o UNI_PLAY

# Główny silnik 3D (VectorEngine3D)
vasmm68k_mot -m68040 -Fhunkexe -kick1hunks -nosym -I. src/main.s -o VECTOR_ENGINE

# WHDLoad .slave (obowiązkowe -no-opt!)
vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym -I. src/whdload_slave.s -o Nazwa.slave
```
