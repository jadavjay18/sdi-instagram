#!/usr/bin/env python3
"""Usage:
  python3 run.py ep1 still 3.0 13.6     # preview PNG frames at those seconds -> stills/
  python3 run.py ep1 build              # render the full episode -> out/<FILENAME>.mp4
  python3 run.py all build              # build every episode (ep1 ... ep5)
"""
import importlib, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib

ep = sys.argv[1]
mode = sys.argv[2]
if ep == "all":
    import glob
    eps = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ep[0-9]*.py")))
    for e in eps:
        if subprocess.call([sys.executable, os.path.abspath(__file__), e, mode] + sys.argv[3:]):
            sys.exit(f"{e} failed")
    sys.exit(0)
M = importlib.import_module(ep)
OUT = os.path.join("out", ep)
os.makedirs(OUT, exist_ok=True)

if mode == "still":
    os.makedirs("stills", exist_ok=True)
    for ts in sys.argv[3:]:
        lib.frame_at(M.SCENES, float(ts)).save(f"stills/{ep}_{float(ts):05.2f}.png")
elif mode == "scene":
    n = int(sys.argv[3])
    lib.render_scene(M.SCENES, n, os.path.join(OUT, f"scene{n}.mp4"))
elif mode == "build":
    n = len(M.SCENES)
    with ThreadPoolExecutor(2) as ex:
        rcs = list(ex.map(lambda i: subprocess.call([sys.executable, __file__, ep, "scene", str(i)]), range(n)))
    if any(rcs):
        sys.exit("scene render failed")
    M.audio(os.path.join(OUT, "audio.wav"))
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for i in range(n):
            f.write(f"file 'scene{i}.mp4'\n")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                           os.path.join(OUT, "list.txt"), "-c", "copy", os.path.join(OUT, "video.mp4")])
    final = os.path.join("out", M.FILENAME)
    tmp = final[:-4] + ".part.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "video.mp4"), "-i",
                           os.path.join(OUT, "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                           "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp])
    os.replace(tmp, final)
    print("built", final)
