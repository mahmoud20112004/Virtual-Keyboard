import os
from dataclasses import dataclass

import cv2
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision


@dataclass
class Hand:
    points: list
    side: str
    score: float = 0.0


class HandTracker:
    def __init__(self, model_path):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}. Run download_model.py first.")
        with open(model_path, "rb") as handle:
            data = handle.read()
        self._landmarker = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=data),
            running_mode=vision.RunningMode.VIDEO, num_hands=2))
        self._last_ms = -1

    def detect(self, frame, timestamp_ms, preferred="Auto"):
        self._last_ms = max(int(timestamp_ms), self._last_ms + 1)
        image = mp.Image(image_format=mp.ImageFormat.SRGB,
                         data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        result = self._landmarker.detect_for_video(image, self._last_ms)
        height, width = frame.shape[:2]
        hands = {}
        for landmarks, handedness in zip(result.hand_landmarks, result.handedness):
            side = handedness[0].category_name
            if preferred in ("Auto", side) and side not in hands:
                hands[side] = Hand([(p.x * width, p.y * height) for p in landmarks], side,
                                   handedness[0].score)
        return list(hands.values())

    @staticmethod
    def draw(frame, hand):
        points = [(int(x), int(y)) for x, y in hand.points]
        for link in vision.HandLandmarksConnections.HAND_CONNECTIONS:
            cv2.line(frame, points[link.start], points[link.end], (200, 200, 200), 1)
        for index, point in enumerate(points):
            color = (0, 255, 255) if index in (4, 8) else (0, 200, 0)
            cv2.circle(frame, point, 7 if index in (4, 8) else 3, color, -1)

    def close(self):
        self._landmarker.close()
