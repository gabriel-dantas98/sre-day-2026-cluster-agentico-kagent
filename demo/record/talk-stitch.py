#!/usr/bin/env python3
"""Junta cards + VHS (passos 1-3) + UI (kagent, palestra, langfuse) no MP4 1920x1080 da talk-demo."""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "video", "full-demo.mp4")
CARDS = os.path.join(HERE, "out", "cards-talk")
TMP = tempfile.mkdtemp(prefix="talk-stitch-")
VF = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0b0f14,fps=30,format=yuv420p"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-an"]

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())

def trim_point(f, hold=2.5):
    log = subprocess.run(["ffmpeg", "-i", f, "-vf", "freezedetect=n=0.001:d=3", "-map", "0:v", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    d = dur(f)
    if starts and (len(ends) < len(starts) or ends[-1] >= d - 0.6):
        return min(d, starts[-1] + hold)
    return d

parts = []
def add_image(png, secs):
    o = os.path.join(TMP, f"{len(parts):02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(secs), "-i", png, "-vf", VF, *ENC, o], check=True)
    parts.append(o)

def add_clip(f, start=0.4, end=None):
    end = end or trim_point(f)
    if end - start < 1:
        end = min(dur(f), start + 1.5)
    o = os.path.join(TMP, f"{len(parts):02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-to", str(end), "-i", f, "-vf", VF, *ENC, o], check=True)
    parts.append(o)

card = lambda k: os.path.join(CARDS, f"{k}.png")
need = lambda n: os.path.join(RAW, n)

add_image(card("00-intro"), 3.5)
add_image(card("01"), 2.2); add_clip(need("talk-step1.mp4"))
add_image(card("02"), 2.2); add_clip(need("talk-step2.mp4"))
add_image(card("03"), 2.2); add_clip(need("talk-step3.mp4"))
# Q1+Q2 do clip original; a partir de 41.5s entra o Q3 antigo (página feia) — cortar antes
add_clip(need("browser-kagent.webm"), start=0.5, end=41.5)
q3 = need("browser-kagent-q3.webm")
if os.path.exists(q3):
    add_image(card("04b"), 2.2)
    add_clip(q3, start=0.5)
page = need("browser-palestra-chrome.mp4")
if not os.path.exists(page):
    page = need("browser-palestra.webm")
add_image(card("05"), 2.2); add_clip(page, start=0.0, end=None)
# começa depois do login (email na tela) e termina no detalhe com k8s_apply_manifest
add_image(card("06"), 2.2); add_clip(need("browser-langfuse.webm"), start=7.0, end=24.0)
add_image(card("99-outro"), 4)

lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT], check=True)
print(f"ok {OUT} {dur(OUT):.1f}s ({len(parts)} segmentos)")
