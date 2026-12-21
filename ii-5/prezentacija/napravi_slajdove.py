"""Pravi prezentaciju za temu II-5 (hooks) kao .pptx fajl.

Pokretanje (potrebna je biblioteka python-pptx, van projektovog .venv-a):
    python napravi_slajdove.py
Rezultat: hooks-prezentacija.pptx u istom folderu.
Beleške za govornika čitaju se iz govor-uz-slajdove.md, pa se tekst menja samo tamo.
"""

import re
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

FOLDER = Path(__file__).resolve().parent
IZLAZ = FOLDER / "hooks-prezentacija.pptx"
SLIKA_TOKA = FOLDER / "slike" / "hook-resolution.png"
GOVOR = FOLDER / "govor-uz-slajdove.md"  # izvor beleški za govornika
UKUPNO_SLAJDOVA = 13

# Tamni slajdovi (naslov, demonstracija, zaključak).
TAMNA = RGBColor(0x1B, 0x1F, 0x24)
TERMINAL = RGBColor(0x11, 0x14, 0x18)
OKVIR = RGBColor(0x3A, 0x43, 0x4D)
BELA = RGBColor(0xFF, 0xFF, 0xFF)
SIVA = RGBColor(0xB8, 0xC0, 0xC8)
CILIBAR = RGBColor(0xE8, 0xA3, 0x3D)
CRVENA = RGBColor(0xE5, 0x5B, 0x50)
ZELENA = RGBColor(0x4C, 0xB5, 0x8A)

# Svetli slajdovi (sadržaj).
TEKST = RGBColor(0x1B, 0x1F, 0x24)
TEKST_2 = RGBColor(0x55, 0x5F, 0x6B)
KARTICA = RGBColor(0xF1, 0xF3, 0xF5)
LINIJA = RGBColor(0xD5, 0xDA, 0xE0)
CILIBAR_T = RGBColor(0xA8, 0x65, 0x0E)
CRVENA_T = RGBColor(0xC0, 0x39, 0x2B)
ZELENA_T = RGBColor(0x1E, 0x7A, 0x52)
CILIBAR_SV = RGBColor(0xFC, 0xF1, 0xE0)
CRVENA_SV = RGBColor(0xFB, 0xE9, 0xE7)
ZELENA_SV = RGBColor(0xE6, 0xF4, 0xED)

NASLOVNI_FONT = "Cambria"
TEKST_FONT = "Calibri"
KOD_FONT = "Courier New"


# ---------------------------------------------------------------------------
# Pomoćne funkcije
# ---------------------------------------------------------------------------


def podloga(slajd, boja):
    pozadina = slajd.background.fill
    pozadina.solid()
    pozadina.fore_color.rgb = boja


def r(sadrzaj, velicina=16, boja=TEKST, font=TEKST_FONT, podebljano=False):
    """Jedan deo teksta (run) sa svojim izgledom."""
    return (sadrzaj, velicina, boja, font, podebljano)


def popuni(tf, redovi, *, poravnanje=PP_ALIGN.LEFT, prored=None, razmak=0.35):
    """Upisuje pasuse u okvir. Pasus je jedan run (tuple) ili lista run-ova."""
    for i, red in enumerate(redovi):
        delovi = red if isinstance(red, list) else [red]
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = poravnanje
        if prored is not None:
            p.line_spacing = Pt(prored)
            p.space_after = Pt(0)
        else:
            p.space_after = Pt(delovi[0][1] * razmak)
        for sadrzaj, velicina, boja, font, podebljano in delovi:
            run = p.add_run()
            run.text = sadrzaj
            run.font.size = Pt(velicina)
            run.font.color.rgb = boja
            run.font.name = font
            run.font.bold = podebljano


def tekst(slajd, x, y, w, h, redovi, *, anchor=MSO_ANCHOR.TOP, ime=None, **kw):
    okvir = slajd.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if ime:
        okvir.name = ime
    tf = okvir.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    popuni(tf, redovi, **kw)
    return okvir


def bez_stila(sh):
    """Uklanja podrazumevani stil oblika, koji u LibreOffice-u daje senku."""
    stil = sh._element.find(qn("p:style"))
    if stil is not None:
        sh._element.remove(stil)


def oblik(
    slajd, vrsta, x, y, w, h, *, ispuna=None, linija=None, debljina=1.25, ime=None
):
    sh = slajd.shapes.add_shape(vrsta, Inches(x), Inches(y), Inches(w), Inches(h))
    if ime:
        sh.name = ime
    if ispuna is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = ispuna
    if linija is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = linija
        sh.line.width = Pt(debljina)
    bez_stila(sh)
    return sh


def kartica(
    slajd, x, y, w, h, *, ispuna=KARTICA, linija=None, zaobljenje=0.08, ime=None
):
    sh = oblik(
        slajd,
        MSO_SHAPE.ROUNDED_RECTANGLE,
        x,
        y,
        w,
        h,
        ispuna=ispuna,
        linija=linija,
        ime=ime,
    )
    sh.adjustments[0] = zaobljenje
    return sh


def oznaka_dogadjaja(slajd, x, y, natpis, boja, w=None, *, ispuna=None, velicina=14):
    """Zaobljena oznaka događaja (npr. PreToolUse), ponavlja se kroz prezentaciju."""
    if w is None:
        w = 0.115 * len(natpis) * velicina / 14 + 0.5
    sh = oblik(
        slajd,
        MSO_SHAPE.ROUNDED_RECTANGLE,
        x,
        y,
        w,
        0.42,
        ispuna=ispuna,
        linija=boja,
        ime=natpis,
    )
    sh.adjustments[0] = 0.5
    tf = sh.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    popuni(
        tf,
        [r(natpis, velicina, boja, KOD_FONT, True)],
        poravnanje=PP_ALIGN.CENTER,
        razmak=0,
    )
    return w


