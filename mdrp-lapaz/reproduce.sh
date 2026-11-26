#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

PAIRS="2025,2026 2027,2028 2029,2030 2031,2032 2033,2034"
SCENARIOS="S1_baja S2_moderada S3_media S4_alta"
EXP=results/experiments
STAMP=$(date +%Y%m%d_%H%M%S)
PY=${PYTHON:-python}

export OSRM_URL=${OSRM_URL:-http://localhost:5000}
export USE_EUCLIDEAN_ON_FAILURE=${USE_EUCLIDEAN_ON_FAILURE:-0}
export MPLBACKEND=${MPLBACKEND:-Agg}

usage() {
  cat <<EOF
Uso: bash reproduce.sh <objetivo> [argumentos]

  smoke          S1, semilla 2025, con OSRM; compara contra $EXP/20261024_repro_check (~2 min)
  smoke-euclid   S1, semilla 2025, sin OSRM; compara contra $EXP/20261023_232220_euclid (~1 min)
  circuity       Circuidad y velocidad de la red (results/circuity_<fecha>/)
  main           Campaña OSRM principal, 40 corridas (Tablas 2, 3 y 5; Fig. 2 y 3)
  euclid         Control euclidiano a 651.1 m/min
  kappa          Control euclidiano a 472.1 m/min (651.1 / kappa)
  updfirst       Orden inverso de las fases de cada época (Tabla 4)
  timing         Tiempo de cómputo por escenario, semilla 2025, un proceso
  all            Todo lo anterior, en ese orden
  compare A B    Compara byte a byte los CSV por semilla de las corridas A y B
  stats RUN      Estadística, figuras y verificaciones de una corrida existente
  paper [args]   Cifras del artículo a partir de las corridas de referencia (results/paper/)

Las corridas nuevas se escriben en $EXP/<fecha>_<objetivo>; las de referencia no se modifican.
OSRM_URL=$OSRM_URL
EOF
}

wait_osrm() {
  [ "${USE_EUCLIDEAN:-0}" = "1" ] && return 0
  "$PY" - <<'EOF'
import os, sys, time, requests
url = os.environ["OSRM_URL"].rstrip("/") + "/route/v1/driving/-110.31,24.14;-110.30,24.15"
for _ in range(60):
    try:
        if requests.get(url, timeout=5).json().get("code") == "Ok":
            sys.exit(0)
    except Exception:
        pass
    time.sleep(2)
sys.exit(f"OSRM no responde en {os.environ['OSRM_URL']}. Inicie el servidor con: docker compose up -d osrm")
EOF
}

compare() {
  local new=$EXP/$1 ref=$EXP/$2 ok=0 bad=0 rel
  [ -d "$new" ] || { echo "No existe $new"; return 1; }
  [ -d "$ref" ] || { echo "No existe $ref"; return 1; }
  for f in "$new"/S*_seed*/*.csv; do
    rel=${f#"$new"/}
    if cmp -s "$f" "$ref/$rel"; then
      ok=$((ok + 1))
    else
      bad=$((bad + 1))
      echo "  DIFERENTE: $rel"
    fi
  done
  echo "Comparación $1 vs $2: $ok archivos idénticos, $bad diferentes"
  [ "$ok" -gt 0 ] && [ "$bad" -eq 0 ]
}

campaign() {
  local rid=$1; shift
  local pids=() fail=0 p
  mkdir -p results/logs
  echo "Corrida $rid ($*): 5 procesos en paralelo; bitácoras en results/logs/"
  for p in $PAIRS; do
    "$PY" scripts/run_experiments.py --run-id "$rid" --no-analysis --seeds "$p" "$@" \
      > "results/logs/${rid}_${p/,/-}.log" 2>&1 &
    pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p" || fail=1; done
  [ "$fail" -eq 0 ] || { echo "Falló al menos un proceso; revise results/logs/${rid}_*.log"; return 1; }
  "$PY" scripts/run_experiments.py --run-id "$rid" --analyze-only "$@" > "results/logs/${rid}_analysis.log" 2>&1
  "$PY" scripts/check_results.py "$EXP/$rid" | tail -1
}

stats() {
  mkdir -p results/logs
  "$PY" scripts/statistical_analysis.py --run-dir "$EXP/$1" > "results/logs/${1}_stats.log" 2>&1
  "$PY" scripts/plot_results.py --run-dir "$EXP/$1" > "results/logs/${1}_plots.log" 2>&1
  echo "Estadística y figuras en $EXP/$1"
}

do_smoke() {
  wait_osrm
  local rid=${STAMP}_smoke
  "$PY" scripts/run_experiments.py --run-id "$rid" --scenario S1_baja --seeds 2025 --no-analysis > /dev/null
  compare "$rid" 20261024_repro_check
}

do_smoke_euclid() {
  local rid=${STAMP}_smoke_euclid
  "$PY" scripts/run_experiments.py --run-id "$rid" --euclidean --speed 651.1 --scenario S1_baja --seeds 2025 --no-analysis > /dev/null
  compare "$rid" 20261023_232220_euclid
}

do_circuity() {
  wait_osrm
  local out=results/circuity_${STAMP}
  "$PY" scripts/circuity.py --out-dir "$out" > /dev/null
  if cmp -s "$out/circuity_summary.json" results/circuity/circuity_summary.json; then
    echo "Circuidad: $out/circuity_summary.json idéntico a results/circuity/"
  else
    echo "Circuidad: $out/circuity_summary.json difiere de results/circuity/"; return 1
  fi
}

do_main() {
  wait_osrm
  local rid=${STAMP}_osrm
  campaign "$rid" && stats "$rid" && compare "$rid" 20261023_233115_osrm
}

do_euclid() {
  local rid=${STAMP}_euclid
  campaign "$rid" --euclidean --speed 651.1 && stats "$rid" && compare "$rid" 20261023_232220_euclid
}

do_kappa() {
  local rid=${STAMP}_euclid_kappa
  campaign "$rid" --euclidean --speed 472.1 && compare "$rid" 20261024_euclid_kappa
}

do_updfirst() {
  wait_osrm
  local rid=${STAMP}_updfirst
  campaign "$rid" --update-first && compare "$rid" 20261024_updfirst_osrm
}

do_timing() {
  wait_osrm
  local sc rid
  mkdir -p results/logs
  for sc in $SCENARIOS; do
    rid=${STAMP}_timing_${sc}
    "$PY" scripts/run_experiments.py --run-id "$rid" --scenario "$sc" --seeds 2025 > "results/logs/${rid}.log" 2>&1
    "$PY" - "$EXP/$rid/experiment_comparison.csv" "$sc" <<'EOF'
import sys, pandas as pd
d = pd.read_csv(sys.argv[1]).iloc[0]
print(f"  {sys.argv[2]:<12} FCFS {d['FCFS Time (s)']:.1f} s   RH {d['RH Time (s)']:.1f} s")
EOF
    compare "$rid" "20261024_timing_${sc}"
  done
}

target=${1:-help}
shift || true
case "$target" in
  smoke) do_smoke ;;
  smoke-euclid) do_smoke_euclid ;;
  circuity) do_circuity ;;
  main) do_main ;;
  euclid) do_euclid ;;
  kappa) do_kappa ;;
  updfirst) do_updfirst ;;
  timing) do_timing ;;
  all) do_smoke && do_circuity && do_main && do_euclid && do_kappa && do_updfirst && do_timing && "$PY" scripts/paper_tables.py ;;
  compare) compare "$1" "$2" ;;
  stats) stats "$1" && "$PY" scripts/check_results.py "$EXP/$1" | tail -1 ;;
  paper) "$PY" scripts/paper_tables.py "$@" ;;
  help|-h|--help) usage ;;
  *) usage; exit 1 ;;
esac
