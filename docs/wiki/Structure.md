**Wiki:** [Home](Home.md) | [Architektura](Architecture.md) | [Kodeki](Codecs-and-Formats.md) | [Mapa Pamięci](Memory-Map.md) | [AGA & Paula](Hardware-AGA-Paula.md) | [WHDLoad & THEA1200](WHDLoad-and-THEA1200.md) | [Narzędzia](Tools-and-Pipeline.md) | [Struktura](Structure.md) | [API](API-Reference.md)

---

# Struktura repozytorium (`v2.0.9`)

```text
amiga1200-vector-engine/
├── README.md / README_EN.md          # Główny opis projektu (PL / EN)
├── CHANGELOG.md / CHANGELOG_EN.md    # Historia zmian
├── ROADMAP.md                        # Plan rozwoju
├── THEA1200_TECHNICAL_NOTES.md       # Specyfikacja THEA1200 v1.0.5 (WHDLoad, AGS, Manhattan)
├── WHDLOAD_AND_EMULATORS_NOTES.md    # WHDLoad, Amiberry, FS-UAE, WinUAE, RetroArch PUAE
├── archive/
│   ├── legacy_players/               # Starsze odtwarzacze zastąpione przez UNI_PLAY
│   ├── build_stage1/                 # Archiwalne dane Stage 1
│   └── tools/                        # Historyczne skrypty konwersji
├── assets/                           # demo_track.mod, pal256.bin, sin1024.bin
├── data/                             # hp_meshes.i, rgb32_256.i
├── docs/
│   ├── AMIGA_THEA1200_GURU_BOOK.md   # Złote zasady HUNK_EXE, WHDLoad v17 i THEA1200
│   ├── ARCHITECTURE.md               # Architektura VectorEngine3D v2.0.0
│   ├── CODECS.md                     # Pełna specyfikacja bajtowa formatów UNI_PLAY
│   ├── ENGINE_v1.0.md / v1.1.md      # Dokumentacja historyczna
│   ├── MAKING_OF.md                  # Historia powstawania projektu
│   └── wiki/                         # Wiki projektu (ten katalog)
├── src/                              # Źródła VectorEngine3D (main.s, c2p, Z-Buffer, Paula, IPC)
└── tools/
    ├── demo_640p_src/
    │   ├── uni_player.s              # Główny uniwersalny odtwarzacz UNI_PLAY (7,6 KB)
    │   ├── vec_raster_640p.i         # Rasteryzator wektorowy 640×480
    │   ├── gfx_astral_2bpl.i         # Grafika menu (2 bpl)
    │   └── gfx_astral_4bpl.i         # Grafika menu (4 bpl)
    ├── demo_2d_src/                  # Starszy silnik 2D/WHDLoad
    ├── auto_pack_yt.py               # Automat YT/MP4 → UNI_PLAY
    ├── vectorize_dynpal_640p.py      # Wideo → V64Q
    ├── build_r32_movie.py            # Wideo → R32L (32 kol. planar)
    ├── v64c_to_v64l.py               # Pakowanie blokowe LZ4 -9
    ├── build_scenowy_hdf.py          # DEMO_MENU + bootowalne RDB .hdf
    └── gen_wiki.py                   # Generator API-Reference.md
```

*(Katalogi `demos/` i `releases/` są ignorowane przez `.gitignore` — wydania binarne są publikowane w GitHub Releases).*