def linija(slajd, x1, y1, x2, y2, boja=LINIJA, debljina=1.5):
    veza = slajd.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    veza.line.color.rgb = boja
    veza.line.width = Pt(debljina)
    bez_stila(veza)
    return veza


def strelica(slajd, x, y, w=0.35, h=0.3, boja=TEKST_2):
    return oblik(slajd, MSO_SHAPE.RIGHT_ARROW, x, y, w, h, ispuna=boja, ime="Strelica")


def svetli_slajd(prez, broj, naslov):
    s = prez.slides.add_slide(prez.slide_layouts[6])
    podloga(s, BELA)
    tekst(
        s,
        0.7,
        0.45,
        11.9,
        0.8,
        [r(naslov, 32, TEKST, NASLOVNI_FONT, True)],
        anchor=MSO_ANCHOR.MIDDLE,
        ime="Naslov",
    )
    tekst(
        s,
        11.6,
        7.0,
        1.0,
        0.3,
        [r(f"{broj} / {UKUPNO_SLAJDOVA}", 11, TEKST_2)],
        poravnanje=PP_ALIGN.RIGHT,
        ime="Broj slajda",
    )
    return s


def izvor(slajd, sadrzaj, y=6.95):
    tekst(slajd, 0.7, y, 10.5, 0.3, [r(sadrzaj, 11, TEKST_2)], ime="Izvor")


def _cist_tekst(linija):
    """Uklanja markdown oznake (`kod`, **podebljano**) iz teksta za beleške."""
    return linija.replace("`", "").replace("**", "")


def _pasusi(redovi):
    """Spaja prelomljene redove u pasuse; prazan red odvaja pasuse."""
    pasusi, tekuci = [], []
    for red in redovi:
        if red.strip():
            tekuci.append(_cist_tekst(red.strip()))
        elif tekuci:
            pasusi.append(" ".join(tekuci))
            tekuci = []
    if tekuci:
        pasusi.append(" ".join(tekuci))
    return pasusi


def ucitaj_beleske(putanja=None):
    """Čita govor-uz-slajdove.md i vraća {broj slajda: tekst beleški}.

    Odeljak „## N. Naslov (vreme)“ daje beleške za slajd N. Red „**Oslonac:** …“ ide na vrh,
    uz vreme, da se u prikazu za govornika vidi odmah. Odeljak „## Uz video“ dodaje se slajdu
    koji mu prethodi (slajd Demonstracija).
    """
    putanja = putanja or GOVOR
    odeljci, trenutni, poslednji, slajd_videa = {}, None, None, None
    for red in putanja.read_text(encoding="utf-8").splitlines():
        naslov = re.match(r"## (\d+)\. .*\((\d+:\d+)\)\s*$", red)
        if naslov:
            trenutni = poslednji = int(naslov.group(1))
            odeljci[trenutni] = {"vreme": naslov.group(2), "redovi": []}
        elif red.startswith("## Uz video"):
            slajd_videa = poslednji
            trenutni = "video"
            odeljci[trenutni] = {"redovi": []}
        elif red.startswith("## ") or red.strip() == "---":
            trenutni = None
        elif trenutni is not None:
            odeljci[trenutni]["redovi"].append(red)

    beleske_po_slajdu = {}
    for broj, odeljak in odeljci.items():
        if broj == "video":
            continue
        oslonac, ostalo = "", []
        for red in odeljak["redovi"]:
            if red.startswith("**Oslonac:**"):
                oslonac = _cist_tekst(red.removeprefix("**Oslonac:**").strip())
            else:
                ostalo.append(red)
        zaglavlje = f"Vreme: {odeljak['vreme']}"
        if oslonac:
            zaglavlje += f" · Oslonac: {oslonac}"
        pasusi = [zaglavlje, *_pasusi(ostalo)]
        if broj == slajd_videa:
            redovi_videa = []
            for red in odeljci["video"]["redovi"]:
                if red.startswith("### "):
                    redovi_videa += ["", red.removeprefix("### ") + ":", ""]
                else:
                    redovi_videa.append(red)
            pasusi += ["UZ VIDEO (6:40)", *_pasusi(redovi_videa)]
        beleske_po_slajdu[broj] = "\n\n".join(pasusi)
    return beleske_po_slajdu


def upisi_beleske(prez):
    """Upisuje beleške za govornika iz govor-uz-slajdove.md u svaki slajd."""
    beleske_po_slajdu = ucitaj_beleske()
    for broj, slajd in enumerate(prez.slides, start=1):
        if broj in beleske_po_slajdu:
            slajd.notes_slide.notes_text_frame.text = beleske_po_slajdu[broj]


# ---------------------------------------------------------------------------
# Slajdovi
# ---------------------------------------------------------------------------


