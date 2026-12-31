"""Shared helpers: paths, offline environment, ffmpeg/ffprobe, audio math, text metrics."""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import List, Tuple

import numpy as np

SKILL_DIR = Path(__file__).resolve().parent.parent
VIENEU_HOME = Path(os.environ.get("VIENEU_HOME", Path.home() / ".vieneu-tts")).expanduser()
LOCK_FILE = VIENEU_HOME / "models.lock.json"
SR = 48_000
VIENEU_PIN = "3.8.7"


def setup_env(online: bool = False) -> None:
    """Point huggingface_hub at the skill's own model store and go offline.
    Must run before vieneu / huggingface_hub are imported."""
    os.environ.setdefault("HF_HOME", str(VIENEU_HOME / "hf"))
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    if not online and os.environ.get("VIENEU_ONLINE") != "1":
        os.environ["HF_HUB_OFFLINE"] = "1"


def log(*a) -> None:
    print(*a, file=sys.stderr, flush=True)


def need_ffmpeg() -> Tuple[str, str]:
    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    if not ff or not fp:
        sys.exit("✗ ffmpeg/ffprobe not found on PATH. Install FFmpeg (6+), then run again.")
    return ff, fp


def run(cmd: List[str], check: bool = True) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}): {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p


def probe(path: Path) -> dict:
    p = run(["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_name,sample_rate,channels,bit_rate",
             "-of", "json", str(path)])
    d = json.loads(p.stdout)
    st = (d.get("streams") or [{}])[0]
    return {"duration": float(d["format"]["duration"]), "codec": st.get("codec_name"),
            "sample_rate": int(st.get("sample_rate", 0)), "channels": int(st.get("channels", 0)),
            "bit_rate": st.get("bit_rate")}


def loudness(path: Path) -> dict:
    """Integrated loudness (LUFS), loudness range and true peak via ffmpeg ebur128."""
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
             "-f", "null", "-"], check=False)
    txt = p.stderr
    summ = txt[txt.rfind("Summary:"):] if "Summary:" in txt else txt
    def grab(pat):
        m = re.search(pat, summ)
        return float(m.group(1)) if m else None
    return {"integrated_lufs": grab(r"I:\s*(-?[\d.]+) LUFS"),
            "lra": grab(r"LRA:\s*(-?[\d.]+) LU"),
            "true_peak_dbtp": grab(r"Peak:\s*(-?[\d.]+|-inf) dBFS")}


def silences(path: Path, noise_db: float = -45, min_d: float = 1.2) -> List[Tuple[float, float]]:
    p = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
             f"silencedetect=noise={noise_db}dB:d={min_d}", "-f", "null", "-"], check=False)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def sha256_file(path: Path, bufsize: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(bufsize)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def has_vnni() -> bool:
    try:
        flags = Path("/proc/cpuinfo").read_text()
        return "avx512_vnni" in flags or "avx_vnni" in flags
    except OSError:
        return False


# ── audio math ──────────────────────────────────────────────────────────────
def db(x: float) -> float:
    return 20 * np.log10(max(float(x), 1e-12))


def speech_bounds(wav: np.ndarray, sr: int = SR, thresh_db: float = -42.0, win_s: float = 0.01) -> Tuple[int, int]:
    """First/last sample of speech, using a short-window RMS threshold relative to full scale."""
    if wav.size == 0:
        return 0, 0
    win = max(1, int(sr * win_s))
    n = wav.size // win
    if n == 0:
        return 0, wav.size
    frames = wav[: n * win].reshape(n, win)
    rms = np.sqrt((frames.astype(np.float64) ** 2).mean(axis=1) + 1e-20)
    on = np.where(20 * np.log10(rms) > thresh_db)[0]
    if on.size == 0:
        return 0, 0
    return int(on[0] * win), int(min(wav.size, (on[-1] + 1) * win))


def trim_edges(wav: np.ndarray, sr: int = SR, head_s: float = 0.04, tail_s: float = 0.10, fade_s: float = 0.008) -> np.ndarray:
    """Cut leading/trailing silence down to fixed margins and fade the edges (no clicks at joins)."""
    a, b = speech_bounds(wav, sr)
    if b <= a:
        return wav.astype(np.float32)
    a = max(0, a - int(head_s * sr))
    b = min(wav.size, b + int(tail_s * sr))
    out = wav[a:b].astype(np.float32).copy()
    f = min(int(fade_s * sr), out.size // 4)
    if f > 0:
        ramp = np.linspace(0.0, 1.0, f, dtype=np.float32)
        out[:f] *= ramp
        out[-f:] *= ramp[::-1]
    return out


def audio_stats(wav: np.ndarray, sr: int = SR) -> dict:
    a, b = speech_bounds(wav, sr)
    peak = float(np.max(np.abs(wav))) if wav.size else 0.0
    return {"duration": round(wav.size / sr, 3),
            "speech_duration": round(max(0, b - a) / sr, 3),
            "peak_dbfs": round(db(peak), 2),
            "rms_dbfs": round(db(np.sqrt(np.mean(wav.astype(np.float64) ** 2))) if wav.size else -240, 2),
            "clipped_samples": int(np.sum(np.abs(wav) >= 0.999)),
            "nan": bool(np.isnan(wav).any()) if wav.size else False}


# ── text metrics ────────────────────────────────────────────────────────────
_SEA = None


def sea_normalize(text: str) -> str:
    global _SEA
    if _SEA is None:
        from sea_g2p import Normalizer
        _SEA = Normalizer()
    return _SEA.normalize(text)


def syllables(spoken: str) -> int:
    """Approximate syllable count after the engine's own normalization.
    Vietnamese words are single syllables; letters spelled inside <en>..</en> count one each."""
    t = sea_normalize(re.sub(r"\[(cười|thở dài|hắng giọng)\]", " ", spoken))
    n = 0
    for en in re.findall(r"<en>(.*?)</en>", t):
        n += len(en.split())
    t = re.sub(r"<en>.*?</en>", " ", t)
    for w in re.findall(r"[^\W\d_]+", t):
        plain = unicodedata.normalize("NFD", w)
        if any(unicodedata.combining(c) for c in plain) or "đ" in w.lower() or len(w) <= 7:
            n += 1
        else:  # an English word left in the text: count vowel groups
            n += max(1, len(re.findall(r"[aeiouy]+", w.lower())))
    return n


def strip_diacritics(s: str) -> str:
    s = s.replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def _canon(s: str) -> str:
    s = sea_normalize(s).lower()
    s = re.sub(r"</?en>", " ", s)
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def asr_similarity(expected_spoken: str, heard: str) -> Tuple[float, float]:
    """(similarity with tones, similarity without tones), word-level SequenceMatcher on
    both texts after the same normalization, so '150 nghìn' == 'một trăm năm mươi nghìn'."""
    e, h = _canon(expected_spoken), _canon(heard)
    full = difflib.SequenceMatcher(None, e.split(), h.split()).ratio()
    base = difflib.SequenceMatcher(None, strip_diacritics(e).split(), strip_diacritics(h).split()).ratio()
    return round(full, 3), round(base, 3)


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
