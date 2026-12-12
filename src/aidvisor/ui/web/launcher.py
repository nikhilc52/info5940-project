"""Launch one of the local browser demos on the approved loopback port."""

from __future__ import annotations

import threading
import webbrowser
from typing import Literal

import uvicorn

from .app import create_app


def run_demo(shell_id: Literal["class-roster", "programs-of-study"]) -> None:
    url = "http://127.0.0.1:8765/"
    threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    uvicorn.run(create_app(shell_id), host="127.0.0.1", port=8765, workers=1, log_level="warning", access_log=False)
