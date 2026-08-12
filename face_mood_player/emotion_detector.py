"""Webcam face capture and mood estimation from facial landmarks."""

from __future__ import annotations

import time
from collections import deque
from typing import Optional

import cv2
import numpy as np

from config import EMOTION_INTERVAL_MS, MOOD_CONFIRM_FRAMES, MOODS


class EmotionDetector:
    """
    Detects a face from the webcam and estimates mood.

    Uses OpenCV Haar cascades + simple geometric heuristics on the face
    region (smile-ish mouth openness / brightness). Falls back to the last
    known mood when no face is found. Demo/keyboard override is supported
    by Main via set_override().
    """

    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.cap: Optional[cv2.VideoCapture] = None
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.smile_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_smile.xml"
        )

        self.current_mood = "neutral"
        self.confidence = 0.0
        self.last_frame: Optional[np.ndarray] = None
        self.face_box: Optional[tuple[int, int, int, int]] = None
        self._override: Optional[str] = None
        self._vote_buffer: deque[str] = deque(maxlen=MOOD_CONFIRM_FRAMES)
        self._last_infer_ms = 0.0
        self.camera_ok = False

    def open(self) -> bool:
        self.cap = cv2.VideoCapture(self.camera_index)
        if self.cap is None or not self.cap.isOpened():
            if self.cap is not None:
                self.cap.release()
                self.cap = None
            self.camera_ok = False
            return False
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera_ok = True
        return True

    def close(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.camera_ok = False

    def set_override(self, mood: Optional[str]) -> None:
        if mood is None or mood in MOODS:
            self._override = mood
            if mood is not None:
                self.current_mood = mood
                self.confidence = 1.0

    def clear_override(self) -> None:
        self._override = None

    def update(self) -> tuple[Optional[np.ndarray], str, float]:
        """Grab a frame and refresh mood estimate. Returns (bgr_frame, mood, confidence)."""
        frame = self._read_frame()
        now = time.time() * 1000

        if self._override is not None:
            self.current_mood = self._override
            self.confidence = 1.0
            if frame is not None:
                self.last_frame = frame
                self._annotate(frame)
            return frame, self.current_mood, self.confidence

        if frame is None:
            return None, self.current_mood, self.confidence

        self.last_frame = frame
        if now - self._last_infer_ms >= EMOTION_INTERVAL_MS:
            self._last_infer_ms = now
            mood, conf, box = self._estimate_mood(frame)
            self.face_box = box
            if mood is not None:
                self._vote_buffer.append(mood)
                if len(self._vote_buffer) == self._vote_buffer.maxlen:
                    # majority vote for stability
                    chosen = max(set(self._vote_buffer), key=self._vote_buffer.count)
                    self.current_mood = chosen
                    self.confidence = conf

        self._annotate(frame)
        return frame, self.current_mood, self.confidence

    def _read_frame(self) -> Optional[np.ndarray]:
        if self.cap is None or not self.cap.isOpened():
            # Synthetic placeholder when camera is unavailable
            placeholder = np.zeros((360, 480, 3), dtype=np.uint8)
            placeholder[:] = (35, 35, 45)
            cv2.putText(
                placeholder,
                "No camera - use keys 1-6 for moods",
                (30, 180),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (200, 200, 210),
                1,
                cv2.LINE_AA,
            )
            return placeholder

        ok, frame = self.cap.read()
        if not ok or frame is None:
            return None
        return cv2.flip(frame, 1)

    def _estimate_mood(
        self, frame: np.ndarray
    ) -> tuple[Optional[str], float, Optional[tuple[int, int, int, int]]]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.15, minNeighbors=5, minSize=(80, 80)
        )
        if len(faces) == 0:
            return None, 0.0, None

        # Largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        face_roi = gray[y : y + h, x : x + w]
        if face_roi.size == 0:
            return "neutral", 0.3, (x, y, w, h)

        # Mouth region (lower third of face)
        mouth_y0 = int(h * 0.58)
        mouth = face_roi[mouth_y0:h, int(w * 0.2) : int(w * 0.8)]
        eye_band = face_roi[int(h * 0.2) : int(h * 0.45), :]

        smiles = []
        if mouth.size > 0 and not self.smile_cascade.empty():
            smiles = self.smile_cascade.detectMultiScale(
                mouth, scaleFactor=1.7, minNeighbors=22, minSize=(25, 15)
            )

        mouth_mean = float(np.mean(mouth)) if mouth.size else 100.0
        mouth_std = float(np.std(mouth)) if mouth.size else 10.0
        eye_std = float(np.std(eye_band)) if eye_band.size else 10.0

        # Heuristic mood mapping
        if len(smiles) > 0 and mouth_std > 18:
            return "happy", 0.85, (x, y, w, h)
        if mouth_std > 28 and mouth_mean < 90:
            return "surprise", 0.7, (x, y, w, h)
        if eye_std > 35 and mouth_mean < 85:
            return "angry", 0.55, (x, y, w, h)
        if mouth_mean < 70 and mouth_std < 16:
            return "sad", 0.6, (x, y, w, h)
        if eye_std > 40 and mouth_std > 20:
            return "fear", 0.5, (x, y, w, h)
        return "neutral", 0.65, (x, y, w, h)

    def _annotate(self, frame: np.ndarray) -> None:
        if self.face_box is not None:
            x, y, w, h = self.face_box
            color = (90, 200, 255)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            label = f"{self.current_mood} ({self.confidence:.0%})"
            cv2.putText(
                frame,
                label,
                (x, max(20, y - 10)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
                cv2.LINE_AA,
            )
