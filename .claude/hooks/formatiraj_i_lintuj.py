#!/usr/bin/env python3
"""PostToolUse hook: posle svake izmene .py fajla pokreće linter i formater (ruff).

Claude Code posle svake izmene fajla (alati Edit i Write) pošalje ovoj skripti JSON
na standardni ulaz. Putanja fajla je u polju tool_input.file_path.

Redosled:
1. ruff check --fix: ispravi probleme koje ume sam (npr. nekorišćen import);
2. ruff format: sredi izgled koda (razmaci, navodnici, dužina reda).

Izlazni kod 0: sve je u redu (ili fajl nije .py iz projekta); agent ne vidi ništa.
Izlazni kod 2: ostao je problem koji ruff ne ume sam da reši, ili ruff ne radi.
Izmena je već urađena (PostToolUse ne može da je spreči), ali agent dobija tekst
sa stderr i sam ispravlja kod.

Literatura: https://code.claude.com/docs/en/hooks (PostToolUse),
https://code.claude.com/docs/en/hooks-guide (primer sa formaterom posle Edit|Write)
"""

import json
import os
import shutil
import subprocess
import sys

U_REDU = 0
JAVI_AGENTU = 2


def u_projektu(putanja, projekat):
    """True ako je putanja unutar foldera projekta (fajlove van projekta ne diramo)."""
    projekat = os.path.realpath(projekat)
    puna_putanja = os.path.realpath(os.path.join(projekat, putanja))
    return puna_putanja.startswith(projekat + os.sep)


def nadji_ruff(projekat):
    """Ruff iz aktiviranog okruženja (PATH), inače iz .venv u projektu; None ako ga nema."""
    ruff = shutil.which("ruff")
    if ruff:
        return ruff
    iz_venv = os.path.join(projekat, ".venv", "bin", "ruff")
    if os.path.isfile(iz_venv):
        return iz_venv
    return None


def pokreni(komanda, projekat):
    """Pokreće ruff u folderu projekta (tamo je ruff.toml) i vraća rezultat."""
    return subprocess.run(
        komanda,
        cwd=projekat,
        capture_output=True,
        text=True,
        timeout=10,  # dva poziva po 10 s staju u timeout: 30 iz settings.json
        check=False,  # izlazni kod proveravamo sami
    )


def obradi_fajl(putanja, projekat):
    """Pokreće ruff nad fajlom; vraća poruku za agenta ili None ako je sve u redu."""
    ruff = nadji_ruff(projekat)
    if ruff is None:
        return (
            "Hook formatiraj_i_lintuj.py: ruff nije instaliran, pa izmena nije proverena ni "
            "formatirana. Korisnik treba da pokrene 'pip install -r requirements.txt' u "
            "aktiviranom .venv okruženju."
        )

    provera = pokreni(
        [ruff, "check", "--fix", "--output-format", "concise", putanja], projekat
    )
    format_ = pokreni([ruff, "format", putanja], projekat)

    poruke = []
    if provera.returncode != 0:
        poruke.append(provera.stdout.strip() or provera.stderr.strip())
    if format_.returncode != 0:
        poruke.append(format_.stderr.strip())
    if not poruke:
        return None
    return (
        f"Hook formatiraj_i_lintuj.py: ruff je u {putanja} našao probleme koje ne ume "
        "sam da ispravi. Ispravi ih:\n" + "\n".join(poruke)
    )


def main():
    try:
        podaci = json.load(sys.stdin)
        putanja = podaci["tool_input"]["file_path"]
        projekat = os.environ.get("CLAUDE_PROJECT_DIR") or podaci["cwd"]
        if not putanja.endswith(".py") or not u_projektu(putanja, projekat):
            return U_REDU  # ruff proverava samo Python fajlove iz projekta
        poruka = obradi_fajl(putanja, projekat)
    except Exception as greska:  # noqa: BLE001 (namerno: greška se ne sme prećutati)
        poruka = (
            f"Hook formatiraj_i_lintuj.py nije uspeo da proveri izmenu ({greska}). "
            "Fajl možda nije formatiran ni proveren."
        )

    if poruka:
        print(poruka, file=sys.stderr)
        return JAVI_AGENTU
    return U_REDU


if __name__ == "__main__":
    sys.exit(main())
