#!/usr/bin/env python3
"""Bygger sajten Fabians simuleringar till mappen _site.

Varje mapp i repots rot som har en index.html blir en simulering.
Startsidan skapas från varje simulerings <title>, <meta name="description">,
<meta name="arskurs"> och <meta name="amne">. En valfri bild.png (eller
bild.jpg/bild.webp) i mappen visas på kortet.

Körs av GitHub Actions vid varje push till main. Lokalt:
    python3 scripts/bygg_sajt.py && python3 -m http.server -d _site
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ds27  # noqa: E402  DS27-stilen (typsnitt, färger) som alla sidor delar

ROT = Path(__file__).resolve().parent.parent
UT = ROT / "_site"
HOPPA_OVER = {"scripts", "_site", "mall", "node_modules"}
BILDER = ("bild.png", "bild.jpg", "bild.webp")

# Ord som aldrig får finnas i en publicerad fil (repot är publikt).
# Klasskoder som Sh7e/Sh9c och "elev:"-listor stoppar bygget.
FORBJUDET = [
    (re.compile(r"\bSh[789][a-z]\b"), "klasskod (t.ex. Sh7e)"),
    (re.compile(r"\b1[123][A-E]\b"), "klasskod (t.ex. 12E)"),
]


class Meta(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.meta: dict[str, str] = {}
        self._i_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._i_title = True
        elif tag == "meta" and a.get("name") and a.get("content") is not None:
            self.meta[a["name"].lower()] = a["content"].strip()

    def handle_endtag(self, tag):
        if tag == "title":
            self._i_title = False

    def handle_data(self, data):
        if self._i_title:
            self.title += data


def las_simulering(mapp: Path) -> dict:
    text = (mapp / "index.html").read_text(encoding="utf-8")
    for monster, vad in FORBJUDET:
        traff = monster.search(text)
        if traff:
            sys.exit(f"STOPP: {mapp.name}/index.html innehåller {vad}: '{traff.group(0)}'. "
                     "Repot är publikt och får inte innehålla något om elever.")
    p = Meta()
    p.feed(text)
    bild = next((b for b in BILDER if (mapp / b).exists()), None)
    return {
        "slug": mapp.name,
        "titel": p.title.strip() or mapp.name.replace("-", " ").capitalize(),
        "beskrivning": p.meta.get("description", ""),
        "arskurs": p.meta.get("arskurs", ""),
        "amne": p.meta.get("amne", "Kemi"),
        "bild": bild,
    }


def hitta_simuleringar() -> list[dict]:
    sims = []
    for mapp in sorted(ROT.iterdir()):
        if (not mapp.is_dir() or mapp.name.startswith((".", "_"))
                or mapp.name in HOPPA_OVER or not (mapp / "index.html").exists()):
            continue
        sims.append(las_simulering(mapp))

    def nyckel(s):
        ak = re.findall(r"\d", s["arskurs"])
        return (int(ak[0]) if ak else 99, s["titel"].lower())

    return sorted(sims, key=nyckel)


def kort(s: dict) -> str:
    e = html.escape
    delar = [d for d in (s["amne"], f'Åk {s["arskurs"]}' if s["arskurs"] else "") if d]
    over = " · ".join(e(d) for d in delar)
    bild = (f'<img src="{e(s["slug"])}/{e(s["bild"])}" alt="" loading="lazy">'
            if s["bild"] else f'<div class="ph" aria-hidden="true">{e(s["titel"][:1])}</div>')
    return f"""
    <a class="kort" href="{e(s["slug"])}/" data-sim>
      {bild}
      <div class="txt">
        <div class="over">{over}</div>
        <h2>{e(s["titel"])}</h2>
        <p>{e(s["beskrivning"])}</p>
      </div>
    </a>"""


# Knappen "Meny" som byggs in i varje simulering (bara i den publicerade kopian).
MENY_CSS = """<style id="simhem-stil">
.simhem{display:inline-grid;place-items:center;flex:none;width:44px;height:44px;border:1.5px solid #8C8C8C;border-radius:4px;background:#fff;color:#0F4761;text-decoration:none}
.simhem:hover{border-color:#0F4761;background:#E6EDF2}
.simhem:focus-visible{outline:3px solid #0F4761;outline-offset:2px}
.simhem svg{width:22px;height:22px}
@media print{.simhem{display:none}}
</style>
"""
MENY_KNAPP = (
    '<a class="simhem" href="../" title="Alla simuleringar" aria-label="Alla simuleringar">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5"/><path d="M5.5 9v11h13V9"/>'
    '<path d="M10 20v-6h4v6"/></svg></a>\n  ')
MENY_JS = """<script id="simhem-js">
// Öppnad i ny flik från startsidan (t.ex. i Google Sites): stäng fliken så att man
// kommer tillbaka till menyn. Annars: gå till startsidan.
document.addEventListener("click", function (e) {
  var a = e.target.closest && e.target.closest("a.simhem");
  if (!a) return;
  var fran = document.referrer, start = new URL(a.href, location.href).href;
  if (history.length <= 1 && fran && fran.indexOf(start) === 0) {
    e.preventDefault();
    window.close();
    setTimeout(function () { location.href = a.href; }, 300);
  }
});
</script>
"""


def lagg_in_meny(html_text: str) -> str:
    if "simhem-stil" in html_text or "simhem-js" in html_text:
        return html_text
    if '<meta name="simhem" content="egen">' in html_text:
        # Simuleringen ritar husknappen själv (t.ex. spelet): bara skriptet som stänger fliken.
        k = html_text.rfind("</body>")
        return html_text[:k] + MENY_JS + html_text[k:]
    text = html_text.replace("</head>", MENY_CSS + "</head>", 1)
    i = text.find("<h1")
    if i == -1:  # ingen rubrik: lägg knappen först i body
        j = text.find(">", text.find("<body")) + 1
        text = text[:j] + '\n<div style="padding:.5rem 1rem">' + MENY_KNAPP + "</div>" + text[j:]
    else:
        text = text[:i] + MENY_KNAPP + text[i:]
    k = text.rfind("</body>")
    return text[:k] + MENY_JS + text[k:] if k != -1 else text + MENY_JS


def startsida(sims: list[dict]) -> str:
    korten = "".join(kort(s) for s in sims) or '<p class="tom">Inga simuleringar ännu.</p>'
    uppdaterad = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    return f"""<!DOCTYPE html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fabians simuleringar</title>
<meta name="description" content="Interaktiva simuleringar i kemi och biologi för högstadiet.">
<style>
{ds27.font_face()}
:root{{color-scheme:light;--ink:{ds27.TEXT};--muted:{ds27.GRA};--line:{ds27.LINJE};--rule:{ds27.STRECK};--soft:{ds27.TON};--accent:{ds27.ACCENT};--font:{ds27.FONT};--font-rubrik:{ds27.FONT_RUBRIK}}}
*{{box-sizing:border-box}}
html{{font-size:clamp(15px,.45vw + 10px,20px)}}
body{{margin:0;background:#fff;color:var(--ink);font:1rem/1.4 var(--font)}}
.over,.hv,footer{{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase}}
header{{padding:.8rem max(18px,4vw) .75rem}}
.hv{{display:flex;justify-content:space-between;gap:1rem;padding-bottom:.35rem;margin-bottom:.6rem;border-bottom:2px solid var(--accent);color:var(--accent)}}
.hv b{{font-weight:700}}
h1{{margin:0;font-family:var(--font-rubrik);font-size:clamp(1.6rem,1.6vw + 1rem,2.5rem);line-height:1.05;color:var(--accent);letter-spacing:-.01em}}
header p{{margin:.3rem 0 0;color:var(--ink)}}
main{{padding:.4rem max(18px,4vw) 1.6rem}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,17rem),1fr));gap:1rem}}
.kort{{display:flex;flex-direction:column;border:1.5px solid var(--line);border-radius:4px;overflow:hidden;color:inherit;text-decoration:none;background:#fff;transition:border-color .15s}}
.kort:hover{{border-color:var(--accent)}}
.kort:hover h2{{text-decoration:underline;text-underline-offset:3px}}
.kort:focus-visible{{outline:3px solid var(--accent);outline-offset:2px}}
.kort img,.ph{{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:var(--soft);border-bottom:1.5px solid var(--line)}}
.ph{{display:grid;place-items:center;font-size:3rem;font-weight:700;color:var(--accent)}}
.txt{{flex:1;padding:.6rem .9rem .85rem;background:var(--soft)}}
.over{{color:var(--accent);font-weight:700}}
h2{{margin:.3rem 0 .25rem;font-family:var(--font-rubrik);font-size:1.2rem;line-height:1.15;color:var(--accent)}}
.txt p{{margin:0;color:var(--ink);font-size:.92rem}}
footer{{display:flex;justify-content:space-between;gap:1rem;margin:0 max(18px,4vw) 1.4rem;padding-top:.4rem;border-top:1px solid var(--accent);color:var(--muted)}}
@media (prefers-reduced-motion:reduce){{.kort{{transition:none}}}}
</style>
</head>
<body>
<header>
  <div class="hv"><span>Kemi och biologi · Årskurs 7–9</span><b>Simuleringar</b></div>
  <h1>Fabians simuleringar</h1>
  <p>Interaktiva simuleringar i kemi och biologi för högstadiet. Klicka på en simulering för att öppna den.</p>
</header>
<main>
  <div class="grid">{korten}
  </div>
</main>
<footer><span>Fabians simuleringar · DS27</span><span>Uppdaterad {uppdaterad}</span></footer>
<script>
// Inbäddad (t.ex. i Google Sites): öppna simuleringen i en ny flik så att den får hela skärmen.
if (window.self !== window.top) {{
  document.querySelectorAll("a[data-sim]").forEach(a => {{ a.target = "_blank"; a.rel = "noopener"; }});
}}
</script>
</body>
</html>
"""


def main() -> None:
    sims = hitta_simuleringar()
    if UT.exists():
        shutil.rmtree(UT)
    UT.mkdir()
    for s in sims:
        shutil.copytree(ROT / s["slug"], UT / s["slug"])
        sida = UT / s["slug"] / "index.html"
        text = sida.read_text(encoding="utf-8")
        if not ds27.har_ds27(text):  # ny simulering utan DS27: publiceras ändå i DS27
            print(f"  OBS: {s['slug']} saknar DS27 i källan – läggs in i den publicerade kopian")
            text = ds27.anvand(text)
        sida.write_text(lagg_in_meny(text), encoding="utf-8")
    (UT / "index.html").write_text(startsida(sims), encoding="utf-8")
    (UT / "simuleringar.json").write_text(
        json.dumps(sims, ensure_ascii=False, indent=2), encoding="utf-8")
    (UT / ".nojekyll").write_text("")
    print(f"Byggde {len(sims)} simulering(ar) till {UT}:")
    for s in sims:
        print(f"  {s['slug']}/  {s['titel']}  (åk {s['arskurs'] or '?'})")


if __name__ == "__main__":
    main()
