import asyncio
import time

import aiohttp

from common import BASE_URL, auth_headers, login

async def main():
    async with aiohttp.ClientSession() as session:
        token = await login(session)
        input("Pritisni ENTER na dogovoreni znak...")
        start = time.perf_counter()
        async with session.get(
            f"{BASE_URL}/kamere/RO-02/ocitanje",
            headers=auth_headers(token),
            params={"scenarij": "poteskoce"},
            timeout=aiohttp.ClientTimeout(total=5),
        ) as resp:
            print(f"Status: {resp.status}, trajanje: {time.perf_counter() - start:.2f} s")
            if resp.status == 429:
                print("Retry-After:", resp.headers.get("Retry-After"))
            print("Tijelo odgovora:", await resp.text())

asyncio.run(main())
