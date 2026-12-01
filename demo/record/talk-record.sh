#!/usr/bin/env bash
# Grava os passos 1..3 do terminal da talk-demo com VHS (brew install vhs).
# Roda no Mac, com kubectl no contexto sre-day.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p demo/record/out
secs() { case $1 in 1) echo 45;; 2) echo 160;; 3) echo 50;; *) echo 40;; esac; }
for s in ${STEPS:-1 2 3}; do
  sed -e "s#./demo/full-demo.sh __STEP__#./demo/talk-demo.sh $s#g" \
      -e "s/__STEP__/$s/g" \
      -e "s/__SECS__/$(secs $s)/g" \
      demo/record/terminal.tape.tmpl > "demo/record/out/talk-step$s.tape"
  # o tmpl ainda escreve Output demo/record/out/stepN.mp4; ajusta o nome
  sed -i.bak -e "s#Output demo/record/out/step${s}.mp4#Output demo/record/out/talk-step${s}.mp4#" \
    "demo/record/out/talk-step$s.tape"
  rm -f "demo/record/out/talk-step$s.tape.bak"
  vhs "demo/record/out/talk-step$s.tape"
done
