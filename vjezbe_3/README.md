# Vježba 3 – Konkurentna obrada zahtjeva prema poslužitelju „Kamere"

## Pokretanje
```powershell
python -m pip install aiohttp
$env:RS_EMAIL="imeprezime@unipu.hr"
$env:RS_PASSWORD="<lozinka>"
python zadatak_0.py --register
python zadatak_0.py
python zadatak_1.py
python zadatak_2.py
```
Interval u svim mjerenjima: `jutro`.

## Zadatak 0
**Rute (iz Swaggera):**
- `GET /health`
- `POST /auth/register`
- `POST /auth/login`
- `GET /kamere`
- `GET /kamere/{kamera_id}/ocitanje` (parametri: `interval`, `scenarij`, `pokusaj`)

**curl:**
```bash
TOKEN=$(curl -s -X POST https://fipubot.unipu.hr/rs3/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"unipu_email\": \"$RS_EMAIL\", \"lozinka\": \"$RS_PASSWORD\"}" | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -s https://fipubot.unipu.hr/rs3/kamere -H "Authorization: Bearer $TOKEN"
```

**Kamere:** PU-01 (Pula, sjever), PU-02 (Pula, jug), RO-01 (Rovinj, sjever), RO-02 (Rovinj, jug), PO-01 (Poreč, sjever), PO-02 (Poreč, jug).

## Zadatak 1 – tablica mjerenja
| Način dohvata | Izmjereno trajanje (s) | Broj uspješnih očitanja |
|---|---|---|
| Sekvencijalno | 1.90 | 6/6 |
| Konkurentno, najviše 2 aktivna zahtjeva | 0.98 | 6/6 |
| Konkurentno, najviše 6 aktivnih zahtjeva | 0.37 | 6/6 |

**Objašnjenje razlike:** Svaki zahtjev traje ≈0,3 s pa sekvencijalno ukupno traje ≈6 × 0,3 s, a konkurentno se zahtjevi preklapaju (≈3 × 0,3 s uz limit 2, ≈0,3 s uz limit 6); nasumične vrijednosti vozila ne utječu na trajanje.

## Zadatak 2
1. PU-02, `scenarij=normalno` → **200**; `scenarij=poteskoce`: `pokusaj=1` → **503**, `pokusaj=2` → **200**.
2. Retry: za PU-02 u scenariju `poteskoce` klijent je dobio 503 u 1. pokušaju i 200 u 2. pokušaju.
3. Backoff (RO-02, `poteskoce`, timeout 1 s): sva tri pokušaja istekla (poslužitelj čeka 3 s); čekanje 0,5 s prije 2. i 1,0 s prije 3. pokušaja; rezultat nakon 3 pokušaja: timeout.
4. 160 istodobnih zahtjeva (bez semafora, `TCPConnector(limit=160)`): **200 = 160, 429 = 0**, `Retry-After` nije vraćen jer nije bilo odbijenih zahtjeva. Svi zahtjevi su uspjeli; broj preklapajućih zahtjeva na javnom poslužitelju ovisi i o mreži.
5. S obradom `Retry-After` (isti pokus, 160 zahtjeva): **160/160 uspjelo**, od toga **9 naknadno** (nakon što su pri prvom pokušaju bili odbijeni).

## Zadatak 3
Nije rađen (zadatak je samostalan, bez kolega za istodobno slanje zahtjeva).

## Primjer završnog izvještaja (bez lozinke i JWT-a)
```
GET /health -> 200
Token dobiven (duljina): 211
PU-01  grad=Pula  ulaz=sjever
PU-02  grad=Pula  ulaz=jug
RO-01  grad=Rovinj  ulaz=sjever
RO-02  grad=Rovinj  ulaz=jug
PO-01  grad=Poreč  ulaz=sjever
PO-02  grad=Poreč  ulaz=jug

| Sekvencijalno | 1.90 | 6/6 |
| Konkurentno, najviše 2 | 0.98 | 6/6 |
| Konkurentno, najviše 6 | 0.37 | 6/6 |

2.1 PU-02: normalno -> 200; poteskoce pokusaj=1 -> 503; pokusaj=2 -> 200
2.2 PU-02 pokušaj 1: 503, čekam 0.5 s, pokušaj 2: 200
2.3 RO-02 pokušaj 1: timeout, čekam 0.5 s, pokušaj 2: timeout, čekam 1.0 s, pokušaj 3: timeout
2.4 160 zahtjeva bez retryja: 200: 160, 429: 0
2.5 160 zahtjeva s Retry-After: uspjelo 160/160, naknadno 9, neuspjelo 0
```
