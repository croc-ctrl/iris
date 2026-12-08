"""Synchronous RTSP capture for a Reolink camera on the local network."""

import re
from dataclasses import dataclass, field
from ipaddress import IPv6Address
from time import perf_counter
from typing import Literal
from urllib.parse import quote

import cv2
import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class ReolinkStreamConfig:
    host: str
    username: str
    password: str = field(repr=False)
    port: int = 554
    stream: Literal["main", "sub"] = "main"
    open_timeout_ms: int = 5000
    read_timeout_ms: int = 5000

    def __post_init__(self) -> None:
        if self.stream not in ("main", "sub"):
            raise ValueError("Stream must be main or sub.")
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Port must be an integer from 1 to 65535.")
        for timeout in (self.open_timeout_ms, self.read_timeout_ms):
            if type(timeout) is not int or not 1 <= timeout <= 2**31 - 1:
                raise ValueError("Timeouts must be positive integers fitting an OpenCV int.")
        if not isinstance(self.host, str) or not (
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.-]*", self.host) or _is_ipv6(self.host)
        ):
            raise ValueError("Host must be a hostname or bare IP address.")
        if not isinstance(self.username, str) or not isinstance(self.password, str):
            raise ValueError("Camera credentials must be strings.")
        try:
            self.username.encode()
            self.password.encode()
        except UnicodeError:
            pass
        else:
            return
        raise ValueError("Camera credentials must be valid UTF-8 text.")

    @property
    def rtsp_url(self) -> str:
        """Return the credential-bearing URL for OpenCV. Treat it as a secret."""
        username = quote(self.username, safe="")
        password = quote(self.password, safe="")
        host = f"[{self.host}]" if ":" in self.host else self.host
        return f"rtsp://{username}:{password}@{host}:{self.port}/Preview_01_{self.stream}"


def _is_ipv6(host: str) -> bool:
    if "%" in host:
        return False
    try:
        IPv6Address(host)
    except ValueError:
        return False
    return True


class ReolinkStreamError(RuntimeError):
    """The stream could not be opened, read, or released."""


class ReolinkStream:
    """Open and validate on context entry, then yield decoded BGR frames (H, W, 3)."""

    def __init__(self, config: ReolinkStreamConfig) -> None:
        self._config = config
        self._capture: cv2.VideoCapture | None = None
        self._first_frame: NDArray[np.uint8] | None = None
        self.connection_seconds: float | None = None
        self.first_frame_seconds: float | None = None

    def __enter__(self) -> "ReolinkStream":
        if self._capture is not None:
            raise ReolinkStreamError("The camera stream is already open.")
        self.connection_seconds = self.first_frame_seconds = None
        try:
            try:
                self._capture = cv2.VideoCapture()
                url = self._config.rtsp_url
                started = perf_counter()
                opened = self._capture.open(
                    url,
                    cv2.CAP_FFMPEG,
                    [
                        cv2.CAP_PROP_OPEN_TIMEOUT_MSEC,
                        self._config.open_timeout_ms,
                        cv2.CAP_PROP_READ_TIMEOUT_MSEC,
                        self._config.read_timeout_ms,
                    ],
                )
                open_finished = perf_counter()
            except cv2.error:
                opened = False
            if not opened:
                raise ReolinkStreamError("Could not open the camera stream.")
            self.connection_seconds = open_finished - started
            started = perf_counter()
            self._first_frame = self._read_capture()
            self.first_frame_seconds = perf_counter() - started
        except BaseException:
            try:
                self.close()
            except ReolinkStreamError:
                pass  # Preserve the original initialization failure.
            raise
        return self

    def _read_capture(self) -> NDArray[np.uint8]:
        if self._capture is None:
            raise ReolinkStreamError("The camera stream is closed.")
        try:
            ok, frame = self._capture.read()
        except cv2.error:
            ok, frame = False, None
        if not ok or frame is None or frame.size == 0:
            raise ReolinkStreamError("The camera did not deliver a decoded frame.")
        return frame

    def read(self) -> NDArray[np.uint8]:
        if self._first_frame is not None:
            frame, self._first_frame = self._first_frame, None
            return frame
        return self._read_capture()

    def close(self) -> None:
        capture, self._capture = self._capture, None
        self._first_frame = None
        if capture is not None:
            try:
                capture.release()
            except cv2.error:
                pass
            else:
                return
            raise ReolinkStreamError("Could not release the camera stream.")

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        try:
            self.close()
        except ReolinkStreamError:
            if exc_type is None:
                raise
