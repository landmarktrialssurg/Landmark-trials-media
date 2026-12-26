"""Dynamic Reel voice for long-form: Kokoro am_michael+am_fenrir blend, pace/pause/gain tags."""
import re, os, sys, json, numpy as np, soundfile as sf
sys.path.insert(0, "/home/claude/tech/endo")
from script import S

SPEECH_SUB = [("dez-or-MOH","day zor moh"),("Lichtleiter","likt-lighter"),("Kussmaul","kooss-mowl"),("Bozzini","bot-see-nee"),("Hirschowitz","hersh-oh-vits"),("Mikulicz","mee-koo-litch"),("oesophagus","esophagus"),("anaesthetic","anesthetic"),("fibrescope","fiber scope"),("fibres","fibers"),("fibre","fiber"),("Kapany","kuh-pah-nee"),("Désormeaux","day zor moh"),("theatre","theater"),("A S G E","A. S. G. E."),("A C M I","A. C. M. I.")]
FIX = {"ɛndˈoʊskəpi": "ɛndˈɑːskəpi", "ˈɛndoʊskˌɑːpɪsts": "ɛndˈɑːskəpɪsts", "ˈɛndoʊskˌɑːpɪst": "ɛndˈɑːskəpɪst", "dˈɑːɹ sˈɑːn vˈɑːl": "dˌɑːɹsɔnvˈɑːl", "hˌiːmoʊstˈɑːsiz": "hˌiːmoʊstˈeɪsɪs", "fˈʊlɡjʊɹˌeɪt": "fˈʌlɡjʊɹˌeɪt", "nˈʊɹɹəsˌɜːdʒən": "nˈʊɹoʊsˌɜːdʒən", "bɹˈɪɡæm": "bɹˈɪɡəm"}
SR = 24000
_k = None
def kk():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro("/home/claude/tts/kokoro.onnx", "/home/claude/tts/voices.bin")
    return _k

def say(text, speed):
    for a, b in SPEECH_SUB: text = text.replace(a, b)
    ph = kk().tokenizer.phonemize(text, "en-us")
    for a, b in FIX.items(): ph = ph.replace(a, b)
    V = 0.5 * kk().get_voice_style("am_michael") + 0.5 * kk().get_voice_style("am_fenrir")
    a, sr = kk().create(ph, voice=V, speed=speed, lang="en-us", is_phonemes=True)
    return a.astype(np.float32)

def z(sec): return np.zeros(int(sec * SR), np.float32)

def swoosh(sec=0.45):
    n = int(sec * SR); t = np.linspace(0, 1, n)
    rng = np.random.default_rng(3); x = rng.standard_normal(n).astype(np.float32)
    # moving one-pole low-pass for a rising sweep
    y = np.zeros(n, np.float32); s = 0.0
    for i in range(n):
        a = 0.02 + 0.25 * t[i]; s += a * (x[i] - s); y[i] = s
    env = np.sin(np.pi * t) ** 2
    return (y * env * 0.06).astype(np.float32)

def build(workdir):
    os.makedirs(workdir, exist_ok=True)
    voice, fx, timing = [], [], []
    t = 0.0
    for si, s in enumerate(S):
        st = t; beats = []
        lead = 0.55 if s["kind"] == "sting" else 0.4
        voice.append(z(lead)); fx.append(swoosh() if si else z(0.45)); fx.append(z(lead - 0.45 if lead > 0.45 else 0))
        t += lead
        for sp, cap in s["beats"]:
            speed, pre, gain = 1.08, 0.0, 1.0
            if "[fast]" in sp: speed = 1.16
            if "[slow]" in sp: speed, pre = 0.97, 0.15
            if "[big]" in sp: speed, pre, gain = 1.0, 0.35, 1.12
            txt = re.sub(r"\[\w+\]\s*", "", sp)
            a = say(txt, speed) * gain
            seg = np.concatenate([z(pre), a])
            beats.append((t + pre, t + len(seg) / SR))
            gap = 0.45 if "[big]" in sp or "[slow]" in sp else 0.22
            seg = np.concatenate([seg, z(gap)])
            voice.append(seg); fx.append(z(len(seg) / SR)); t += len(seg) / SR
        hold = 0.5 if s["kind"] in ("flow", "summary", "km", "bars") else 0.3
        voice.append(z(hold)); fx.append(z(hold)); t += hold
        timing.append(dict(start=st, end=t, beats=[(a - st, b - st) for a, b in beats]))
        print(si, s["kind"], round(t - st, 1), flush=True)
    v = np.concatenate(voice); f = np.concatenate(fx)
    n = min(len(v), len(f)); mix = v[:n] + f[:n]
    sf.write(f"{workdir}/voice.wav", mix, SR)
    json.dump(timing, open(f"{workdir}/timing.json", "w"))
    print("total", round(len(mix) / SR, 1))

if __name__ == "__main__":
    build("/home/claude/tech/endo/work")
