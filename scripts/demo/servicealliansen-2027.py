#!/usr/bin/env python3
"""Smakebiter for Servicealliansen 2027 (demo, unlisted, noindex).

Builds public/demo/servicealliansen-nvuhbu/2027/: an overview page, three landing pages
(local water-damage page, additional work for policyholders, carpenter recruitment) and
Meta banners rendered with Playwright. Photos are Servicealliansen's own, from
servicealliansen.no. Forms only pretend to submit (scripts/check-demo.mjs).

    python3 scripts/demo/servicealliansen-2027.py   # then delete scripts/demo/.sa27-banners
"""
import json, subprocess, shutil
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public/demo/servicealliansen-nvuhbu/2027"
TMP = ROOT / "scripts/demo/.sa27-banners"
FONTS = "https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75..125,400;75..125,600;75..125,800&family=Inter:wght@400;500;600&display=swap"

CSS = """
:root{--n:#002855;--n2:#04467E;--l:#EDF4FA;--y:#F2B705;--ink:#121820;--mut:#5A6573;--bg:#F7F8F6}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Inter,system-ui,sans-serif}
img{max-width:100%;display:block}a{color:inherit}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.demo{background:var(--ink);color:#fff;font-size:13px;margin:0;padding:8px 20px;text-align:center}
.demo a{color:#fff}
.top{background:#fff;border-bottom:1px solid #E3E7EC}.top .wrap{display:flex;align-items:center;justify-content:space-between;height:68px}
.top img{height:40px;width:auto}.top .tel{font:700 16px Archivo,sans-serif;text-decoration:none;color:var(--n)}
h1,h2,h3{font-family:Archivo,sans-serif;font-stretch:88%;line-height:1.05;margin:0 0 .4em;letter-spacing:-.01em}
h1{font-size:clamp(38px,6vw,72px);font-weight:800}h2{font-size:clamp(28px,3.6vw,44px);font-weight:800}h3{font-size:21px;font-weight:700}
.hero{background:var(--n);color:#fff}.hero .wrap{display:grid;grid-template-columns:1.05fr .95fr;gap:48px;align-items:center;padding-top:56px;padding-bottom:56px}
.hero p.lead{font-size:19px;color:#D7E3F0;max-width:32em}
.hero img{border-radius:4px;aspect-ratio:4/5;object-fit:cover;width:100%}
.kicker{font:600 14px Inter,sans-serif;color:var(--y);margin:0 0 14px}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.b{display:inline-block;padding:15px 22px;border-radius:4px;font:700 17px Archivo,sans-serif;text-decoration:none}
.b.y{background:var(--y);color:var(--ink)}.b.o{border:2px solid #fff;color:#fff}.b.n{background:var(--n);color:#fff}
.band{padding:64px 0}.band.l{background:var(--l)}.band.w{background:#fff}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:28px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}
.step b{display:block;font:800 44px Archivo,sans-serif;color:var(--n2);line-height:1}
.facts{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;margin:0;padding:0;list-style:none}
.facts li{border-top:3px solid var(--n);padding-top:12px}.facts b{display:block;font:800 24px Archivo,sans-serif;color:var(--n)}
.form{background:#fff;border:1px solid #E3E7EC;border-radius:6px;padding:28px}
.form label{display:block;font-weight:600;font-size:15px;margin:0 0 14px}
.form input,.form select,.form textarea{display:block;width:100%;margin-top:6px;padding:12px;border:1px solid #C7CFD8;border-radius:4px;font:inherit;background:#fff}
.form button{width:100%;border:0;cursor:pointer}.form .ok{display:none;background:var(--l);padding:16px;border-radius:4px}
.small{font-size:14px;color:var(--mut)}
.src{font-size:14px;color:var(--mut);padding:40px 0}
@media(max-width:860px){.hero .wrap,.grid2,.grid3{grid-template-columns:1fr}.facts{grid-template-columns:1fr 1fr}.hero img{aspect-ratio:16/10}}
@media(prefers-reduced-motion:no-preference){.hero h1{animation:up .6s ease-out both}@keyframes up{from{opacity:0;transform:translateY(12px)}}}
"""

FORM_JS = """<script>document.querySelectorAll('form[data-demo]').forEach(function(f){f.addEventListener('submit',function(e){e.preventDefault();
f.querySelectorAll('label,button').forEach(function(x){x.style.display='none'});f.querySelector('.ok').style.display='block';});});</script>"""

