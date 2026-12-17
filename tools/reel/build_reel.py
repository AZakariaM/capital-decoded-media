"""Build an educational Reel (1080x1920, voice-over, karaoke captions, dense motion).

usage: python3 build_reel.py script.json out.mp4
script.json = {"voice": "am_adam", "speed": 1.12,
               "scenes": [{"say": "...", "cap": "optional caption text", "kind": "hook|text|grid|list|counter|clock|stamp|compare|type|cta", "data": {...}}]}
Needs: pip install kokoro-onnx ; Kokoro model files in $KOKORO_DIR (downloaded if missing).
Frames: render_reel.js (Node + Playwright Chromium) by default; REEL_RENDERER=pil uses render_pil.py (Pillow only),
which is also picked automatically when Playwright's Chromium is missing.
"""
import json, os, subprocess, sys, tempfile, urllib.request, wave, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KDIR = os.environ.get("KOKORO_DIR", os.path.expanduser("~/.cache/kokoro"))
SR = 24000
GAP = 0.12


def model():
    os.makedirs(KDIR, exist_ok=True)
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = os.path.join(KDIR, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(f"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{f}", p)
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(KDIR, "kokoro-v1.0.onnx"), os.path.join(KDIR, "voices-v1.0.bin"))


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def renderer():
    r = os.environ.get("REEL_RENDERER")
    if r: return r
    have = glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium*"))
    return "node" if have else "pil"


def sfx_whoosh(n):
    t = np.arange(n) / SR
    noise = np.random.default_rng(1).standard_normal(n)
    # crude band-pass sweep: difference of moving averages
    k1, k2 = 3, 40
    hp = noise - np.convolve(noise, np.ones(k2) / k2, "same")
    bp = np.convolve(hp, np.ones(k1) / k1, "same")
    env = np.sin(np.pi * np.clip(t / t[-1], 0, 1)) ** 2
    return bp * env * 0.6


def beat_track(n):
    out = np.zeros(n)
    step = int(0.6 * SR)
    kl = int(0.25 * SR); tk = np.arange(kl) / SR
    kick = np.sin(2 * np.pi * (48 * tk + 140 * (1 - np.exp(-tk * 30)) / 30)) * np.exp(-tk * 11)
    hl = int(0.05 * SR)
    hat = np.random.default_rng(2).standard_normal(hl) * np.exp(-np.arange(hl) / SR * 90) * 0.25
    for s in range(0, n, step):
        e = min(n, s + kl); out[s:e] += kick[: e - s]
        h = s + step // 2; e2 = min(n, h + hl)
        if h < n: out[h:e2] += hat[: e2 - h]
    return out


def main(script_path, out_path):
    S = json.load(open(script_path))
    k = model()
    lead = 0.15
    voice_parts, scenes, t = [np.zeros(int(lead * SR))], [], lead
    for sc in S["scenes"]:
        a, sr = k.create(sc["say"], voice=S.get("voice", "am_adam"), speed=S.get("speed", 1.12), lang="en-gb" if S.get("voice", "am_adam")[0] == "b" else "en-us")
        a = np.asarray(a, dtype=np.float32)
        # trim leading/trailing silence
        idx = np.where(np.abs(a) > 0.01)[0]
        if len(idx): a = a[max(0, idx[0] - 240): idx[-1] + 480]
        d = len(a) / SR
        words = (sc.get("cap") or sc["say"]).split()
        weights = np.array([len(w) + 2 for w in words], float); weights /= weights.sum()
        ts = np.concatenate([[0], np.cumsum(weights)[:-1]]) * d
        scenes.append({"kind": sc["kind"], "data": sc.get("data", {}), "say": sc["say"], "start": t - (lead if not scenes else 0),
                       "words": [{"w": w, "t": float(ts[i]), "d": float(weights[i] * d)} for i, w in enumerate(words)]})
        voice_parts += [a, np.zeros(int(GAP * SR))]
        t += d + GAP
    # scene durations: until the next scene starts
    for i, s in enumerate(scenes):
        s["dur"] = (scenes[i + 1]["start"] if i + 1 < len(scenes) else t + 0.6) - s["start"]
        # word times are relative to the scene start; shift by the lead for the first scene
        if i == 0:
            for w in s["words"]: w["t"] += lead
    total = t + 0.6
    voice = np.concatenate(voice_parts); n = int(total * SR)
    voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
    mix = voice * 1.0 + beat_track(n) * 0.10
    wl = int(0.35 * SR); wh = sfx_whoosh(wl)
    for s in scenes[1:]:
        p = int(max(0, s["start"] - 0.12) * SR); e = min(n, p + wl); mix[p:e] += wh[: e - p] * 0.22
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.92

    work = tempfile.mkdtemp()
    write_wav(f"{work}/audio.wav", mix)
    json.dump({"total": total, "scenes": scenes}, open(f"{work}/timeline.json", "w"))
    os.makedirs(f"{work}/frames")
    cmd = ["node", os.path.join(HERE, "render_reel.js")] if renderer() == "node" else [sys.executable, os.path.join(HERE, "render_pil.py")]
    subprocess.run(cmd + [f"{work}/timeline.json", f"{work}/frames"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{work}/frames/f%05d.jpg", "-i", f"{work}/audio.wav",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out_path], check=True)
    print(json.dumps({"out": out_path, "seconds": round(total, 2), "work": work}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
