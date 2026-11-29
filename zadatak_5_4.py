import asyncio
import time

aktivni = 0
najvise_aktivnih = 0


async def obradi_zahtjev(broj_zahtjeva, semafor):
    global aktivni, najvise_aktivnih
    async with semafor:
        aktivni += 1
        najvise_aktivnih = max(najvise_aktivnih, aktivni)
        print(f"Zahtjev {broj_zahtjeva} u obradi (aktivnih: {aktivni})")
        await asyncio.sleep(1)
        aktivni -= 1


async def pokreni(ogranicenje):
    global aktivni, najvise_aktivnih
    aktivni = 0
    najvise_aktivnih = 0
    semafor = asyncio.Semaphore(ogranicenje)

    start = time.perf_counter()
    await asyncio.gather(*(obradi_zahtjev(i, semafor) for i in range(1, 9)))
    trajanje = time.perf_counter() - start

    print(f"Ogranicenje {ogranicenje}: najvise aktivnih = {najvise_aktivnih}, trajanje = {trajanje:.2f} s\n")


async def main():
    await pokreni(3)
    await pokreni(4)
    print("Procjena: trajanje = ceil(broj zahtjeva / ogranicenje) * trajanje obrade")
    print("Za 3: ceil(8 / 3) * 1 s = 3 s, za 4: ceil(8 / 4) * 1 s = 2 s")


asyncio.run(main())