def shell(title, body, depth=1):
    up = "../" * depth
    return f"""<!doctype html><html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>{E(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="{FONTS}">
<style>{CSS}</style></head><body>
<p class="demo">Smakebit fra Elevate Marketing til Servicealliansen. Skjemaet sender ingenting. <a href="{up}">Til oversikten</a></p>
{body}
<section class="src"><div class="wrap">Bilder og fakta fra servicealliansen.no. Utkast, ikke publisert.</div></section>
{FORM_JS}</body></html>"""

def top(depth, tel):
    up = "../" * depth
    return f'<header class="top"><div class="wrap"><img src="{up}img/sa-logo.png" alt="Servicealliansen"><a class="tel" href="tel:{tel.replace(" ","")}">{E(tel)}</a></div></header>'

# ---------------------------------------------------------------- page 1: vannskade Bergen
def vannskade():
    tel = "965 02 485"
    body = top(1, tel) + f"""
<section class="hero"><div class="wrap"><div>
<p class="kicker">Skadebegrensning i Bergen og omegn</p>
<h1>Vannskade? Vi rykker ut i Bergen.</h1>
<p class="lead">Rørbrudd, lekkasje eller oversvømmelse: vi stopper skadeutviklingen, tørker kontrollert og dokumenterer skaden for forsikringsselskapet. Avdelingen vår ligger på Godvik.</p>
<div class="btns"><a class="b y" href="tel:96502485">Ring vakttelefonen {tel}</a><a class="b o" href="#skjema">Ikke akutt? Skriv til oss</a></div>
</div><img src="../img/vannsug.webp" alt="Servicealliansen suger opp vann i en garasje" fetchpriority="high"></div></section>
<section class="band w"><div class="wrap"><h2>Dette skjer når du ringer</h2><div class="grid3">
<div class="step"><b>1</b><h3>Utrykning og strakstiltak</h3><p>Vi finner årsaken og setter i gang tiltak som stopper skadeutviklingen.</p></div>
<div class="step"><b>2</b><h3>Avfukting og tørking</h3><p>Kontrollert tørking etter Norsk Standard, Sintef Byggforsk og TEK17.</p></div>
<div class="step"><b>3</b><h3>Dokumentasjon</h3><p>Målinger, bilder og rapport som gir et tydelig grunnlag i dialogen med forsikringsselskapet.</p></div>
</div></div></section>
<section class="band l"><div class="wrap grid2"><img src="../img/avfukt.webp" alt="Avfukter og slanger satt opp etter vannskade" loading="lazy" style="border-radius:4px">
<div><h2>Fra skade til ferdig, med samme firma</h2><p>Når skaden er tørket, gjør våre tømrere, malere og renholdere ferdig jobben. Du har én kontaktperson hele veien.</p>
<ul class="facts" style="grid-template-columns:1fr 1fr"><li><b>Tusenvis</b>vannskader i året i Norge</li><li><b>Lokalt</b>avdeling på Godvik</li><li><b>Tverrfaglig</b>tømrer, maler og renhold</li><li><b>Forsikring</b>vi jobber for forsikringsselskapene</li></ul></div></div></section>
<section id="skjema" class="band w"><div class="wrap grid2"><div><h2>Ikke akutt?</h2><p>Fortell kort hva som har skjedd. Postnummeret sender saken til nærmeste avdeling, og vi ringer deg tilbake.</p><p class="small">Er det vann som renner nå, ring {tel}.</p></div>
<form class="form" data-demo novalidate>
<label>Navn<input autocomplete="name"></label><label>Telefon<input type="tel" autocomplete="tel"></label>
<label>Postnummer<input inputmode="numeric" maxlength="4"></label>
<label>Hva har skjedd?<textarea rows="3"></textarea></label>
<label>Forsikringsselskap (valgfritt)<input></label>
<button class="b n" type="submit">Send til avdelingen</button><div class="ok">Takk. I den ekte versjonen går dette rett til avdelingen i Bergen.</div></form></div></section>"""
    return shell("Vannskade i Bergen", body, 1)

