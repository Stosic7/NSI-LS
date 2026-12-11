# Proverene činjenice o Claude Code-u

**Datum provere: 28.11.2026.** Ponoviti proveru 20.12.2026. (alat se brzo menja).

Oznake pouzdanosti:
- **[A]** pročitao sam stranicu direktno i uporedio tekst (setup, permission-modes, pricing);
- **[B]** pročitao pomoćni agent i naveo izvor; proveriti rukom u probama pre nego što ode na slajd;
- **[?]** nije potvrđeno u dokumentaciji; ne tvrditi na odbrani dok se ne proveri.

Izvori (svi na `https://code.claude.com/docs/en/`): `quickstart`, `setup`, `interactive-mode`, `permission-modes`,
`permissions`, `commands`, `cli-reference`, `checkpointing`, `common-workflows`, `best-practices`, `vs-code`,
`overview`, `settings-reference`. Cene: `https://claude.com/pricing`. Ollama: `https://docs.ollama.com/integrations/claude-code`.

## 1. Instalacija (macOS)

| Činjenica | Izvor |
| --- | --- |
| Preporučeno: `curl -fsSL https://claude.ai/install.sh \| bash` („Native Install (Recommended)“) | setup [A] |
| Homebrew: `brew install --cask claude-code` (stabilni kanal, oko nedelju dana iza); ne ažurira se sam | setup [A] |
| npm: `npm install -g @anthropic-ai/claude-code@latest`; traži Node.js 22+; nikad sa `sudo` | setup [A] |
| Zahtevi: macOS 13.0+, 4 GB+ RAM, internet. Node.js **nije** potreban za nativnu instalaciju | setup [A] |
| Provera: `claude --version`, pa `claude doctor` (dijagnostika, samo čita) | setup [A] |
| Ažuriranje: nativna instalacija se ažurira sama u pozadini; ručno `claude update` | setup [A] |

## 2. Prijava i nalozi

| Činjenica | Izvor |
| --- | --- |
| Prva prijava: pokrene se `claude` i prati se tok u pregledaču. U sesiji: `/login`, `/logout` | setup [A], commands [B] |
| Rade nalozi: Pro, Max, Ultra, Team, Enterprise, Console (API). **Besplatan claude.ai plan ne uključuje Claude Code** | setup [A] |
| Može i preko Amazon Bedrock, Google Cloud, Microsoft Foundry | setup [A] |

## 3. Cene (claude.com/pricing)

| Plan | Cena | Claude Code |
| --- | --- | --- |
| Free | 0 USD | ne |
| Pro | 20 USD mesečno (17 USD mesečno uz godišnje plaćanje) | da |
| Max | 100 USD mesečno („5x Pro usage“) | da |
| Ultra | 200 USD mesečno („10x Pro usage“) | da |

[A] Naziv „Max 20x“ se više ne pojavljuje na stranici; plan od 200 USD se zove Ultra.

## 4. Pokretanje iz terminala

| Komanda | Šta radi | Izvor |
| --- | --- | --- |
| `claude` | interaktivna sesija u tekućem folderu | cli-reference [B] |
| `claude "pitanje"` | sesija sa početnim promptom | cli-reference [B] |
| `claude -p "pitanje"` | jedan odgovor, pa izlaz (za skripte) | cli-reference [B] |
| `claude -c` | nastavlja poslednji razgovor u ovom folderu | cli-reference [B] |
| `claude -r` | bira raniji razgovor za nastavak | cli-reference [B] |
| `claude --permission-mode plan` | sesija počinje u režimu planiranja | permission-modes [A] |

## 5. Komande u sesiji (slash komande) [B]

`/help` pomoć · `/clear` nov razgovor sa praznim kontekstom · `/compact` sažima razgovor · `/context` zauzeće konteksta ·
`/init` pravi CLAUDE.md · `/model` bira model · `/config` podešavanja · `/permissions` pravila dozvola ·
`/resume` nastavak ranije sesije · `/rewind` vraćanje koda i/ili razgovora (drugo ime: `/undo`) ·
`/diff` pregled izmena u radnom stablu · `/plan` ulazak u režim planiranja · `/usage` potrošnja i limiti (drugo ime: `/cost`) ·
`/memory` uređivanje CLAUDE.md · `/review` pregled koda · `/exit` izlaz.

