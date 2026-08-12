"""Procedural mood-based music engine using pygame."""

from __future__ import annotations

import numpy as np
import pygame

from config import MOOD_TONES, MOODS


class MusicEngine:
    """Generates and loops short procedural tones matched to each mood."""

    SAMPLE_RATE = 22050

    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=self.SAMPLE_RATE, size=-16, channels=2, buffer=512)
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._current: str | None = None
        self.enabled = True
        self._build_library()

    def _build_library(self) -> None:
        for mood in MOODS:
            base_hz, _tempo, feel = MOOD_TONES[mood]
            self._sounds[mood] = self._make_loop(base_hz, feel)

    def _make_loop(self, base_hz: float, feel: str, seconds: float = 2.0) -> pygame.mixer.Sound:
        n = int(self.SAMPLE_RATE * seconds)
        t = np.linspace(0, seconds, n, endpoint=False)

        if feel == "bright":
            wave = (
                0.45 * np.sin(2 * np.pi * base_hz * t)
                + 0.25 * np.sin(2 * np.pi * base_hz * 1.25 * t)
                + 0.15 * np.sin(2 * np.pi * base_hz * 1.5 * t)
            )
            amp = 0.55 + 0.45 * (0.5 + 0.5 * np.sin(2 * np.pi * 2.5 * t))
        elif feel == "spark":
            wave = 0.5 * np.sin(2 * np.pi * base_hz * t) + 0.3 * np.sin(
                2 * np.pi * (base_hz * 2) * t
            )
            amp = (0.4 + 0.6 * ((np.sin(2 * np.pi * 6 * t) > 0).astype(float)))
        elif feel == "heavy":
            wave = 0.6 * np.sin(2 * np.pi * base_hz * t) + 0.25 * np.sign(
                np.sin(2 * np.pi * base_hz * 0.5 * t)
            )
            amp = 0.7 + 0.3 * np.sin(2 * np.pi * 1.5 * t)
        elif feel == "tremolo":
            wave = 0.5 * np.sin(2 * np.pi * base_hz * t)
            amp = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(2 * np.pi * 8 * t))
        elif feel == "soft":
            wave = 0.4 * np.sin(2 * np.pi * base_hz * t) + 0.2 * np.sin(
                2 * np.pi * (base_hz * 1.5) * t
            )
            amp = 0.5 + 0.3 * np.sin(2 * np.pi * 0.6 * t)
        else:  # calm
            wave = 0.4 * np.sin(2 * np.pi * base_hz * t) + 0.2 * np.sin(
                2 * np.pi * (base_hz * 5 / 4) * t
            )
            amp = 0.55 + 0.25 * np.sin(2 * np.pi * 0.8 * t)

        # Fade edges to reduce click when looping
        fade = int(0.05 * self.SAMPLE_RATE)
        envelope = np.ones(n)
        envelope[:fade] = np.linspace(0, 1, fade)
        envelope[-fade:] = np.linspace(1, 0, fade)

        audio = wave * amp * envelope
        audio = np.clip(audio, -1.0, 1.0)
        pcm = (audio * 32767).astype(np.int16)
        # Stereo frame shape (N, 2) for pygame mixer
        stereo = np.column_stack([pcm, pcm])
        return pygame.sndarray.make_sound(stereo)

    def play_mood(self, mood: str) -> None:
        if not self.enabled or mood not in self._sounds:
            return
        if mood == self._current and pygame.mixer.get_busy():
            return
        pygame.mixer.stop()
        self._sounds[mood].play(loops=-1)
        self._current = mood

    def stop(self) -> None:
        pygame.mixer.stop()
        self._current = None

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop()
        elif self._current:
            self.play_mood(self._current)
        return self.enabled

    @property
    def current_mood(self) -> str | None:
        return self._current
