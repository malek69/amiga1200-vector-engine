# Changelog

## [v1.3.0] - 2026-12-05
### Added
- **Pełny silnik wektorowy 3D w czasie rzeczywistym (50.00 FPS PAL):** macierze obrotu 3×3 (`math3d.i`), obcinanie *near-plane* (`clipper3d.i`), sortowanie głębi (`depth_sort.i`), cieniowanie kierunkowe *dot-product* (`lighting3d.i`) oraz planarny rasteryzer Fast RAM -> Chip RAM (`fast_planar.i`).
- **Wielobiektowe sceny i pole gwiazd 3D:** jednoczesne renderowanie stacji *Ether Core* i statków (*Vespera Interceptor* / *Leviathan*) na tle 64 gwiazd 3D (`planar_stars.i`).
- **HUD odprawy, Copper i Paula SFX:** wielobarwny raster Coppera (`gfx_engine.i`), efekt dalekopisu 8×8 (`hud_text.i`) z kliknięciami układu Paula (`paula_sfx.i`) oraz wybór opcji misji `[1]` / `[2]` zwracany przez `IPC_CHOICE_OUT`.
- **Strumieniowy loader AmigaDOS (`disk_loader.i`):** dynamiczne wczytywanie binarnych modeli `scene_mesh.vec` z dysku bez wyłączania przerywnika.
- **Konwerter z Blendera (`tools/blender_obj2vec.py`):** eksport modeli `.obj` do źródeł `.i` oraz plików binarnych `.vec`.

## [v1.2.0] - 2026-11-29
- Dwukierunkowy protokół IPC `"VECT"` (`engine_ipc.i`) dla silników **Aura 3D** i **Aether Falcon Vanguard**.
