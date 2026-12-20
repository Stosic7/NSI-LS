#!/usr/bin/env bash
# Pravi Docker sliku za demonstraciju iz komitovanog stanja grane ii-5-hooks.
# Nekomitovane izmene ne ulaze u sliku.
set -euo pipefail

FOLDER="$(cd "$(dirname "$0")" && pwd)"
cd "$FOLDER"

git bundle create projekat.bundle ii-5-hooks
docker build --tag ii5-demo .
echo "Slika ii5-demo je napravljena. Pokretanje: $FOLDER/pokreni.sh"
