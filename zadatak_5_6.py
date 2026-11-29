import asyncio
import random
import aiohttp

URL = "https://catfact.ninja/fact"
SIMULACIJA = False
ODGODE = [0.5, 1]


class ServisNedostupan(Exception):
    pass


class HttpGreska(Exception):
    pass


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get(URL) as odgovor:
        if odgovor.status == 503:
            raise ServisNedostupan()
        if odgovor.status != 200:
            raise HttpGreska(f"status {odgovor.status}")
        podaci = await odgovor.json()
        return podaci["fact"]


pokusaji_sim = {}


async def dohvati_cinjenicu_sim(klijent, broj_zahtjeva):
    pokusaji_sim[broj_zahtjeva] = pokusaji_sim.get(broj_zahtjeva, 0) + 1
    if broj_zahtjeva == 2 and pokusaji_sim[broj_zahtjeva] == 1:
        await asyncio.sleep(3)
    await asyncio.sleep(random.uniform(0.1, 0.3))
    if broj_zahtjeva == 5:
        raise ServisNedostupan()
    return f"Simulirana cinjenica broj {broj_zahtjeva}"


async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor):
    dohvat = dohvati_cinjenicu_sim if SIMULACIJA else dohvati_cinjenicu
    razlog = ""
    for pokusaj in range(1, 4):
        async with semafor:
            try:
                cinjenica = await asyncio.wait_for(dohvat(klijent, broj_zahtjeva), timeout=2)
                return broj_zahtjeva, pokusaj, cinjenica, None
            except asyncio.TimeoutError:
                razlog = "isteklo vrijeme"
            except ServisNedostupan:
                razlog = "503 Service Unavailable"
            except HttpGreska as e:
                return broj_zahtjeva, pokusaj, None, str(e)
            except aiohttp.ClientError as e:
                return broj_zahtjeva, pokusaj, None, f"greska u vezi ({e})"
        if pokusaj < 3:
            await asyncio.sleep(ODGODE[pokusaj - 1])
    return broj_zahtjeva, 3, None, razlog


async def main():
    semafor = asyncio.Semaphore(3)
    async with aiohttp.ClientSession() as klijent:
        rezultati = await asyncio.gather(
            *(dohvati_s_ponavljanjem(klijent, i, semafor) for i in range(1, 9))
        )

    uspjesni = 0
    ukupno_pokusaja = 0
    for broj, pokusaji, cinjenica, greska in rezultati:
        ukupno_pokusaja += pokusaji
        if greska:
            print(f"Zahtjev {broj} ({pokusaji} pokusaja): neuspjeh - {greska}")
        else:
            uspjesni += 1
            print(f"Zahtjev {broj} ({pokusaji} pokusaja): {cinjenica}")

    print(f"\nDohvaceno cinjenica: {uspjesni}")
    print(f"Neuspjesnih zahtjeva: {len(rezultati) - uspjesni}")
    print(f"Ukupno pokusaja: {ukupno_pokusaja}")


asyncio.run(main())
