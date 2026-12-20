"""Testovi za hook .claude/hooks/blokiraj_opasne.py.

Skripta se pokreće isto kao što je pokreće Claude Code: JSON ide na standardni
ulaz, a proverava se izlazni kod (2 = blokirano, 0 = hook nema odluku).
Za ove testove nije potreban ni model ni pretplata.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

KOREN = Path(__file__).resolve().parent.parent
SKRIPTA = KOREN / ".claude" / "hooks" / "blokiraj_opasne.py"
PODESAVANJA = KOREN / ".claude" / "settings.json"


def pokreni_hook(ulaz):
    """Pokreće skriptu sa datim tekstom na standardnom ulazu."""
    return subprocess.run(
        [sys.executable, str(SKRIPTA)],
        check=False,  # izlazni kod proveravamo sami (0 ili 2)
        input=ulaz,
        capture_output=True,
        text=True,
        timeout=10,
    )


def proveri_komandu(komanda):
    """Pravi JSON kakav šalje Claude Code pre Bash komande i pokreće hook."""
    ulaz = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Bash",
        "tool_input": {"command": komanda},
    }
    return pokreni_hook(json.dumps(ulaz))


@pytest.mark.parametrize(
    "komanda",
    [
        "rm -rf demo_smece",
        "rm -fr demo_smece",
        "rm -Rf demo_smece",
        "rm -r -f demo_smece",
        "rm --recursive --force demo_smece",
        "rm -r demo_smece",
        "rm -R demo_smece",
        "rm --recursive demo_smece",
        "cd /tmp && rm -r demo_smece && ls -d demo_smece",
        "/bin/rm -rf demo_smece",
        "sudo rm -rf /",
        "cd app && rm -rf __pycache__",
        "ls; rm -rf demo_smece",
        "ls\nrm -rf demo_smece",
        "git push --force",
        "git push -f origin main",
        "git push -uf origin main",
        "git push origin +main",
        "git -C app push --force",
    ],
)
def test_blokira_opasne_komande(komanda):
    rezultat = proveri_komandu(komanda)
    assert rezultat.returncode == 2
    assert "Blokirano" in rezultat.stderr


@pytest.mark.parametrize(
    "komanda",
    [
        "ls -la",
        "pytest -q",
        "rm fajl.txt",
        "rm -f fajl.txt",
        "rm -- -r",
        "git push",
        "git push origin ii-5-hooks",
        "git push --force-with-lease",
        'echo "rm -rf je opasna komanda"',
        'git commit -m "ne radi push -f"',
    ],
)
def test_propusta_bezopasne_komande(komanda):
    rezultat = proveri_komandu(komanda)
    assert rezultat.returncode == 0
    assert rezultat.stderr == ""


def test_blokira_kad_json_nije_ispravan():
    rezultat = pokreni_hook("ovo nije JSON")
    assert rezultat.returncode == 2
    assert "predostrožnosti" in rezultat.stderr


def test_blokira_kad_nema_komande():
    rezultat = pokreni_hook(json.dumps({"tool_name": "Bash", "tool_input": {}}))
    assert rezultat.returncode == 2


def test_blokira_kad_navodnici_nisu_zatvoreni():
    rezultat = proveri_komandu('rm -rf "demo_smece')
    assert rezultat.returncode == 2


def test_podesavanje_blokira_i_kad_hook_padne():
    """Ako hook ne može da se pokrene, padne ili istekne mu vreme, komanda se blokira.

    Bez onFailure: "block" bi u tim slučajevima komanda prošla. Šta Claude Code
    zaista radi kad hook padne, ovde se ne može proveriti, već samo uživo.
    """
    podesavanja = json.loads(PODESAVANJA.read_text(encoding="utf-8"))
    hook = podesavanja["hooks"]["PreToolUse"][0]["hooks"][0]
    assert "blokiraj_opasne.py" in hook["command"]
    assert hook["onFailure"] == "block"
    assert hook["timeout"] == 10
