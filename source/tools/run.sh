# run.sh rom frames "key specs" "shot frames" out.png [peek] : drive the emulator, make a contact sheet
H=${MGBA_HEADLESS_DIR:?folder holding mgba_headless}; export PATH="/c/msys64/mingw64/bin:$PATH"; o=$(basename $5 .png); a=""; for s in $4; do a="$a --shot $s:build/shot_${o}_$s.ppm"; done; k=""; for x in $3; do k="$k --key $x"; done
$H/mgba_headless.exe $1 --frames $2 --fresh-save $k $a $6 2>&1 | tail -${TAILN:-6}
py -c "
import sys; from PIL import Image
f=sys.argv[2:]; n=len(f); c=min(4,n); s=Image.new('RGB',(c*484,((n+c-1)//c)*324))
for i,x in enumerate(f): s.paste(Image.open(f'build/shot_{sys.argv[1]}_{x}.ppm').resize((480,320),0),(i%c*484,i//c*324))
s.save('build/$o.png')" $o $4; rm -f build/shot_${o}_*.ppm