def slajd_1_naslov(prez):
    s = prez.slides.add_slide(prez.slide_layouts[6])
    podloga(s, TAMNA)

    tekst(
        s,
        0.8,
        1.2,
        6.9,
        0.4,
        [
            r(
                "Napredno softversko inženjerstvo · Grupa II: Claude Code · Tema II-5",
                13,
                CILIBAR,
                podebljano=True,
            )
        ],
        ime="Predmet",
    )
    tekst(
        s,
        0.8,
        1.75,
        6.9,
        2.0,
        [r("Hooks: automatizacija i zaštitne ograde", 40, BELA, NASLOVNI_FONT, True)],
        ime="Naslov",
    )
    tekst(
        s,
        0.8,
        3.6,
        6.6,
        0.9,
        [r("Determinističke akcije na događaje u radu agenta", 20, SIVA)],
        ime="Podnaslov",
    )
    tekst(
        s,
        0.8,
        5.6,
        6.0,
        0.9,
        [
            r("Sanja Simić, 2373", 18, BELA, podebljano=True),
            r("Odbrana: 23.12.2026.", 14, SIVA),
        ],
        ime="Autorka",
    )

    # Desno: terminal koji pokazuje šta hook radi.
    x, y, w, h = 8.0, 1.75, 4.55, 3.0
    kartica(
        s, x, y, w, h, ispuna=TERMINAL, linija=OKVIR, zaobljenje=0.06, ime="Terminal"
    )
    for i, boja in enumerate((CRVENA, CILIBAR, ZELENA)):
        oblik(
            s,
            MSO_SHAPE.OVAL,
            x + 0.25 + i * 0.25,
            y + 0.22,
            0.14,
            0.14,
            ispuna=boja,
            ime=f"Tacka {i + 1}",
        )
    tekst(
        s,
        x + 0.3,
        y + 0.65,
        w - 0.55,
        h - 0.85,
        [
            r("$ rm -rf demo_smece", 15, BELA, KOD_FONT, True),
            r("hook: blokiraj_opasne.py", 13, SIVA, KOD_FONT),
            r("izlazni kod: 2", 13, SIVA, KOD_FONT),
            r("Blokirano hook-om:", 14, CRVENA, KOD_FONT, True),
            r("rekurzivni rm trajno", 13, CRVENA, KOD_FONT),
            r("briše ceo folder.", 13, CRVENA, KOD_FONT),
        ],
        ime="Terminal tekst",
    )

    sirina = (w - 0.3) / 2
    oznaka_dogadjaja(s, x, y + h + 0.35, "PreToolUse", CILIBAR, sirina)
    oznaka_dogadjaja(s, x + sirina + 0.3, y + h + 0.35, "PostToolUse", CILIBAR, sirina)


