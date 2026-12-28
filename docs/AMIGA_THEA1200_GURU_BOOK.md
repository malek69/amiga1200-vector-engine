# Amiga 1200 & THEA1200 — Guru Book (Referencja `HUNK_EXE` i `WHDLoad v17`)

Zwięzła referencja techniczna oparta na specyfikacji AmigaOS NDK i `whdload.i`.

---

## 1. Struktura pliku wykonywalnego `HUNK_EXE`

| Kod | Nazwa | Rola |
| :--- | :--- | :--- |
| `$000003F3` | `HUNK_HEADER` | Liczba hunków, zakres indeksów i tabela rozmiarów (w `u32` BE) |
| `$000003E9` | `HUNK_CODE` | Kod maszynowy M68k |
| `$000003EA` | `HUNK_DATA` | Zainicjalizowane dane |
| `$000003EB` | `HUNK_BSS` | Niezainicjalizowane bufory (`0 B` w pliku) |
| `$000003EC` | `HUNK_RELOC32` | Tabela relokacji 32-bit (**niedozwolona w `.slave`**) |
| `$000003F2` | `HUNK_END` | Koniec hunku |

* **Flagi pamięci w `HUNK_HEADER`:** `$40000000` (`MEMF_CHIP` — sekcje `_c`: bitplany, Copper, audio Paula) | `$80000000` (`MEMF_FAST` — kod i bufory CPU).
* **Kompilacja programu (`AmigaDOS` / `.hdf`):** `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -nosym -I. main.s -o PROGRAM`
* **Kompilacja `.slave` (WHDLoad):** `vasmm68k_mot -m68020 -Fhunkexe -kick1hunks -no-opt -nosym -I. whdload_slave.s -o Nazwa.slave` (1 hunk, 100% PC-relatywny).

---

## 2. Nagłówek `WHDLOADS` (`ws_Version = 17`, `54 B`)

| Offset | Rozmiar | Pole | Wartość |
| :--- | :--- | :--- | :--- |
| `+$00` | `4 B` | `ws_Security` | `moveq #-1,d0; rts` (`$70FF4E75`) |
| `+$04` | `8 B` | `ws_ID` | `"WHDLOADS"` |
| `+$0C` | `2 B` | `ws_Version` | `17` |
| `+$0E` | `2 B` | `ws_Flags` | np. `$1032` (`NoError \| Req68020 \| ReqAGA \| ClearMem`) |
| `+$10` | `4 B` | `ws_BaseMemSize` | `$00200000` (`2 MB` Chip RAM) |
| `+$18` | `2 B` | `ws_GameLoader` | `_start - ws` |
| `+$1F` | `1 B` | `ws_keyexit` | `$59` (`F10`) |
| `+$20` | `4 B` | `ws_ExpMem` | żądany Fast RAM (WHDLoad nadpisuje adresem przydziału) |
| `+$24` | `6 B` | `ws_name/copy/info` | `3 ×` offset relatywny do `ws` |
| `+$32` | `2 B` | `ws_config` | `0` (wymagane dla `ws_Version >= 17`) |

---

## 3. Wybrane offsety `resload` (`a0` przy wejściu)

| Offset | Funkcja | Uwaga |
| :--- | :--- | :--- |
| `4` (`$04`) | `resload_Abort` | Wywoływać przez **`jmp 4(a0)`** z `pea 0.w` (`TDREASON_OK`) |
| `8` (`$08`) | `resload_LoadFile` | `a0` = nazwa pliku, `a1` = cel |
| `52` (`$34`) | `resload_LoadFileOffset` | `d0` = rozmiar, `d1` = offset, `a0` = nazwa, `a1` = cel |
| `116` (`$74`) | `resload_FlushCache` | Bezpieczne czyszczenie cache (`68000–68060`) |

* **Zakaz `movec`** w `.slave` — rejestry uprzywilejowane (`VBR`, `CACR`, `TC`) należą do WHDLoad.
* **Struktura `.lha`:** brak katalogu `S/`; podwójna ikona `WBPROJECT` (`Nazwa.info` i `Nazwa/Nazwa.info`).
