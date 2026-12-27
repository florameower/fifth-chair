# bot.sh frames : three test players at once
cd "$(dirname "$0")/.."; export PATH="/c/msys64/mingw64/bin:$PATH"; H=${MGBA_HEADLESS_DIR:?folder holding mgba_headless}
A=$(/c/devkitPro/devkitARM/bin/arm-none-eabi-nm build/o_b1/game.elf | awk '$3=="blog"{print $1}')
for s in 1 2 3; do SH[$s]=""; for f in ${SHOTS}; do SH[$s]="${SH[$s]} --shot $f:build/e${s}_$f.ppm"; done; done
for s in 1 2 3; do $H/mgba_headless.exe b$s.gba --frames $1 --fresh-save ${SH[$s]} --peek 02000000:64 --peek $A:1024 > build/bot$s.txt 2>&1 & done; wait
py - <<'P'
import re,struct
for s in(1,2,3):
    h=re.findall(r'"hex": "([0-9a-f]+)"',open(f'build/bot{s}.txt').read()); g=struct.unpack('<16I',bytes.fromhex(h[0])); b=struct.unpack('<256I',bytes.fromhex(h[1]))
    print('--- player',s,'WON' if g[9]==0x600d else 'not finished','at floor',(g[10]>>16)&255,'xy',g[10]&255,g[10]>>8&255,'steps',g[11],'grade',g[12]&65535,'fights',g[12]>>16,'stuck',g[13],'held',g[14],'| worst walking frame',g[7],'of 561792 late',g[0],'/',g[8],'worst battle frame',g[15])
    for i in range(0,60*4,4):
        if b[i+1]: print('  floor %d grade %d low%% %d minute %.1f steps %d fights %d money %d inv %x'%(b[i]&255,b[i]>>8&255,b[i]>>16,b[i+1]/3600,b[i+2]&65535,b[i+2]>>16,b[i+3]&65535,b[i+3]>>16))
P
