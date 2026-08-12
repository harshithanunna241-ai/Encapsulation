"""
Face-Controlled Mood Wheel & Music Player
-----------------------------------------
Detects your facial mood from the webcam, spins a colorful mood wheel,
and plays matching procedural music.

Controls
  1-6   Override mood: Happy, Surprise, Angry, Fear, Sad, Neutral
  C     Clear override (return to camera mood)
  M     Mute / unmute music
  ESC/Q Quit

Run
  cd face_mood_player
  pip install -r requirements.txt
  python main.py
"""

from __future__ import annotations

import sys

import cv2
import numpy as np
import pygame

from config import (
    CAMERA_HEIGHT,
    CAMERA_WIDTH,
    MOOD_COLORS,
    MOOD_LABELS,
    MOODS,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from emotion_detector import EmotionDetector
from mood_wheel import MoodWheel
from music_engine import MusicEngine


KEY_MOODS = {
    pygame.K_1: "happy",
    pygame.K_2: "surprise",
    pygame.K_3: "angry",
    pygame.K_4: "fear",
    pygame.K_5: "sad",
    pygame.K_6: "neutral",
}


def cv2_to_surface(frame: np.ndarray, size: tuple[int, int]) -> pygame.Surface:
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, size)
    surface = pygame.surfarray.make_surface(np.transpose(rgb, (1, 0, 2)))
    return surface


def draw_panel(surface: pygame.Surface, font: pygame.font.Font, small: pygame.font.Font,
               mood: str, confidence: float, music_on: bool, camera_ok: bool,
               override: bool) -> None:
    pygame.draw.rect(surface, (28, 30, 40), (40, 470, WINDOW_WIDTH - 80, 190), border_radius=16)
    title = font.render("Face-Controlled Mood Wheel & Music Player", True, (245, 245, 250))
    surface.blit(title, (60, 490))

    mood_color = MOOD_COLORS[mood]
    status = small.render(
        f"Mood: {MOOD_LABELS[mood]}   Confidence: {confidence:.0%}   "
        f"Music: {'ON' if music_on else 'MUTED'}   "
        f"Camera: {'OK' if camera_ok else 'Demo / keys'}   "
        f"{'(manual override)' if override else '(face control)'}",
        True,
        mood_color,
    )
    surface.blit(status, (60, 535))

    help_lines = [
        "Keys 1-6: Happy | Surprise | Angry | Fear | Sad | Neutral",
        "C: clear override   M: mute/unmute   ESC/Q: quit",
        "Smile at the camera to shift the wheel and soundtrack.",
    ]
    y = 570
    for line in help_lines:
        surface.blit(small.render(line, True, (180, 185, 200)), (60, y))
        y += 24


def main() -> int:
    pygame.init()
    pygame.display.set_caption("Face-Controlled Mood Wheel & Music Player")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("segoeui", 26, bold=True)
    small = pygame.font.SysFont("segoeui", 18)

    detector = EmotionDetector()
    camera_ok = detector.open()
    music = MusicEngine()
    wheel = MoodWheel(center=(780, 250), radius=175)

    mood = "neutral"
    confidence = 0.0
    override_active = False
    running = True

    music.play_mood(mood)

    while running:
        dt = clock.tick(30) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in KEY_MOODS:
                    detector.set_override(KEY_MOODS[event.key])
                    override_active = True
                elif event.key == pygame.K_c:
                    detector.clear_override()
                    override_active = False
                elif event.key == pygame.K_m:
                    music.toggle()

        frame, mood, confidence = detector.update()
        wheel.set_mood(mood)
        wheel.update(dt)
        music.play_mood(mood)

        # Background atmosphere tinted by mood
        base = tuple(max(10, c // 8) for c in MOOD_COLORS[mood])
        screen.fill(base)

        # Camera panel
        pygame.draw.rect(screen, (20, 22, 30), (40, 40, CAMERA_WIDTH + 20, CAMERA_HEIGHT + 20), border_radius=14)
        if frame is not None:
            cam_surface = cv2_to_surface(frame, (CAMERA_WIDTH, CAMERA_HEIGHT))
            screen.blit(cam_surface, (50, 50))
        cam_title = small.render("Live Face Feed", True, (220, 220, 230))
        screen.blit(cam_title, (50, 20))

        # Mood wheel
        wheel_title = small.render("Mood Wheel", True, (220, 220, 230))
        screen.blit(wheel_title, (700, 20))
        wheel.draw(screen)

        # Now playing badge
        badge = font.render(f"♪  {MOOD_LABELS[mood]} Mix", True, MOOD_COLORS[mood])
        screen.blit(badge, (700, 440))

        draw_panel(
            screen,
            font,
            small,
            mood,
            confidence,
            music.enabled,
            camera_ok,
            override_active,
        )

        pygame.display.flip()

    detector.close()
    music.stop()
    pygame.quit()
    return 0


if __name__ == "__main__":
    sys.exit(main())
