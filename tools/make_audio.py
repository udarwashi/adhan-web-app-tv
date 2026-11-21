#!/usr/bin/env python3
"""
Builds every sound file the Prayer Clock uses, from audio/originals/.

    python tools/make_audio.py            # build everything
    python tools/make_audio.py --thikr    # only (re)download thikr recordings

What it makes (all in audio/):
  adhan-<voice>.mp3   loudness-normalised copy of audio/originals/adhan-<voice>.mp3
  takbir-<voice>.mp3  the opening "Allahu akbar, Allahu akbar" of that adhan
                      (played 5 minutes before the iqama)
  tone-20.mp3         short soft chime (played 20 minutes before each adhan)
  thikr/<id>.mp3      real recorded thikr, one file per phrase (see THIKR below)

Needs:  pip install imageio-ffmpeg numpy
If a takbir cut sounds off, change its (start, end) in TAKBIR_CUTS and re-run.
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np
import imageio_ffmpeg

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AUDIO = os.path.join(ROOT, "audio")
ORIG = os.path.join(AUDIO, "originals")
FF = imageio_ffmpeg.get_ffmpeg_exe()

TARGET_LUFS = -14  # everything plays at roughly the same loudness

# seconds into the ORIGINAL file: start of first takbir -> end of second takbir
# (found from the loudness envelope: each takbir is followed by a breath pause)
TAKBIR_CUTS = {
    "qunoobi": (4.0, 23.4),
    "makkah": (0.1, 29.8),
    "madina": (5.4, 36.9),
    "jordan": (2.0, 29.8),
}

# Real recorded thikr (human reciters), downloaded from open-source apps:
#   ZIKR  = github.com/shamsbd71/zikr (MIT) - per-phrase clips of the Hisn
#           al-Muslim recitation published by dua.gtaf.org, one reciter
#   TAQWA = github.com/rn0x/altaqwaa-android (GPL-3.0) - reminder clips
# id -> source URL. On-screen text/translations live in index.html (THIKR);
# ids must match. Every clip was checked with speech recognition.
ZIKR = "https://raw.githubusercontent.com/shamsbd71/zikr/main/data/audio/{}.mp3"
TAQWA = "https://raw.githubusercontent.com/rn0x/altaqwaa-android/main/src/resources/audio/%D8%A3%D8%B0%D9%83%D8%A7%D8%B1/{}.mp3"
THIKR = {
    "salli":       TAQWA.format("%D8%B5%D9%84%D9%8A_%D8%B9%D9%84%D9%8A_%D9%85%D8%AD%D9%85%D8%AF"),  # صلي_علي_محمد
    "subhan":      ZIKR.format(1),
    "hamd":        ZIKR.format(2),
    "tahlil":      ZIKR.format(4),
    "takbir":      ZIKR.format(3),
    "hawqala":     ZIKR.format(6),
    "istighfar":   ZIKR.format(5),
    "salawat":     ZIKR.format(32),
    "bihamdihi":   ZIKR.format(7),
    "azim":        ZIKR.format(8),
    "baqiyat":     TAQWA.format("%D8%A7%D9%84%D8%A8%D8%A7%D9%82%D9%8A%D8%A7%D8%AA_%D8%A7%D9%84%D8%B5%D8%A7%D9%84%D8%AD%D8%A7%D8%AA"),  # الباقيات_الصالحات
    "hasbuna":     ZIKR.format(10),
    "tawhid":      ZIKR.format(27),
    "yunus":       ZIKR.format(9),
    "tawba":       ZIKR.format(30),
    "radeetu":     ZIKR.format(25),
    "adad":        ZIKR.format(28),
    "hasbi":       ZIKR.format(23),
    "salatFadl":   TAQWA.format("%D9%81%D8%B6%D9%84_%D8%A7%D9%84%D8%B5%D9%84%D8%A7%D8%A9_%D8%B9%D9%84%D9%8A_%D8%A7%D9%84%D9%86%D8%A8%D9%8A"),  # فضل_الصلاة_علي_النبي
    "rabbana":     ZIKR.format(14),
    "afw":         ZIKR.format(15),
    "rabbighfir":  ZIKR.format(12),
    "ainni":       ZIKR.format(46),
}


def ff(*args):
    r = subprocess.run([FF, "-hide_banner", "-y", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        sys.exit("ffmpeg failed:\n" + r.stderr[-2000:])
    return r.stderr


def measure(src, pre=""):
    """first loudnorm pass -> measured values for an exact linear second pass"""
    chain = (pre + "," if pre else "") + f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11:print_format=json"
    err = ff("-i", src, "-af", chain, "-f", "null", "-")
    return json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S).group(0))


def normalise(src, dst, pre="", lufs=TARGET_LUFS, bitrate="128k", post=""):
    m = measure(src, pre)
    ln = (f"loudnorm=I={lufs}:TP=-1.5:LRA=11:linear=true:"
          f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}")
    chain = ",".join(x for x in (pre, ln, post) if x)
    ff("-i", src, "-map", "0:a", "-af", chain, "-ar", "44100", "-ac", "2",
       "-c:a", "libmp3lame", "-b:a", bitrate, "-map_metadata", "-1", dst)
    print("  wrote", os.path.relpath(dst, ROOT))


def build_adhans():
    print("adhans + takbir clips")
    for vid, (a, b) in TAKBIR_CUTS.items():
        src = os.path.join(ORIG, f"adhan-{vid}.mp3")
        normalise(src, os.path.join(AUDIO, f"adhan-{vid}.mp3"))
        dur = b - a
        cut = f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS"
        fades = f"afade=t=in:d=0.15,afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2"
        normalise(src, os.path.join(AUDIO, f"takbir-{vid}.mp3"), pre=cut, post=fades)


def build_tone():
    print("20-minute reminder tone")
    sr, notes = 44100, [(659.25, 0.0), (523.25, 0.42)]  # E5 then C5, soft bell
    total = 2.6
    t = np.arange(int(sr * total)) / sr
    y = np.zeros_like(t)
    for f, start in notes:
        tt = np.clip(t - start, 0, None)
        on = (t >= start).astype(float)
        env = on * (1 - np.exp(-tt * 60)) * np.exp(-tt * 2.6)
        y += env * (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)
                    + 0.12 * np.sin(2 * np.pi * 3 * f * tt))
    y = y / np.abs(y).max() * 0.8
    tmp = os.path.join(AUDIO, "_tone.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32767).astype(np.int16).tobytes())
    normalise(tmp, os.path.join(AUDIO, "tone-20.mp3"), lufs=-15)
    os.remove(tmp)


def build_thikr():
    import urllib.request
    print("thikr recordings")
    out = os.path.join(AUDIO, "thikr")
    os.makedirs(out, exist_ok=True)
    for tid, url in THIKR.items():
        raw = os.path.join(out, f"_{tid}.mp3")
        with urllib.request.urlopen(url, timeout=60) as r, open(raw, "wb") as f:
            f.write(r.read())
        # small lead-in so TVs don't clip the first syllable, then even loudness
        normalise(raw, os.path.join(out, f"{tid}.mp3"), pre="adelay=250:all=1,apad=pad_dur=0.4")
        os.remove(raw)


if __name__ == "__main__":
    only_thikr = "--thikr" in sys.argv
    if not only_thikr:
        build_adhans()
        build_tone()
    build_thikr()
    print("done")
