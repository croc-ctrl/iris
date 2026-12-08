# %% [markdown]
# Copy configs/camera.example.toml to configs/local.camera.toml and edit it.
# From the repository root, run the cells in order or use
# uv run python experiments/reolink_live_preview.py
# The preview uses a native window so live images do not become cell outputs.
# Use a trusted local network. Native OpenCV/FFmpeg diagnostics can include
# connection details, potentially including the credential-bearing RTSP URL.
# Keep native debug logging off and review diagnostics before sharing them.

# %%
import os
import tomllib
from getpass import getpass
from pathlib import Path
from time import perf_counter

import cv2

from iris.reolink import ReolinkStream, ReolinkStreamConfig

CONFIG_PATH = Path("configs/local.camera.toml")
SAMPLE_FRAMES = 120
SHOW_PREVIEW = True


# %%
def load_config(path: Path) -> ReolinkStreamConfig:
    try:
        with path.open("rb") as file:
            settings = tomllib.load(file)
    except (OSError, ValueError):
        pass
    else:
        if "password" in settings:
            raise ValueError("Remove the password from the camera configuration file.")
        if "host" not in settings or "username" not in settings:
            raise ValueError("Set host and username in the local camera configuration.")
        return ReolinkStreamConfig(
            host=settings["host"],
            username=settings["username"],
            password=os.environ.get("IRIS_CAMERA_PASSWORD") or getpass("Camera password: "),
            port=settings.get("port", 554),
            stream=settings.get("stream", "main"),
            open_timeout_ms=settings.get("open_timeout_ms", 5000),
            read_timeout_ms=settings.get("read_timeout_ms", 5000),
        )
    raise ValueError("Could not read the local camera TOML. See configs/camera.example.toml.")


def preview(stream: ReolinkStream) -> None:
    window = "Iris Reolink preview"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    try:
        frame = stream.read()
        height, width = frame.shape[:2]
        preview_width = min(1280, width)
        cv2.resizeWindow(window, preview_width, round(height * preview_width / width))
        print("Press Q or Escape, or close the preview window, to stop.")
        while True:
            cv2.imshow(window, frame)
            if (cv2.waitKey(1) & 0xFF) in (ord("q"), 27):
                break
            if cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break
            frame = stream.read()
    finally:
        # The native window may already have been destroyed by the user.
        try:
            cv2.destroyWindow(window)
        except cv2.error:
            pass


def run(config_path: Path, sample_frames: int, show_preview: bool) -> None:
    if sample_frames < 1:
        raise ValueError("Sample at least one frame.")
    with ReolinkStream(load_config(config_path)) as stream:
        shape = stream.read().shape
        height, width = shape[:2]
        print(f"Receiving {width} × {height} (BGR shape {shape}).")
        print(f"Connection establishment: {stream.connection_seconds:.3f} s")
        print(f"First-frame latency after connection: {stream.first_frame_seconds:.3f} s")
        started = perf_counter()
        for _ in range(sample_frames):
            stream.read()
        elapsed = perf_counter() - started
        print(f"Sustained acquisition: {sample_frames / elapsed:.2f} FPS ({sample_frames} frames)")
        if show_preview:
            preview(stream)


# %%
if __name__ == "__main__":
    run(CONFIG_PATH, SAMPLE_FRAMES, SHOW_PREVIEW)
