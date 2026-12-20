#!/usr/bin/env python3
"""PreToolUse hook: blokira opasne komande pre nego što ih agent pokrene.

Claude Code pre svake Bash komande pošalje ovoj skripti JSON na standardni ulaz.
Komanda je u polju tool_input.command.

Izlazni kod 0 (bez ispisa): hook nema odluku, pa važi uobičajen tok dozvola.
To nije odobrenje: Claude Code i dalje može da pita korisnika.
Izlazni kod 2: komanda je blokirana; tekst ispisan na stderr agent dobija kao razlog.

Literatura: https://code.claude.com/docs/en/hooks
"""

import json
import os
import shlex
import sys

BEZ_ODLUKE = 0  # nije odobrenje, nego „ovaj hook se ne meša“
BLOKIRAJ = 2

# Znakovi koji razdvajaju komande: &&, ||, ;, |, &, zagrade, preusmeravanja.
RAZDVAJACI = set("();<>|&")


def podeli_na_komande(tekst):
    """Deli ceo tekst na pojedinačne komande, poštujući navodnike.

    'cd a && rm -rf b'  ->  [['cd', 'a'], ['rm', '-rf', 'b']]
    'echo "rm -rf"'     ->  [['echo', 'rm -rf']]
    """
    # Novi red razdvaja komande isto kao ';'.
    lekser = shlex.shlex(tekst.replace("\n", " ; "), posix=True, punctuation_chars=True)
    lekser.whitespace_split = True

    komande = []
    tekuca = []
    for deo in lekser:
        if set(deo) <= RAZDVAJACI:
            komande.append(tekuca)
            tekuca = []
        else:
            tekuca.append(deo)
    komande.append(tekuca)
    return [k for k in komande if k]


def bez_prefiksa(komanda):
    """Skida 'sudo', 'env' i dodele promenljivih (X=1) sa početka komande."""
    while komanda and (komanda[0] in ("sudo", "env") or "=" in komanda[0]):
        komanda = komanda[1:]
    return komanda


def opasan_rm(argumenti):
    """True ako rm briše rekurzivno (-r, -R, --recursive), sa -f ili bez njega.

    Opasnost pravi -r, ne -f: rekurzivno brisanje nepovratno uklanja ceo folder,
    a nad običnim fajlovima ni 'rm -r' ništa ne pita. Brisanje pojedinačnih
    fajlova ('rm fajl.txt', 'rm -f fajl.txt') se propušta jer je to normalan rad.
    """
    for arg in argumenti:
        if arg == "--":  # posle '--' dolaze samo imena fajlova
            break
        if arg == "--recursive":
            return True
        # kratke opcije mogu biti spojene: -rf, -fr, -Rf, -rv
        if (
            arg.startswith("-")
            and not arg.startswith("--")
            and ("r" in arg or "R" in arg)
        ):
            return True
    return False


def opasan_git_push(argumenti):
    """True za git push sa --force, -f ili refspec-om koji počinje sa '+'.

    --force-with-lease se propušta: odbija push ako je neko u međuvremenu
    poslao nove komitove, pa ne može da obriše tuđi rad.
    """
    if "push" not in argumenti:
        return False
    posle_push = argumenti[argumenti.index("push") + 1 :]
    for arg in posle_push:
        if arg == "--force":
            return True
        if arg.startswith("-") and not arg.startswith("--") and "f" in arg:
            return True  # -f, ili spojeno: -uf
        if arg.startswith("+"):
            return True  # git push origin +main je isto što i --force
    return False


def razlog_blokade(tekst):
    """Vraća poruku za agenta ako komanda treba da se blokira, inače None."""
    for komanda in podeli_na_komande(tekst):
        komanda = bez_prefiksa(komanda)
        if not komanda:
            continue
        program = os.path.basename(komanda[0])  # /bin/rm -> rm
        if program == "rm" and opasan_rm(komanda[1:]):
            return (
                "Blokirano hook-om blokiraj_opasne.py: rekurzivni rm (-r, sa -f ili bez) "
                "trajno briše ceo folder bez pitanja. Ne pokušavaj drugim putem; ako brisanje zaista "
                "treba, reci korisniku koju komandu da pokrene sam."
            )
        if program == "git" and opasan_git_push(komanda[1:]):
            return (
                "Blokirano hook-om blokiraj_opasne.py: git push --force prepisuje istoriju "
                "na serveru i može da obriše tuđe komitove. Koristi običan git push, a ako "
                "prepisivanje zaista treba, prepusti to korisniku."
            )
    return None


def main():
    try:
        podaci = json.load(sys.stdin)
        komanda = podaci["tool_input"]["command"]
        razlog = razlog_blokade(komanda)
    except Exception as greska:  # noqa: BLE001 (namerno: svaka greška mora da blokira)
        # Izlazni kod 1 bi propustio komandu, zato greška u proveri znači blokadu.
        print(
            f"Blokirano hook-om blokiraj_opasne.py: komanda nije mogla da se proveri "
            f"({greska}), pa je blokirana iz predostrožnosti.",
            file=sys.stderr,
        )
        return BLOKIRAJ

    if razlog:
        print(razlog, file=sys.stderr)
        return BLOKIRAJ
    return BEZ_ODLUKE


if __name__ == "__main__":
    sys.exit(main())
