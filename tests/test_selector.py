from director.config import Weights
from director.selector import SceneSelector
from director.models import CameraScore


def _score(cam: str, scene: str, motion: float, sharpness: float, activity: float, field: float) -> CameraScore:
    return CameraScore(
        camera_name=cam,
        scene_name=scene,
        score=0.0,
        motion=motion,
        sharpness=sharpness,
        activity=activity,
        field_coverage=field,
    )


def test_selector_holds_until_min_time() -> None:
    selector = SceneSelector(Weights(), min_scene_hold_seconds=2.0, switch_threshold=0.05)
    first = selector.pick([
        _score("cam1", "Wide", 0.5, 0.5, 0.5, 0.5),
        _score("cam2", "Pitch", 0.9, 0.8, 0.8, 0.7),
    ], now=0.0)

    assert first.selected_scene == "Pitch"
    assert first.switched is True

    second = selector.pick([
        _score("cam1", "Wide", 1.0, 1.0, 1.0, 1.0),
        _score("cam2", "Pitch", 0.4, 0.4, 0.4, 0.4),
    ], now=1.0)

    assert second.selected_scene == "Pitch"
    assert second.switched is False


def test_selector_switches_after_threshold_and_time() -> None:
    selector = SceneSelector(Weights(), min_scene_hold_seconds=1.0, switch_threshold=0.05)
    selector.pick([
        _score("cam1", "Wide", 0.4, 0.4, 0.4, 0.4),
        _score("cam2", "Pitch", 0.8, 0.7, 0.6, 0.5),
    ], now=0.0)

    switched = selector.pick([
        _score("cam1", "Wide", 0.9, 0.9, 0.8, 0.8),
        _score("cam2", "Pitch", 0.2, 0.3, 0.2, 0.2),
    ], now=1.2)

    assert switched.selected_scene == "Wide"
    assert switched.switched is True