# ---------------------------------------------------------------- page 2: tilleggsarbeid
def tillegg():
    tel = "965 02 485"
    body = top(1, tel) + """
<section class="hero"><div class="wrap"><div>
<p class="kicker">For deg som har en skade under utbedring</p>
<h1>Når vi likevel er i huset</h1>
<p class="lead">Mens forsikringsskaden utbedres, kan vi gjøre andre jobber samtidig: nytt kjøkken, maling av flere rom eller nytt gulv. Du får et eget tilbud, helt adskilt fra forsikringssaken.</p>
<div class="btns"><a class="b y" href="#skjema">Be om tilbud på tilleggsarbeid</a></div>
</div><img src="../img/kjokken.webp" alt="Tømrer fra Servicealliansen monterer kjøkken" fetchpriority="high"></div></section>
<section class="band w"><div class="wrap grid3">
<div><h3>Ett prosjekt, én plan</h3><p>Tømrere og malere er allerede på plass. Tilleggsarbeidet planlegges inn i samme fremdrift.</p></div>
<div><h3>Separat tilbud</h3><p>Forsikringsoppgjøret og tilleggsarbeidet holdes adskilt, med egen pris du godkjenner før vi starter.</p></div>
<div><h3>Én kontaktperson</h3><p>Prosjektlederen din har ansvaret for begge deler, så du slipper flere håndverkere å følge opp.</p></div>
</div></section>
<section class="band l"><div class="wrap grid2"><div><h2>Typiske tilleggsjobber</h2>
<ul><li>Maling av rom som ikke er en del av skaden</li><li>Nytt gulv i hele etasjen, ikke bare det skadde rommet</li><li>Kjøkken, bad eller innvendige dører</li><li>Tilbygg og ombygging</li></ul></div>
<img src="../img/sparkel.webp" alt="Sparkling av vegg" loading="lazy" style="border-radius:4px"></div></section>
<section id="skjema" class="band w"><div class="wrap grid2"><div><h2>Be om tilbud</h2><p>Prosjektlederen din tar kontakt og avtaler befaring.</p></div>
<form class="form" data-demo novalidate>
<label>Navn<input autocomplete="name"></label><label>Telefon<input type="tel"></label>
<label>Saksnummer eller adresse<input></label><label>Hva ønsker du gjort?<textarea rows="3"></textarea></label>
<button class="b n" type="submit">Send forespørsel</button><div class="ok">Takk. I den ekte versjonen går dette til prosjektlederen på saken.</div></form></div></section>"""
    return shell("Tilleggsarbeid", body, 1)

# ---------------------------------------------------------------- page 3: rekruttering
def jobb():
    body = top(2, "Søk på 1 minutt") .replace('href="tel:Søkpå1minutt"', 'href="#skjema"') + """
<section class="hero"><div class="wrap"><div>
<p class="kicker">Ledig stilling, Drammen</p>
<h1>Tømrer i Drammen? Vi har fast stilling.</h1>
<p class="lead">Varierte oppdrag på tvers av fag, fra skadeutbedring til oppussing og ombygging. Faste ansettelser, riktig utstyr og et faglig fellesskap.</p>
<div class="btns"><a class="b y" href="#skjema">Søk på ett minutt</a></div>
</div><img src="../../img/tomrer.webp" alt="Tømrer fra Servicealliansen på jobb" fetchpriority="high"></div></section>
<section class="band w"><div class="wrap"><ul class="facts">
<li><b>Fast</b>ansettelse og trygge rammer</li><li><b>Variert</b>skade, oppussing og ombygging</li><li><b>Utstyr</b>riktig verktøy og verneutstyr</li><li><b>Ansvar</b>kan bli prosjektansvarlig</li></ul></div></section>
<section class="band l"><div class="wrap grid2"><img src="../../img/reis.webp" alt="Tømrere reiser vegger" loading="lazy" style="border-radius:4px">
<div><h2>Slik er hverdagen</h2><p>Du jobber tett med prosjektleder og andre fagfolk i små og store team. I enkelte skadeprosjekter kan du være prosjektansvarlig selv.</p></div></div></section>
<section id="skjema" class="band w"><div class="wrap grid2"><div><h2>Søk på ett minutt</h2><p>Ingen CV nå. Vi ringer deg, og så tar vi resten derfra.</p></div>
<form class="form" data-demo novalidate>
<label>Navn<input autocomplete="name"></label><label>Telefon<input type="tel"></label>
<label>Har du fagbrev?<select><option>Ja</option><option>Nei, men erfaring</option><option>Lærling</option></select></label>
<label>Hvor vil du jobbe?<select><option>Drammen</option><option>Asker og Bærum</option><option>Oslo</option><option>Annet sted</option></select></label>
<button class="b n" type="submit">Send</button><div class="ok">Takk. I den ekte versjonen ringer avdelingslederen deg.</div></form></div></section>"""
    return shell("Tømrer i Drammen", body, 2)

