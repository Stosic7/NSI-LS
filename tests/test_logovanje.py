"""Testovi logovanja, kvarova i generatora logova (tema II-7). Ne traže API ključ."""

import json
import os

import pytest
from fastapi.testclient import TestClient

from agent import generisi_logove
from app import logovanje, sat
from app.main import app, storage


@pytest.fixture(autouse=True)
def cisto_stanje(monkeypatch, tmp_path):
    """Svaki test piše log u privremeni folder; posle testa sve se vraća kako je bilo."""
    # setattr sa istom vrednošću pamti original, pa monkeypatch na kraju vrati pravi sat
    # čak i ako ga generator logova u testu zameni lažnim.
    monkeypatch.setattr(sat, "sada", sat.sada)
    monkeypatch.setattr(sat, "spavaj", sat.spavaj)
    monkeypatch.setattr(logovanje, "_novi_id", logovanje._novi_id)
    monkeypatch.setattr(logovanje, "_log_fajl", tmp_path / "app.log")
    monkeypatch.setattr(generisi_logove, "FOLDER", tmp_path / "logovi")
    monkeypatch.delenv("NSI_KVAR", raising=False)
    storage.clear()
    yield
    storage.clear()
    os.environ.pop("NSI_KVAR", None)  # generator kvar uključuje sam, bez monkeypatch-a


def procitaj(putanja) -> list[dict]:
    return [json.loads(red) for red in open(putanja, encoding="utf-8")]


def test_svaki_zahtev_je_jedan_red_loga(tmp_path):
    client = TestClient(app)
    client.post("/tasks", json={"title": "Prvi"}, headers={"X-Klijent": "test"})
    client.get("/tasks/99")
    zapisi = procitaj(tmp_path / "app.log")
    assert [(z["metod"], z["status"], z["nivo"]) for z in zapisi] == [("POST", 201, "INFO"), ("GET", 404, "WARNING")]
    assert zapisi[0]["klijent"] == "test"
    assert set(zapisi[0]) >= {"vreme", "zahtev_id", "putanja", "trajanje_ms"}


def test_bez_kvara_patch_nepostojeceg_je_404():
    assert TestClient(app).patch("/tasks/99", json={"done": True}).status_code == 404


def test_kvar_pad_daje_500_i_traceback_u_logu(monkeypatch, tmp_path):
    monkeypatch.setenv("NSI_KVAR", "pad")
    odgovor = TestClient(app).patch("/tasks/99", json={"done": True})
    assert odgovor.status_code == 500
    zapis = procitaj(tmp_path / "app.log")[0]
    assert zapis["nivo"] == "ERROR"
    assert zapis["greska"] == "KeyError: 99"
    assert 'File "app/storage.py"' in zapis["traceback"]  # putanja bez foldera sa računara


def test_kvar_usporenje_zavisi_od_broja_zadataka(monkeypatch):
    cekanja = []
    monkeypatch.setattr(sat, "spavaj", cekanja.append)  # ne čekamo zaista, samo beležimo
    monkeypatch.setenv("NSI_KVAR", "usporenje")
    client = TestClient(app)
    for i in range(10):
        client.post("/tasks", json={"title": f"Zadatak {i}"})
    client.get("/tasks")
    assert cekanja == [pytest.approx(0.2)]  # 0,002 * 10²


def test_scenario_pad():
    zapisi = procitaj(generisi_logove.scenario_pad())
    greske = [z for z in zapisi if z["status"] == 500]
    assert len(greske) == 5
    assert all(z["metod"] == "PATCH" and z["greska"].startswith("KeyError") for z in greske)
    # Pre 09:06 isti slučaj (PATCH obrisanog zadatka) uredno vraća 404.
    pre = [z for z in zapisi if z["status"] == 404]
    assert pre and all(z["vreme"] < "2026-12-16T09:06" for z in pre)
    assert all(z["vreme"] >= "2026-12-16T09:06" for z in greske)


def test_scenario_usporenje():
    zapisi = procitaj(generisi_logove.scenario_usporenje())
    liste = [z["trajanje_ms"] for z in zapisi if z["metod"] == "GET" and z["putanja"] == "/tasks"]
    assert liste[0] < 50 and liste[-1] > 5000
    ostali = [z["trajanje_ms"] for z in zapisi if not (z["metod"] == "GET" and z["putanja"] == "/tasks")]
    assert max(ostali) < 50


def test_scenario_los_klijent():
    zapisi = procitaj(generisi_logove.scenario_los_klijent())
    assert not [z for z in zapisi if z["status"] >= 500]
    los = {z["klijent"] for z in zapisi if z["status"] in (404, 422)}
    assert los == {"import-skripta/0.9"}


def test_generator_je_predvidljiv():
    prvi = generisi_logove.scenario_pad().read_text(encoding="utf-8")
    drugi = generisi_logove.scenario_pad().read_text(encoding="utf-8")
    assert prvi == drugi
