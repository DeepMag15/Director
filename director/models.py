from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class CameraScore:
    camera_name: str
    scene_name: str
    score: float
    motion: float
    sharpness: float
    activity: float
    field_coverage: float
