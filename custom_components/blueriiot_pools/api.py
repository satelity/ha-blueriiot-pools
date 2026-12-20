"""Duenner Client fuer die inoffizielle Blue-Riiot-Cloud (mehrere Pools)."""
from __future__ import annotations

import time

import aiohttp
from aws_request_signer import AwsRequestSigner

from .const import AWS_REGION, AWS_SERVICE, BASE_URL, HEADERS


class AuthError(Exception):
    """Login fehlgeschlagen."""


class BlueRiiotClient:
    def __init__(self, session: aiohttp.ClientSession, email: str, password: str) -> None:
        self._s = session
        self._email = email
        self._password = password
        self._cred: dict | None = None
        self._exp = 0.0

    async def _login(self) -> dict:
        if self._cred and self._exp > time.time():
            return self._cred
        async with self._s.post(
            BASE_URL + "user/login", json={"email": self._email, "password": self._password}
        ) as r:
            if r.status != 200:
                raise AuthError(f"Login {r.status}")
            data = await r.json()
        self._cred = data["credentials"]
        self._exp = time.time() + 3000
        return self._cred

    async def _get(self, endpoint: str) -> dict:
        cr = await self._login()
        h = HEADERS.copy()
        signer = AwsRequestSigner(AWS_REGION, cr["access_key"], cr["secret_key"], AWS_SERVICE)
        h.update(signer.sign_with_headers("GET", BASE_URL + endpoint, h))
        h["X-Amz-Security-Token"] = cr["session_token"]
        async with self._s.get(BASE_URL + endpoint, headers=h, ssl=False) as r:
            if r.status != 200:
                raise RuntimeError(f"{endpoint}: HTTP {r.status}")
            return await r.json()

    async def validate(self) -> None:
        await self._login()

    async def fetch_all(self) -> dict:
        """Gibt {pool_id: {name, serial, last, data:{key:{...}}}} zurueck."""
        out: dict = {}
        pools = (await self._get("swimming_pool"))["data"]
        for item in pools:
            pool = item["swimming_pool"]
            pid, name = pool["swimming_pool_id"], pool["name"]
            devs = (await self._get(f"swimming_pool/{pid}/blue"))["data"]
            for dev in devs:
                ser = dev["blue_device_serial"]
                m = await self._get(
                    f"swimming_pool/{pid}/blue/{ser}/lastMeasurements?mode=blue_and_strip"
                )
                out[pid] = {
                    "name": name,
                    "serial": ser,
                    "last": m.get("last_blue_measure_timestamp"),
                    "data": {d["name"]: d for d in m.get("data", [])},
                }
                break
        return out
