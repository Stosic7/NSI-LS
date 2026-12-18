"""Pravi tri primera log fajla, po jedan za svaki scenario kvara.

Pokretanje (iz korena repozitorijuma):

    python -m agent.generisi_logove

Rezultat su fajlovi u agent/logovi/:

    pad.log          od 09:06 PATCH nepostojećeg zadatka vraća 500 (kvar u kodu)
    usporenje.log    GET /tasks je sve sporiji kako lista raste (kvar u kodu)
    los_klijent.log  servis je ispravan; jedan klijent šalje loše zahteve

Servis se ne pokreće kao server: zahtevi idu kroz FastAPI TestClient, ali
prolaze kroz isti middleware za logovanje kao pravi zahtevi. Sat je lažan
(vidi app/sat.py), pa se 15 minuta saobraćaja napravi za sekundu, a
slučajni brojevi imaju fiksno seme, pa je rezultat svaki put isti.
"""

import os
import random
from datetime import datetime, timezone
from pathlib import Path

from fastapi.testclient import TestClient

from app import logovanje, sat
from app.main import app, storage

FOLDER = Path(__file__).parent / "logovi"
POCETAK = datetime(2026, 12, 16, 9, 0, 0, tzinfo=timezone.utc).timestamp()


class LazniSat:
    """Sat koji ne čeka zaista, nego samo pomera svoje vreme unapred."""

    def __init__(self, pocetak: float, rng: random.Random) -> None:
        self.t = pocetak
        self.rng = rng

    def sada(self) -> float:
        # Svako čitanje sata pomeri vreme za 1-6 ms: tako obični zahtevi
        # u logu traju nekoliko milisekundi, kao na pravom serveru.
        trenutno = self.t
        self.t += self.rng.uniform(0.001, 0.006)
        return trenutno

    def spavaj(self, sekunde: float) -> None:
        self.t += sekunde

    def pauza(self, od: float, do: float) -> None:
        """Razmak između dva zahteva, u sekundama."""
        self.t += self.rng.uniform(od, do)


class Saobracaj:
    """Pomoćnik koji šalje zahteve u ime različitih klijenata."""

    def __init__(self, rng: random.Random, laznisat: LazniSat) -> None:
        self.rng = rng
        self.sat = laznisat
        self.client = TestClient(app)
        self.postojeci: list[int] = []  # id-jevi zadataka koji postoje

    def zahtev(self, klijent: str, metod: str, putanja: str, **kwargs):
        return self.client.request(metod, putanja, headers={"X-Klijent": klijent}, **kwargs)

    def napravi(self, klijent: str) -> None:
        naslov = self.rng.choice(["Kupiti hleb", "Platiti račun", "Poslati izveštaj", "Pozvati servis",
                                  "Pripremiti prezentaciju", "Odgovoriti na mejl", "Zakazati sastanak"])
        odgovor = self.zahtev(klijent, "POST", "/tasks", json={"title": naslov})
        self.postojeci.append(odgovor.json()["id"])

    def jedan_obican(self, klijent: str) -> None:
        """Jedan nasumičan, ispravan zahtev, kakve šalju obični korisnici."""
        izbor = self.rng.random()
        if izbor < 0.30 or not self.postojeci:
            self.napravi(klijent)
        elif izbor < 0.55:
            self.zahtev(klijent, "GET", "/tasks")
        elif izbor < 0.70:
            self.zahtev(klijent, "GET", f"/tasks/{self.rng.choice(self.postojeci)}")
        elif izbor < 0.85:
            self.zahtev(klijent, "PATCH", f"/tasks/{self.rng.choice(self.postojeci)}", json={"done": True})
        elif izbor < 0.95:
            task_id = self.rng.choice(self.postojeci)
            self.zahtev(klijent, "DELETE", f"/tasks/{task_id}")
            self.postojeci.remove(task_id)
        else:
            self.zahtev(klijent, "GET", "/health")

    def obican_saobracaj(self, broj: int) -> None:
        for _ in range(broj):
            self.jedan_obican(self.rng.choice(["web-app", "web-app", "mobilna-app"]))
            self.sat.pauza(1, 6)


