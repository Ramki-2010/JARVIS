"""Prepare a push-to-talk recording before speech recognition, using numpy and scipy only (both already in the voice
environment): remove low rumble, bring a quiet voice up, and judge whether any speech
is present at all, so a clip that is only noise is reported as "nothing heard" instead of being guessed at.
Audio stays in memory; nothing is stored."""

import numpy as np
from scipy import signal

RATE = 16000
FRAME = 512          # STFT window (32 ms); hop is half
MIN_SNR_DB = 6.0     # the loudest frames must beat the quietest frames by this much, or there is no speech
MIN_LOUD_RMS = 0.02  # and the louder parts must be audible at all (95th-percentile level, about -34 dBFS).
#                      Measured 2026-12-20 on RK's laptop microphone in a quiet room: that level was 0.009-0.012 with nobody speaking.
FILLERS = {"yeah", "you", "thank you", "thanks", "thanks for watching", "bye", "okay", "ok", "uh", "um", "hmm", "mm", "oh", "so", "the"}
WEAK_LEVEL = 0.05    # below this level, a bare filler word is taken to be the recogniser's invention from noise


def is_noise_text(text, level):
    """True for a bare filler word ("Yeah.", "you") from a recording whose loud parts were quiet."""
    word = "".join(c for c in text.lower() if c.isalpha() or c == " ").strip()
    return level < WEAK_LEVEL and word in FILLERS


def level(audio):
    """How loud the louder parts of a recording are (95th percentile of the sample size, full scale = 1)."""
    return float(np.percentile(np.abs(np.asarray(audio, dtype=np.float32)), 95)) if len(audio) else 0.0


def clean(audio):
    """Return (cleaned float32 audio, has_speech)."""
    x = np.asarray(audio, dtype=np.float32)
    if x.size < FRAME * 4:
        return x, False
    sos = signal.butter(4, 90.0, btype="highpass", fs=RATE, output="sos")
    x = signal.sosfilt(sos, x).astype(np.float32)
    f, t, spec = signal.stft(x, fs=RATE, nperseg=FRAME, noverlap=FRAME // 2)
    mag = np.abs(spec)
    energy = (mag ** 2).sum(axis=0) + 1e-12
    order = np.argsort(energy)
    quiet = order[: max(3, len(order) // 5)]          # the quietest fifth of the frames stands for the background
    loud = order[-max(3, len(order) // 10):]          # the loudest tenth stands for speech, if there is any
    snr_db = 10.0 * np.log10(energy[loud].mean() / energy[quiet].mean())
    rms_loud = float(np.percentile(np.abs(x), 95))      # how loud the louder parts really are
    y = x
    peak = float(np.max(np.abs(y))) if y.size else 0.0
    if peak > 0:
        y = y * min(0.9 / peak, 8.0)                    # bring a quiet voice up, never more than 8 times
    has_speech = snr_db >= MIN_SNR_DB and rms_loud >= MIN_LOUD_RMS
    return y, has_speech
