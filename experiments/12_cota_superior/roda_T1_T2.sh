#!/usr/bin/env bash
# T1 (m=7) e T2 (m=8) do PROMPT.md, em sequência, uma coisa por vez.
# Espera o fim da cadeia h=7 L=60 (crt.py + extende_rigor H=7) antes de começar.
# Uso: setsid nohup bash roda_T1_T2.sh PID_A_ESPERAR > T1_T2.log 2>&1 &
cd "$(dirname "$0")"
ESPERA=${1:-}; M1=${M1:-7}; M2=${M2:-8}
if [ -n "$ESPERA" ]; then
  echo "=== aguardando pid $ESPERA ($(date '+%F %T'))"
  while kill -0 "$ESPERA" 2>/dev/null; do sleep 60; done
fi
echo "=== T1 início $(date '+%F %T')"; free -m | head -2
diad() { python3 -c "import sys; print(round(float(sys.argv[1])*64)/64)" "$1"; }
cert() { # m cols ta tb tg tol -> imprime e devolve linha de resultado
  local tag="cert_m$1_c$2"
  python3 -I medir.py ./cotasup "$@" 2> "stderr_$tag.txt" | tee "$tag.out"
  grep -v '^col' "stderr_$tag.txt"; grep '^col' "stderr_$tag.txt" | tail -3
}
# --- T1: otimiza θ em m=7 (float, sem certificar) ---
python3 -I opt.py $M1 20 | tee opt_m$M1.log
read -r _ _ TH <<<"$(tail -1 opt_m$M1.log | tr -d '[],')"
set -- $TH; TA=$(diad "$1"); TB=$(diad "$2"); TG=$(diad "$3")
echo "theta diádico m=$M1: $TA $TB $TG"
cert $M1 80 "$TA" "$TB" "$TG" 1e-8
R=$(python3 - <<EOF
import re; s=open('cert_m${M1}_c80.out').read()
lf=float(re.search(r'lam_float=([\d.]+)',s).group(1)); lc=float(re.search(r'lam_cert=([\d.]+)',s).group(1)); print(lc/lf)
EOF
)
echo "razão lam_cert/lam_float (m=$M1, 80 col) = $R"
if python3 -c "import sys; sys.exit(0 if float('$R')>1.001 else 1)"; then
  echo "w não convergiu: repetindo com 400 colunas"; cert $M1 400 "$TA" "$TB" "$TG" 1e-9
fi
echo "=== T1 fim $(date '+%F %T')"
# --- T2: m=8 com os θ de m=7 (sem otimizar aqui) ---
DISP=$(free -m | awk '/^Mem/{print $7}')
echo "=== T2 memória disponível ${DISP} MB"
if [ "$DISP" -lt 7500 ]; then echo "memória insuficiente para m=$M2; T2 NÃO rodado"; exit 0; fi
echo "=== T2 início $(date '+%F %T')"
cert $M2 60 "$TA" "$TB" "$TG" 1e-7
echo "=== T2 fim $(date '+%F %T')"
