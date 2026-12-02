#!/usr/bin/env bash
# Grava os passos 1..6 do terminal com VHS (brew install vhs). Roda no Mac com kubectl no contexto do cluster.
# Cada passo dorme um tempo fixo (folgado); o stitch.sh corta o fim congelado.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p demo/record/out
secs() { case $1 in 1) echo 25;; 2) echo 45;; 3) echo 40;; 4) echo 110;; 5) echo 110;; *) echo 90;; esac; }
for s in ${STEPS:-1 2 3 4 5 6}; do
  sed -e "s/__STEP__/$s/g" -e "s/__SECS__/$(secs $s)/g" demo/record/terminal.tape.tmpl > "demo/record/out/step$s.tape"
  vhs "demo/record/out/step$s.tape"
done