## 6. Režimi dozvola [A]

| Režim | Šta radi bez pitanja | Statusna linija |
| --- | --- | --- |
| `default` (u interfejsu „Manual“) | samo čitanje fajlova | `⏸ manual mode on` |
| `acceptEdits` | čitanje, izmene fajlova, `mkdir`/`touch`/`mv`/`cp` | `⏵⏵ accept edits on` |
| `plan` | čitanje i istraživanje; **ne menja izvorni kod** | `⏸ plan mode on` |
| `auto` | sve, uz pozadinsku proveru bezbednosti | `⏵⏵ auto mode on` |
| `dontAsk` | samo unapred odobreno; ostalo odbija (za CI) | `⏵⏵ don't ask on` |
| `bypassPermissions` | sve; samo za izolovane kontejnere | `⏵⏵ bypass permissions on` |

- **Početni režim:** od verzije 2.1.283 interaktivna sesija u terminalu i VS Code-u počinje u `auto` režimu.
- **Shift+Tab** menja režim: iz `auto` prvi pritisak vodi u `default`, zatim `default` → `acceptEdits` → `plan`,
  pa opcioni režimi (`bypassPermissions`, na kraju `auto`). `dontAsk` nije u krugu.

**Posledica za demonstraciju:** da bi se svaka izmena odobravala kroz diff, sesija mora biti u `default` (Manual)
režimu ili se pri odobravanju plana bira „Yes, manually approve edits“.

## 7. Režim planiranja [A]

- Ulazak: Shift+Tab, `/plan` ispred prompta, ili `claude --permission-mode plan`.
- Claude čita fajlove, pokreće komande za istraživanje i piše plan; izvorni kod ne menja dok plan nije odobren.
- Opcije pri odobravanju plana:
  1. „Yes, and use auto mode“ (ako auto nije dostupan: „Yes, auto-accept edits“),
  2. „Yes, manually approve edits“,
  3. „No, keep planning“ (ostaje se u planiranju i kaže se šta da promeni).
- Ctrl+G otvara plan u editoru radi ručne izmene.
- Izlazak bez odobravanja: Esc na upitu, pa Shift+Tab (Shift+Tab na samom upitu **odobrava** plan).

## 8. Pregled izmena i vraćanje

| Činjenica | Izvor |
| --- | --- |
| VS Code: diff sa dugmadima „Accept this change“ / „Reject this change“ po izmeni (od v2.1.275) | vs-code [B] |
| Na upitu za dozvolu: Tab dodaje komentar uz odgovor, Esc odbija | permissions [B] |
| Tačan tekst opcija na upitu za izmenu fajla u terminalu | [?] snimiti ekran u probi |
| Kontrolne tačke: Esc Esc na praznom promptu ili `/rewind`; vraća izmene koje je Claude napravio alatima za fajlove | checkpointing [B] |
| **Ne** vraća: izmene napravljene Bash komandama, spoljne izmene, udaljene efekte. Nije zamena za git | checkpointing [B] |

## 9. Prečice [B]

Esc prekida Claude-a (urađeno ostaje) · Esc Esc briše nacrt, a na praznom promptu otvara vraćanje ·
Ctrl+C prekida operaciju (drugi pritisak izlazi) · Ctrl+O prikaz transkripta sa detaljima alata ·
`!` na početku: komanda ljuske, izlaz ide u kontekst · `@` pominjanje fajla · Ctrl+R pretraga istorije ·
novi red: `\` + Enter ili Ctrl+J svuda, Shift+Enter samo u nekim terminalima.

Prečica `#` za memoriju: [?] nije nađena u dokumentaciji; koristiti `/memory`.

## 10. Tok rada u četiri koraka

- Stranica `anthropic.com/engineering/claude-code-best-practices` preusmerava na `code.claude.com/docs/en/best-practices`. [B]
- Ta stranica **više ne sadrži** izraz „explore → plan → implement → commit“. Izraz „explore → plan → code → commit“
  je naziv lekcije u kursu Claude Code 101 (modul „Daily workflows“). Na odbrani citirati kurs, ne best-practices. [B]
