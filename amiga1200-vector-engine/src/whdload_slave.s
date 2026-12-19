; WHDLoad v17 Slave - VectorEngine3D AGA (THEA1200 v1.0.5)
; vasm: -m68020 -Fhunkexe -kick1hunks -no-opt -nosym (0x HUNK_RELOC32)
WHDLOAD_VERSION EQU 17
WSF_NoError EQU (1<<1)
WSF_EmulTrap EQU (1<<2)
WSF_ReqAGA EQU (1<<5)
resload_Abort EQU 4
resload_LoadFile EQU 8
resload_FlushCache EQU 84
HUNK_HEADER EQU $03F3
HUNK_CODE EQU $03E9
HUNK_DATA EQU $03EA
HUNK_BSS EQU $03EB
HUNK_RELOC32 EQU $03EC
HUNK_END EQU $03F2
MAX_HUNKS EQU 32
section code,code
ws:
dc.l ws_end-ws ; +0: ws_Security
dc.b "WHDLOADS" ; +4: ws_ID
dc.w WHDLOAD_VERSION ; +12: ws_Version (17)
dc.w WSF_NoError|WSF_EmulTrap|WSF_ReqAGA ; +14: ws_Flags ($0026)
dc.l $00100000 ; +16: ws_BaseMemSize (1 MB Chip)
dc.l 0 ; +20: ws_ExecInstall
dc.w _start-ws ; +24: ws_GameLoader
dc.w 0 ; +26: ws_CurrentDir
dc.w 0 ; +28: ws_DontCache
dc.b 0 ; +30: ws_keydebug
dc.b $59 ; +31: ws_keyexit (F10)
dc.l $00680000 ; +32: ws_ExpMem (6.5 MB <= 7.5 MB)
dc.w _n-ws ; +36: ws_name
dc.w _c-ws ; +38: ws_copy
dc.w _i-ws ; +40: ws_info
dc.w 0 ; +42: ws_kickname
dc.l 0 ; +44: ws_kicksize
dc.w 0 ; +48: ws_kickcrc
dc.w _cfg-ws ; +50: ws_config
_n: dc.b "Vector Engine 3D AGA",0
_c: dc.b "2026 Malek69 / AuraStudio",0
_i: dc.b "AGA 640x480 3D Demo (THEA1200 v1.0.5)",0
_cfg: dc.b 0
_exe: dc.b "VECTOR_ENGINE",0
even
_start:
lea _resload(pc),a1
move.l a0,(a1)
move.l a0,a2
lea _chip_ptr(pc),a1
move.l #$00002000,(a1)
lea ws(pc),a0
move.l 32(a0),d0 ; Baza ExpMem wpisana przez WHDLoad
lea _fast_ptr(pc),a1
move.l d0,(a1)
; Bufor tymczasowy na plik EXE w górnej części ExpMem (+3 MB)
move.l d0,a1
add.l #$00300000,a1
lea _file_buf(pc),a3
move.l a1,(a3)
lea _exe(pc),a0
jsr resload_LoadFile(a2)
move.l _file_buf(pc),a4
cmp.l #HUNK_HEADER,(a4)+
bne.w _fail
.skip_libs:
move.l (a4)+,d0
beq.s .libs_done
lsl.l #2,d0
add.l d0,a4
bra.s .skip_libs
.libs_done:
move.l (a4)+,d4 ; Liczba hunków
move.l (a4)+,d5 ; Pierwszy hunk
move.l (a4)+,d6 ; Ostatni hunk
cmp.l #MAX_HUNKS,d4
bhi.w _fail
lea hb(pc),a5
move.l d5,d7
.alloc_loop:
cmp.l d6,d7
bgt.s .alloc_done
move.l (a4)+,d0
move.l d0,d1
and.l #$3FFFFFFF,d0
lsl.l #2,d0
addq.l #8,d0
and.l #$FFFFFFF8,d0 ; Wyrównanie 64-bit AGA
btst #30,d1 ; MEMF_CHIP?
bne.s .alloc_chip
lea _fast_ptr(pc),a0
bra.s .do_alloc
.alloc_chip:
lea _chip_ptr(pc),a0
.do_alloc:
move.l (a0),d2
move.l d2,0(a5,d7.w*4)
add.l d0,(a0)
addq.l #1,d7
bra.s .alloc_loop
.alloc_done:
moveq #0,d7
lea hb(pc),a5
.parse_hunks:
cmp.l d6,d7
bgt.w .run
move.l (a4)+,d0
and.l #$3FFFFFFF,d0
cmp.l #HUNK_CODE,d0
beq.s .copy_hunk
cmp.l #HUNK_DATA,d0
beq.s .copy_hunk
cmp.l #HUNK_BSS,d0
beq.s .clear_bss
cmp.l #HUNK_RELOC32,d0
beq.s .reloc32
cmp.l #HUNK_END,d0
beq.s .end_hunk
bra.w _fail
.copy_hunk:
move.l (a4)+,d1
move.l 0(a5,d7.w*4),a0
tst.l d1
beq.s .parse_hunks
subq.l #1,d1
.cp: move.l (a4)+,(a0)+
dbf d1,.cp
bra.s .parse_hunks
.clear_bss:
move.l (a4)+,d1
move.l 0(a5,d7.w*4),a0
tst.l d1
beq.s .parse_hunks
subq.l #1,d1
.cl: clr.l (a0)+
dbf d1,.cl
bra.s .parse_hunks
.reloc32:
move.l 0(a5,d7.w4),a0
.r_blk: move.l (a4)+,d1
beq.s .parse_hunks
move.l (a4)+,d2
move.l 0(a5,d2.w4),d3
subq.l #1,d1
.r_off: move.l (a4)+,d0
add.l d3,0(a0,d0.l)
dbf d1,.r_off
bra.s .r_blk
.end_hunk:
addq.l #1,d7
bra.w .parse_hunks
.run:
move.l _resload(pc),a2
jsr resload_FlushCache(a2) ; jsr 84(a2) bez uprzywilejowanego movec
lea hb(pc),a5
move.l (a5),a0
jsr (a0)
move.l _resload(pc),a2
pea 0.w ; TDREASON_OK
move.l (sp)+,-(sp)
pea 0.w
jmp resload_Abort(a2)
_fail:
move.l _resload(pc),a2
pea -1.w
jmp resload_Abort(a2)
even
_resload: dc.l 0
_file_buf: dc.l 0
_chip_ptr: dc.l 0
_fast_ptr: dc.l 0
hb: ds.l MAX_HUNKS ; 32 sloty tablicy hunków
ws_end:
end
