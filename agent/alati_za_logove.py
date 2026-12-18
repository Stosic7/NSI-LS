"""Obične Python funkcije za čitanje logova. Agent ih koristi kao sopstvene alate.

Zašto sopstveni alati, kad agent ume i sam da čita fajlove (alat Read)?
Log ima stotine redova, a svaki traceback desetine. Kada bi model čitao sve,
potrošio bi mnogo tokena (dakle novca) i lako bi prevideo bitno. Ove funkcije
urade dosadan deo (brojanje, grupisanje, izdvajanje grešaka) u Pythonu, besplatno
i uvek isto, a modelu vrate kratak tekst nad kojim on rasuđuje.

Funkcije ne znaju ništa o Agent SDK-u, pa se testiraju običnim pytest-om
(tests/test_agent.py), bez API ključa.
"""

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
# Endpoint čiji je najsporiji zahtev duži od ovoga dobija u sažetku i trend trajanja.
PRAG_SPOROSTI_MS = 1000
BROJ_INTERVALA = 5

# Agent sme da otvori samo logove iz ovih foldera.
DOZVOLJENI_FOLDERI_ZA_LOGOVE = [KOREN / "agent" / "logovi", KOREN / "logs"]


def proveri_putanju_loga(putanja: str) -> Path:
    """Vraća punu putanju do log fajla ili baca ValueError ako fajl nije dozvoljen."""
    p = Path(putanja)
    if not p.is_absolute():
        p = KOREN / p
    p = p.resolve()
    if not any(p.is_relative_to(folder) for folder in DOZVOLJENI_FOLDERI_ZA_LOGOVE):
        raise ValueError(f"Dozvoljeni su samo logovi iz agent/logovi/ i logs/, a tražen je {putanja}")
    if not p.is_file():
        raise ValueError(f"Log fajl ne postoji: {putanja}")
    return p


def ucitaj(putanja: str) -> tuple[list[dict], int]:
    """Čita log (jedan JSON po redu). Vraća zapise i broj redova koji nisu ispravan JSON."""
    zapisi, neispravni = [], 0
    with proveri_putanju_loga(putanja).open(encoding="utf-8") as f:
        for red in f:
            if not red.strip():
                continue
            try:
                zapisi.append(json.loads(red))
            except json.JSONDecodeError:
                neispravni += 1
    return zapisi, neispravni


def endpoint(zapis: dict) -> str:
    """'PATCH /tasks/17' -> 'PATCH /tasks/{id}', da bi se zahtevi mogli grupisati."""
    putanja = re.sub(r"/\d+", "/{id}", zapis.get("putanja", "?"))
    return f"{zapis.get('metod', '?')} {putanja}"


def sazetak(putanja: str) -> str:
    """Pregled celog loga: period, statusi, endpoint-i, klijenti, najsporiji zahtevi i trend trajanja."""
    zapisi, neispravni = ucitaj(putanja)
    if not zapisi:
        return "Log je prazan."

    redovi = [
        f"Fajl: {putanja}",
        f"Period: {zapisi[0].get('vreme')} do {zapisi[-1].get('vreme')}",
        f"Ukupno zahteva: {len(zapisi)}" + (f" (neispravnih redova: {neispravni})" if neispravni else ""),
        "",
        "Po statusu: " + ", ".join(f"{s}: {n}" for s, n in sorted(Counter(z.get("status") for z in zapisi).items())),
        "",
        "Po endpoint-u (broj | greške 4xx/5xx | prosek ms | max ms):",
    ]

    po_endpointu = defaultdict(list)
    for z in zapisi:
        po_endpointu[endpoint(z)].append(z)
    for ime, lista in sorted(po_endpointu.items(), key=lambda par: -len(par[1])):
        trajanja = [z.get("trajanje_ms", 0) for z in lista]
        c4 = sum(1 for z in lista if 400 <= z.get("status", 0) < 500)
        c5 = sum(1 for z in lista if z.get("status", 0) >= 500)
        redovi.append(f"  {ime}: {len(lista)} | {c4}/{c5} | {sum(trajanja) / len(trajanja):.1f} | {max(trajanja):.1f}")

    redovi += ["", "Po klijentu (broj | greške 4xx/5xx):"]
    po_klijentu = defaultdict(list)
    for z in zapisi:
        po_klijentu[z.get("klijent", "?")].append(z)
    for ime, lista in sorted(po_klijentu.items(), key=lambda par: -len(par[1])):
        c4 = sum(1 for z in lista if 400 <= z.get("status", 0) < 500)
        c5 = sum(1 for z in lista if z.get("status", 0) >= 500)
        redovi.append(f"  {ime}: {len(lista)} | {c4}/{c5}")

    redovi += ["", "Pet najsporijih zahteva:"]
    for z in sorted(zapisi, key=lambda z: -z.get("trajanje_ms", 0))[:5]:
        redovi.append(f"  {z.get('vreme')} {endpoint(z)} {z.get('trajanje_ms')} ms (zahtev {z.get('zahtev_id')})")

    redovi += [""] + trend_trajanja(zapisi, po_endpointu)
    return "\n".join(redovi)


