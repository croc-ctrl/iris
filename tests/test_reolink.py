import traceback
from dataclasses import replace
from unittest.mock import Mock

import cv2
import numpy as np
import pytest

from iris.reolink import ReolinkStream, ReolinkStreamConfig, ReolinkStreamError


@pytest.fixture
def config():
    return ReolinkStreamConfig("camera.test", "camera@user", "test:/#%password")


@pytest.fixture
def capture(monkeypatch):
    capture = Mock(spec=cv2.VideoCapture)
    capture.open.return_value = True
    capture.read.return_value = True, np.zeros((2, 3, 3), dtype=np.uint8)
    monkeypatch.setattr("iris.reolink.cv2.VideoCapture", Mock(return_value=capture))
    return capture


@pytest.mark.parametrize("stream", ["main", "sub"])
def test_reolink_url_encodes_credentials(config, stream):
    config = replace(config, stream=stream)
    assert config.rtsp_url == (
        f"rtsp://camera%40user:test%3A%2F%23%25password@camera.test:554/Preview_01_{stream}"
    )
    assert config.password not in repr(config)
    assert config.rtsp_url not in repr(config)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("stream", "other"),
        ("port", 0),
        ("port", 65536),
        ("port", True),
        ("port", "554"),
        ("open_timeout_ms", -1),
        ("open_timeout_ms", 3.5),
        ("read_timeout_ms", 0),
        ("read_timeout_ms", 2**31),
        ("host", "rtsp://user:password@camera.test"),
    ],
)
def test_invalid_configuration_is_rejected_without_echoing_values(config, field, value):
    with pytest.raises(ValueError) as exc:
        replace(config, **{field: value})
    assert config.password not in str(exc.value)
    if isinstance(value, str):
        assert value not in str(exc.value)


def test_open_options_timings_and_first_frame(config, capture, monkeypatch):
    times = iter([1.0, 2.0, 2.5, 3.0])
    monkeypatch.setattr("iris.reolink.perf_counter", lambda: next(times))
    config = replace(config, open_timeout_ms=1234, read_timeout_ms=4321)
    first = np.zeros((2, 3, 3), dtype=np.uint8)
    second = np.ones_like(first)
    capture.read.side_effect = [(True, first), (True, second)]
    with ReolinkStream(config) as stream:
        capture.open.assert_called_once_with(
            config.rtsp_url,
            cv2.CAP_FFMPEG,
            [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 1234, cv2.CAP_PROP_READ_TIMEOUT_MSEC, 4321],
        )
        assert stream.connection_seconds == 1.0
        assert stream.first_frame_seconds == 0.5
        assert stream.read() is first
        capture.read.assert_called_once()
        assert stream.read() is second
    capture.release.assert_called_once()


@pytest.mark.parametrize("failure", ["open", "first_frame"])
def test_failed_initialization_releases_capture(config, capture, failure):
    if failure == "open":
        capture.open.return_value = False
        message = "Could not open"
    else:
        capture.read.return_value = False, None
        message = "decoded frame"
    stream = ReolinkStream(config)
    with pytest.raises(ReolinkStreamError, match=message):
        with stream:
            pytest.fail("The stream should fail during entry.")
    stream.close()
    capture.release.assert_called_once()


def test_close_is_idempotent_and_discards_unread_frame(config, capture):
    stream = ReolinkStream(config)
    stream.close()
    with stream:
        stream.close()
        stream.close()
        with pytest.raises(ReolinkStreamError, match="closed"):
            stream.read()
    capture.release.assert_called_once()


def test_failed_read_releases_on_context_exit(config, capture):
    capture.read.side_effect = [capture.read.return_value, (True, np.array([], dtype=np.uint8))]
    with pytest.raises(ReolinkStreamError, match="decoded frame"), ReolinkStream(config) as stream:
        stream.read()
        stream.read()
    capture.release.assert_called_once()


@pytest.mark.parametrize("operation", ["open", "read", "release"])
def test_native_exception_is_not_exposed(config, capture, operation, capsys):
    getattr(capture, operation).side_effect = cv2.error(f"{config.password} {config.rtsp_url}")
    with pytest.raises(ReolinkStreamError) as exc, ReolinkStream(config):
        pass
    diagnostic = "".join(traceback.format_exception(exc.value))
    output = capsys.readouterr()
    for secret in (config.username, config.password, config.rtsp_url):
        assert secret not in diagnostic + output.out + output.err
    assert exc.value.__context__ is None
    capture.release.assert_called_once()


def test_capture_is_released_when_initial_read_is_interrupted(config, capture):
    capture.read.side_effect = KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt), ReolinkStream(config):
        pass
    capture.release.assert_called_once()
