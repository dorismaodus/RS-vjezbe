import asyncio


async def dohvati_brzinu(pokusaj, trajanja):
    await asyncio.sleep(trajanja[pokusaj - 1])
    return 54


async def dohvati_s_ponavljanjem(trajanja):
    odgoda = 0.5
    for pokusaj in range(1, 4):
        try:
            brzina = await asyncio.wait_for(dohvati_brzinu(pokusaj, trajanja), timeout=0.3)
            print(f"Pokusaj {pokusaj}: uspjeh, {brzina} km/h")
            return brzina
        except asyncio.TimeoutError:
            print(f"Pokusaj {pokusaj}: isteklo vrijeme")
            if pokusaj < 3:
                print(f"Cekam {odgoda} s")
                await asyncio.sleep(odgoda)
                odgoda *= 2
    print("Dohvat nije uspio nakon 3 pokusaja")
    return None


async def main():
    print("Slucaj 1:")
    await dohvati_s_ponavljanjem([0.8, 0.6, 0.1])

    print("\nSlucaj 2:")
    await dohvati_s_ponavljanjem([0.8, 0.6, 0.8])
    print("\nU drugom slucaju klijent je poslao 3 zahtjeva i cekao 2 puta,")
    print("jer nakon zadnjeg neuspjelog pokusaja nema smisla cekati.")


asyncio.run(main())
