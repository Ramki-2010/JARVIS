"""The recording check: noise alone is "nothing heard", speech (even quiet, even over noise) passes. Skipped where numpy/scipy are absent
(they live in the voice environment, not the project's own)."""
import unittest

try:
    import numpy as np
    import scipy.signal  # noqa: F401
    from voice import denoise
except ImportError:  # pragma: no cover
    denoise = None


@unittest.skipIf(denoise is None, "numpy/scipy not installed here")
class DenoiseTests(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3)
        t = np.arange(32000) / 16000.0
        gate = (np.sin(2 * np.pi * 3 * t) > -0.3).astype("float32")   # word-like on/off bursts
        self.speech = (0.3 * np.sin(2 * np.pi * 220 * t) * gate + 0.1 * np.sin(2 * np.pi * 880 * t) * gate).astype("float32")

    def test_noise_alone_is_not_speech(self):
        hiss = (self.rng.standard_normal(48000) * 0.05).astype("float32")
        self.assertFalse(denoise.clean(hiss)[1])

    def test_silence_is_not_speech(self):
        self.assertFalse(denoise.clean(np.zeros(48000, "float32"))[1])

    def test_speech_passes_loud_and_quiet_and_over_noise(self):
        for gain in (1.0, 0.2):
            self.assertTrue(denoise.clean(self.speech * gain)[1])
        noisy = self.speech + (self.rng.standard_normal(32000) * 0.03).astype("float32")
        self.assertTrue(denoise.clean(noisy)[1])

    def test_room_level_noise_with_bursts_is_not_speech(self):
        # what RK's microphone heard in a quiet room: tiny hiss with small clicks (measured peak 0.02-0.05, p95 about 0.01)
        sig = (self.rng.standard_normal(40000) * 0.004).astype("float32")
        sig[8000:8200] += 0.04
        sig[22000:22300] -= 0.03
        self.assertFalse(denoise.clean(sig)[1])

    def test_a_lone_filler_from_a_quiet_recording_is_noise_but_a_real_answer_is_kept(self):
        self.assertTrue(denoise.is_noise_text("Yeah.", 0.02))
        self.assertTrue(denoise.is_noise_text("you", 0.01))
        self.assertFalse(denoise.is_noise_text("Yeah.", 0.2))                       # said clearly: a real answer
        self.assertFalse(denoise.is_noise_text("what time is it", 0.02))
        self.assertFalse(denoise.is_noise_text("yeah open the downloads folder", 0.02))

    def test_quiet_speech_is_brought_up_but_never_beyond_full_scale(self):
        y, _ = denoise.clean(self.speech * 0.05)
        self.assertLessEqual(float(np.abs(y).max()), 1.0)
        self.assertGreater(float(np.abs(y).max()), float(np.abs(self.speech * 0.05).max()))


if __name__ == "__main__":
    unittest.main()
