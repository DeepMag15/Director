from __future__ import annotations

import argparse
import time

import cv2

from director.capture import CameraStream
from director.config import load_config
from director.obs_client import ObsController
from director.selector import SceneSelector
from director.vision import FrameAnalyzer


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Cricket Director prototype")
    parser.add_argument("--config", required=True, help="Path to YAML configuration file")
    parser.add_argument(
        "--max-iterations",
        type=int,
        default=0,
        help="Stop after N loop iterations (0 = run forever)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)

    streams: list[CameraStream] = []
    analyzer = FrameAnalyzer()
    selector = SceneSelector(
        weights=cfg.weights,
        min_scene_hold_seconds=cfg.min_scene_hold_seconds,
        switch_threshold=cfg.switch_threshold,
    )
    obs_ctrl = ObsController(
        host=cfg.obs.host,
        port=cfg.obs.port,
        password=cfg.obs.password,
        enabled=cfg.obs.enabled,
    )

    try:
        for cam in cfg.cameras:
            streams.append(
                CameraStream(
                    name=cam.name,
                    source=cam.source,
                    scene=cam.scene,
                    width=cfg.frame_width,
                    height=cfg.frame_height,
                )
            )

        iteration = 0
        frame_delay = 1.0 / max(cfg.target_fps, 1.0)

        while True:
            loop_start = time.monotonic()
            scores = []

            for stream in streams:
                packet = stream.read()
                if packet is None:
                    continue
                score = analyzer.analyze(packet.camera_name, packet.scene_name, packet.frame)
                scores.append(score)

                if cfg.display_preview:
                    label = (
                        f"{score.camera_name} | s={score.score:.2f} m={score.motion:.2f} "
                        f"sh={score.sharpness:.2f} a={score.activity:.2f}"
                    )
                    cv2.putText(packet.frame, label, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.imshow(packet.camera_name, packet.frame)

            if scores:
                selection = selector.pick(scores)
                if selection.switched:
                    obs_ctrl.switch_scene(selection.selected_scene)
                    print(
                        f"[SWITCH] scene={selection.selected_scene} "
                        f"camera={selection.selected_camera}"
                    )
                else:
                    print(
                        f"[HOLD] scene={selection.selected_scene} "
                        f"camera={selection.selected_camera}"
                    )

            if cfg.display_preview and cv2.waitKey(1) & 0xFF == ord("q"):
                break

            iteration += 1
            if args.max_iterations > 0 and iteration >= args.max_iterations:
                break

            elapsed = time.monotonic() - loop_start
            time.sleep(max(0.0, frame_delay - elapsed))

    finally:
        for stream in streams:
            stream.close()
        obs_ctrl.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
