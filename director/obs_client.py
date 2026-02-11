from __future__ import annotations

from dataclasses import dataclass

import obsws_python as obs


@dataclass(slots=True)
class ObsStatus:
    connected: bool
    current_scene: str | None


class ObsController:
    def __init__(self, host: str, port: int, password: str, enabled: bool) -> None:
        self._enabled = enabled
        self._client: obs.ReqClient | None = None
        self._current_scene: str | None = None
        if self._enabled:
            self._client = obs.ReqClient(host=host, port=port, password=password, timeout=3)
            self._current_scene = self._client.get_current_program_scene().current_program_scene_name

    def status(self) -> ObsStatus:
        return ObsStatus(connected=self._enabled, current_scene=self._current_scene)

    def switch_scene(self, scene_name: str) -> None:
        if self._enabled and self._client:
            self._client.set_current_program_scene(scene_name)
        self._current_scene = scene_name

    def close(self) -> None:
        # obsws-python doesn't require an explicit close in current versions.
        self._client = None
