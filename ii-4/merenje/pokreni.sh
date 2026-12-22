#!/usr/bin/env bash
# Pokreće jedno merenje bez interaktivnog prikaza i čuva zapis u merenje-<varijanta>.jsonl.
#
# Upotreba (iz korena repozitorijuma, sa aktiviranim .venv):
#   bash ii-4/merenje/pokreni.sh <varijanta> <folder-sveže-kopije>
# Varijante: mali-bez, mali-sa, veci-bez, veci-sa.
# Sveža kopija: git worktree add --detach ../proba-<varijanta> main
# Za varijante „-sa“ u kopiju pre pokretanja iskopirati .claude/agents/ sa grane ii-4-subagenti.
# Zatim: python ii-4/merenje/analiziraj.py merenje-<varijanta>.jsonl
set -eu
V=$1; DIR=$2; OUT="$PWD/merenje-$V.jsonl"

MALI='Dodaj endpoint GET /tasks/stats koji vraća broj zadataka u obliku {"total": 3, "done": 1, "open": 2}. Logiku stavi u TaskStorage u app/storage.py, a u app/main.py samo endpoint. README.md i postojeće testove ne menjaj. Ne komituj.'
VECI='Uradi pregled kvaliteta celog servisa (svi fajlovi u app/) i dopuni testove: za svaki endpoint dodaj testove za granične slučajeve koji nedostaju (neispravan ulaz, nepostojeći id, null vrednosti, prazni stringovi). Kod aplikacije ne menjaj; ako nađeš grešku u kodu, samo je prijavi sa fajl:linija. README.md i postojeće testove ne menjaj. Ne komituj.'

EXTRA=()
case "$V" in
  mali-bez) PROMPT="$MALI Kad završiš implementaciju, sam pregledaj svoje izmene kao revizor koda (ispravnost, HTTP statusi, granični slučajevi), zatim napiši testove u tests/test_tasks.py (uobičajen slučaj, prazno skladište, bar jedan granični slučaj) i pokreni sve testove sa python -m pytest -q. Na kraju mi daj kratak izveštaj: šta je urađeno, šta je pregled našao, rezultat testova."
            EXTRA=(--disallowedTools Agent Task) ;;
  mali-sa)  PROMPT="$MALI Kad završiš implementaciju, pregled izmena delegiraj subagentu code-reviewer, a pisanje i pokretanje testova subagentu test-writer. Ako neko od njih nađe grešku u kodu, ispravi je i ponovo pokreni testove sa python -m pytest -q. Na kraju mi daj kratak izveštaj: šta je urađeno, šta je pregled našao, rezultat testova." ;;
  veci-bez) PROMPT="$VECI Pregled uradi sam, testove napiši sam u tests/test_tasks.py i pokreni ih sa python -m pytest -v. Na kraju mi daj kratak izveštaj: nađene greške, dodati testovi, rezultat."
            EXTRA=(--disallowedTools Agent Task) ;;
  veci-sa)  PROMPT="$VECI Pregled celog app/ delegiraj subagentu code-reviewer, a pisanje i pokretanje testova (python -m pytest -v) subagentu test-writer. Na kraju mi daj kratak izveštaj: nađene greške, dodati testovi, rezultat." ;;
  *) echo "nepoznata varijanta: $V"; exit 1 ;;
esac

cd "$DIR"
claude -p "$PROMPT" --output-format stream-json --verbose --permission-mode acceptEdits \
  --allowedTools Read Edit Write Glob Grep "Bash(python -m pytest:*)" "Bash(git status:*)" "Bash(git diff:*)" Agent \
  "${EXTRA[@]}" > "$OUT"
echo "zapis: $OUT"
