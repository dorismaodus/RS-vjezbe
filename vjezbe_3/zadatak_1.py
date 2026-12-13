import asyncio
import time

import aiohttp

from common import fetch_reading, get_cameras, login

async def sequential(session, token, ids):
    start = time.perf_counter()
    res = [await fetch_reading(session, token, i) for i in ids]
    return time.perf_counter() - start, sum(r[0] == 200 for r in res)

async def concurrent(session, token, ids, limit):
    sem = asyncio.Semaphore(limit)

    async def one(i):
        async with sem:
            return await fetch_reading(session, token, i)

    start = time.perf_counter()
    res = await asyncio.gather(*(one(i) for i in ids))
    return time.perf_counter() - start, sum(r[0] == 200 for r in res)

async def main():
    async with aiohttp.ClientSession() as session:
        token = await login(session)
        ids = [k["kamera_id"] for k in await get_cameras(session, token)]
        rows = [
            ("Sekvencijalno", *await sequential(session, token, ids)),
            ("Konkurentno, najviše 2", *await concurrent(session, token, ids, 2)),
            ("Konkurentno, najviše 6", *await concurrent(session, token, ids, 6)),
        ]
    print("| Način dohvata | Izmjereno trajanje (s) | Broj uspješnih očitanja |")
    print("|---|---|---|")
    for name, t, ok in rows:
        print(f"| {name} | {t:.2f} | {ok}/{len(ids)} |")

asyncio.run(main())
