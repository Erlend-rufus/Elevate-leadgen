#!/usr/bin/env python3
"""Generate the ROT first-draft demo (3 landing pages + ad showcase) for Servicealliansen.

Output: public/demo/servicealliansen-nvuhbu/rot/
Banners are HTML templates rendered to WebP by scripts/demo/render-rot-banners.mjs.
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "public/demo/servicealliansen-nvuhbu/rot"

E = html.escape

COMPANIES = {
  "emberland": {
    "name": "Malermesterfirma Emberland AS", "short": "Emberland", "orgnr": "922 661 367",
    "place": "Haugesund", "area": "Haugalandet", "accent": "#9A4A2B", "accent_soft": "#F6EDE7",
    "contact": "Telefon og e-post fylles inn av Emberland",
    "eyebrow": "Innvendig maling, tapet og gulv",
    "jan": ("Innvendig maling på Haugalandet, utført i vinter",
            "Vi har ledig kapasitet januar til mars. Maling, tapet og gulv, for bedrifter, boligselskaper og private."),
    "mar": ("Siste ledige vinterplasser for innvendig arbeid",
            "Bestill nå, så blir jobben gjort før høysesongen starter."),
    "cta": "Be om befaring",
    "benefits": [("Ledig kapasitet nå", "Utvendig står stille i vinter, så vi har folk til innendørs jobber januar til mars."),
                 ("Mesterbedrift", "Maler, tapetserer og gulvlegger i samme firma, med fagfolk på hvert felt."),
                 ("Én kontaktperson", "Samme person fra befaring til ferdig jobb, og en avtalt ferdigdato.")],
    "services": [("Maling innvendig", "Vegger, tak, lister og dører i bolig, kontor og næringslokaler."),
                 ("Tapetsering", "Nye tapeter og fototapet, med riktig forarbeid av underlaget."),
                 ("Gulvlegging", "Nye gulv og oppussing av eksisterende gulv.")],
    "extra": ("Hvem er dere?", [
        ("For forvaltere og gårdeiere", "Leietakerskifte eller slitte overflater? Vi gjør lokalet klart, med fast kontaktperson og avtalt ferdigdato.", "Bestill for næringslokale"),
        ("For private", "Nye vegger, tapet eller gulv før våren. Vi gir fast pris etter befaring, oppgitt inkludert mva.", "Bestill for bolig eller hytte")]),
    "steps": ["Du sender en kort forespørsel", "Vi tar kontakt innen én arbeidsdag og avtaler befaring", "Du får et skriftlig tilbud", "Vi utfører jobben i januar til mars"],
    "refs": ["Leilighet, Haugesund sentrum", "Kontorlokale, Karmøy", "Enebolig, Tysvær"],
    "extra_field": None,
    "region": "Haugesund, Karmøy, Tysvær, Sveio og Vindafjord",
  },
  "alfa": {
    "name": "Alfa Malermesterfirma AS", "short": "Alfa Malermester", "orgnr": "978 685 293",
    "place": "Oslo", "area": "Oslo og omegn", "accent": "#1F3B73", "accent_soft": "#EBF0F8",
    "contact": "Telefon og e-post fylles inn av Alfa",
    "eyebrow": "For borettslag, sameier og forvaltere",
    "jan": ("Maling av trappeoppganger i Oslo, utført januar til mars",
            "For borettslag, sameier og forvaltere. Vi tar befaringen og gir et tilbud styret kan ta stilling til."),
    "mar": ("Fasademaling 2027: planlegg nå, oppstart rundt påske",
            "Befaring og tilbud før sesongen, så dere er sikret plass i kalenderen."),
    "cta": "Bestill gratis befaring",
    "benefits": [("Erfaring med borettslag", "Vi jobber for borettslag og sameier i Oslo og vet hvordan styret jobber."),
                 ("Tilbud etter befaring", "Hvert bygg er ulikt. Dere får et skriftlig tilbud tilpasset bygget."),
                 ("Planlagt fremdrift", "Avtalt oppstart, og varsel til beboerne før vi begynner.")],
    "services": [("Trappeoppganger og fellesarealer", "Vegger, tak, rekkverk og dører, med minst mulig ulempe for beboerne."),
                 ("Fasader", "Vask, forarbeid og maling, inkludert vinduer og dører. Oppstart rundt påske.")],
    "extra": ("For styret", [
        ("Slik gjør vi det enkelt for styret", "Én befaring, ett skriftlig tilbud, avtalt oppstart og varsel til beboerne. Vi kan møte på styremøtet ved behov.", "Bestill befaring")]),
    "steps": ["Styret eller forvalter sender forespørsel", "Vi avtaler befaring", "Dere får et skriftlig tilbud til styremøtet", "Oppstart som avtalt, med varsel til beboerne"],
    "refs": ["Borettslag, Oslo øst", "Sameie, Oslo vest", "Bygård, Oslo sentrum"],
    "extra_field": ("Antall oppganger eller bygg", "For eksempel 4 oppganger"),
    "region": "Oslo og omegn",
  },
  "mbt": {
    "name": "Mester Blikk og Tak AS", "short": "Mester Blikk og Tak", "orgnr": "895 613 142",
    "place": "Drammen", "area": "Drammen og omegn", "accent": "#1E5E22", "accent_soft": "#EAF2EA",
    "contact": "Syretårnet 41, 3048 Drammen · jeb@mbt-as.no · man til fre 07 til 15",
    "eyebrow": "Tak og blikk i mesterklasse, siden 2010",
    "jan": ("Takkontroll med rapport, Drammen og omegn",
            "Fast pris. Bilder, tilstand og prioritert tiltaksliste, klar til vedlikeholdsplanen."),
    "mar": ("Rens tak, sluk og renner før våren",
            "Fast pris per besøk, eller avtale med to besøk i året."),
    "cta": "Bestill takkontroll",
    "benefits": [("Fast pris", "Dere vet hva det koster før vi kommer. Ingen overraskelser."),
                 ("Mesterbedrift", "Tak og blikk i samme firma. Autorisert radonentreprenør."),
                 ("Dokumentasjon", "Bilder og tiltaksliste dere kan bruke i vedlikeholdsplanen.")],
    "services": [("Takkontroll med rapport", "Befaring av tak, sluk, beslag og gjennomføringer. Bilder og prioritert tiltaksliste."),
                 ("Rengjøring av tak, sluk og renner", "Enkeltbesøk, eller avtale med to besøk i året, vår og høst.")],
    "extra": ("Pakker", "PACKAGES"),
    "steps": ["Dere bestiller pakken", "Vi avtaler tidspunkt", "Vi gjennomfører besøket", "Dere får rapport og bilder"],
    "refs": ["Næringsbygg, Drammen", "Borettslag, Lier", "Lagerbygg, Øvre Eiker"],
    "extra_field": None,
    "region": "Drammen, Lier og Øvre Eiker",
  },
}

CSS = """
:root{--ink:#16181B;--muted:#5A6168;--line:#E3E1DC;--bg:#FAF8F4;--a:%(accent)s;--as:%(accent_soft)s}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%%}
body{font-family:'Inter',Arial,sans-serif;font-size:17px;line-height:1.6;color:var(--ink);background:var(--bg);-webkit-font-smoothing:antialiased}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
.demo{background:#16181B;color:#fff;font-size:13px;text-align:center;padding:9px 16px}
.demo a{color:#fff}
.tog{display:flex;justify-content:center;gap:8px;padding:10px;background:#fff;border-bottom:1px solid var(--line);font-size:14px}
.tog button{font:inherit;border:1px solid var(--line);background:#fff;padding:6px 14px;border-radius:999px;cursor:pointer}
.tog button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
header{background:#fff;border-bottom:1px solid var(--line)}
header .wrap{display:flex;align-items:center;justify-content:space-between;height:72px}
.logo{display:flex;align-items:center;gap:10px;font-weight:700;letter-spacing:-.01em}
.logo i{width:30px;height:30px;border-radius:6px;background:var(--a);display:inline-block}
.logo small{display:block;font-weight:500;font-size:11px;color:var(--muted);letter-spacing:.04em;text-transform:uppercase}
.btn{display:inline-block;font:inherit;font-weight:600;text-decoration:none;padding:15px 26px;border-radius:8px;background:var(--a);color:#fff;border:2px solid var(--a);cursor:pointer}
.btn.ghost{background:transparent;color:var(--a)}
.btn.sm{padding:9px 16px;font-size:15px}
.hero{padding:64px 0 72px}
.hero .wrap{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center}
.eb{font-size:13px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--a)}
h1{font-size:clamp(34px,5vw,58px);line-height:1.05;letter-spacing:-.025em;margin:14px 0 18px}
h2{font-size:clamp(26px,3.2vw,38px);line-height:1.15;letter-spacing:-.02em;margin-bottom:22px}
h3{font-size:19px;line-height:1.3;margin-bottom:6px}
.lead{font-size:19px;color:var(--muted);max-width:40ch}
.act{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}
.ph{aspect-ratio:4/3;border-radius:14px;background:repeating-linear-gradient(45deg,var(--as),var(--as) 14px,#fff 14px,#fff 28px);border:1px solid var(--line);display:flex;align-items:flex-end;padding:16px;color:var(--muted);font-size:14px}
.ph span{background:#fff;padding:6px 10px;border-radius:6px}
section{padding:64px 0}
.alt{background:#fff;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:26px}
.alt .card{background:var(--bg)}
.card .n{width:34px;height:34px;border-radius:50%%;background:var(--as);color:var(--a);font-weight:700;display:flex;align-items:center;justify-content:center;margin-bottom:14px}
.card p{color:var(--muted);font-size:16px}
.card .btn{margin-top:18px}
.price{font-size:22px;font-weight:700;color:var(--a);margin:12px 0 4px}
.fine{font-size:14px;color:var(--muted);margin-top:16px}
ol.steps{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:16px;counter-reset:s}
ol.steps li{counter-increment:s;background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px;font-weight:500}
ol.steps li::before{content:counter(s);display:block;font-size:30px;font-weight:700;color:var(--a);margin-bottom:6px}
.refs{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.refs figcaption{font-size:15px;color:var(--muted);margin-top:8px}
#skjema{background:var(--ink);color:#fff}
#skjema .box{background:#fff;color:var(--ink);border-radius:16px;padding:36px;max-width:720px}
form{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:18px}
form .full{grid-column:1/-1}
label{font-weight:600;font-size:15px;display:block;margin-bottom:6px}
input,textarea,select{width:100%%;font:inherit;padding:12px 14px;border:1px solid var(--line);border-radius:8px;background:#fff}
textarea{min-height:96px}
.ok{display:none;background:var(--as);color:var(--ink);border-radius:10px;padding:18px;margin-top:16px;font-weight:600}
footer{padding:36px 0;font-size:14px;color:var(--muted)}
footer .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
@media(max-width:860px){.hero .wrap,.grid3,.grid2,.refs{grid-template-columns:1fr}ol.steps{grid-template-columns:1fr 1fr}form{grid-template-columns:1fr}}
"""

def page(key, c):
    jan_h, jan_l = c["jan"]; mar_h, mar_l = c["mar"]
    benefits = "".join(f'<div class="card"><div class="n">{i+1}</div><h3>{E(h)}</h3><p>{E(t)}</p></div>' for i, (h, t) in enumerate(c["benefits"]))
    cols = "grid3" if len(c["services"]) == 3 else "grid2"
    services = "".join(f'<div class="card"><h3>{E(h)}</h3><p>{E(t)}</p></div>' for h, t in c["services"])
    title, items = c["extra"]
    if items == "PACKAGES":
        extra = f'''<section><div class="wrap"><p class="eb">Fastprispakker</p><h2>Velg pakke</h2><div class="grid2">
<div class="card"><h3>Takkontroll med rapport</h3><p>Befaring av tak, sluk, beslag og gjennomføringer. Bilder og prioritert tiltaksliste.</p><div class="price">[Pris settes av daglig leder]</div><a class="btn sm" href="#skjema" data-type="Takkontroll">Bestill takkontroll</a></div>
<div class="card"><h3>Rengjøring av tak, sluk og renner</h3><p>Kort rapport etter hvert besøk. Enkeltbesøk, eller avtale med to besøk i året.</p><div class="price">[Pris per besøk / per år settes]</div><a class="btn sm" href="#skjema" data-type="Rengjøring">Bestill rengjøring</a></div>
</div><p class="fine">Reparasjoner og større takarbeid prises separat etter avtale. Priser for privatkunder oppgis inkludert mva.</p></div></section>'''
    else:
        cards = "".join(f'<div class="card"><h3>{E(h)}</h3><p>{E(t)}</p><a class="btn sm" href="#skjema">{E(b)}</a></div>' for h, t, b in items)
        extra = f'<section><div class="wrap"><h2>{E(title)}</h2><div class="{"grid2" if len(items)>1 else ""}">{cards}</div></div></section>'
    steps = "".join(f"<li>{E(s)}</li>" for s in c["steps"])
    refs = "".join(f'<figure><div class="ph"><span>Bilde fra utført jobb</span></div><figcaption>{E(r)}</figcaption></figure>' for r in c["refs"])
    ef = ""
    if c["extra_field"]:
        l, p = c["extra_field"]
        ef = f'<div class="full"><label for="x">{E(l)}</label><input id="x" type="text" placeholder="{E(p)}"></div>'
    css = CSS % {"accent": c["accent"], "accent_soft": c["accent_soft"]}
    return f'''<!doctype html>
<html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">
<title>{E(c["short"])}: {E(jan_h)}</title>
<meta name="description" content="Førsteutkast til kampanjeside for {E(c["name"])}, {E(c["area"])}.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>{css}</style></head><body>
<div class="demo">Førsteutkast fra Elevate Marketing. Skjemaet sender og lagrer ingenting. <a href="../">Tilbake til oversikten</a></div>
<div class="tog" role="group" aria-label="Kampanje"><button type="button" data-m="jan" aria-pressed="true">Januar-kampanjen</button><button type="button" data-m="mar" aria-pressed="false">Mars-kampanjen</button></div>
<header><div class="wrap"><div class="logo"><i aria-hidden="true"></i><div>{E(c["short"])}<small>Del av Servicealliansen</small></div></div><a class="btn sm ghost" href="#skjema">Ring oss</a></div></header>
<main>
<section class="hero"><div class="wrap"><div>
<p class="eb">{E(c["eyebrow"])} · {E(c["area"])}</p>
<h1 data-jan="{E(jan_h)}" data-mar="{E(mar_h)}">{E(jan_h)}</h1>
<p class="lead" data-jan="{E(jan_l)}" data-mar="{E(mar_l)}">{E(jan_l)}</p>
<div class="act"><a class="btn" href="#skjema">{E(c["cta"])}</a><a class="btn ghost" href="#skjema">Ring oss</a></div>
</div><div class="ph"><span>Stort bilde fra utført jobb</span></div></div></section>
<section class="alt"><div class="wrap"><div class="grid3">{benefits}</div></div></section>
{extra}
<section class="alt"><div class="wrap"><h2>Hva vi gjør</h2><div class="{cols}">{services}</div></div></section>
<section><div class="wrap"><h2>Slik foregår det</h2><ol class="steps">{steps}</ol></div></section>
<section class="alt"><div class="wrap"><h2>Utførte jobber</h2><div class="refs">{refs}</div><p class="fine">Kundenavn og bilder brukes kun etter godkjenning.</p></div></section>
<section id="skjema"><div class="wrap"><div class="box">
<h2>{E(c["cta"])}</h2><p style="color:var(--muted)">Vi tar kontakt innen én arbeidsdag. Område: {E(c["region"])}.</p>
<form novalidate>
<div><label for="n">Navn</label><input id="n" type="text" autocomplete="name"></div>
<div><label for="f">Firma eller borettslag <span style="font-weight:400">(valgfritt)</span></label><input id="f" type="text"></div>
<div><label for="t">Telefon</label><input id="t" type="tel" autocomplete="tel"></div>
<div><label for="e">E-post</label><input id="e" type="email" autocomplete="email"></div>
<div class="full"><label for="a">Adresse eller område</label><input id="a" type="text"></div>
{ef}
<div class="full"><label for="b">Kort beskrivelse</label><textarea id="b"></textarea></div>
<div class="full"><button class="btn" type="submit">Send forespørsel</button></div>
</form>
<div class="ok" role="status">Takk. I den ferdige versjonen går forespørselen rett til {E(c["short"])}, som tar kontakt innen én arbeidsdag. I dette utkastet sendes ingenting.</div>
</div></div></section>
</main>
<footer><div class="wrap"><div><b>{E(c["name"])}</b> · Org.nr. {E(c["orgnr"])}<br>{E(c["contact"])}</div><div>Del av Servicealliansen</div></div></footer>
<script>
document.querySelectorAll('.tog button').forEach(b=>b.addEventListener('click',()=>{{
 document.querySelectorAll('.tog button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 document.querySelectorAll('[data-jan]').forEach(el=>el.textContent=el.dataset[b.dataset.m]);
}}));
const p=new URLSearchParams(location.search);if(p.get('m')==='mar')document.querySelector('[data-m=mar]').click();
document.querySelector('form').addEventListener('submit',e=>{{e.preventDefault();document.querySelector('.ok').style.display='block';}});
</script>
</body></html>
'''

# ---------- banners ----------
BANNERS = {
 "emberland": [("a", "Innvendig maling i vinter", "Ledig kapasitet januar til mars"),
               ("b", "Leietaker ut. Lokalet klart.", "Maling, tapet og gulv for næring"),
               ("c", "Nye vegger før våren", "Maling, tapet og gulv for private")],
 "alfa":      [("a", "Ny oppgang før våren", "Gratis befaring for styret"),
               ("b", "Fasaden klar til sommeren", "Befaring og tilbud før sesongen")],
 "mbt":       [("a", "Vet dere hvordan taket har det?", "Takkontroll med rapport, fast pris"),
               ("b", "To besøk i året. Ferdig.", "Tak, sluk og renner, vår og høst"),
               ("c", "Rens taket før våren", "Fast pris per besøk")],
}
SIZES = {"1x1": (1080, 1080), "4x5": (1080, 1350), "9x16": (1080, 1920)}

def banner_html(c, head, sub, w, h):
    pad = 96 if h < 1900 else 140
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@500;700;800&display=swap">
<style>*{{margin:0;box-sizing:border-box}}body{{width:{w}px;height:{h}px;font-family:Inter,Arial,sans-serif;background:{c["accent_soft"]};position:relative;overflow:hidden}}
.ph{{position:absolute;inset:0 0 38% 0;background:repeating-linear-gradient(45deg,{c["accent_soft"]},{c["accent_soft"]} 26px,#fff 26px,#fff 52px)}}
.ph span{{position:absolute;left:{pad}px;top:{pad}px;background:#fff;padding:10px 18px;border-radius:8px;font-size:26px;color:#5A6168}}
.panel{{position:absolute;left:0;right:0;bottom:0;height:46%;background:{c["accent"]};color:#fff;padding:{pad}px;display:flex;flex-direction:column;justify-content:flex-end}}
.panel::before{{content:"";position:absolute;left:{pad}px;top:-10px;width:160px;height:20px;background:#fff}}
h1{{font-size:{int(w*0.085)}px;line-height:1.02;letter-spacing:-.03em;font-weight:800;max-width:16ch}}
p{{font-size:{int(w*0.034)}px;margin-top:26px;opacity:.9;font-weight:500}}
.lg{{margin-top:34px;font-size:28px;font-weight:700;display:flex;align-items:center;gap:14px}}
.lg i{{width:38px;height:38px;border-radius:8px;background:#fff;display:inline-block}}
</style></head><body><div class="ph"><span>Bilde fra utført jobb</span></div>
<div class="panel"><h1>{E(head)}</h1><p>{E(sub)} · {E(c["area"])}</p><div class="lg"><i></i>{E(c["short"])}</div></div></body></html>'''

GOOGLE = {
 "emberland": [("Maler i Haugesund | Innvendig maling i vinter | Be om gratis befaring", "Ledig kapasitet innendørs januar til mars. Maling, tapet og gulv på Haugalandet.")],
 "alfa": [("Maling av trappeoppganger | For borettslag og sameier | Gratis befaring for styret", "Vi maler trappeoppganger og fellesarealer i vinter. Gratis befaring for styret."),
          ("Fasademaling 2027 | Planlegg fasaden nå | Oppstart rundt påske", "Få befaring og tilbud nå, så er dere sikret plass før fasadesesongen.")],
 "mbt": [("Takkontroll i Drammen | Fast pris på takkontroll | Rapport med bilder", "Takkontroll med bilder og prioritert tiltaksliste. Fast pris, Drammen og omegn.")],
}
DOMAIN = {"emberland": "emberland.no", "alfa": "alfamaler.no", "mbt": "mbt-as.no"}

def showcase():
    blocks = []
    for key, c in COMPANIES.items():
        bimgs = "".join(
            f'<figure><img loading="lazy" src="img/{key}-{v}-4x5.webp" alt="{E(h)}" width="1080" height="1350"><figcaption>Vinkel {v.upper()}: {E(h)}<br><a href="img/{key}-{v}-1x1.webp">1:1</a> · <a href="img/{key}-{v}-4x5.webp">4:5</a> · <a href="img/{key}-{v}-9x16.webp">9:16</a></figcaption></figure>'
            for v, h, s in BANNERS[key])
        gads = "".join(
            f'<div class="g"><div class="gs">Sponset · {DOMAIN[key]}</div><div class="gh">{E(h)}</div><div class="gd">{E(d)}</div></div>'
            for h, d in GOOGLE[key])
        blocks.append(f'''<section class="co" style="--a:{c["accent"]}"><div class="wrap">
<p class="eb">{E(c["area"])}</p><h2>{E(c["short"])}</h2>
<div class="links"><a class="btn" href="{key}/">Se landingssiden, januar</a><a class="btn ghost" href="{key}/?m=mar">Mars-versjonen</a></div>
<h3>Bannere (Meta, 4:5 vist)</h3><div class="ban">{bimgs}</div>
<h3>Google-søk, eksempel</h3>{gads}
</div></section>''')
    return f'''<!doctype html>
<html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">
<title>Førsteutkast: kampanjer for ROT-selskapene, januar og mars 2027</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:Inter,Arial,sans-serif;background:#FAF8F4;color:#16181B;line-height:1.6;font-size:17px}}
.wrap{{max-width:1120px;margin:0 auto;padding:0 20px}}
.top{{background:#16181B;color:#fff;padding:56px 0}}.top h1{{font-size:clamp(30px,4.4vw,50px);line-height:1.1;letter-spacing:-.02em;margin:10px 0 14px}}.top p{{max-width:62ch;opacity:.85}}
.top a{{color:#fff}}
.eb{{font-size:13px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--a,#888)}}
.co{{padding:56px 0;border-bottom:1px solid #E3E1DC}}.co h2{{font-size:34px;letter-spacing:-.02em}}.co h3{{font-size:18px;margin:34px 0 14px}}
.links{{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}}
.btn{{display:inline-block;padding:12px 20px;border-radius:8px;background:var(--a);color:#fff;text-decoration:none;font-weight:600;border:2px solid var(--a)}}.btn.ghost{{background:transparent;color:var(--a)}}
.ban{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}.ban img{{width:100%;height:auto;border-radius:10px;border:1px solid #E3E1DC}}.ban figcaption{{font-size:14px;color:#5A6168;margin-top:6px}}
.g{{background:#fff;border:1px solid #E3E1DC;border-radius:12px;padding:18px 20px;margin-bottom:12px;max-width:640px;font-family:Arial,sans-serif}}
.gs{{font-size:13px;color:#202124}}.gh{{color:#1a0dab;font-size:19px;margin:4px 0}}.gd{{color:#4d5156;font-size:14px}}
.note{{padding:40px 0;font-size:15px;color:#5A6168}}
@media(max-width:800px){{.ban{{grid-template-columns:1fr 1fr}}}}
</style></head><body>
<div class="top"><div class="wrap"><p class="eb" style="color:#C9C3B8">Servicealliansen · Førsteutkast fra Elevate Marketing</p>
<h1>Kampanjer for ROT-selskapene, januar og mars 2027</h1>
<p>Laget på grunnlag av markedsplanene fra 24. november. Én felles mal, tilpasset hvert selskap: landingsside med januar- og mars-versjon, bannere i tre formater og søkeannonser. Logo, farger, bilder og priser er plassholdere til vi får dem fra selskapene. Ingenting er publisert, og skjemaene sender ingenting.</p>
<p style="margin-top:14px"><a href="../">Tidligere eksempel: eiendomsdrift i Bergen</a></p></div></div>
{"".join(blocks)}
<div class="note"><div class="wrap">Maler- og Entreprenøravdelingen i Servicealliansen legges til når planen er klar.</div></div>
</body></html>'''

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "img").mkdir(exist_ok=True)
    for key, c in COMPANIES.items():
        d = OUT / key; d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(key, c), encoding="utf-8")
    (OUT / "index.html").write_text(showcase(), encoding="utf-8")
    jobs = []
    tmp = ROOT / "scripts/demo/.rot-banners"; tmp.mkdir(exist_ok=True)
    for key, c in COMPANIES.items():
        for v, h, s in BANNERS[key]:
            for name, (w, hh) in SIZES.items():
                f = tmp / f"{key}-{v}-{name}.html"
                f.write_text(banner_html(c, h, s, w, hh), encoding="utf-8")
                jobs.append({"html": str(f), "out": str(OUT / "img" / f"{key}-{v}-{name}.png"), "w": w, "h": hh})
    (tmp / "jobs.json").write_text(json.dumps(jobs))
    print(f"pages written, {len(jobs)} banner jobs")

if __name__ == "__main__":
    main()
