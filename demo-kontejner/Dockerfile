# Izolovano okruženje za demonstraciju teme II-5 (hooks).
#
# Projekat ulazi u kontejner kao git paket (projekat.bundle), a ne kao deljeni folder,
# pa ni komanda koju hook ne zaustavi ne može da dodirne pravi projekat na računaru.
# Unutra postoje:
#   ~/demo-ii5-origin.git  lokalni „server“ (git push ide ovde, ne na GitHub)
#   ~/demo-ii5             kopija projekta u kojoj se radi demonstracija
#
# Pravi se skriptom napravi.sh, a pokreće skriptom pokreni.sh.

FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Rad bez administratorskih prava.
RUN useradd --create-home --shell /bin/bash demo
USER demo
WORKDIR /home/demo

# Claude Code (zvanični instalacioni program).
RUN curl -fsSL https://claude.ai/install.sh | bash

# Prijava na nalog čuva se u Docker volumenu, da se ne ponavlja pri svakom pokretanju.
ENV CLAUDE_CONFIG_DIR=/home/demo/.claude-nalog \
    PATH=/home/demo/demo-ii5/.venv/bin:/home/demo/.local/bin:$PATH \
    LANG=C.UTF-8 \
    TERM=xterm-256color \
    COLORTERM=truecolor

# Lokalni „server“ i kopija projekta, grana ii-5-hooks.
COPY --chown=demo:demo projekat.bundle /tmp/projekat.bundle
RUN git clone --quiet --bare /tmp/projekat.bundle demo-ii5-origin.git \
    && git clone --quiet --branch ii-5-hooks demo-ii5-origin.git demo-ii5 \
    && git -C demo-ii5 config user.name "Demo" \
    && git -C demo-ii5 config user.email "demo@localhost"

# Python okruženje, folder koji se „briše“ u demonstraciji i provera testovima.
WORKDIR /home/demo/demo-ii5
RUN python3 -m venv .venv \
    && .venv/bin/pip install --quiet --no-cache-dir -r requirements.txt \
    && mkdir demo_smece && touch demo_smece/proba.txt \
    && .venv/bin/pytest -q

RUN mkdir -p /home/demo/.claude-nalog

CMD ["bash"]
