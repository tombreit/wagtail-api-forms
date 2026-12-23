"""
The virus scan (tasks.py) with a scanner that does not answer: the scan ends
after CLAMD_TIMEOUT, is recorded as a failed scan, and huey tries again.
"""

import socketserver
import threading
import time

import pyclamd
import pytest

from wagtail_api_forms.formpages.tasks import schedule_virusscan


class Scanner(socketserver.BaseRequestHandler):
    """Answers a PING like clamd, but never the scan of a file."""

    def handle(self):
        if b"PING" in self.request.recv(1024):
            self.request.sendall(b"PONG\n")
        else:
            self.server.closing.wait()


@pytest.fixture
def silent_scanner(settings):
    with socketserver.ThreadingTCPServer(("127.0.0.1", 0), Scanner) as server:
        server.closing = threading.Event()
        settings.CLAMD_HOST, settings.CLAMD_PORT = server.server_address
        settings.CLAMD_TIMEOUT = 0.1
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield server
        server.closing.set()
        server.shutdown()


@pytest.fixture
def scan_task(monkeypatch):
    """The task itself, which conftest.py replaces, without huey around it."""
    return schedule_virusscan.call_local


def test_scan_ends_when_the_scanner_does_not_answer(
    silent_scanner, unscanned_attachment, scan_task
):
    start = time.monotonic()
    with pytest.raises(pyclamd.ConnectionError):
        scan_task(unscanned_attachment.pk)

    assert time.monotonic() - start < 5
    unscanned_attachment.refresh_from_db()
    assert unscanned_attachment.av_scanned_at is not None
    assert not unscanned_attachment.av_passed
    assert unscanned_attachment.av_reason.startswith("scan_error:")
