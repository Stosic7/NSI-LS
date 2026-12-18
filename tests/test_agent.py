"""Testovi agenta (tema II-7) koji ne pozivaju model, pa ne traže API ključ ni kredit.

Proveravaju sopstvene alate, hook i podešavanja. Rad samog modela se ne može
proveriti testom koji uvek daje isti rezultat; to se vidi u izveštajima u
agent/izvestaji/ i u odeljku „Ograničenja“ u agent/README.md.
"""

import asyncio

import pytest

pytest.importorskip("claude_agent_sdk")  # preskoči ako paketi agenta nisu instalirani

from agent import alati_za_logove as alati  # noqa: E402
from agent import log_detektiv  # noqa: E402


def test_sazetak_pad():
    tekst = alati.sazetak("agent/logovi/pad.log")
    assert "Ukupno zahteva: 208" in tekst
    assert "500: 5" in tekst
    assert "PATCH /tasks/{id}" in tekst


def test_trend_usporenje_raste_kroz_vreme():
    tekst = alati.sazetak("agent/logovi/usporenje.log")
    deo = tekst.split("GET /tasks:\n")[1].splitlines()[: alati.BROJ_INTERVALA]
    proseci = [float(red.split("|")[1]) for red in deo]
    assert len(proseci) == alati.BROJ_INTERVALA
    assert proseci == sorted(proseci)  # svaki interval sporiji od prethodnog
    assert proseci[0] < 1000 < 10000 < proseci[-1]


def test_trend_pad_nema_sporih_endpointa():
    assert "nijedan endpoint nema zahtev sporiji od 1000 ms" in alati.sazetak("agent/logovi/pad.log")


def test_greske_pad_sadrze_mesto_u_kodu():
    tekst = alati.greske("agent/logovi/pad.log")
    assert "Zahteva sa statusom >= 500: 5" in tekst
    assert 'File "app/storage.py"' in tekst
    assert "KeyError" in tekst


def test_greske_los_klijent_nema_500():
    assert alati.greske("agent/logovi/los_klijent.log").startswith("Nema zahteva")
    assert "import-skripta/0.9" in alati.greske("agent/logovi/los_klijent.log", od_statusa=400)


@pytest.mark.parametrize("putanja", ["app/main.py", "../NSI-LS/README.md", "agent/logovi/nema.log"])
def test_alati_citaju_samo_postojece_logove(putanja):
    with pytest.raises(ValueError):
        alati.ucitaj(putanja)


@pytest.mark.parametrize(
    "putanja, dozvoljeno",
    [
        ("app/storage.py", True),
        ("agent/logovi/pad.log", True),
        (None, True),
        (".env", False),
        ("agent/.env", False),
        (".git/config", False),
        ("../../etc/passwd", False),
        ("/etc/passwd", False),
    ],
)
def test_putanja_je_dozvoljena(putanja, dozvoljeno):
    assert log_detektiv.putanja_je_dozvoljena(putanja) is dozvoljeno


def test_hook_blokira_citanje_env():
    ulaz = {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": ".env"}}
    odgovor = asyncio.run(log_detektiv.proveri_putanju(ulaz, None, None))
    assert odgovor["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_hook_pusta_citanje_koda():
    ulaz = {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": {"file_path": "app/storage.py"}}
    assert asyncio.run(log_detektiv.proveri_putanju(ulaz, None, None)) == {}


def test_opcije_agenta_samo_citanje():
    opcije = log_detektiv.napravi_opcije("claude-sonnet-5-5", 0.5)
    assert opcije.tools == ["Read", "Grep", "Glob"]
    assert opcije.permission_mode == "dontAsk"
    assert opcije.setting_sources == []
    assert opcije.max_budget_usd == 0.5


def test_kratko_skracuje_putanju_u_repozitorijumu():
    puna = str(log_detektiv.KOREN / "app" / "storage.py")
    assert log_detektiv.kratko({"file_path": puna}) == "app/storage.py"
    assert log_detektiv.kratko({"putanja": "agent/logovi/pad.log", "od_statusa": 400}) == "agent/logovi/pad.log (od 400)"
