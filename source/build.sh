#!/bin/bash
set -e; cd "$(dirname "$0")"; P=/c/devkitPro/devkitARM/bin/arm-none-eabi-; O=${OUT:-fifth-chair}; B=build/o_$O; mkdir -p $B
CF="$DBG -O2 -mcpu=arm7tdmi -mthumb -mthumb-interwork -ffast-math -fno-strict-aliasing -Wall -Wno-misleading-indentation -Wno-parentheses -Wno-unused -Isrc"
F="main game"; for f in $F; do ${P}gcc $CF -c src/$f.c -o $B/$f.o & done
${P}gcc $CF -O3 -fno-tree-loop-distribute-patterns -marm -c src/render.c -o $B/render.o & [ build/data.o -nt src/data.s ] && [ -z "$(find data -newer build/data.o)" ] || ${P}gcc -c src/data.s -o build/data.o & wait
${P}gcc -mthumb -mthumb-interwork -specs=gba.specs $(for f in $F render; do echo $B/$f.o; done) build/data.o -Wl,-Map,$B/game.map -o $B/game.elf
${P}objcopy -O binary $B/game.elf $O.gba; /c/devkitPro/tools/bin/gbafix.exe $O.gba -tFIFTHCHAIR -cZCHE -m01 >/dev/null
${P}size -A $B/game.elf | grep -E "iwram|bss|ewram"; ls -la $O.gba | awk '{print $5,$9}'
