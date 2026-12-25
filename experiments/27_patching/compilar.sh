#!/bin/sh
# compilar.sh -- compila os binários da etapa 27 em $1 (padrão: /tmp/knight27).
# Mesmas flags para todos os métodos. O gerador do exp. 08 (bt e dnc) é compilado da
# versão versionada no commit 07774cd (o checkout pode ter alterações locais nele).
set -e
B=${1:-/tmp/knight27}
AQUI=$(cd "$(dirname "$0")" && pwd)
RAIZ=$(cd "$AQUI/../.." && pwd)
CF="-O2 -march=native"
mkdir -p "$B/c2008"
git -C "$RAIZ" show 07774cd:experiments/08_heuristicas/dnc_blocos/c2008/gerador.c > "$B/c2008/gerador.c"
git -C "$RAIZ" show 07774cd:experiments/08_heuristicas/dnc_blocos/c2008/motor.h > "$B/c2008/motor.h"
gcc $CF -o "$B/gerador" "$B/c2008/gerador.c"
gcc $CF -Wall -o "$B/patching" "$AQUI/patching.c"
gcc $CF -Wall -o "$B/warnsdorff27" "$AQUI/warnsdorff27.c"
gcc $CF -Wall -o "$B/fase1" "$AQUI/fase1.c"
gcc $CF -I"$B/c2008" -o "$B/bt_despejo" "$AQUI/bt_despejo.c"
gcc --version | head -1
echo "binarios em $B"
