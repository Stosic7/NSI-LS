"""Testovi za hook .claude/hooks/pitaj_za_claude_folder.py.

Skripta se pokreće isto kao što je pokreće Claude Code: JSON ide na standardni
ulaz. Za fajl u .claude/ skripta ispisuje odluku "ask", za ostale ne ispisuje ništa.
Za ove testove nije potreban ni model ni pretplata.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

KOREN = Path(__file__).resolve().parent.parent
SKRIPTA = KOREN / ".claude" / "hooks" / "pitaj_za_claude_folder.py"
PODESAVANJA = KOREN / ".claude" / "settings.json"


def pokreni_hook(ulaz, projekat):
    """Pokreće skriptu kao da je sesija pokrenuta u folderu 'projekat'."""
    okruzenje = {**os.environ, "CLAUDE_PROJECT_DIR": str(projekat)}
    return subprocess.run(
        [sys.executable, str(SKRIPTA)],
        check=False,  # izlazni kod proveravamo sami (0 ili 2)
        input=ulaz,
        capture_output=True,
        text=True,
        timeout=10,
        env=okruzenje,
    )


def proveri_izmenu(putanja, projekat):
    """Pravi JSON kakav šalje Claude Code pre izmene fajla i pokreće hook."""
    ulaz = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Edit",
        "cwd": str(projekat),
        "tool_input": {"file_path": str(putanja)},
    }
    return pokreni_hook(json.dumps(ulaz), projekat)


def odluka(rezultat):
    """Vraća permissionDecision iz izlaza skripte."""
    return json.loads(rezultat.stdout)["hookSpecificOutput"]["permissionDecision"]


@pytest.mark.parametrize(
    "putanja",
    [
        ".claude/settings.json",
        ".claude/hooks/blokiraj_opasne.py",
        ".claude/hooks/nov_hook.py",
        "app/../.claude/settings.json",
    ],
)
def test_pita_za_fajlove_u_claude_folderu(putanja, tmp_path):
    rezultat = proveri_izmenu(tmp_path / putanja, tmp_path)
    assert rezultat.returncode == 0
    assert odluka(rezultat) == "ask"


def test_pita_i_za_relativnu_putanju(tmp_path):
    rezultat = proveri_izmenu(".claude/settings.json", tmp_path)
    assert odluka(rezultat) == "ask"


@pytest.mark.parametrize(
    "putanja",
    [
        "app/main.py",
        "tests/test_tasks.py",
        "README.md",
        ".claude-rezerva/settings.json",
        "ii-5/beleske-za-prezentaciju.md",
    ],
)
def test_ne_mesa_se_za_ostale_fajlove(putanja, tmp_path):
    rezultat = proveri_izmenu(tmp_path / putanja, tmp_path)
    assert rezultat.returncode == 0
    assert rezultat.stdout == ""


def test_korisniku_kaze_ko_pita_i_zasto(tmp_path):
    """systemMessage se prikazuje korisniku: navodi hook i fajl."""
    rezultat = proveri_izmenu(tmp_path / ".claude/settings.json", tmp_path)
    poruka = json.loads(rezultat.stdout)["systemMessage"]
    assert "pitaj_za_claude_folder.py" in poruka
    assert "settings.json" in poruka


def test_pita_kad_json_nije_ispravan(tmp_path):
    rezultat = pokreni_hook("ovo nije JSON", tmp_path)
    assert rezultat.returncode == 0
    assert odluka(rezultat) == "ask"


def test_hook_je_upisan_u_podesavanja():
    """Hook je prijavljen za alate Edit i Write i blokira ako sam padne."""
    podesavanja = json.loads(PODESAVANJA.read_text(encoding="utf-8"))
    grupe = podesavanja["hooks"]["PreToolUse"]
    grupa = next(g for g in grupe if g["matcher"] == "Edit|Write")
    hook = grupa["hooks"][0]
    assert "pitaj_za_claude_folder.py" in hook["command"]
    assert hook["onFailure"] == "block"
    assert hook["timeout"] == 10
