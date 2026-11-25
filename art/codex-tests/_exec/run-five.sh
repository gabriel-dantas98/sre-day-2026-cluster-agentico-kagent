#!/bin/bash
set -u
cd /workspace/sre-day-2026
ANCHOR=/workspace/sre-day-2026/art/codex-tests/bugadeiro-front/bugadeiro-front-v2-raw.png
LOGDIR=/workspace/sre-day-2026/art/codex-tests/_exec
exec > >(tee -a "$LOGDIR/run-five.log") 2>&1
echo "START $(date)"
for slug in vigia grafos helm forasteiro jeronimo; do
  dest="/workspace/sre-day-2026/art/codex-tests/${slug}-front/${slug}-front-v1-raw.png"
  echo "======= $slug $(date) ======="
  if [ -s "$dest" ]; then
    echo "already exists, skip $dest"
    continue
  fi
  codex exec \
    -C /workspace/sre-day-2026 \
    --approve-for-me \
    --enable image_generation \
    -i "$ANCHOR" \
    --color never \
    --json \
    -o "$LOGDIR/${slug}-last.md" \
    - \
    < "$LOGDIR/${slug}-exec.md" \
    > "$LOGDIR/${slug}.jsonl" \
    2> "$LOGDIR/${slug}.err"
  echo "${slug}_EXIT:$?"
  date
  ls -la "$dest" 2>/dev/null || echo "MISSING $dest"
  echo '--- last ---'
  cat "$LOGDIR/${slug}-last.md" 2>/dev/null || true
  if [ -s "$LOGDIR/${slug}.err" ]; then
    echo '--- err ---'
    tail -c 2000 "$LOGDIR/${slug}.err"
  fi
done
echo "ALL_DONE $(date)"