def _pripremi(ime: str, seme: int) -> tuple[Saobracaj, Path]:
    """Zajednička priprema za svaki scenario: prazno skladište, nov fajl, lažni sat."""
    rng = random.Random(seme)
    laznisat = LazniSat(POCETAK, rng)
    sat.sada = laznisat.sada
    sat.spavaj = laznisat.spavaj
    logovanje._novi_id = lambda: f"{rng.getrandbits(32):08x}"

    storage.clear()
    fajl = FOLDER / f"{ime}.log"
    fajl.parent.mkdir(parents=True, exist_ok=True)
    fajl.unlink(missing_ok=True)
    logovanje.postavi_log_fajl(fajl)
    os.environ.pop("NSI_KVAR", None)
    return Saobracaj(rng, laznisat), fajl


def scenario_pad() -> Path:
    """Posle izmene u 09:06 PATCH zadatka koji je u međuvremenu obrisan obara servis."""
    s, fajl = _pripremi("pad", seme=1)
    for _ in range(4):
        s.napravi("web-app")

    def obrisan_pa_izmenjen() -> None:
        # Web aplikacija obriše zadatak, a mobilna (sa starom listom) ga označi kao završen.
        task_id = s.rng.choice(s.postojeci)
        s.zahtev("web-app", "DELETE", f"/tasks/{task_id}")
        s.postojeci.remove(task_id)
        s.sat.pauza(2, 8)
        s.zahtev("mobilna-app", "PATCH", f"/tasks/{task_id}", json={"done": True})

    # Pre izmene: isti slučaj daje uredan odgovor 404.
    s.obican_saobracaj(40)
    obrisan_pa_izmenjen()
    s.obican_saobracaj(30)
    obrisan_pa_izmenjen()

    # Od ovog trenutka u servisu je kod sa kvarom.
    s.sat.t = max(s.sat.t, POCETAK + 6 * 60)
    os.environ["NSI_KVAR"] = "pad"
    for _ in range(5):
        s.obican_saobracaj(20)
        obrisan_pa_izmenjen()
    s.obican_saobracaj(20)
    return fajl


def scenario_usporenje() -> Path:
    """GET /tasks postaje sve sporiji kako broj zadataka raste; ostali endpoint-i su brzi."""
    s, fajl = _pripremi("usporenje", seme=2)
    os.environ["NSI_KVAR"] = "usporenje"
    for _ in range(150):
        klijent = s.rng.choice(["web-app", "web-app", "mobilna-app"])
        # Više pravljenja nego brisanja, pa lista raste tokom vremena.
        if s.rng.random() < 0.35:
            s.napravi(klijent)
        else:
            s.jedan_obican(klijent)
        s.sat.pauza(2, 8)
    return fajl


def scenario_los_klijent() -> Path:
    """Servis je ispravan, ali skripta za uvoz šalje talas neispravnih zahteva."""
    s, fajl = _pripremi("los_klijent", seme=3)
    s.obican_saobracaj(60)
    for _ in range(80):
        if s.rng.random() < 0.6:
            s.zahtev("import-skripta/0.9", "POST", "/tasks", json={"title": ""})
        else:
            s.zahtev("import-skripta/0.9", "GET", f"/tasks/{s.rng.randint(1000, 9999)}")
        s.sat.pauza(0.1, 0.6)
        if s.rng.random() < 0.15:
            s.jedan_obican("web-app")
    s.obican_saobracaj(40)
    return fajl


def main() -> None:
    for scenario in (scenario_pad, scenario_usporenje, scenario_los_klijent):
        fajl = scenario()
        broj = sum(1 for _ in fajl.open(encoding="utf-8"))
        print(f"{fajl.name}: {broj} zahteva")
    os.environ.pop("NSI_KVAR", None)


if __name__ == "__main__":
    main()
