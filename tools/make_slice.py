"""Turn this project into a light slice project for [a, b): the phone video is cut to just that range
(so the renderer extracts only those frames) and every <audio> is dropped (audio is mixed once, at the join).
Usage: python3 tools/make_slice.py A B   (run in a copy of the project)"""
import re, subprocess, sys

a, b = float(sys.argv[1]), float(sys.argv[2])
html = open("index.html", encoding="utf-8").read()

# 1 s of handle on both sides so seeks at the slice edges land on real frames
pre = min(1.0, a)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a - pre:.3f}", "-i", "assets/phone.mp4", "-t", f"{b - a + pre + 1:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "15", "-pix_fmt", "yuv420p", "-an",
                "assets/phone_slice.mp4"], check=True)
html = re.sub(r'(<video id="phonevid"[^>]*?)src="assets/phone.mp4"', r'\1src="assets/phone_slice.mp4"', html)
html = re.sub(r'(<video id="phonevid"[^>]*?)data-start="0"', rf'\1data-start="{a - pre:.3f}"', html)
html = re.sub(r'(<video id="phonevid"[^>]*?)data-duration="[\d.]+"', rf'\1data-duration="{b - a + pre + 1:.3f}"', html)
html = re.sub(r'\s*<audio\b[^>]*></audio>', '', html)
open("index.html", "w", encoding="utf-8").write(html)
print("slice", a, b, "audio tags left:", html.count("<audio"))
