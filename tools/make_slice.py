"""Turn this project into a light slice project for timeline range [a, b): the long phone video is cut to just the
part that plays inside the range (plus 1 s handles), or removed when it does not play there, so the renderer extracts
only those frames; every <audio> is dropped (audio is mixed once, at the join).
Usage: python3 tools/make_slice.py A B   (run in a copy of the project)"""
import re, subprocess, sys

a, b = float(sys.argv[1]), float(sys.argv[2])
html = open("index.html", encoding="utf-8").read()

tag = re.search(r'<video id="phonevid"[^>]*></video>', html).group(0)
vs = float(re.search(r'data-start="([\d.]+)"', tag).group(1))
vd = float(re.search(r'data-duration="([\d.]+)"', tag).group(1))
lo, hi = max(a, vs), min(b, vs + vd)
if lo >= hi:
    html = html.replace(tag, "")
    print("phone video not in this slice: removed")
else:
    m0, m1 = max(0.0, lo - vs - 1.0), min(vd, hi - vs + 1.0)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{m0:.3f}", "-i", "assets/phone.mp4", "-t", f"{m1 - m0:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-g", "15", "-pix_fmt", "yuv420p", "-an",
                    "assets/phone_slice.mp4"], check=True)
    new = tag.replace('src="assets/phone.mp4"', 'src="assets/phone_slice.mp4"')
    new = re.sub(r'data-start="[\d.]+"', f'data-start="{vs + m0:.3f}"', new)
    new = re.sub(r'data-duration="[\d.]+"', f'data-duration="{m1 - m0:.3f}"', new)
    html = html.replace(tag, new)
    print(f"phone video media {m0:.2f}-{m1:.2f} placed at {vs + m0:.2f}")
html = re.sub(r'\s*<audio\b[^>]*></audio>', '', html)
open("index.html", "w", encoding="utf-8").write(html)
print("slice", a, b, "audio tags left:", html.count("<audio"))
