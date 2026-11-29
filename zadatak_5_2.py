import asyncio
import aiohttp

URL = "https://catfact.ninja/fact"


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get(URL) as odgovor:
        odgovor.raise_for_status()
        podaci = await odgovor.json()
    print(f"Primljen odgovor za zahtjev {broj_zahtjeva}")
    return broj_zahtjeva, podaci["fact"], podaci["length"]


async def main():
    async with aiohttp.ClientSession() as klijent:
        zadaci = [dohvati_cinjenicu(klijent, i) for i in range(1, 6)]
        rezultati = await asyncio.gather(*zadaci)

    broj, tekst, duljina = max(rezultati, key=lambda r: r[2])
    print(f"\nNajdulja cinjenica (zahtjev {broj}, duljina {duljina}):")
    print(tekst)


asyncio.run(main())
