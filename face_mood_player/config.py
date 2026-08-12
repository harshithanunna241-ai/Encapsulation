"""Shared configuration for the Face-Controlled Mood Wheel & Music Player."""

# Mood order around the wheel (clockwise)
MOODS = ["happy", "surprise", "angry", "fear", "sad", "neutral"]

MOOD_COLORS = {
    "happy": (255, 210, 50),
    "surprise": (255, 140, 40),
    "angry": (220, 60, 60),
    "fear": (160, 90, 220),
    "sad": (70, 120, 220),
    "neutral": (90, 190, 140),
}

MOOD_LABELS = {
    "happy": "Happy",
    "surprise": "Surprised",
    "angry": "Angry",
    "fear": "Fearful",
    "sad": "Sad",
    "neutral": "Chill",
}

# Simple tone presets: (base_hz, tempo_ms, waveform_feel)
MOOD_TONES = {
    "happy": (392.0, 220, "bright"),
    "surprise": (523.0, 160, "spark"),
    "angry": (110.0, 280, "heavy"),
    "fear": (185.0, 340, "tremolo"),
    "sad": (220.0, 480, "soft"),
    "neutral": (262.0, 360, "calm"),
}

WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 700
CAMERA_WIDTH = 420
CAMERA_HEIGHT = 320

# How often to re-run emotion inference (ms)
EMOTION_INTERVAL_MS = 350

# Smooth mood changes: require N consistent reads before switching
MOOD_CONFIRM_FRAMES = 3
