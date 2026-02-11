from __future__ import annotations

import cv2
import numpy as np

from director.models import CameraScore

class FrameAnalyzer:
    def __init__(self) -> None:
        self._hog = cv2.HOGDescriptor()
        self._hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        self._prev_gray: dict[str, np.ndarray] = {}

    def analyze(self, camera_name: str, scene_name: str, frame: np.ndarray) -> CameraScore:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var()) / 500.0
        sharpness = float(np.clip(sharpness, 0.0, 1.0))

        motion = self._compute_motion(camera_name, gray)
        activity = self._detect_people_activity(frame)
        field_coverage = self._green_coverage(frame)

        score = float((motion + sharpness + activity + field_coverage) / 4.0)

        return CameraScore(
            camera_name=camera_name,
            scene_name=scene_name,
            score=float(score),
            motion=motion,
            sharpness=sharpness,
            activity=activity,
            field_coverage=field_coverage,
        )

    def _compute_motion(self, camera_name: str, gray: np.ndarray) -> float:
        prev = self._prev_gray.get(camera_name)
        self._prev_gray[camera_name] = gray
        if prev is None:
            return 0.0
        diff = cv2.absdiff(prev, gray)
        motion = float(np.mean(diff) / 32.0)
        return float(np.clip(motion, 0.0, 1.0))

    def _detect_people_activity(self, frame: np.ndarray) -> float:
        resized = cv2.resize(frame, (640, 360))
        rects, _ = self._hog.detectMultiScale(
            resized,
            winStride=(8, 8),
            padding=(8, 8),
            scale=1.05,
        )
        people_count = len(rects)
        return float(np.clip(people_count / 6.0, 0.0, 1.0))

    def _green_coverage(self, frame: np.ndarray) -> float:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower = np.array([35, 35, 35], dtype=np.uint8)
        upper = np.array([95, 255, 255], dtype=np.uint8)
        mask = cv2.inRange(hsv, lower, upper)
        return float(np.mean(mask > 0))