def _vreme(zapis: dict) -> datetime:
    """'2026-12-16T09:00:01.250Z' -> datetime (fromisoformat u Pythonu 3.11 ne prima 'Z')."""
    return datetime.fromisoformat(zapis["vreme"].replace("Z", "+00:00"))


def trend_trajanja(zapisi: list[dict], po_endpointu: dict[str, list[dict]]) -> list[str]:
    """Za spore endpoint-e: prosek i max trajanja u svakom od BROJ_INTERVALA jednakih delova loga.

    Tako se vidi da li je sporost rasla postepeno (zavisi od količine podataka)
    ili je nastala naglo, u jednom trenutku (npr. posle nove verzije koda).
    """
    spori = [ime for ime, lista in po_endpointu.items()
             if max(z.get("trajanje_ms", 0) for z in lista) > PRAG_SPOROSTI_MS]
    if not spori:
        return [f"Trend trajanja: nijedan endpoint nema zahtev sporiji od {PRAG_SPOROSTI_MS} ms."]

    pocetak, kraj = _vreme(zapisi[0]), _vreme(zapisi[-1])
    duzina = (kraj - pocetak) / BROJ_INTERVALA
    redovi = [f"Trend trajanja (log podeljen na {BROJ_INTERVALA} jednakih intervala; broj | prosek ms | max ms):"]
    for ime in spori:
        redovi.append(f"  {ime}:")
        intervali = defaultdict(list)
        for z in po_endpointu[ime]:
            # Redni broj intervala; poslednji zapis pada tačno na kraj, pa ga vraćamo u poslednji interval.
            i = min(int((_vreme(z) - pocetak) / duzina), BROJ_INTERVALA - 1)
            intervali[i].append(z.get("trajanje_ms", 0))
        for i in range(BROJ_INTERVALA):
            od = (pocetak + i * duzina).strftime("%H:%M:%S")
            do = (pocetak + (i + 1) * duzina).strftime("%H:%M:%S")
            trajanja = intervali.get(i, [])
            if trajanja:
                redovi.append(f"    {od}-{do}: {len(trajanja)} | {sum(trajanja) / len(trajanja):.1f} | {max(trajanja):.1f}")
            else:
                redovi.append(f"    {od}-{do}: 0 | - | -")
    return redovi


def greske(putanja: str, od_statusa: int = 500, najvise: int = 10) -> str:
    """Zahtevi sa statusom >= od_statusa, sa poslednjim redovima traceback-a."""
    zapisi, _ = ucitaj(putanja)
    nadjeni = [z for z in zapisi if z.get("status", 0) >= od_statusa]
    if not nadjeni:
        return f"Nema zahteva sa statusom {od_statusa} ili većim."

    redovi = [f"Zahteva sa statusom >= {od_statusa}: {len(nadjeni)}. Prikazujem prvih {min(najvise, len(nadjeni))}.", ""]
    for z in nadjeni[:najvise]:
        redovi.append(f"- {z.get('vreme')} {z.get('metod')} {z.get('putanja')} -> {z.get('status')} "
                      f"(klijent {z.get('klijent')}, zahtev {z.get('zahtev_id')})")
        if z.get("greska"):
            redovi.append(f"  greška: {z['greska']}")
        if z.get("traceback"):
            # Bitni su poslednji redovi: tu je naš kod i mesto gde je izuzetak nastao.
            kraj = z["traceback"].strip().splitlines()[-8:]
            redovi += ["  traceback (kraj):"] + [f"    {r}" for r in kraj]
    return "\n".join(redovi)
