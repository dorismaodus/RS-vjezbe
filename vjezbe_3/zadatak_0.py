import asyncio
import sys

import aiohttp

from common import BASE_URL, EMAIL, get_cameras, login

async def main():
    async with aiohttp.ClientSession() as session:

        async with session.get(f"{BASE_URL}/health") as resp:
            print("GET /health ->", resp.status, await resp.json())

        if "--register" in sys.argv:
            async with session.post(
                f"{BASE_URL}/auth/register", json={"unipu_email": EMAIL}
            ) as resp:
                print("POST /auth/register ->", resp.status, await resp.text())
            return

        token = await login(session)
        print("Token dobiven (duljina):", len(token))

        for k in await get_cameras(session, token):
            print(f"{k['kamera_id']}  grad={k.get('grad')}  ulaz={k.get('ulaz')}")

asyncio.run(main())
