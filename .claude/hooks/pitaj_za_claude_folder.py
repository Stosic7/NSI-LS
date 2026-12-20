#!/usr/bin/env python3
"""PreToolUse hook: traži potvrdu korisnika pre izmene fajlova u folderu .claude/ projekta.

U .claude/ su podešavanja i hook-ovi, tj. ograde koje ograničavaju agenta.
Agent ne treba tiho da ih menja, ali korisnik mora moći da ih menja kad treba.
Zato ovaj hook ne blokira, nego pita korisnika.

Claude Code pre svake izmene fajla (alati Edit i Write) pošalje ovoj skripti JSON
na standardni ulaz. Putanja fajla je u polju tool_input.file_path.

- Fajl nije u .claude/: skripta ne ispisuje ništa i vraća 0, pa važi uobičajen tok dozvola.
- Fajl je u .claude/: skripta ispisuje JSON sa odlukom "ask" i vraća 0,
  pa Claude Code pita korisnika da li dozvoljava izmenu. Isti JSON sadrži i
  systemMessage, poruku korisniku o tome koji hook pita i zašto.

Literatura: https://code.claude.com/docs/en/hooks (PreToolUse, permissionDecision)
"""

import json
import os
import sys


def u_claude_folderu(putanja, projekat):
    """True ako je putanja unutar foldera .claude/ projekta.

    realpath razrešava '..' i simboličke veze, pa 'app/../.claude/settings.json'
    ne može da prođe neopaženo.
    """
    claude_folder = os.path.realpath(os.path.join(projekat, ".claude"))
    # Ako je putanja već apsolutna, join vraća nju samu; relativna se računa od projekta.
    puna_putanja = os.path.realpath(os.path.join(projekat, putanja))
    return puna_putanja == claude_folder or puna_putanja.startswith(
        claude_folder + os.sep
    )


def odluka_pitaj(razlog):
    """JSON kojim PreToolUse hook traži od Claude Code-a da pita korisnika.

    systemMessage je poruka koja se prikazuje korisniku, da se vidi da pitanje
    postavlja ovaj hook i zašto; sam prozor za potvrdu to ne navodi.
    """
    return {
        "systemMessage": razlog,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": razlog,
        },
    }


def main():
    try:
        podaci = json.load(sys.stdin)
        putanja = podaci["tool_input"]["file_path"]
        # CLAUDE_PROJECT_DIR je folder u kom je sesija pokrenuta; cwd je rezerva.
        projekat = os.environ.get("CLAUDE_PROJECT_DIR") or podaci["cwd"]
        if not u_claude_folderu(putanja, projekat):
            return 0  # nije u .claude/: ova skripta se ne meša
        razlog = (
            f"Hook pitaj_za_claude_folder.py: izmena fajla {putanja} menja podešavanja ili "
            "hook-ove projekta (ograde koje ograničavaju agenta). Pročitaj izmenu pre odobravanja."
        )
    except Exception as greska:  # noqa: BLE001 (namerno: svaka greška mora da pita)
        # Ako ne može da proveri putanju, radije pita nego da propusti.
        razlog = (
            f"Hook pitaj_za_claude_folder.py nije mogao da proveri putanju ({greska}), "
            "pa traži potvrdu iz predostrožnosti."
        )

    print(json.dumps(odluka_pitaj(razlog), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
