# AI Cricket Director (Prototype)

A working prototype for an **AI-based real-time cricket broadcasting director** that can:

1. Read multiple camera feeds.
2. Score each feed in real time using lightweight computer-vision signals.
3. Select the best camera angle for the current moment.
4. Switch OBS program scene automatically via OBS WebSocket.

> This is a practical prototype you can run today and then improve with stronger models later.

## Features

- Multi-camera ingestion (`webcam index`, local video path, or stream URL).
- Real-time scene scoring using:
  - motion intensity,
  - image sharpness,
  - people/activity estimation,
  - cricket-field green coverage.
- Scene decision logic with:
  - minimum hold time (avoid rapid scene thrashing),
  - score gain threshold (switch only when meaningfully better).
- OBS integration through `obsws-python`.
- Dry-run mode (`obs.enabled: false`) for local development/testing without OBS.

## Project structure

```text
Director/
├── director/
│   ├── app.py          # main runtime loop
│   ├── capture.py      # camera stream abstraction
│   ├── config.py       # YAML config loading
│   ├── obs_client.py   # OBS WebSocket controller
│   ├── selector.py     # switching decision logic
│   └── vision.py       # frame analysis/scoring
├── configs/
│   └── prototype.yaml  # sample config
├── tests/
│   └── test_selector.py
└── pyproject.toml
```

## Requirements

- Python 3.10+
- OBS Studio (for live switching)
- OBS WebSocket enabled (OBS 28+ includes it)
- Cameras / capture devices / test video sources

## Quick start

### 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
```

### 2) Configure cameras and OBS

Edit `configs/prototype.yaml`:

- `cameras[*].source`
  - `"0"`, `"1"`, `"2"` for local webcams/capture cards
  - `/path/to/video.mp4` for file-based testing
  - `rtsp://...` for IP cameras
- `cameras[*].scene`
  - Must match scene names in OBS.
- `obs.enabled`
  - Set `true` to switch OBS scenes live.

### 3) Start OBS side

In OBS:

1. Create scenes matching YAML scene names (e.g., `Wide`, `Pitch`, `Crowd`).
2. Add each camera source to the corresponding scene.
3. Enable WebSocket server (Tools → WebSocket Server Settings).
4. Ensure host/port/password match config.

### 4) Run the director

```bash
cricket-director --config configs/prototype.yaml
```

Useful debug run:

```bash
cricket-director --config configs/prototype.yaml --max-iterations 200
```

## How scoring works

Each camera frame gets metrics in `vision.py`:

- **motion**: frame difference from previous frame.
- **sharpness**: Laplacian variance proxy.
- **activity**: HOG person detections (prototype-level approximation).
- **field_coverage**: proportion of green HSV pixels.

`selector.py` combines metrics using configurable weights and switches only when:

- hold-time condition is satisfied, and
- best camera score beats current scene by `switch_threshold`.

## Prototype notes (important)

This is intentionally lightweight and designed for fast iteration. For production quality, next steps are:

- Replace heuristic activity with ball/batsman/fielder detection (YOLO/RT-DETR).
- Add shot-type classifier (wide shot, bowler run-up, batsman close-up, crowd reaction).
- Add match-state integration (wickets, boundaries, replay triggers).
- Add replay buffer and event timeline.
- Add GPU inference and async pipeline for lower latency.

## Troubleshooting

- **Camera fails to open**
  - Check index/path/URL and OS permissions.
- **OBS not switching**
  - Verify `obs.enabled: true`, host/port/password, and scene names.
- **Frequent scene jitter**
  - Increase `min_scene_hold_seconds` and/or `switch_threshold`.

## Tests

```bash
pytest
```
