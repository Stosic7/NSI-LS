#!/usr/bin/env bash
# Pokreće novi kontejner za demonstraciju. Svako pokretanje počinje od čistog stanja
# (--rm briše kontejner na izlasku); ostaje samo prijava na nalog, u volumenu ii5-nalog.
set -euo pipefail

exec docker run --rm -it \
    --name ii5-demo \
    --hostname demo \
    --volume ii5-nalog:/home/demo/.claude-nalog \
    ii5-demo "$@"
