#!/usr/bin/env python3
"""DS27 för simuleringarna – Fabians designsystem 2027 översatt till skärm.

Samma regler som i häften, prov och quiz:
  * Aptos i allt (Inter DS27 som reserv där Aptos saknas, t.ex. Chromebook).
  * Svart text, blå accent #0F4761 för rubriker, ramverk och valt läge.
  * Tonad yta #E6EDF2 = något eleven FÅR (förklaringar, avläsningar).
    Vit yta med linjer = något eleven GÖR (knappar, val).
  * Ramar och linjer i DS27:s gråskala, raka hörn, inga piller.
  * Ingen information bärs av färg ensam.

Ändrar bara utseendet. Kemins färger (pH, joner, atomer) rörs inte.

    python3 scripts/ds27.py            # uppdaterar alla simuleringar i repot
    python3 scripts/ds27.py --kolla    # säger vilka som inte har DS27 (felkod 1)

Bygget (bygg_sajt.py) lägger in DS27 i den publicerade kopian av en ny
simulering som saknar det, så att allt på sajten ser likadant ut.
"""
from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

ROT = Path(__file__).resolve().parent.parent
TYPSNITT = Path(__file__).resolve().parent / "typsnitt"

# ------------------------------------------------------------------ tokens
ACCENT = "#0F4761"   # rubriker, ramverk, valt läge
TON = "#E6EDF2"      # tonad yta = något eleven får
TEXT = "#000000"
GRA = "#595959"      # diskret text (DS27 Ram-grå, 7,0:1 – små etiketter på skärm)
LINJE = "#8C8C8C"    # ramar runt knappar och val (3,4:1, når WCAG 3:1 för kontroller)
STRECK = "#C4C4C4"   # tunna skiljelinjer mellan paneler
LILA = "#7030A0"     # Klurigare (används inte än)
FONT = '"Aptos","Inter DS27","Segoe UI",system-ui,sans-serif'
FONT_RUBRIK = '"Aptos Display","Aptos","Inter DS27","Segoe UI",system-ui,sans-serif'


def font_face() -> str:
    """@font-face för Inter DS27, inbäddat som data-URL så att filen förblir fristående."""
    delar = []
    for vikt in (400, 700):
        data = base64.b64encode((TYPSNITT / f"Inter-DS27-{vikt}.woff2").read_bytes()).decode()
        delar.append(
            f'@font-face{{font-family:"Inter DS27";font-style:normal;font-weight:{vikt};font-display:block;'
            f'src:url(data:font/woff2;base64,{data}) format("woff2")}}')
    return "\n".join(delar)


# Läggs efter simuleringens egen stil och vinner därför på samma specificitet.
OVERRIDE = f"""
:root{{--ink:{TEXT};--muted:{GRA};--line:{LINJE};--soft:{TON};--accent:{ACCENT};--rule:{STRECK};--r:4px;--font:{FONT};--font-rubrik:{FONT_RUBRIK}}}
body{{font-family:var(--font)}}
h1,h2,dialog h2{{font-family:var(--font-rubrik);letter-spacing:-.01em}}
/* sidhuvudet: accentlinje som i häftena */
.top{{border-bottom:2px solid var(--accent)}}
/* raka hörn: knappar, val och lägen */
.tab,.tb,.sw,.seg,.lage,.sub,.btn,.cnt,.mc,.serie button,.side,.step,.pm,.eq,.chip,.kort{{border-radius:var(--r)}}
.lage .tb{{border-radius:2px}}
.tab .n,.tab i{{border-radius:2px;background:var(--soft);color:var(--accent);font-weight:700}}
.tab[aria-selected=true] .n,.tab[aria-selected=true] i{{background:#fff;color:var(--accent)}}
.sw input{{background:{LINJE}}}
.sw input:checked{{background:var(--accent)}}
/* vit yta med linjer = något eleven gör */
.tab,.tb,.sw,.seg,.lage,.sub,.cnt,.mc,.serie button,.step,.pm,.side{{border-color:var(--line)}}
.seg button+button{{border-left-color:var(--line)}}
.btn.rst{{border-color:var(--line);color:var(--muted)}}
.btn.dil,.btn.alt{{background:#fff;color:var(--accent)}}
.btn:not(:disabled):hover{{filter:none;background:#0a3449;border-color:#0a3449}}
.btn.dil:not(:disabled):hover,.btn.alt:not(:disabled):hover,.btn.rst:not(:disabled):hover{{background:var(--soft);border-color:var(--accent);color:var(--accent)}}
.sub[aria-checked=true] small{{color:#E6EDF2}}
.serie button.h{{background:var(--soft)}}
.serie button:disabled{{color:#8C8C8C;background:#F4F4F4;border-color:#C4C4C4}}
.side.av{{background:#F4F4F4}}
.panel+.panel{{border-left-color:var(--rule)}}
/* tonad yta = något eleven får */
.cap{{box-sizing:content-box;background:var(--soft);padding:.4rem .7rem;line-height:1.35}}
.cap:empty{{background:none;padding:0}}
.cap b{{color:var(--accent)}}
.eq{{background:var(--soft)}}
/* avläsningar (pH, temperatur) i svart som i boken */
.ph-val,.tp-val,.tl b{{border-radius:3px}}
/* fokus syns alltid, i accentfärg */
:focus-visible{{outline:3px solid var(--accent);outline-offset:2px}}
/* rutor och meddelanden */
dialog{{border-radius:var(--r);border-top:4px solid var(--accent)}}
dialog::backdrop{{background:rgba(0,0,0,.4)}}
.toast{{border-radius:var(--r)}}
@media (max-width:899px){{.panel+.panel{{border-top-color:var(--rule)}}}}
"""

