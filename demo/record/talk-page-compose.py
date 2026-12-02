#!/usr/bin/env python3
"""Compõe a vista da página com barra de endereço e um zoom leve no conteúdo.
Uso: python3 demo/record/talk-page-compose.py [browser-palestra.webm] [saida.mp4]
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "browser-palestra.webm")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "browser-palestra-chrome.mp4")
CHROME = os.path.join(HERE, "browser-chrome.png")
BAR = 72

def dur(f):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]
    ).decode())

d = max(dur(SRC), 4.0)
# conteúdo em 1920x1008, zoom 1.0 → 1.08 no logo/título, barra fixa por cima
# skip o 1.º segundo (possível frame preto)
start = 1.0 if d > 3 else 0
usable = d - start
# 2s estático + zoom ~5s + hold
zf = (
    "scale=1920:1080:force_original_aspect_ratio=increase,"
    "crop=1920:1080,"
    "zoompan=z='min(1.08,1+0.012*on/30)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)-80':s=1920x1080:fps=30,"
    f"scale=1920:{1080-BAR},"
    f"pad=1920:1080:0:{BAR}:color=0x140f18,"
    "format=rgba"
)
tmp = tempfile.mkdtemp(prefix="palestra-compose-")
page = os.path.join(tmp, "page.mp4")
# duração do zoompan: use 8s de saída
OUT_SECS = 8
subprocess.run([
    "ffmpeg", "-v", "error", "-y",
    "-ss", str(start), "-t", str(min(usable, 8)), "-i", SRC,
    "-vf", zf, "-t", str(OUT_SECS),
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-an",
    "-pix_fmt", "yuv420p", page,
], check=True)
# overlay da chrome (barra + URL)
subprocess.run([
    "ffmpeg", "-v", "error", "-y",
    "-i", page, "-i", CHROME,
    "-filter_complex", "overlay=0:0",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-an",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT,
], check=True)
print(f"ok {OUT} {dur(OUT):.1f}s")
