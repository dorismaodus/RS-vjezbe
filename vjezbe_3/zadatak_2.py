import asyncio
import sys
import time

import aiohttp

from common import fetch_reading, login

MAX_POKUSAJA = 3

async def fetch_with_retry(session, token, kamera_id, *, scenarij="normalno",
                           timeout=None, verbose=False):
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        wait = 0.0
        try:
            status, body, headers = await fetch_reading(
                session, token, kamera_id, scenarij=scenarij,
                pokusaj=pokusaj, timeout=timeout)
        except asyncio.TimeoutError:
            status, body, headers = "timeout", None, {}
            wait = 0.5 * 2 ** (pokusaj - 1)
        if verbose:
            print(f"  {kamera_id} pokušaj {pokusaj}: {status}")
        if status == 200:
            return pokusaj, status, body
        if status == 503:
            wait = 0.5 * 2 ** (pokusaj - 1)
        elif status == 429:
            wait = float(headers.get("Retry-After", 1))
        elif status != "timeout":
            return pokusaj, status, None
        if pokusaj == MAX_POKUSAJA:
            return pokusaj, status, None
        if verbose:
            print(f"  čekam {wait} s prije pokušaja {pokusaj + 1}")
        await asyncio.sleep(wait)

async def t1(session, token):
    print("2.1 PU-02")
    s, _, _ = await fetch_reading(session, token, "PU-02", scenarij="normalno")
    print("  normalno ->", s)
    for p in (1, 2):
        s, _, _ = await fetch_reading(session, token, "PU-02",
                                      scenarij="poteskoce", pokusaj=p)
        print(f"  poteskoce, pokusaj={p} ->", s)

async def t2(session, token):
    print("2.2 retry na PU-02 (poteskoce)")
    print(" ", await fetch_with_retry(session, token, "PU-02",
                                      scenarij="poteskoce", verbose=True))

async def t3(session, token):
    print("2.3 backoff na RO-02 (poteskoce, timeout 1 s)")
    print(" ", await fetch_with_retry(session, token, "RO-02",
                                      scenarij="poteskoce", timeout=1, verbose=True))

async def burst(token, retry: bool):
    conn = aiohttp.TCPConnector(limit=160)
    async with aiohttp.ClientSession(connector=conn) as session:
        ids = ["PU-02"] * 160
        if not retry:
            res = await asyncio.gather(
                *(fetch_reading(session, token, i) for i in ids))
            statuses = [r[0] for r in res]
            ra = {r[2].get("Retry-After") for r in res if r[0] == 429}
            print(f"  200: {statuses.count(200)}, 429: {statuses.count(429)}, "
                  f"ostalo: {len(statuses) - statuses.count(200) - statuses.count(429)}, "
                  f"Retry-After: {ra or '-'}")
        else:
            res = await asyncio.gather(
                *(fetch_with_retry(session, token, i) for i in ids))
            ok = sum(r[1] == 200 for r in res)
            retried = sum(r[0] > 1 and r[1] == 200 for r in res)
            print(f"  uspjelo: {ok}/160, od toga naknadno (nakon odbijanja): {retried}, "
                  f"neuspjelo: {160 - ok}")

async def main():
    which = sys.argv[1:] or ["1", "2", "3", "4", "5"]
    async with aiohttp.ClientSession() as session:
        token = await login(session)
        if "1" in which: await t1(session, token)
        if "2" in which: await t2(session, token)
        if "3" in which: await t3(session, token)
    if "4" in which:
        print("2.4 160 zahtjeva bez retryja"); await burst(token, retry=False)
    if "5" in which:
        print("2.5 160 zahtjeva s Retry-After"); await burst(token, retry=True)

asyncio.run(main())