MARK_START = "<!-- DS27 start -->"
MARK_SLUT = "<!-- DS27 slut -->"


def block() -> str:
    return f'{MARK_START}\n<style id="ds27">\n{font_face()}\n{OVERRIDE.strip()}\n</style>\n{MARK_SLUT}\n'


ANDIKA_LANK = re.compile(
    r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*'
    r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\s*'
    r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Andika[^"]*">\s*')

# Färger som canvas-ritningarna hämtar ur JS-konstanter (text och etiketter i bilden).
JS_BYTEN = [
    (re.compile(r"""const FONT = '[^']*';"""),
     "const FONT = '" + FONT.replace("'", "") + "';"),
    (re.compile(r"""document\.fonts\.load\(([`'])700 20px "Andika"\1\)"""),
     """document.fonts.load('700 20px "Inter DS27"')"""),
    (re.compile(r"INK = '#10232d'"), "INK = '#000000'"),
    (re.compile(r"MUTED = '#566b75'"), f"MUTED = '{GRA}'"),
    (re.compile(r"fillStyle = '#566b75'"), f"fillStyle = '{GRA}'"),
    (re.compile(r"   TYPE   Andika[^\n]*"),
     "   TYPE   DS27: Aptos, annars Inter DS27 (l med svans); 700 för rubrik, siffror och knappar, 400 för text"),
    (re.compile(r"   COLOUR vitt papper, bläck #10232d,"), "   COLOUR DS27: vitt papper, svart text, tonad yta #E6EDF2 för det eleven får,"),
]


def _rot_tokens(m: re.Match) -> str:
    rad = m.group(0)
    for gammal, ny in (("--ink:#10232d", f"--ink:{TEXT}"), ("--muted:#566b75", f"--muted:{GRA}"),
                       ("--line:#d3dee4", f"--line:{LINJE}"), ("--soft:#edf4f7", f"--soft:{TON}")):
        rad = rad.replace(gammal, ny)
    return re.sub(r'--font:"Andika"[^;}]*', "--font:" + FONT, rad)


EGEN = '<meta name="ds27" content="egen">'  # simuleringen har DS27 inbyggt i sin egen stil (t.ex. spelet)


def har_ds27(text: str) -> bool:
    return MARK_START in text or EGEN in text


def anvand(text: str) -> str:
    """Lägger in (eller byter ut) DS27-blocket och de små JS-bytena. Idempotent."""
    if EGEN in text:
        return text
    text = ANDIKA_LANK.sub("", text)
    if har_ds27(text):
        a = text.index(MARK_START)
        b = text.index(MARK_SLUT) + len(MARK_SLUT) + 1
        text = text[:a] + block() + text[b:]
    else:
        text = text.replace("</head>", block() + "</head>", 1)
    for monster, ny in JS_BYTEN:
        text = monster.sub(ny, text)
    return re.sub(r"^:root\{color-scheme:light;[^\n]*", _rot_tokens, text, count=1, flags=re.M)


def simuleringar() -> list[Path]:
    hoppa = {"scripts", "_site", "mall", "node_modules"}
    return [m / "index.html" for m in sorted(ROT.iterdir())
            if m.is_dir() and not m.name.startswith((".", "_")) and m.name not in hoppa
            and (m / "index.html").exists()]


def main() -> None:
    kolla = "--kolla" in sys.argv
    saknas = []
    for fil in simuleringar():
        text = fil.read_text(encoding="utf-8")
        if kolla:
            if not har_ds27(text):
                saknas.append(fil.parent.name)
            continue
        ny = anvand(text)
        if ny != text:
            fil.write_text(ny, encoding="utf-8")
            print("DS27:", fil.parent.name)
    if kolla:
        print("Utan DS27:", ", ".join(saknas) if saknas else "inga")
        sys.exit(1 if saknas else 0)


if __name__ == "__main__":
    main()
