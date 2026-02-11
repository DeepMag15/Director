from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(slots=True)
class FramePacket:
    camera_name: str
    scene_name: str
    frame: np.ndarray


class CameraStream:
    def __init__(self, name: str, source: str, scene: str, width: int, height: int) -> None:
        self.name = name
        self.source = source
        self.scene = scene
        self.width = width
        self.height = height
        self.capture = cv2.VideoCapture(self._normalize_source(source))
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        if not self.capture.isOpened():
            raise RuntimeError(f"Unable to open source '{source}' for camera '{name}'.")

    def _normalize_source(self, source: str):
        return int(source) if source.isdigit() else source

    def read(self) -> FramePacket | None:
        ok, frame = self.capture.read()
        if not ok or frame is None:
            return None
        return FramePacket(camera_name=self.name, scene_name=self.scene, frame=frame)

    def close(self) -> None:
        self.capture.release()
