"""Logovanje zahteva: svaki HTTP zahtev postaje jedan red JSON-a u log fajlu.

Primer jednog reda (u fajlu je sve u jednom redu):

    {"vreme": "2026-12-16T10:00:01.250Z", "nivo": "INFO", "zahtev_id": "a1b2c3d4",
     "metod": "GET", "putanja": "/tasks", "status": 200, "trajanje_ms": 3.1,
     "klijent": "web-app"}

Ako endpoint baci izuzetak, red dobija i polja "greska" i "traceback",
a klijent dobija odgovor 500.

Format je JSON po redu (JSON Lines) jer ga lako čita i čovek i program:
agentovi alati (agent/alati_za_logove.py) čitaju fajl red po red.
"""

import json
import os
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import sat

# Koren repozitorijuma. Iz traceback-a se briše ovaj deo putanje, da bi u logu
# stajalo "app/storage.py" umesto pune putanje sa računara na kom servis radi.
_KOREN = str(Path(__file__).resolve().parent.parent) + os.sep

# Gde se piše log. Može da se promeni promenljivom okruženja NSI_LOG
# ili funkcijom postavi_log_fajl (to koristi generator logova).
_log_fajl = Path(os.environ.get("NSI_LOG", "logs/app.log"))


def postavi_log_fajl(putanja: str | Path) -> None:
    """Menja fajl u koji se upisuju logovi."""
    global _log_fajl
    _log_fajl = Path(putanja)


def _novi_id() -> str:
    """Kratak slučajan ID zahteva, da bi se svi redovi istog zahteva mogli povezati.

    Izdvojen je u funkciju da bi generator logova mogao da ga zameni predvidljivim.
    """
    return uuid.uuid4().hex[:8]


def _upisi(zapis: dict) -> None:
    """Dodaje jedan zapis na kraj log fajla kao jedan red JSON-a."""
    _log_fajl.parent.mkdir(parents=True, exist_ok=True)
    with _log_fajl.open("a", encoding="utf-8") as f:
        f.write(json.dumps(zapis, ensure_ascii=False) + "\n")


def _nivo(status: int) -> str:
    """Nivo zapisa prema HTTP statusu: 5xx je greška servisa, 4xx upozorenje."""
    if status >= 500:
        return "ERROR"
    if status >= 400:
        return "WARNING"
    return "INFO"


def dodaj_logovanje(app: FastAPI) -> None:
    """Uključuje logovanje svih zahteva u datoj FastAPI aplikaciji."""

    @app.middleware("http")
    async def loguj_zahtev(request: Request, call_next):
        pocetak = sat.sada()
        zapis = {
            "vreme": datetime.fromtimestamp(pocetak, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "nivo": "INFO",
            "zahtev_id": _novi_id(),
            "metod": request.method,
            "putanja": request.url.path,
        }
        # Klijent može da se predstavi zaglavljem X-Klijent (npr. "mobilna-app");
        # ako to ne uradi, beleži se njegova adresa.
        zapis["klijent"] = request.headers.get("x-klijent") or (request.client.host if request.client else "?")

        try:
            odgovor = await call_next(request)
            status = odgovor.status_code
        except Exception as e:  # neuhvaćen izuzetak u endpoint-u
            status = 500
            zapis["greska"] = f"{type(e).__name__}: {e}"
            tekst = traceback.format_exc().replace(_KOREN, "")
            # Windows piše putanje sa obrnutom kosom crtom; pišemo / da log izgleda isto svuda.
            zapis["traceback"] = tekst.replace("\\", "/") if os.sep == "\\" else tekst
            odgovor = JSONResponse({"detail": "Interna greška servisa"}, status_code=500)

        zapis["status"] = status
        zapis["nivo"] = _nivo(status)
        zapis["trajanje_ms"] = round((sat.sada() - pocetak) * 1000, 1)
        _upisi(zapis)
        return odgovor
