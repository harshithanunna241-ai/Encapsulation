"""Mood wheel visualization drawn with pygame."""

from __future__ import annotations

import math

import pygame

from config import MOOD_COLORS, MOOD_LABELS, MOODS


class MoodWheel:
    def __init__(self, center: tuple[int, int], radius: int = 180):
        self.center = center
        self.radius = radius
        self.angle = 0.0  # rotation animation
        self.target_mood = "neutral"
        self.pulse = 0.0

    def set_mood(self, mood: str) -> None:
        if mood in MOODS:
            self.target_mood = mood

    def update(self, dt: float) -> None:
        self.angle = (self.angle + 18.0 * dt) % 360.0
        self.pulse = (self.pulse + dt * 2.5) % (math.pi * 2)

    def draw(self, surface: pygame.Surface) -> None:
        cx, cy = self.center
        n = len(MOODS)
        slice_deg = 360.0 / n
        highlight = int(6 + 4 * (0.5 + 0.5 * math.sin(self.pulse)))

        # Soft outer glow ring
        pygame.draw.circle(surface, (40, 42, 55), (cx, cy), self.radius + 18)

        for i, mood in enumerate(MOODS):
            start = math.radians(i * slice_deg - 90 + self.angle * 0.05)
            end = math.radians((i + 1) * slice_deg - 90 + self.angle * 0.05)
            color = MOOD_COLORS[mood]
            active = mood == self.target_mood
            draw_color = color if active else tuple(max(0, c - 70) for c in color)
            points = [(cx, cy)]
            steps = 28
            for s in range(steps + 1):
                a = start + (end - start) * (s / steps)
                r = self.radius + (highlight if active else 0)
                points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            pygame.draw.polygon(surface, draw_color, points)
            pygame.draw.polygon(surface, (20, 20, 28), points, 2)

            # Label
            mid = (start + end) / 2
            lx = cx + (self.radius * 0.62) * math.cos(mid)
            ly = cy + (self.radius * 0.62) * math.sin(mid)
            self._blit_label(surface, MOOD_LABELS[mood], (lx, ly), active)

        # Hub
        pygame.draw.circle(surface, (24, 26, 34), (cx, cy), 52)
        pygame.draw.circle(surface, MOOD_COLORS[self.target_mood], (cx, cy), 46)
        pygame.draw.circle(surface, (24, 26, 34), (cx, cy), 34)
        self._blit_label(
            surface, MOOD_LABELS[self.target_mood], (cx, cy), True, size=22
        )

    def _blit_label(
        self,
        surface: pygame.Surface,
        text: str,
        pos: tuple[float, float],
        active: bool,
        size: int = 16,
    ) -> None:
        font = pygame.font.SysFont("segoeui", size, bold=active)
        color = (255, 255, 255) if active else (210, 210, 220)
        label = font.render(text, True, color)
        rect = label.get_rect(center=(int(pos[0]), int(pos[1])))
        surface.blit(label, rect)