- Iz best-practices: dati agentu proveru koju može sam da pokrene i koja vraća prolaz ili pad (testovi);
  pisati konkretne promptove (koji fajl, koje ponašanje, kako se proverava). [B]

## 11. Komit [B]

- Na zahtev Claude priprema izmene, piše poruku i komituje; podrazumevano dodaje red
  `Co-Authored-By: <model> <noreply@anthropic.com>`. Podešava se ključem `attribution` u podešavanjima.
- Tačan redosled koraka (`git status`, `git diff`, `git log`) nije opisan u dokumentaciji. [?] Zabeležiti u probi.

## 12. VS Code dodatak [B]

Instalacija: Extensions → „Claude Code“ (izdavač Anthropic). Dodaje grafički interfejs, pregled plana kao dokumenta
sa komentarima, diff u editoru, `@` pominjanja sa opsegom linija. Samo u terminalu: prečica `!` i dopunjavanje Tab-om.
Za komandu `claude` u terminalu i dalje treba zasebna instalacija.

## 13. Besplatna varijanta: `ollama launch claude` [B]

- Pokreće Claude Code preko Ollama API-ja kompatibilnog sa Anthropic-ovim, sa lokalnim ili cloud modelom. Traži Ollama 0.15+.
- Primer: `ollama launch claude --model <model>:cloud`. Model mora da podržava alate i kontekst od 64k+.
- Besplatan nivo Ollama Cloud-a postoji, ali tačni limiti nisu potvrđeni. [?]
- Ovo opisuje Ollama, ne Anthropic. Na ovom računaru nije isprobano (Ollama nije instaliran).

## 13a. Provereno na ovom računaru 11.12.2026. (Claude Code 2.1.197, model Fable 5)

Posmatrano u pravoj interaktivnoj sesiji; nijedan upit nije odobren (svaki je zatvoren tasterom Esc).

| Šta | Kako izgleda na verziji 2.1.197 |
| --- | --- |
| Pokretanje | okvir „Welcome back“, verzija, model; može da iskoči dijalog „Try the new fullscreen renderer?“ (Esc) |
| Početni režim | ručni; u statusnoj liniji piše samo `? for shortcuts`, bez naziva režima |
| Krug Shift+Tab | ručni → `accept edits on` → `plan mode on` → `auto mode on` → ručni |
| Nalepljen višeredni prompt | prikazuje se kao `[Pasted text #1 +5 lines]`, uz „paste again to expand“ |
| Meni posle plana | „1. Yes, and use auto mode“ (strelica je tu), „2. Yes, manually approve edits“, „3. Tell Claude what to change“; ispod: „shift+tab to approve with this feedback“, „ctrl+g to edit in VS Code“ |
| Ispravka plana | taster 3, tekst se upisuje u red opcije, Enter; dopunjen plan sadrži tražene testove |
| Upit za izmenu fajla | diff sa brojevima linija, pa „Do you want to make this edit to <fajl>?“: „1. Yes“, „2. Yes, allow all edits during this session (shift+tab)“, „3. No“; „Esc to cancel · Tab to amend“ |
| Upit za komandu | „Bash command … This command requires approval. Do you want to proceed?“: „1. Yes“, „2. Yes, and don't ask again for: pytest *“, „3. No“ |
| `!` | u statusnoj liniji „! for shell mode“; posle ispisa komande agent sam doda kratak komentar |
| `/diff` | „Uncommitted changes (git diff HEAD)“, spisak fajlova, „↑/↓ to select · Enter to view · Esc to close“ |
| Trajanje | plan za pravi prompt: 31 s; kratak plan: 44 s (sa pomoćnim agentom Explore) |

Nije provereno: ceo tok posle odobravanja plana (koliko upita stiže), jer upite sme da odobri samo korisnik.

## 14. Ovaj računar (stanje 28.11.2026.)

- `claude --version` → `2.1.197`, instaliran preko npm-a pod Node.js 20 (nvm).
- To je starije od 2.1.283, pa se početni režim i izgled upita mogu razlikovati od dokumentacije.
- Preporuka pre proba: preći na nativnu instalaciju (ili bar `npm install -g @anthropic-ai/claude-code@latest`),
  pa u README upisati tačnu verziju na kojoj je demonstracija snimljena.
