import asyncio
import time


async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Saljem zahtjev kameri {kamera_id}")
    await asyncio.sleep(trajanje)
    print(f"Odgovor od kamere {kamera_id}")
    return kamera_id


async def main():
    kamere = [(1, 3), (2, 1), (3, 2)]

    print("Sekvencijalno:")
    start = time.perf_counter()
    rezultati = []
    for kamera_id, trajanje in kamere:
        rezultati.append(await posalji_zahtjev(kamera_id, trajanje))
    print(rezultati)
    print(f"Vrijeme: {time.perf_counter() - start:.2f} s")

    print("\nKonkurentno:")
    start = time.perf_counter()
    zadaci = [posalji_zahtjev(kamera_id, trajanje) for kamera_id, trajanje in kamere]
    rezultati = await asyncio.gather(*zadaci)
    print(rezultati)
    print(f"Vrijeme: {time.perf_counter() - start:.2f} s")

    print("\nOcekivano: sekvencijalno 3 + 1 + 2 = 6 s, konkurentno oko 3 s (najsporija kamera).")
    print("Odgovori stizu redom 2, 3, 1 jer kamera 2 najbrze odgovara,")
    print("ali gather() vraca rezultate redom kojim su korutine predane, a ne kojim su zavrsile.")


asyncio.run(main())
