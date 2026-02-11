from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any



@dataclass(slots=True)
class CameraConfig:
    name: str
    source: str
    scene: str


@dataclass(slots=True)
class ObsConfig:
    host: str = "localhost"
    port: int = 4455
    password: str = ""
    enabled: bool = False


@dataclass(slots=True)
class Weights:
    motion: float = 0.45
    sharpness: float = 0.25
    activity: float = 0.20
    field_coverage: float = 0.10


@dataclass(slots=True)
class DirectorConfig:
    frame_width: int = 1280
    frame_height: int = 720
    target_fps: float = 8.0
    min_scene_hold_seconds: float = 2.5
    switch_threshold: float = 0.08
    display_preview: bool = False
    cameras: list[CameraConfig] = field(default_factory=list)
    obs: ObsConfig = field(default_factory=ObsConfig)
    weights: Weights = field(default_factory=Weights)

    @staticmethod
    def from_dict(raw: dict[str, Any]) -> "DirectorConfig":
        cameras = [
            CameraConfig(
                name=item["name"],
                source=str(item["source"]),
                scene=item["scene"],
            )
            for item in raw.get("cameras", [])
        ]
        if not cameras:
            raise ValueError("At least one camera must be configured.")

        obs = ObsConfig(**raw.get("obs", {}))
        weights = Weights(**raw.get("weights", {}))
        cfg = DirectorConfig(
            frame_width=raw.get("frame_width", 1280),
            frame_height=raw.get("frame_height", 720),
            target_fps=raw.get("target_fps", 8.0),
            min_scene_hold_seconds=raw.get("min_scene_hold_seconds", 2.5),
            switch_threshold=raw.get("switch_threshold", 0.08),
            display_preview=raw.get("display_preview", False),
            cameras=cameras,
            obs=obs,
            weights=weights,
        )
        return cfg


def load_config(path: str | Path) -> DirectorConfig:
    import yaml

    with Path(path).expanduser().open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    return DirectorConfig.from_dict(raw)
