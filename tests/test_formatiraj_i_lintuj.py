"""Testovi za hook .claude/hooks/formatiraj_i_lintuj.py.

Svaki test pravi privremeni mini-projekat (tmp_path) sa kopijom ruff.toml i u njemu
fajl koji je agent „upravo izmenio“. Skripta dobija isti JSON koji šalje Claude Code.
Za ove testove nije potreban ni model ni pretplata, samo ruff iz requirements.txt.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

KOREN = Path(__file__).resolve().parent.parent
SKRIPTA = KOREN / ".claude" / "hooks" / "formatiraj_i_lintuj.py"
PODESAVANJA = KOREN / ".claude" / "settings.json"
# ruff je instaliran u isto okruženje u kom rade testovi
FOLDER_SA_RUFF = str(Path(sys.executable).parent)


@pytest.fixture
def projekat(tmp_path):
    """Privremeni projekat sa istim ruff.toml kao pravi."""
    shutil.copy(KOREN / "ruff.toml", tmp_path / "ruff.toml")
    return tmp_path


def pokreni_hook(ulaz, projekat, putanja_programa=FOLDER_SA_RUFF):
    """Pokreće skriptu kao da je sesija pokrenuta u folderu 'projekat'."""
    okruzenje = {
        **os.environ,
        "CLAUDE_PROJECT_DIR": str(projekat),
        "PATH": putanja_programa + os.pathsep + "/usr/bin:/bin",
    }
    return subprocess.run(
        [sys.executable, str(SKRIPTA)],
        check=False,  # izlazni kod proveravamo sami (0 ili 2)
        input=ulaz,
        capture_output=True,
        text=True,
        timeout=60,
        env=okruzenje,
    )


def posle_izmene(fajl, projekat, **kwargs):
    """Pravi JSON kakav šalje Claude Code posle izmene fajla i pokreće hook."""
    ulaz = {
        "hook_event_name": "PostToolUse",
        "tool_name": "Edit",
        "cwd": str(projekat),
        "tool_input": {"file_path": str(fajl)},
    }
    return pokreni_hook(json.dumps(ulaz), projekat, **kwargs)


def test_formatira_fajl(projekat):
    fajl = projekat / "a.py"
    fajl.write_text("x=1\ny =  'tekst'\n")
    rezultat = posle_izmene(fajl, projekat)
    assert rezultat.returncode == 0
    assert fajl.read_text() == 'x = 1\ny = "tekst"\n'


def test_sam_ispravlja_nekoriscen_import(projekat):
    fajl = projekat / "a.py"
    fajl.write_text("import os\nx=1\n")
    rezultat = posle_izmene(fajl, projekat)
    assert rezultat.returncode == 0
    assert fajl.read_text() == "x = 1\n"


def test_javlja_agentu_problem_koji_ruff_ne_ume_sam(projekat):
    fajl = projekat / "a.py"
    fajl.write_text("print(nepostojeca)\n")
    rezultat = posle_izmene(fajl, projekat)
    assert rezultat.returncode == 2
    assert "F821" in rezultat.stderr  # Undefined name
    assert "Ispravi ih" in rezultat.stderr


def test_javlja_agentu_gresku_u_sintaksi(projekat):
    fajl = projekat / "a.py"
    fajl.write_text("def f(:\n")
    rezultat = posle_izmene(fajl, projekat)
    assert rezultat.returncode == 2
    assert "invalid-syntax" in rezultat.stderr


def test_ne_dira_fajlove_koji_nisu_python(projekat):
    fajl = projekat / "README.md"
    fajl.write_text("x=1\n")
    rezultat = posle_izmene(fajl, projekat)
    assert rezultat.returncode == 0
    assert fajl.read_text() == "x=1\n"


def test_ne_dira_fajlove_van_projekta(projekat, tmp_path_factory):
    van = tmp_path_factory.mktemp("van_projekta") / "a.py"
    van.write_text("x=1\n")
    rezultat = posle_izmene(van, projekat)
    assert rezultat.returncode == 0
    assert van.read_text() == "x=1\n"


def test_javlja_agentu_kad_ruff_nije_instaliran(projekat):
    fajl = projekat / "a.py"
    fajl.write_text("x=1\n")
    rezultat = posle_izmene(fajl, projekat, putanja_programa="/nepostoji")
    assert rezultat.returncode == 2
    assert "ruff nije instaliran" in rezultat.stderr


def test_javlja_kad_json_nije_ispravan(projekat):
    rezultat = pokreni_hook("ovo nije JSON", projekat)
    assert rezultat.returncode == 2
    assert "nije uspeo" in rezultat.stderr


def test_hook_je_upisan_u_podesavanja():
    """Hook je prijavljen kao PostToolUse za alate Edit i Write."""
    podesavanja = json.loads(PODESAVANJA.read_text(encoding="utf-8"))
    grupe = podesavanja["hooks"]["PostToolUse"]
    grupa = next(g for g in grupe if g["matcher"] == "Edit|Write")
    hook = grupa["hooks"][0]
    assert "formatiraj_i_lintuj.py" in hook["command"]
    assert hook["onFailure"] == "block"
    assert hook["timeout"] == 30
