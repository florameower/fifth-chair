cd "$(dirname "$0")/.."; export PATH="/c/msys64/mingw64/bin:$PATH"; H=${MGBA_HEADLESS_DIR:?folder holding mgba_headless}
for f in 0 2 4; do ($H/mgba_headless.exe c$f.gba --frames ${1:-9000} --fresh-save --shot 640:build/p$f.ppm --peek 02000000:64 2>/dev/null | grep hex | py -c "
import sys,re,struct; g=struct.unpack('<16I',bytes.fromhex(re.search(r'\"hex\": \"(\w+)',sys.stdin.read())[1])); print($f,'worst',g[7],'render',g[12],'objs',g[13],'sprites',g[14],'at %x'%g[11],'door worst',g[10],'late',g[0],'/',g[8])") & done; wait