def slajd_2_grupa(prez):
    s = svetli_slajd(prez, 2, "Mesto teme u grupi II")

    # Sredina: ova tema.
    cx, cy, cw, ch = 5.17, 3.1, 3.0, 1.7
    kartica(s, cx, cy, cw, ch, ispuna=TAMNA, zaobljenje=0.12, ime="II-5")
    tekst(
        s,
        cx,
        cy,
        cw,
        ch,
        [
            r("II-5", 28, CILIBAR, NASLOVNI_FONT, True),
            r("Hooks", 18, BELA, podebljano=True),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
        poravnanje=PP_ALIGN.CENTER,
        ime="II-5 tekst",
    )

    teme = [
        ("II-1", "Prvi koraci", "isti servis i repozitorijum", False),
        (
            "II-2",
            "Memorija i dozvole",
            "glavno poređenje: CLAUDE.md, dozvole, sandbox",
            True,
        ),
        ("II-3", "Veštine", "hook u zaglavlju veštine; razlika hook i veština", False),
        ("II-4", "Subagenti", "hook u zaglavlju subagenta", False),
        ("II-6", "Plugin-ovi", "pakuje ove hook-ove u hooks/hooks.json", True),
        ("II-7", "Agent SDK", "isti događaji kao funkcije u kodu", False),
    ]
    kw, kh = 4.1, 1.25
    redovi_y = [1.55, 3.33, 5.11]
    for i, (oznaka, naziv, veza, glavna) in enumerate(teme):
        levo = i < 3
        x = 0.7 if levo else 8.53
        y = redovi_y[i % 3]
        kartica(
            s,
            x,
            y,
            kw,
            kh,
            ispuna=CILIBAR_SV if glavna else KARTICA,
            linija=CILIBAR if glavna else None,
            ime=oznaka,
        )
        tekst(
            s,
            x + 0.25,
            y + 0.17,
            kw - 0.5,
            kh - 0.3,
            [
                [
                    r(f"{oznaka}  ", 18, CILIBAR_T, NASLOVNI_FONT, True),
                    r(naziv, 16, TEKST, podebljano=True),
                ],
                r(veza, 14, TEKST_2),
            ],
            razmak=0.2,
            ime=f"{oznaka} tekst",
        )
        # Linija od kartice do sredine.
        if levo:
            linija(s, x + kw, y + kh / 2, cx, cy + ch / 2)
        else:
            linija(s, x, y + kh / 2, cx + cw, cy + ch / 2)


def slajd_3_problem(prez):
    s = svetli_slajd(prez, 3, "Problem: uputstvo nije obaveza")

    # Levo: fajl CLAUDE.md.
    x, y, w, h = 0.7, 1.55, 5.9, 3.6
    kartica(
        s, x, y, w, h, ispuna=KARTICA, linija=LINIJA, zaobljenje=0.05, ime="CLAUDE.md"
    )
    tekst(
        s,
        x + 0.35,
        y + 0.25,
        w - 0.7,
        0.4,
        [r("CLAUDE.md", 16, TEKST_2, KOD_FONT, True)],
    )
    tekst(
        s,
        x + 0.35,
        y + 0.85,
        w - 0.7,
        1.5,
        [
            r("- Posle svake izmene pokreni formater.", 16, TEKST, KOD_FONT),
            r("- Nikada ne koristi git push --force.", 16, TEKST, KOD_FONT),
        ],
        razmak=0.6,
    )
    tekst(
        s,
        x + 0.35,
        y + 2.35,
        w - 0.7,
        1.1,
        [
            r(
                "Model ovo čita kao kontekst, a ne kao pravilo koje se sprovodi. "
                "Može da ga ispuni, preskoči ili zaboravi.",
                16,
                CRVENA_T,
                podebljano=True,
            )
        ],
    )

    # Desno: dve vrste radnji.
    x2, w2 = 7.1, 5.5
    kartica(s, x2, 1.55, w2, 1.65, ispuna=ZELENA_SV, ime="Mora uvek")
    tekst(
        s,
        x2 + 0.35,
        1.75,
        w2 - 0.7,
        1.3,
        [
            r("Mora da se desi uvek", 20, ZELENA_T, NASLOVNI_FONT, True),
            r("formatiranje i provera koda posle svake izmene", 16, TEKST),
        ],
        razmak=0.3,
    )
    kartica(s, x2, 3.5, w2, 1.65, ispuna=CRVENA_SV, ime="Ne sme nikad")
    tekst(
        s,
        x2 + 0.35,
        3.7,
        w2 - 0.7,
        1.3,
        [
            r("Ne sme da se desi nikad", 20, CRVENA_T, NASLOVNI_FONT, True),
            [
                r("rm -rf", 16, TEKST, KOD_FONT, True),
                r(", ", 16),
                r("git push --force", 16, TEKST, KOD_FONT, True),
                r(": posledice su nepovratne", 16),
            ],
        ],
        razmak=0.3,
    )

    kartica(s, 0.7, 5.55, 11.9, 1.0, ispuna=TAMNA, zaobljenje=0.15, ime="Zakljucak")
    tekst(
        s,
        1.05,
        5.55,
        11.2,
        1.0,
        [
            r(
                "Potreban je mehanizam čije dejstvo ne zavisi od odluke modela.",
                20,
                BELA,
                podebljano=True,
            )
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    izvor(
        s,
        "Izvor: code.claude.com/docs/en/memory (CLAUDE.md je kontekst, a ne podešavanje)",
    )


def slajd_4_resenje(prez):
    s = svetli_slajd(prez, 4, "Rešenje: hooks")

    tekst(
        s,
        0.7,
        1.4,
        11.9,
        0.9,
        [
            [
                r("Hook", 20, TEKST, podebljano=True),
                r(" je korisnički definisana shell komanda koju ", 20),
                r("Claude Code", 20, TEKST, podebljano=True),
                r(" pokreće kada nastane određeni događaj u radu agenta.", 20),
            ]
        ],
    )

    # Tok: zahtev -> PreToolUse -> alat -> PostToolUse -> kraj odgovora.
    y = 2.65
    koraci = [
        ("Zahtev", None, 1.45),
        ("PreToolUse", CILIBAR_T, 2.0),
        ("Alat: Bash, Edit, Write", None, 2.75),
        ("PostToolUse", CILIBAR_T, 2.0),
        ("Kraj odgovora", None, 1.86),
    ]
    x = 0.7
    pozicije = []
    for i, (natpis, boja, w) in enumerate(koraci):
        if boja:
            oznaka_dogadjaja(s, x, y, natpis, boja, w, ispuna=CILIBAR_SV, velicina=15)
        else:
            kartica(s, x, y, w, 0.42, ispuna=KARTICA, zaobljenje=0.5, ime=natpis)
            tekst(
                s,
                x,
                y,
                w,
                0.42,
                [r(natpis, 14, TEKST_2, podebljano=True)],
                anchor=MSO_ANCHOR.MIDDLE,
                poravnanje=PP_ALIGN.CENTER,
            )
        pozicije.append((x, w))
        x += w
        if i < len(koraci) - 1:
            strelica(s, x + 0.08, y + 0.08, 0.3, 0.26, LINIJA)
            x += 0.46
    for (px, pw), opis in (
        (pozicije[1], "može da spreči radnju"),
        (pozicije[3], "alat je već izvršen"),
    ):
        tekst(
            s,
            px - 0.3,
            y + 0.55,
            pw + 0.6,
            0.35,
            [r(opis, 13, TEKST_2)],
            poravnanje=PP_ALIGN.CENTER,
        )

    # Tri namene iz vodiča.
    namene = [
        ("Sprovođenje pravila", "blokiraj_opasne.py", "pitaj_za_claude_folder.py"),
        ("Automatizacija", "formatiraj_i_lintuj.py", "posle svake izmene"),
        ("Povezivanje sa alatima", "poziv alata ruff", "sopstvena logika u Python-u"),
    ]
    w, gap = 3.8, 0.25
    for i, (naziv, a, b) in enumerate(namene):
        x = 0.7 + i * (w + gap)
        kartica(s, x, 3.95, w, 1.45, ime=naziv)
        tekst(
            s,
            x + 0.3,
            4.15,
            w - 0.6,
            1.45,
            [
                r(naziv, 18, TEKST, NASLOVNI_FONT, True),
                r(
                    a,
                    14,
                    CILIBAR_T,
                    KOD_FONT if a.endswith(".py") else TEKST_FONT,
                    True,
                ),
                r(b, 14, TEKST_2, KOD_FONT if b.endswith(".py") else TEKST_FONT),
            ],
            razmak=0.3,
        )

    tekst(
        s,
        0.7,
        5.7,
        11.9,
        0.5,
        [
            r(
                "Hook pokreće program, a ne model: isti ulaz uvek daje isti ishod.",
                18,
                TEKST,
                podebljano=True,
            )
        ],
    )
    izvor(s, "Izvor: code.claude.com/docs/en/hooks-guide")


def slajd_5_kraj_rada(prez):
    s = svetli_slajd(prez, 5, "Kraj rada: Stop i SessionEnd")

    tekst(
        s,
        0.7,
        1.4,
        11.9,
        0.5,
        [
            r(
                "Dva događaja na kraju rada, sa bitnom razlikom: "
                "jedan može da zadrži agenta, drugi ne.",
                18,
                TEKST_2,
            )
        ],
    )

    dogadjaji = [
        (
            "Stop",
            "agent je završio odgovor",
            "Može da zadrži agenta",
            [
                [
                    r("decision: block", 14, TEKST, KOD_FONT, True),
                    r(
                        " sa razlogom, ili izlazni kod 2: agent dobija razlog "
                        "i nastavlja rad",
                        15,
                    ),
                ],
                [
                    r("služi za: ", 15, TEKST, podebljano=True),
                    r("proveru da je posao zaista gotov (testovi, linter)", 15),
                ],
                [
                    r("pažnja: ", 15, CRVENA_T, podebljano=True),
                    r("stop_hook_active", 14, TEKST, KOD_FONT, True),
                    r(" pokazuje da agent već nastavlja zbog hook-a", 15),
                ],
            ],
            CILIBAR_T,
            CILIBAR_SV,
        ),
        (
            "SessionEnd",
            "sesija je završena",
            "Ne može ništa da spreči",
            [
                [
                    r("nema odluke; razlog završetka je u polju ", 15),
                    r("reason", 14, TEKST, KOD_FONT, True),
                    r(" (npr. ", 15),
                    r("clear", 14, TEKST, KOD_FONT, True),
                    r(", ", 15),
                    r("logout", 14, TEKST, KOD_FONT, True),
                    r(")", 15),
                ],
                [
                    r("služi za: ", 15, TEKST, podebljano=True),
                    r("čišćenje, beleženje, čuvanje stanja", 15),
                ],
            ],
            TEKST_2,
            KARTICA,
        ),
    ]
    w, gap, y, h = 5.8, 0.3, 2.05, 3.35
    for i, (dog, kada, ishod, stavke, boja, ispuna) in enumerate(dogadjaji):
        x = 0.7 + i * (w + gap)
        kartica(s, x, y, w, h, ispuna=ispuna, ime=dog)
        sirina = oznaka_dogadjaja(
            s, x + 0.3, y + 0.3, dog, boja, ispuna=BELA, velicina=15
        )
        tekst(
            s,
            x + 0.3 + sirina + 0.2,
            y + 0.3,
            w - sirina - 0.8,
            0.42,
            [r(kada, 15, TEKST_2)],
            anchor=MSO_ANCHOR.MIDDLE,
        )
        tekst(
            s,
            x + 0.3,
            y + 0.95,
            w - 0.6,
            h - 1.1,
            [r(ishod, 24, boja, NASLOVNI_FONT, True), *stavke],
            razmak=0.45,
        )

    kartica(s, 0.7, 5.65, 11.9, 0.95, ispuna=TAMNA, zaobljenje=0.15, ime="Nadogradnja")
    tekst(
        s,
        1.05,
        5.65,
        11.2,
        0.95,
        [
            [
                r("Moguća nadogradnja: ", 17, CILIBAR, podebljano=True),
                r(
                    "Stop hook koji ne pušta agenta da završi dok ruff javlja greške "
                    "(nije realizovano).",
                    17,
                    BELA,
                ),
            ]
        ],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    izvor(s, "Izvor: code.claude.com/docs/en/hooks (odeljci „Stop“ i „SessionEnd“)")


def slajd_6_definicija(prez):
    s = svetli_slajd(prez, 6, "Definisanje hook-a u .claude/settings.json")

    kod = [
        ('"PreToolUse": [', "događaj: pre upotrebe alata"),
        ("  {", ""),
        ('    "matcher": "Bash",', "samo alat Bash"),
        ('    "hooks": [', ""),
        ("      {", ""),
        ('        "type": "command",', "vrsta: shell komanda"),
        (
            (
                '        "command": "python3 \\"$CLAUDE_PROJECT_DIR\\"'
                '/.claude/hooks/blokiraj_opasne.py",'
            ),
            "šta se pokreće",
        ),
        ('        "timeout": 10,', "najviše 10 sekundi"),
        ('        "onFailure": "block"', "ako hook padne: blokiraj"),
        ("      }", ""),
        ("    ]", ""),
        ("  }", ""),
        ("]", ""),
    ]
    x, y, w = 0.7, 1.45, 9.15
    prored = 17
    visina = len(kod) * prored / 72 + 0.5
    kartica(s, x, y, w, visina, ispuna=TERMINAL, zaobljenje=0.04, ime="Kod")
    tekst(
        s,
        x + 0.3,
        y + 0.25,
        w - 0.5,
        visina - 0.4,
        [r(linija_koda, 12, BELA, KOD_FONT) for linija_koda, _ in kod],
        prored=prored,
        ime="Kod tekst",
    )
    tekst(
        s,
        x + w + 0.25,
        y + 0.25,
        12.63 - (x + w + 0.25),
        visina - 0.4,
        [
            r(f"← {opis}" if opis else " ", 12, CILIBAR_T, TEKST_FONT, True)
            for _, opis in kod
        ],
        prored=prored,
        ime="Objasnjenja",
    )

    # Tipovi hook-ova.
    yt = y + visina + 0.35
    tekst(
        s, 0.7, yt + 0.06, 2.2, 0.4, [r("Tipovi hook-ova:", 16, TEKST, podebljano=True)]
    )
    xt = 2.65
    for tip in ("command", "http", "mcp_tool", "prompt", "agent"):
        glavni = tip == "command"
        xt += (
            oznaka_dogadjaja(
                s,
                xt,
                yt,
                tip,
                CILIBAR_T if glavni else TEKST_2,
                ispuna=CILIBAR_SV if glavni else None,
            )
            + 0.2
        )
    tekst(
        s,
        0.7,
        yt + 0.6,
        11.9,
        0.7,
        [
            [
                r("command", 14, CILIBAR_T, KOD_FONT, True),
                r(" je korišćen u ovom radu. Kod tipova ", 14, TEKST_2),
                r("prompt", 14, TEKST, KOD_FONT, True),
                r(" i ", 14, TEKST_2),
                r("agent", 14, TEKST, KOD_FONT, True),
                r(
                    " odluku donosi model, pa nisu deterministički; agent je još eksperimentalan.",
                    14,
                    TEKST_2,
                ),
            ]
        ],
    )
    izvor(s, "Izvor: code.claude.com/docs/en/hooks (odeljak „Hook handler fields“)")


def slajd_7_tok(prez):
    s = svetli_slajd(prez, 7, "Tok jednog hook-a")

    # Samo slika iz dokumentacije; tok sopstvenog hook-a prikazuje se u video demonstraciji.
    sirina = 11.9
    visina = sirina * 810 / 2790
    y = 2.2  # slika sa potpisom centrirana po visini prostora ispod naslova
    s.shapes.add_picture(
        str(SLIKA_TOKA), Inches(0.7), Inches(y), Inches(sirina), Inches(visina)
    ).name = "How a hook resolves"
    tekst(
        s,
        0.7,
        y + visina + 0.05,
        11.9,
        0.3,
        [
            r(
                "Slika: code.claude.com/docs/en/hooks, odeljak „How a hook resolves“",
                11,
                TEKST_2,
            )
        ],
        poravnanje=PP_ALIGN.RIGHT,
    )


def slajd_8_poredjenje(prez):
    s = svetli_slajd(prez, 8, "Poređenje: ko odlučuje?")

    zaglavlje = ["", "Uputstvo u CLAUDE.md", "Veština (II-3)", "Hook"]
    redovi = [
        [
            "Šta je",
            "uputstvo koje se stalno nalazi u kontekstu",
            "uputstvo sa skriptama, učitava se po potrebi",
            "shell komanda prijavljena za događaj",
        ],
        [
            "Kada deluje",
            "kada ga model primeni",
            "kada model proceni da je potrebna",
            "svaki put kada nastane događaj",
        ],
        ["Ko odlučuje", "model", "model", "Claude Code (program)"],
        [
            "Daje",
            "smernice za rad",
            "znanje kako se obavlja posao",
            "garanciju da se radnja uvek ili nikad ne izvrši",
        ],
    ]
    sirine = [2.0, 3.2, 3.2, 3.5]
    x, y = 0.7, 1.55
    visina_reda = [0.6, 0.95, 0.8, 0.65, 0.95]
    tabela = s.shapes.add_table(
        len(redovi) + 1,
        len(zaglavlje),
        Inches(x),
        Inches(y),
        Inches(sum(sirine)),
        Inches(sum(visina_reda)),
    )
    tabela.name = "Poredjenje"
    t = tabela.table
    t.first_row = True
    t.horz_banding = False
    for j, sir in enumerate(sirine):
        t.columns[j].width = Inches(sir)
    for i, vis in enumerate(visina_reda):
        t.rows[i].height = Inches(vis)

    sve = [zaglavlje, *redovi]
    for i, red in enumerate(sve):
        for j, sadrzaj in enumerate(red):
            c = t.cell(i, j)
            hook_kolona = j == 3
            if i == 0:
                ispuna = TAMNA if hook_kolona else KARTICA
            else:
                ispuna = CILIBAR_SV if hook_kolona else BELA
            c.fill.solid()
            c.fill.fore_color.rgb = ispuna
            c.margin_left = c.margin_right = Inches(0.15)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            if i == 0:
                boja = CILIBAR if hook_kolona else TEKST
                stil = r(sadrzaj, 16, boja, NASLOVNI_FONT, True)
            elif j == 0:
                stil = r(sadrzaj, 15, TEKST_2, podebljano=True)
            else:
                stil = r(sadrzaj, 15, TEKST, podebljano=hook_kolona)
            popuni(tf, [stil])

    tekst(
        s,
        0.7,
        y + sum(visina_reda) + 0.35,
        11.9,
        0.9,
        [
            r(
                "Veština uči agenta kako da obavi posao, a hook garantuje da se radnja desi "
                "ili ne desi. Mogu i zajedno: hook u zaglavlju veštine važi dok je veština aktivna.",
                16,
                TEKST,
            )
        ],
    )
    izvor(
        s,
        "Izvori: code.claude.com/docs/en/memory, code.claude.com/docs/en/hooks; "
        "opis teme II-3 (veštine)",
    )


def slajd_9_napravljeno(prez):
    s = svetli_slajd(prez, 9, "Šta sam napravila")

    hookovi = [
        (
            "PreToolUse · Bash",
            "blokiraj_opasne.py",
            "Blokira",
            "rekurzivni rm i git push --force; izlazni kod 2 i razlog za agenta",
            CRVENA_T,
            CRVENA_SV,
        ),
        (
            "PreToolUse · Edit|Write",
            "pitaj_za_claude_folder.py",
            "Pita",
            "pre izmene foldera .claude/ vraća JSON odluku ask, pa odlučuje korisnik",
            CILIBAR_T,
            CILIBAR_SV,
        ),
        (
            "PostToolUse · Edit|Write",
            "formatiraj_i_lintuj.py",
            "Sredi i javi",
            "ruff check --fix, pa ruff format; preostale greške agentu, izlazni kod 2",
            ZELENA_T,
            ZELENA_SV,
        ),
    ]
    w, gap = 3.8, 0.25
    y, h = 1.5, 3.0
    for i, (dog, fajl, ishod, opis, boja, ispuna) in enumerate(hookovi):
        x = 0.7 + i * (w + gap)
        kartica(s, x, y, w, h, ispuna=ispuna, ime=fajl)
        oznaka_dogadjaja(
            s, x + 0.3, y + 0.3, dog, boja, w - 0.6, ispuna=BELA, velicina=13
        )
        tekst(
            s,
            x + 0.3,
            y + 0.95,
            w - 0.6,
            h - 1.1,
            [
                r(ishod, 28, boja, NASLOVNI_FONT, True),
                r(fajl, 14, TEKST, KOD_FONT, True),
                r(opis, 15, TEKST),
            ],
            razmak=0.35,
        )

    # Testovi.
    y2 = 4.9
    kartica(s, 0.7, y2, 11.9, 1.35, ispuna=TAMNA, zaobljenje=0.12, ime="Testovi")
    tekst(
        s,
        1.05,
        y2,
        2.0,
        1.35,
        [r("66", 54, CILIBAR, NASLOVNI_FONT, True)],
        anchor=MSO_ANCHOR.MIDDLE,
    )
    tekst(
        s,
        2.75,
        y2,
        9.6,
        1.35,
        [
            r("automatskih testova, od toga 54 za hook-ove", 20, BELA, podebljano=True),
            r(
                "test šalje skripti isti JSON kao Claude Code: nisu potrebni ni model ni pretplata; "
                "sva tri hook-a imaju onFailure: block",
                14,
                SIVA,
            ),
        ],
        anchor=MSO_ANCHOR.MIDDLE,
        razmak=0.25,
    )


def slajd_10_demonstracija(prez):
    s = prez.slides.add_slide(prez.slide_layouts[6])
    podloga(s, TAMNA)
    tekst(
        s,
        0.8,
        2.6,
        11.7,
        1.3,
        [r("Demonstracija", 54, BELA, NASLOVNI_FONT, True)],
        anchor=MSO_ANCHOR.MIDDLE,
        ime="Naslov",
    )
    tekst(
        s,
        0.8,
        3.95,
        11.7,
        0.6,
        [r("$ claude", 22, CILIBAR, KOD_FONT, True)],
        ime="Prompt",
    )


def slajd_11_ogranicenja(prez):
    s = svetli_slajd(prez, 11, "Ograničenja hook-ova")

    tacke = [
        (
            "1",
            "Hook vidi samo svoj alat",
            (
                "Matcher Edit|Write se ne pokreće za Bash, pa se zaštićeni fajl može "
                "izmeniti shell komandom."
            ),
            "hooks-guide",
        ),
        (
            "2",
            "PostToolUse ne poništava",
            "Alat je već izvršen: hook može samo da sredi kod i javi grešku, ne i da spreči izmenu.",
            "hooks-guide",
        ),
        (
            "3",
            "Pokvaren hook propušta",
            (
                "Kod većine događaja radnja se izvršava i kada hook padne ili mu istekne "
                'vreme; zato onFailure: "block".'
            ),
            "hooks",
        ),
        (
            "4",
            "Za stroga pravila: dozvole i sandbox",
            (
                "Filter if radi samo približno; zabrane sprovodi sistem dozvola, a upis "
                "ograničava sandbox (tema II-2)."
            ),
            "hooks, hooks-guide",
        ),
    ]
    w, h = 5.8, 2.35
    for i, (broj, naslov, opis, izv) in enumerate(tacke):
        x = 0.7 + (i % 2) * (w + 0.3)
        y = 1.5 + (i // 2) * (h + 0.3)
        kartica(s, x, y, w, h, ime=naslov)
        krug = oblik(
            s,
            MSO_SHAPE.OVAL,
            x + 0.3,
            y + 0.3,
            0.6,
            0.6,
            ispuna=TAMNA,
            ime=f"Broj {broj}",
        )
        tf = krug.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        popuni(
            tf, [r(broj, 20, CILIBAR, NASLOVNI_FONT, True)], poravnanje=PP_ALIGN.CENTER
        )
        tekst(
            s,
            x + 1.15,
            y + 0.3,
            w - 1.45,
            0.6,
            [r(naslov, 19, TEKST, NASLOVNI_FONT, True)],
            anchor=MSO_ANCHOR.MIDDLE,
        )
        tekst(s, x + 0.3, y + 1.1, w - 0.6, 0.9, [r(opis, 15, TEKST)])
        tekst(
            s,
            x + 0.3,
            y + h - 0.4,
            w - 0.6,
            0.3,
            [r(f"Izvor: {izv}", 11, TEKST_2)],
        )


def slajd_12_troskovi(prez):
    s = svetli_slajd(prez, 12, "Preduslovi, troškovi i upotreba AI-ja")

    # Levo: preduslovi i troškovi.
    x, y, w, h = 0.7, 1.5, 5.8, 4.3
    kartica(s, x, y, w, h, ime="Preduslovi")
    tekst(
        s,
        x + 0.35,
        y + 0.3,
        w - 0.7,
        0.4,
        [
            r(
                "Preduslovi i troškovi (provereno 18.12.2026.)",
                16,
                TEKST_2,
                podebljano=True,
            )
        ],
    )
    tekst(
        s,
        x + 0.35,
        y + 0.8,
        w - 0.7,
        1.3,
        [
            [
                r("20 USD", 44, CILIBAR_T, NASLOVNI_FONT, True),
                r("  mesečno", 18, TEKST_2),
            ],
            r("plan Claude Pro, korišćen u ovom radu", 15, TEKST),
        ],
        razmak=0.1,
    )
    tekst(
        s,
        x + 0.35,
        y + 2.35,
        w - 0.7,
        2.6,
        [
            r("Claude Code 2.1.295 ili noviji (zbog onFailure)", 15, TEKST),
            r("Python 3.10+, git, ruff; probano na Linux-u", 15, TEKST),
            r("testovi hook-ova: 0 USD, bez naloga i modela", 15, TEKST),
            r("besplatna varijanta preko Ollama-e: nije isprobana", 15, TEKST),
        ],
        razmak=0.6,
    )

    # Desno: upotreba AI-ja.
    x2 = 6.8
    kartica(s, x2, y, w, h, ispuna=TAMNA, ime="Upotreba AI-ja")
    tekst(
        s,
        x2 + 0.35,
        y + 0.3,
        w - 0.7,
        0.4,
        [r("Upotreba AI-ja", 16, SIVA, podebljano=True)],
    )
    tekst(
        s,
        x2 + 0.35,
        y + 0.8,
        w - 0.7,
        4.1,
        [
            r(
                "Claude Code (VS Code, model Claude Opus 5.5)",
                16,
                CILIBAR,
                podebljano=True,
            ),
            r("literatura, skripte hook-ova, testovi, README, scenario", 15, BELA),
            r("Moj udeo", 16, CILIBAR, podebljano=True),
            r("zahtevi i pregled koda; proširenje hook-a na rm -r", 15, BELA),
            r("sve probe uživo i odluke o dizajnu", 15, BELA),
            r("Detalji su u README-u, odeljak „Upotreba AI-ja“.", 13, SIVA),
        ],
        razmak=0.45,
    )


def slajd_13_zakljucak(prez):
    s = prez.slides.add_slide(prez.slide_layouts[6])
    podloga(s, TAMNA)
    tekst(
        s,
        0.8,
        0.8,
        11.7,
        0.8,
        [r("Zaključak", 36, BELA, NASLOVNI_FONT, True)],
        ime="Naslov",
    )
    tvrdnje = [
        ("Hook pokreće program, a ne model:", "pravilo ne može da se zaboravi."),
        ("PreToolUse sprečava,", "PostToolUse sređuje i javlja."),
        ("Hook je jedan sloj zaštite:", "uz dozvole i sandbox, a ne umesto njih."),
    ]
    for i, (a, b) in enumerate(tvrdnje):
        y = 1.9 + i * 0.85
        oblik(
            s,
            MSO_SHAPE.OVAL,
            0.85,
            y + 0.17,
            0.22,
            0.22,
            ispuna=CILIBAR,
            ime=f"Tacka {i + 1}",
        )
        tekst(
            s,
            1.35,
            y,
            11.0,
            0.6,
            [[r(a + " ", 22, BELA, podebljano=True), r(b, 22, SIVA)]],
        )

    tekst(
        s,
        0.8,
        4.9,
        6.0,
        1.0,
        [r("Pitanja?", 44, CILIBAR, NASLOVNI_FONT, True)],
        ime="Pitanja",
    )
    tekst(
        s,
        0.8,
        5.95,
        11.7,
        0.5,
        [r("github.com/Stosic7/NSI-LS/tree/ii-5-hooks", 18, BELA, KOD_FONT, True)],
        ime="Repozitorijum",
    )


def main():
    prez = Presentation()
    prez.slide_width = Inches(13.333)
    prez.slide_height = Inches(7.5)
    prez.core_properties.title = "Hooks: automatizacija i zaštitne ograde"
    prez.core_properties.author = "Sanja Simić"

    slajd_1_naslov(prez)
    slajd_2_grupa(prez)
    slajd_3_problem(prez)
    slajd_4_resenje(prez)
    slajd_5_kraj_rada(prez)
    slajd_6_definicija(prez)
    slajd_7_tok(prez)
    slajd_8_poredjenje(prez)
    slajd_9_napravljeno(prez)
    slajd_10_demonstracija(prez)
    slajd_11_ogranicenja(prez)
    slajd_12_troskovi(prez)
    slajd_13_zakljucak(prez)
    upisi_beleske(prez)

    prez.save(IZLAZ)
    print(f"Sačuvano: {IZLAZ}")


if __name__ == "__main__":
    main()
