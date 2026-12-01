"""Small, typed-enough REST boundary for this example."""

from __future__ import annotations

import os
import time
from typing import Any

import requests

BASE_URL = "https://api.infrai.cc"


class InfraiError(RuntimeError):
    """A business result returned in Infrai's response envelope."""

    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, key: str | None = None, session: requests.Session | None = None) -> None:
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.session = session or requests.Session()

    def call(self, method: str, path: str, params: dict[str, str] | None = None) -> dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.key}"}
        for attempt in range(4):
            response = self.session.request(
                method=method, url=f"{BASE_URL}{path}", params=params,
                headers=headers, timeout=20,
            )
            envelope = response.json()
            if response.status_code == 429 and attempt < 3:
                retry_after = response.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else 2**attempt
                time.sleep(delay)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(str(error.get("code", "INFRAI_ERROR")), error, response.status_code)
            if response.status_code >= 500:
                raise requests.HTTPError(f"Infrai server response: {response.status_code}")
            return envelope.get("data") or {}
        raise requests.HTTPError("Infrai request retry limit reached")

    def user(self, user_id: str) -> dict[str, Any]:
        return self.call("GET", f"/v1/auth/user/get/{user_id}")

    def flag_value(self, key: str, user_id: str) -> Any:
        # Capability: flags.get_value, with the real flag key in the path.
        return self.call("GET", f"/v1/flags/get_value/{key}", {"user_id": user_id}).get("value")