# ---------------------------------------------------------------- banners
BAN = [
    ("rekr-a", 1080, 1350, "tomrer", "Tømrer? Vi har fast stilling i Drammen", "Søk på ett minutt, uten CV"),
    ("rekr-b", 1080, 1350, "reis", "Fra skadeutbedring til ombygging", "Varierte dager. Faste ansettelser."),
    ("rekr-story", 1080, 1920, "tak", "Bli tømrer hos Servicealliansen", "Søk på ett minutt"),
    ("tillegg", 1080, 1350, "kjokken", "Når vi likevel er i huset", "Tilleggsarbeid med eget tilbud"),
]
def banner_html(img, w, h, head, sub):
    ph = int(h * 0.6)
    return f"""<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}"><style>
body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;font-family:Archivo,sans-serif;background:#002855}}
.ph{{height:{ph}px;background:url('{(OUT/"img"/(img+".webp")).as_uri()}') center/cover}}
.t{{padding:{int(h*.045)}px 70px;color:#fff}}h1{{font-size:{86 if h<1500 else 104}px;font-weight:800;font-stretch:85%;line-height:1;margin:0 0 22px}}
p{{font:600 48px Inter,sans-serif;color:#F2B705;margin:0}}img{{position:absolute;right:56px;bottom:52px;height:92px;background:#fff;padding:10px;border-radius:6px}}
</style></head><body><div class="ph"></div><div class="t"><h1>{E(head)}</h1><p>{E(sub)}</p></div><img src="{(OUT/'img'/'sa-logo.png').as_uri()}"></body></html>"""

def render_banners():
    TMP.mkdir(parents=True, exist_ok=True)
    jobs = []
    for key, w, h, img, head, sub in BAN:
        p = TMP / f"{key}.html"; p.write_text(banner_html(img, w, h, head, sub), encoding="utf-8")
        jobs.append({"html": str(p), "png": str(TMP / f"{key}.png"), "w": w, "h": h})
    js = TMP / "r.cjs"
    js.write_text("""const {chromium}=require('playwright');const J=%s;(async()=>{const b=await chromium.launch();
for(const j of J){const p=await b.newPage({viewport:{width:j.w,height:j.h}});await p.goto('file://'+j.html);await p.waitForTimeout(700);await p.screenshot({path:j.png});await p.close()}await b.close()})();""" % json.dumps(jobs))
    subprocess.run(["node", str(js)], check=True)
    from PIL import Image
    for key, *_ in BAN:
        Image.open(TMP / f"{key}.png").convert("RGB").save(OUT / "img" / f"b-{key}.webp", quality=82)

