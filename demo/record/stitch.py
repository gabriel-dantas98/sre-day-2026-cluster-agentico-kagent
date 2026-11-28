#!/usr/bin/env python3
"""Junta cards + gravações de terminal (VHS) + navegador (Playwright) num MP4 1920x1080.
uso: python3 stitch.py [RAW_DIR] [SAIDA]
RAW_DIR precisa ter step1..6.mp4, browser-argo.webm e, opcional, browser-kagent.webm e langfuse/*.png.
"""
import glob, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = sys.argv[1] if len(sys.argv) > 1 else "/workspace/demo-rec"
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "video", "full-demo.mp4")
CARDS = os.path.join(HERE, "out", "cards")
TMP = tempfile.mkdtemp(prefix="stitch-")
VF = "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0b0f14,fps=30,format=yuv420p"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-an"]

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())

def trim_point(f, hold=2.5):
    """fim da gravação = início do último congelamento que vai até o fim + hold."""
    log = subprocess.run(["ffmpeg", "-i", f, "-vf", "freezedetect=n=0.001:d=3", "-map", "0:v", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", log)]
    d = dur(f)
    # o último freeze que encosta no fim do vídeo é a "sobra" do Sleep do VHS
    if starts and (len(ends) < len(starts) or ends[-1] >= d - 0.6):
        return min(d, starts[-1] + hold)
    return d

parts = []
def add_image(png, secs):
    o = os.path.join(TMP, f"{len(parts):02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(secs), "-i", png, "-vf", VF, *ENC, o], check=True)
    parts.append(o)

def add_clip(f, start=0.0, end=None, speed=1.0):
    end = end or trim_point(f)
    o = os.path.join(TMP, f"{len(parts):02d}.mp4")
    vf = VF + (f",setpts=PTS/{speed}" if speed != 1.0 else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-to", str(end), "-i", f, "-vf", vf, *ENC, o], check=True)
    parts.append(o)

card = lambda k: os.path.join(CARDS, f"{k}.png")
add_image(card("00-intro"), 4)
for s in range(1, 7):
    add_image(card(f"{s:02d}"), 2.5)
    add_clip(os.path.join(RAW, f"step{s}.mp4"))
    if s == 5 and os.path.exists(os.path.join(RAW, "browser-kagent.webm")):
        add_clip(os.path.join(RAW, "browser-kagent.webm"), start=0.5)
    if s == 6:
        add_clip(os.path.join(RAW, "browser-argo.webm"), start=0.5)
shots = sorted(glob.glob(os.path.join(RAW, "langfuse", "*.png")))
if shots:
    add_image(card("07-tracing"), 3)
for png in shots:
    add_image(png, 5)
add_image(card("99-outro"), 4)

lst = os.path.join(TMP, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT], check=True)
print(f"ok {OUT} {dur(OUT):.1f}s ({len(parts)} segmentos, {len(shots)} prints do langfuse)")
