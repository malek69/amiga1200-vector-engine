#!/usr/bin/env bash
cd /home/malek69/amiga1200-vector-engine || exit 1
exec fs-uae --amiga_model=A1200 --cpu=68040 --jit_compiler=1 --cachesize=8192 --uae_mmu_model=0 --chip_memory=2048 --fast_memory=8192 --fullscreen=0 --window_width=768 --window_height=576 --keep_aspect=1 --hard_drive_0="$(pwd)/build_stage1" --automatic_input_grab=0 --floppy_drive_0_sounds=0 --floppy_drive_1_sounds=0
