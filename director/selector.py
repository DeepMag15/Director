from __future__ import annotations

import time
from dataclasses import dataclass

from director.config import Weights
from director.models import CameraScore


@dataclass(slots=True)
class SelectionResult:
    selected_scene: str
    selected_camera: str
    switched: bool


class SceneSelector:
    def __init__(
        self,
        weights: Weights,
        min_scene_hold_seconds: float,
        switch_threshold: float,
    ) -> None:
        self._weights = weights
        self._hold_seconds = min_scene_hold_seconds
        self._switch_threshold = switch_threshold
        self._active_scene: str | None = None
        self._last_switch_at = 0.0

    def pick(self, scores: list[CameraScore], now: float | None = None) -> SelectionResult:
        if not scores:
            raise ValueError("No camera scores were provided.")

        now = now if now is not None else time.monotonic()

        ranked = sorted(scores, key=self._weighted_score, reverse=True)
        best = ranked[0]

        if self._active_scene is None:
            self._active_scene = best.scene_name
            self._last_switch_at = now
            return SelectionResult(best.scene_name, best.camera_name, switched=True)

        current = next((s for s in scores if s.scene_name == self._active_scene), None)
        current_weighted = self._weighted_score(current) if current else 0.0
        best_weighted = self._weighted_score(best)

        can_switch = now - self._last_switch_at >= self._hold_seconds
        significant_gain = best_weighted - current_weighted >= self._switch_threshold

        if best.scene_name != self._active_scene and can_switch and significant_gain:
            self._active_scene = best.scene_name
            self._last_switch_at = now
            return SelectionResult(best.scene_name, best.camera_name, switched=True)

        if current:
            return SelectionResult(current.scene_name, current.camera_name, switched=False)

        self._active_scene = best.scene_name
        self._last_switch_at = now
        return SelectionResult(best.scene_name, best.camera_name, switched=True)

    def _weighted_score(self, score: CameraScore | None) -> float:
        if score is None:
            return 0.0
        return (
            self._weights.motion * score.motion
            + self._weights.sharpness * score.sharpness
            + self._weights.activity * score.activity
            + self._weights.field_coverage * score.field_coverage
        )
