import os, subprocess, sys
from pathlib import Path
Path("/content/out").mkdir(parents=True, exist_ok=True)
log = open("/content/job.log", "ab")
running = subprocess.run(["pgrep", "-f", "extract_and_gen.py"], capture_output=True, text=True).stdout.split()
if running:
    print("LAUNCHED already", running)
else:
    p = subprocess.Popen(
        [sys.executable, "-u", "/content/extract_and_gen.py"],
        stdout=log, stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL, start_new_session=True, cwd="/content",
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    print("LAUNCHED pid", p.pid)
