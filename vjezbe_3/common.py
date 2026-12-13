import os
import sys

import aiohttp

BASE_URL = "https://fipubot.unipu.hr/rs3"
EMAIL = os.environ.get("RS_EMAIL")
PASSWORD = os.environ.get("RS_PASSWORD")
INTERVAL = "jutro"

def require_credentials():
    if not EMAIL or not PASSWORD:
        sys.exit("Postavi varijable okoline RS_EMAIL i RS_PASSWORD.")

async def login(session: aiohttp.ClientSession) -> str:
    require_credentials()
    async with session.post(
        f"{BASE_URL}/auth/login",
        json={"unipu_email": EMAIL, "lozinka": PASSWORD},
    ) as resp:
        resp.raise_for_status()
        return (await resp.json())["access_token"]

def auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}

async def get_cameras(session: aiohttp.ClientSession, token: str) -> list[dict]:
    async with session.get(f"{BASE_URL}/kamere", headers=auth_headers(token)) as resp:
        resp.raise_for_status()
        data = await resp.json()

    return data["kamere"] if isinstance(data, dict) and "kamere" in data else data

async def fetch_reading(session, token, kamera_id, *, scenarij="normalno",
                        pokusaj=None, interval=INTERVAL, timeout=None):
    params = {"interval": interval, "scenarij": scenarij}
    if pokusaj is not None:
        params["pokusaj"] = pokusaj
    kw = {"timeout": aiohttp.ClientTimeout(total=timeout)} if timeout else {}
    async with session.get(
        f"{BASE_URL}/kamere/{kamera_id}/ocitanje",
        headers=auth_headers(token), params=params, **kw,
    ) as resp:
        body = await resp.json() if resp.status == 200 else None
        return resp.status, body, resp.headers
