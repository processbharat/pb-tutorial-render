"""Mix every <audio> of index.html (start, duration, volume) into one track, as the renderer would.
Usage: python3 tools/mix_audio.py out.m4a"""
import re, subprocess, sys

html = open("index.html", encoding="utf-8").read()
dur = float(re.search(r'data-composition-id="main"[^>]*data-duration="([\d.]+)"', html).group(1))
tags = re.findall(r'<audio\b([^>]*)></audio>', html)
ins, chains, labels = [], [], []
for n, t in enumerate(tags):
    g = lambda k, d=None: (re.search(rf'{k}="([^"]*)"', t) or [None, d])[1]
    src, st, du, vol = g("src"), float(g("data-start", 0)), float(g("data-duration", dur)), float(g("data-volume", 1))
    ins += ["-i", src]
    ms = int(round(st * 1000))
    chains.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{du:.3f},volume={vol},adelay={ms}|{ms}[a{n}]")
    labels.append(f"[a{n}]")
fc = ";".join(chains) + f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0:dropout_transition=0,atrim=0:{dur:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[out]", "-c:a", "aac", "-b:a", "192k", sys.argv[1]], check=True)
print("mixed", len(tags), "audio clips,", dur, "s")
