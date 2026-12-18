"""Log detektiv: agent koji čita logove servisa, nalazi uzrok greške i piše izveštaj.

Napravljen je sa Claude Agent SDK-om: to je ista agentna petlja koju koristi
Claude Code (model razmišlja -> poziva alat -> čita rezultat -> ponavlja),
samo što je mi pokrećemo iz svog programa i sami biramo alate i pravila.

Pokretanje (iz korena repozitorijuma, sa API ključem u .env fajlu):

    python -m agent.log_detektiv agent/logovi/pad.log

Šta agent sme:
  - Read, Grep, Glob: da čita i pretražuje fajlove (ugrađeni alati Claude Code-a);
  - sazetak_loga, greske_iz_loga: naša dva alata iz alati_za_logove.py.
Šta ne sme: da menja fajlove ili pokreće komande. Ti alati mu uopšte nisu dati,
a hook (proveri_putanju) mu dodatno ne da da čita tajne, kao što je .env.

Izveštaj upisuje ovaj program, ne agent, u agent/izvestaji/.
"""

import argparse
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKError,
    HookMatcher,
    ResultMessage,
    TextBlock,
    ToolUseBlock,
    create_sdk_mcp_server,
    query,
    tool,
)

from agent import alati_za_logove as alati

KOREN = alati.KOREN
FOLDER_IZVESTAJA = KOREN / "agent" / "izvestaji"

SISTEMSKI_PROMPT = """Ti si inženjer za održavanje koji analizira logove REST servisa za zadatke
(FastAPI, kod je u folderu app/). Tvoj zadatak je da pronađeš uzrok problema i napišeš izveštaj.

Postupak:
1. Prvo pozovi alat sazetak_loga za dati log.
2. Zatim pozovi greske_iz_loga (prvo za status 500, pa po potrebi za 400).
3. Ako traceback pokazuje na fajl u app/, pročitaj taj fajl alatom Read i nađi tačnu liniju.
4. Razlikuj grešku u servisu od greške klijenta: talas 4xx odgovora jednom klijentu
   ne znači da je servis neispravan.
Ne izmišljaj: svaku tvrdnju potkrepi vremenom, endpoint-om ili ID-jem zahteva iz loga.
Ne menjaš kod; samo opisuješ šta bi trebalo popraviti.

Odgovori isključivo izveštajem na srpskom jeziku, latinicom, sa slovima č, ć, š, ž, đ, u ovom obliku:

## Sažetak
(dve-tri rečenice: šta se desilo, od kada, koliko zahteva je pogođeno)
## Dokazi iz loga
(spisak: vreme, zahtev, šta pokazuje)
## Uzrok
(gde je problem: u servisu ili kod klijenta; ako je u kodu, fajl i linija)
## Preporuka
(šta popraviti i kako proveriti da je popravljeno)
## Pouzdanost
(visoka, srednja ili niska, i zašto)
"""


# --- Sopstveni alati: omotači oko običnih funkcija iz alati_za_logove.py ---------

@tool("sazetak_loga", "Pregled log fajla: period, statusi, endpoint-i, klijenti, najsporiji zahtevi "
      "i trend trajanja sporih endpoint-a kroz vreme.",
      {"putanja": str})
async def sazetak_loga(args: dict) -> dict:
    try:
        tekst = alati.sazetak(args["putanja"])
    except ValueError as e:
        return {"content": [{"type": "text", "text": str(e)}], "is_error": True}
    return {"content": [{"type": "text", "text": tekst}]}


@tool("greske_iz_loga", "Zahtevi sa statusom >= od_statusa (npr. 500 ili 400), sa krajem traceback-a.",
      {"putanja": str, "od_statusa": int})
async def greske_iz_loga(args: dict) -> dict:
    try:
        tekst = alati.greske(args["putanja"], od_statusa=args.get("od_statusa", 500))
    except ValueError as e:
        return {"content": [{"type": "text", "text": str(e)}], "is_error": True}
    return {"content": [{"type": "text", "text": tekst}]}


# --- Hook: kontrola pre svakog čitanja ---------------------------------------

def putanja_je_dozvoljena(putanja: str | None) -> bool:
    """Agent sme da čita samo unutar repozitorijuma, i to ne .env (tajne), .git i .venv."""
    if not putanja:
        return True  # Grep/Glob bez putanje rade u korenu repozitorijuma
    p = Path(putanja)
    if not p.is_absolute():
        p = KOREN / p
    p = p.resolve()
    if not p.is_relative_to(KOREN):
        return False
    for deo in p.relative_to(KOREN).parts:
        if deo in (".git", ".venv") or deo.startswith(".env"):
            return False
    return True


async def proveri_putanju(input_data: dict, tool_use_id: str | None, context) -> dict:
    """PreToolUse hook: SDK ga poziva pre svakog Read/Grep/Glob poziva."""
    ulaz = input_data.get("tool_input", {})
    putanja = ulaz.get("file_path") or ulaz.get("path")
    if putanja_je_dozvoljena(putanja):
        return {}  # prazan odgovor znači: ne mešam se, neka ide dalje
    print(f"   [hook] blokirano: {input_data.get('tool_name')} {putanja}")
    return {
        "hookSpecificOutput": {
            "hookEventName": input_data["hook_event_name"],
            "permissionDecision": "deny",
            "permissionDecisionReason": "Agent sme da čita samo kod i logove ovog repozitorijuma, bez tajni.",
        }
    }