# ---------------------------------------------------------------- overview
GOOGLE = [
    ("Vannskade Bergen", "Vannskade i Bergen? | Ring vakttelefonen | Avdeling på Godvik",
     "Strakstiltak, avfukting og dokumentasjon for forsikringen. Ring vakttelefonen nå.",
     ["vannskade bergen", "rørbrudd bergen", "lekkasje hjelp bergen", "avfukting bergen", "fuktskade bergen"]),
    ("Tømrer Drammen (rekruttering)", "Tømrer i Drammen? | Fast stilling hos oss | Søk på ett minutt",
     "Varierte oppdrag fra skadeutbedring til ombygging. Faste ansettelser og riktig utstyr.",
     ["tømrer jobb drammen", "ledig stilling tømrer", "tømrerjobb buskerud", "jobb som tømrer"]),
]
def overview():
    pages = [("vannskade-bergen/", "Lokal side: vannskade i Bergen", "Mal for skadebegrensning per lokasjon. Vakttelefon øverst, skjema for det som ikke er akutt, postnummer sender saken til riktig avdeling. Samme mal gir 18 lokale sider.", "vannsug"),
             ("tilleggsarbeid/", "Tilleggsarbeid for forsikringstakere", "Det dere ba om i planen: vise at dere kan gjøre tilleggsarbeid parallelt med forsikringsutbedringen, med eget tilbud.", "kjokken"),
             ("jobb/tomrer-drammen/", "Rekruttering: tømrer i Drammen", "Søknad på ett minutt uten CV. Én side per lokasjon og fag, styrt fra Meta- og Google-annonser.", "tomrer")]
    cards = "".join(f'<a href="{u}" style="text-decoration:none;background:#fff;border:1px solid #E3E7EC;border-radius:6px;overflow:hidden;display:block"><img src="img/{i}.webp" alt="" style="aspect-ratio:16/10;object-fit:cover;width:100%"><div style="padding:18px"><h3>{E(t)}</h3><p class="small">{E(d)}</p></div></a>' for u, t, d, i in pages)
    bans = "".join(f'<figure style="margin:0"><img src="img/b-{k}.webp" alt="{E(hd)}" loading="lazy" style="border-radius:4px;border:1px solid #E3E7EC"><figcaption class="small">{w}×{h}</figcaption></figure>' for k, w, h, _, hd, _ in BAN)
    gads = "".join(f'<div class="form" style="padding:20px"><p class="small" style="margin:0 0 6px">Annonse · servicealliansen.no</p><h3 style="color:#1a0dab;font-family:Inter,sans-serif;font-stretch:100%;font-size:19px">{E(h)}</h3><p style="margin:0 0 12px">{E(d)}</p><p class="small" style="margin:0"><b>{E(n)}:</b> {", ".join(E(k) for k in kws)}</p></div>' for n, h, d, kws in GOOGLE)
    body = f"""<header class="top"><div class="wrap"><img src="img/sa-logo.png" alt="Servicealliansen"><span class="small">Smakebit, desember 2026</span></div></header>
<section class="hero"><div class="wrap" style="grid-template-columns:1fr"><div><p class="kicker">Servicealliansen 2027</p><h1>Slik kan det se ut</h1>
<p class="lead">Tre landingssider, Meta-annonser og Google-søkeannonser bygget på deres egne bilder og tjenester, som eksempel på det vi beskriver i løsningsforslaget. Ingenting er publisert.</p></div></div></section>
<section class="band w"><div class="wrap"><h2>Landingssider</h2><div class="grid3">{cards}</div></div></section>
<section class="band l"><div class="wrap"><h2>Meta-annonser</h2><p>Rekruttering hele året, og tilleggsarbeid rettet mot dem som allerede har en sak hos dere.</p>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px;align-items:start">{bans}</div></div></section>
<section class="band w"><div class="wrap"><h2>Google-søkeannonser</h2><div class="grid2" style="align-items:start">{gads}</div></div></section>
<section class="band l"><div class="wrap grid2" style="align-items:start"><div><h2>Eksisterende kunder</h2><p>Kort melding etter ferdig jobb, sendt av avdelingen. Gir anmeldelser på Google-profilen til riktig avdeling, og det er en av de viktigste kildene AI-søk og Google bruker for å anbefale et lokalt firma.</p></div>
<div class="form"><p class="small" style="margin:0 0 8px">SMS etter ferdig jobb</p><p style="margin:0">Hei [fornavn]! Takk for at du valgte Servicealliansen [avdeling]. Hvordan opplevde du jobben? Vi blir glade for en kort anmeldelse: [lenke]. Var det noe som ikke var bra, svar på denne meldingen, så ringer [prosjektleder] deg.</p></div></div></section>
<style>@media(max-width:860px){{section .wrap>div[style*="repeat(4"]{{grid-template-columns:1fr 1fr!important}}}}</style>"""
    html = shell("Servicealliansen 2027: smakebit", body, 0).replace('<p class="demo">Smakebit fra Elevate Marketing til Servicealliansen. Skjemaet sender ingenting. <a href="">Til oversikten</a></p>', '<p class="demo">Smakebit fra Elevate Marketing til Servicealliansen. Ingenting er publisert.</p>')
    return html

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    render_banners()
    for path, html in (("index.html", overview()), ("vannskade-bergen/index.html", vannskade()),
                       ("tilleggsarbeid/index.html", tillegg()), ("jobb/tomrer-drammen/index.html", jobb())):
        p = OUT / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(html, encoding="utf-8")
    shutil.rmtree(TMP, ignore_errors=True)
    print("built", OUT)

if __name__ == "__main__":
    main()
