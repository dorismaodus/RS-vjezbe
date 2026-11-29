import asyncio

KAMERE = {
    1: (0.2, 48),
    2: (2, 65),
    3: (0.1, None),
    4: (0.4, 52),
}


async def dohvati_brzinu(kamera_id):
    trajanje, brzina = KAMERE[kamera_id]
    await asyncio.sleep(trajanje)
    if brzina is None:
        raise ConnectionError("veza prekinuta")
    return brzina


async def obradi_ocitanje(kamera_id):
    try:
        brzina = await asyncio.wait_for(dohvati_brzinu(kamera_id), timeout=1)
        return kamera_id, brzina, None
    except asyncio.TimeoutError:
        return kamera_id, None, "isteklo vrijeme"
    except ConnectionError:
        return kamera_id, None, "greska u vezi"


async def main():
    rezultati = await asyncio.gather(*(obradi_ocitanje(k) for k in KAMERE))

    brzine = []
    for kamera_id, brzina, greska in rezultati:
        if greska:
            print(f"Kamera {kamera_id}: neuspjeh ({greska})")
        else:
            print(f"Kamera {kamera_id}: {brzina} km/h")
            brzine.append(brzina)

    if brzine:
        print(f"\nProsjecna brzina: {sum(brzine) / len(brzine):.1f} km/h")
    else:
        print("\nNema uspjesnih ocitanja, prosjek se ne moze izracunati.")

    print("Ako sve kamere zakasne, svaka ispisuje 'isteklo vrijeme', a umjesto prosjeka")
    print("ispisuje se da nema uspjesnih ocitanja (bez provjere bi doslo do dijeljenja s nulom).")


asyncio.run(main())