# --- Podešavanja agenta --------------------------------------------------------

def napravi_opcije(model: str, budzet_usd: float) -> ClaudeAgentOptions:
    server = create_sdk_mcp_server(name="logovi", tools=[sazetak_loga, greske_iz_loga])
    return ClaudeAgentOptions(
        system_prompt=SISTEMSKI_PROMPT,
        model=model,
        cwd=str(KOREN),
        # Jedini ugrađeni alati koje agent uopšte ima: samo čitanje.
        tools=["Read", "Grep", "Glob"],
        mcp_servers={"logovi": server},
        # Ovi pozivi prolaze bez pitanja ...
        allowed_tools=["Read", "Grep", "Glob", "mcp__logovi__sazetak_loga", "mcp__logovi__greske_iz_loga"],
        # ... a sve ostalo što bi tražilo dozvolu odbija se (niko ne sedi pored programa da odobrava).
        permission_mode="dontAsk",
        hooks={"PreToolUse": [HookMatcher(matcher="Read|Grep|Glob", hooks=[proveri_putanju])]},
        # Ne učitavaj lična i projektna podešavanja Claude Code-a: ponašanje zavisi samo od ovog fajla.
        setting_sources=[],
        max_turns=25,
        max_budget_usd=budzet_usd,  # zaštita od neočekivanog troška
    )


def kratko(ulaz: dict) -> str:
    """Kratak opis ulaza alata za ispis na ekranu."""
    vrednost = ulaz.get("file_path") or ulaz.get("putanja") or ulaz.get("pattern") or ulaz.get("path") or ""
    # Pune putanje skraćujemo na deo unutar repozitorijuma (lakše se čita na projektoru).
    if vrednost and Path(vrednost).is_absolute() and Path(vrednost).is_relative_to(KOREN):
        vrednost = Path(vrednost).relative_to(KOREN).as_posix()
    dodatak = f" (od {ulaz['od_statusa']})" if "od_statusa" in ulaz else ""
    return f"{vrednost}{dodatak}"


async def analiziraj(log: str, model: str, budzet_usd: float) -> Path:
    prompt = f"Analiziraj log fajl {log} i napiši izveštaj."
    izvestaj, rezultat = "", None

    # Agentna petlja: SDK vraća poruke kako agent radi, sve dok ne završi.
    async for poruka in query(prompt=prompt, options=napravi_opcije(model, budzet_usd)):
        if isinstance(poruka, AssistantMessage):
            for blok in poruka.content:
                if isinstance(blok, ToolUseBlock):
                    ime = blok.name.replace("mcp__logovi__", "")
                    print(f" → {ime} {kratko(blok.input)}")
                elif isinstance(blok, TextBlock):
                    izvestaj = blok.text  # poslednji tekst je izveštaj
        elif isinstance(poruka, ResultMessage):
            rezultat = poruka

    if rezultat is None:
        raise RuntimeError("Agent nije vratio rezultat.")
    if rezultat.result:
        izvestaj = rezultat.result

    upotreba = rezultat.usage or {}
    cena = rezultat.total_cost_usd or 0.0
    FOLDER_IZVESTAJA.mkdir(parents=True, exist_ok=True)
    fajl = FOLDER_IZVESTAJA / f"{Path(log).stem}-{datetime.now():%Y%m%d-%H%M%S}.md"
    fajl.write_text(
        f"# Izveštaj: {log}\n\n"
        f"Napravljeno: {datetime.now():%d.%m.%Y. %H:%M}, model {model}, ishod: {rezultat.subtype}\n\n"
        f"{izvestaj}\n\n---\n\n"
        f"Koraka (poziva modela): {rezultat.num_turns} · trajanje {rezultat.duration_ms / 1000:.0f} s · "
        f"ulaznih tokena {upotreba.get('input_tokens', 0)} "
        f"(+ upisano u keš {upotreba.get('cache_creation_input_tokens', 0)}, "
        f"+ pročitano iz keša {upotreba.get('cache_read_input_tokens', 0)}) · "
        f"izlaznih {upotreba.get('output_tokens', 0)} · cena {cena:.4f} USD\n",
        encoding="utf-8",
    )
    print(f"\nIshod: {rezultat.subtype} · koraka {rezultat.num_turns} · cena {cena:.4f} USD")
    print(f"Izveštaj: {fajl.relative_to(KOREN)}")
    return fajl


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent koji analizira log servisa i piše izveštaj.")
    parser.add_argument("log", help="putanja do log fajla, npr. agent/logovi/pad.log")
    parser.add_argument("--model", default="claude-sonnet-5-5", help="model (podrazumevano claude-sonnet-5-5)")
    parser.add_argument("--budzet", type=float, default=0.50, help="najveći dozvoljeni trošak u USD (podrazumevano 0.50)")
    args = parser.parse_args()

    try:
        alati.proveri_putanju_loga(args.log)
    except ValueError as e:
        sys.exit(str(e))
    load_dotenv(KOREN / ".env")  # API ključ se čuva u .env, koji git ne prati
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Nema ANTHROPIC_API_KEY. Napravite .env u korenu repozitorijuma (vidi agent/.env.example).")

    try:
        asyncio.run(analiziraj(args.log, args.model, args.budzet))
    except ClaudeSDKError as e:
        # Npr. pogrešan ključ, nema kredita, nema mreže: kratka poruka umesto dugog traceback-a.
        sys.exit(f"Agent nije uspeo: {e}")


if __name__ == "__main__":
    main()
