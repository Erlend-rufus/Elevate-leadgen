#!/usr/bin/env python3
"""ROT first-draft demo for Servicealliansen (v2: one structure, three identities).

Output: public/demo/servicealliansen-nvuhbu/rot/
Photos: Unsplash stand-ins (Unsplash licence), in rot/img/ph-*.webp, until the companies send their own.
Banners: HTML rendered to PNG with Playwright, then WebP (see render step in main()).
"""
import html, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "public/demo/servicealliansen-nvuhbu/rot"
E = html.escape
FONTS = "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&family=Archivo:wdth,wght@62..125,400;62..125,600;62..125,800&family=Instrument+Sans:wght@400;500;600;700&display=swap"

C = {
 "emberland": dict(
   name="Malermesterfirma Emberland AS", short="Emberland", orgnr="922 661 367", area="Haugalandet",
   region="Haugesund, Karmøy, Tysvær, Sveio og Vindafjord", contact="52 71 32 91, post@mmfe.no",
   font="'Bricolage Grotesque'", ink="#1C1A17", paper="#F3F0EA", accent="#2F4B3A",
   hero_img="emb-mural.webp",
   jan=("Innvendig maling på Haugalandet i januar til mars", "Fasadearbeidet starter ikke før april. Frem til da har vi malere, tapetserere og gulvleggere ledig til jobber innendørs."),
   mar=("Vi har fortsatt ledig kapasitet innendørs i mars", "Bestiller du nå, blir jobben gjort før vi går over til fasader i april."),
   cta="Be om befaring",
   facts=["Malermester i Haugesund siden 1936", "Miljøfyrtårn-sertifisert", "Maling, tapet og gulv fra samme firma"],
   split=[("Næringslokaler", "Skal lokalet leies ut på nytt? Vi maler, tapetserer og legger gulv, og avtaler en ferdigdato som passer innflyttingen.", "emb-sparebank.webp", "Bestill for næringslokale"),
          ("Bolig og hytte", "Maling, tapet eller nytt gulv i bolig eller hytte. Du får pris etter befaring, inkludert mva.", "ph-e7.webp", "Bestill for bolig")],
   services=[("Maling", "Vegger, tak, lister og dører."), ("Tapet", "Nye tapeter og fototapet, med forarbeid."), ("Gulv", "Nye gulv og oppussing av gamle.")],
   steps=["Du sender en kort forespørsel", "Vi ringer innen én arbeidsdag", "Befaring og skriftlig tilbud", "Jobben gjøres i januar til mars"],
   signature="swatch"),
 "alfa": dict(
   name="Alfa Malermesterfirma AS", short="Alfa Malermester", orgnr="978 685 293", area="Oslo og omegn",
   region="Oslo og omegn", contact="Telefon og e-post fylles inn av Alfa",
   font="'Archivo'", ink="#17191C", paper="#EEEDEA", accent="#B8321F",
   hero_img="ph-s3.webp",
   jan=("Maling av trappeoppganger i Oslo, januar til mars", "For borettslag, sameier og forvaltere. Vi kommer på befaring og gir et skriftlig tilbud styret kan behandle."),
   mar=("Fasademaling i Oslo: befaring nå, oppstart rundt påske", "Fasadesesongen fylles opp tidlig. Får vi befart bygget nå, kan dere få plass fra påske."),
   cta="Bestill gratis befaring",
   facts=["For styrer og forvaltere", "Tilbud etter befaring, tilpasset bygget", "Varsel til beboerne før vi starter"],
   split=[("Oppganger og fellesarealer", "Vegger, tak, rekkverk og dører. Vi tar én oppgang om gangen, så beboerne kommer seg inn og ut hele tiden.", "ph-s2.webp", "Bestill befaring av oppgangen"),
          ("Fasader", "Vask, forarbeid og maling, med vinduer og dører. Oppstart rundt påske, hovedsesong mai til september.", "ph-o1.webp", "Bestill befaring av fasaden")],
   services=None,
   steps=["Styret eller forvalter tar kontakt", "Vi avtaler befaring", "Skriftlig tilbud til styremøtet", "Oppstart som avtalt, med varsel til beboerne"],
   signature="floors"),
 "mbt": dict(
   name="Mester Blikk og Tak AS", short="Mester Blikk og Tak", orgnr="895 613 142", area="Buskerud, Akershus og Vestfold",
   region="Buskerud opp til Kongsberg, Akershus inn til Oslo-grensen og Vestfold ned til Sandefjord",
   callback="Vi ringer tilbake innen én arbeidsdag for å avtale befaring.", contact="Syretårnet 41, Drammen. jeb@mbt-as.no. Hverdager 07 til 15",
   font="'Instrument Sans'", ink="#0F1A12", paper="#EFF1EC", accent="#1E5E22",
   hero_img="mbt-snotak.webp",
   jan=("Taktekking, membran og blikk", "For borettslag, sameier og næringsbygg. Omtekking av flate tak med papp eller membran, med renner, nedløp og beslag i samme jobb. Gratis befaring og skriftlig tilbud."),
   mar=("Lekkasje i taket? Vi finner årsaken før vi reparerer", "Vi bruker termokamera og røyktest, og våre egne taktekkere og blikkenslagere utbedrer lekkasjen."),
   cta="Bestill gratis befaring",
   facts=["Gratis befaring og skriftlig tilbud", "Taktekker og blikkenslager i samme firma", "Fast pris eller enhetspriser"],
   split=[("Taktekking og membran", "Omtekking av flate tak med papp eller membran. Renner, nedløp og beslag tar vi i samme jobb.", "mbt-membran.webp", "Bestill gratis befaring"),
          ("Lekkasjesøk", "Vi finner årsaken med termokamera og røyktest før vi reparerer. Lekkasjesøk faktureres etter avtale.", "mbt-beslag.webp", "Bestill lekkasjesøk")],
   services=[("Taktekking", "Papp og membran på flate tak, også omtekking."), ("Blikkenslagerarbeid", "Takrenner, nedløp og beslag."), ("Takkontroll og rens", "Kontroll og rens av tak, sluk og renner.")],
   steps=["Styret eller forvalter sender en forespørsel", "Vi ringer tilbake innen én arbeidsdag", "Gratis befaring og skriftlig tilbud", "Jobben gjøres som avtalt"],
   signature="none"),
}

PILOT = ["emberland", "mbt"]  # Anders 10. desember: Alfa er ikke med i piloten

EXTRA = {
 "emberland": dict(
   logo="emb-logo.png",
   proof=[("1936", "et av landets eldste malermesterfirma"), ("Miljøfyrtårn", "sertifisert"), ("6", "kåringer som Gasellebedrift, 2009 til 2019"), ("In4mo", "avtalepartner for forsikringsskader")],
   proof_note="Fra mmfe.no og Emberlands tidligere nettside.",
   case=dict(title="Kommunegården i Haugesund", text="Tre bygg fra 1920 med 54 leiligheter, kalt «De tusen hjem». Emberland blåste og malte fasadene på alle tre byggene for HAUBO, ferdig i 2022.", before="emb-kg-for.webp", after="emb-kg-etter.webp"),
   quote=[("Haubo har gode erfaringer med Malermester Emberland og kan anbefale dette firmaet på fremtidige jobber som skal utføres.", "Svein Åge Johnsen, Teknisk Haubo"), ("Gode erfaringer over flere år.", "Dag Einar Solberg, senterleder, Oasen Storsenter")],
   sources=[("mmfe.no", "https://www.mmfe.no/"), ("Emberlands tidligere nettside", "https://malermesterfirmaemberland.wordpress.com/"), ("Malerbloggen: Kommunegården", "https://malermesterfirmaemberland.wordpress.com/2022/09/14/kommunegarden-fra-kondemnert-til-ferdigstilling/"), ("Stillingsannonse på Finn", "https://www.finn.no/448341161"), ("Facebook", "https://www.facebook.com/emberland.as"), ("Instagram", "https://instagram.com/malermesterfirmaemberland")],
   credit="Bilder, logo, fakta og sitater er hentet fra mmfe.no, Emberlands tidligere nettside og Finn-annonse. Bildet av rommet i «Bolig og hytte» er et eksempelbilde fra Unsplash."),
 "alfa": dict(
   logo=None, proof=None, proof_note="", case=None, quote=None,
   sources=[("Enhetsregisteret og registeroppføringer (fant ingen nettside eller sosiale medier)", "https://w2.brreg.no/enhet/sok/detalj.jsp?orgnr=978685293")],
   credit="Eksempelbilder fra Unsplash. Vi fant ingen nettside eller sosiale medier for Alfa, så bilder og logo byttes med deres egne."),
 "mbt": dict(
   logo="mbt-logo.png",
   proof=[("40 år", "erfaring i faget"), ("Mesterbrev", "i tak og blikk"), ("Takstmann", "i eget firma"), ("Termo\u00adkamera", "og røyktest ved lekkasjesøk")],
   proof_note="Fra Mester Blikk og Tak.",
   case=None, quote=None,
   sources=[("mbt-as.no", "https://mbt-as.no/"), ("Facebook", "https://www.facebook.com/MesterBlikkOgTakAs")],
   credit="Bilder og logo er hentet fra Mester Blikk og Taks egen nettside. Bildet av rennen i mars-banneret er et eksempelbilde fra Unsplash."),
}

SWATCHES = [("Granitt", "#2F4B3A"), ("Havdis", "#5D7B8A"), ("Leire", "#A4573A"), ("Sand", "#C9B48E"), ("Natt", "#22283A")]

def signature(key, c):
    if c["signature"] == "swatch":
        chips = "".join(f'<button type="button" class="sw" style="--c:{h}" data-c="{h}" aria-pressed="{str(i==0).lower()}"><i></i>{n}</button>' for i, (n, h) in enumerate(SWATCHES))
        return f'<div class="swatches" role="group" aria-label="Prøv en farge på veggen">{chips}</div>'
    if c["signature"] == "year":
        months = ["jan","feb","mar","apr","mai","jun","jul","aug","sep","okt","nov","des"]
        cells = []
        for i, m in enumerate(months):
            cls = "k" if i in (0, 1, 2) else ("v" if i in (3, 9) else "")
            lab = {0: "Kontroll", 3: "Vårbesøk", 9: "Høstbesøk"}.get(i, "")
            cells.append(f'<li class="{cls}"><span>{m}</span><b>{lab}</b></li>')
        return f'''<section class="year"><div class="wrap"><h2>Når vi kommer i løpet av året</h2>
<p class="sub">Kontrollen i januar til mars gir grunnlaget for vedlikeholdsplanen. Rengjøringen i april og oktober holder sluk og renner åpne.</p>
<ol class="months">{"".join(cells)}</ol></div></section>'''
    return ""

def page(key, c):
    jh, jl = c["jan"]; mh, ml = c["mar"]
    facts = "".join(f"<li>{E(f)}</li>" for f in c["facts"])
    split = "".join(f'''<article class="half"><img src="../img/{img}" alt="" loading="lazy"><div class="txt"><h3>{E(h)}</h3><p>{E(t)}</p><a class="link" href="#skjema">{E(b)}</a></div></article>''' for h, t, img, b in c["split"])
    steps = "".join(f'<li data-floor="{i+1}"><b>{E(s)}</b></li>' for i, s in enumerate(c["steps"]))
    svc = ""
    if c["services"]:
        rows = "".join(f"<li><span>{E(h)}</span><em>{E(t)}</em></li>" for h, t in c["services"])
        svc = f'<section class="svc"><div class="wrap"><h2>Tjenester</h2><ul class="rows">{rows}</ul></div></section>'
    price = ""
    if key == "mbt":
        price = '''<section class="price"><div class="wrap"><h2>Pris</h2><div class="pp">
<div><h3>Befaring og skriftlig tilbud</h3><p class="amt">Gratis</p><p>Vi går over taket og gir dere et skriftlig tilbud, med fast pris eller enhetspriser.</p></div>
<div><h3>Takkontroll og rens</h3><p class="amt">Fra 3 000 kr eks. mva.</p><p>Endelig pris avhenger av takets størrelse, omfang og reiseavstand.</p></div>
<div><h3>Lekkasjesøk</h3><p class="amt">Etter avtale</p><p>Lekkasjesøk med røyktest eller termokamera faktureres etter avtale.</p></div></div></div></section>'''
    floor_ui = '<div class="lift" aria-hidden="true"><span class="arrow">▲</span><span id="fl">1</span></div>' if c["signature"] == "floors" else ""
    extra_field = '<label class="full">Antall oppganger eller bygg<input type="text" placeholder="For eksempel fire oppganger"></label>' if key == "alfa" else ""
    x = EXTRA[key]
    mark = f'<img class="logo" src="../img/{x["logo"]}" alt="{E(c["name"])}">' if x["logo"] else f'<span class="mark">{E(c["short"])}</span>'
    credit = x["credit"]
    proof = ""
    if x["proof"]:
        cells = "".join(f'<li><b>{E(n)}</b><span>{E(t)}</span></li>' for n, t in x["proof"])
        proof = f'<section class="proof"><div class="wrap"><ul>{cells}</ul><p class="pn">{E(x["proof_note"])}</p></div></section>'
    case = ""
    if x["case"]:
        k = x["case"]
        case = f'''<section id="referanser" class="case"><div class="wrap"><h2>{E(k["title"])}</h2><p class="sub">{E(k["text"])}</p>
<div class="ba"><figure><img src="../img/{k["before"]}" alt="Før"><figcaption>Før</figcaption></figure><figure><img src="../img/{k["after"]}" alt="Etter"><figcaption>Etter</figcaption></figure></div></div></section>'''
    quote = ""
    if x["quote"]:
        qs = x["quote"] if isinstance(x["quote"], list) else [x["quote"]]
        quote = '<section class="quote"><div class="wrap">' + "".join(f'<blockquote>«{E(q)}»</blockquote><p>{E(who)}</p>' for q, who in qs) + '</div></section>'
    srcs = "".join(f'<li><a href="{u}" rel="noopener">{E(t)}</a></li>' for t, u in x["sources"])
    sources = f'<section class="src"><div class="wrap"><h3>Kilder</h3><p>Dette utkastet bygger på det vi fant offentlig om selskapet:</p><ul>{srcs}</ul></div></section>'
    hero_sig = signature(key, c) if c["signature"] == "swatch" else ""
    after_split = signature(key, c) if c["signature"] == "year" else ""
    return f'''<!doctype html>
<html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">
<title>{E(c["short"])}: {E(jh)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="../rot.css">
<style>:root{{--f:{c["font"]};--ink:{c["ink"]};--paper:{c["paper"]};--a:{c["accent"]};--wall:{c["accent"]}}}</style>
</head><body class="t-{key}">
<p class="demo">Førsteutkast fra Elevate Marketing for Servicealliansen. Skjemaet sender ingenting. <a href="../">Til oversikten</a></p>
<header class="top"><div class="wrap">{mark}
<div class="mode" role="group" aria-label="Kampanje"><button type="button" data-m="jan" aria-pressed="true">Januar</button><button type="button" data-m="mar" aria-pressed="false">Mars</button></div>
<a class="call" href="#skjema">Ring oss</a></div></header>
<main>
<section class="hero" data-enter>
<div class="h-txt"><div class="in">
<h1 data-jan="{E(jh)}" data-mar="{E(mh)}">{E(jh)}</h1>
<p class="lead" data-jan="{E(jl)}" data-mar="{E(ml)}">{E(jl)}</p>
<a class="btn" href="#skjema">{E(c["cta"])}</a>
{hero_sig}
</div></div>
<div class="h-img"><img src="../img/{c["hero_img"]}" alt="" fetchpriority="high"></div>
</section>
<section class="facts"><div class="wrap"><ul>{facts}</ul></div></section>
{proof}
<section class="split"><div class="wrap two">{split}</div></section>
{case}{quote}{after_split}{svc}{price}
<section id="slik-jobber-vi" class="steps"><div class="wrap"><h2>Fra forespørsel til ferdig jobb</h2><ol>{steps}</ol></div></section>
<section id="skjema" class="form"><div class="wrap two">
<div><h2>{E(c["cta"])}</h2><p>{E(c.get("callback", "Vi ringer innen én arbeidsdag."))} Vi jobber i {E(c["region"])}.</p></div>
<form novalidate>
<label>Navn<input type="text" autocomplete="name"></label>
<label>Firma eller borettslag<input type="text"></label>
<label>Telefon<input type="tel" autocomplete="tel"></label>
<label>E-post<input type="email" autocomplete="email"></label>
<label class="full">Adresse eller område<input type="text"></label>
{extra_field}
<label class="full">Hva gjelder det?<textarea rows="3"></textarea></label>
<button class="btn full" type="submit">Send forespørsel</button>
<p class="ok full" role="status" hidden>Takk. I den ferdige siden går forespørselen rett til {E(c["short"])}. Her sendes ingenting.</p>
</form></div></section>
{sources}
</main>
{floor_ui}
<footer><div class="wrap"><p><b>{E(c["name"])}</b>, org.nr. {E(c["orgnr"])}. {E(c["contact"])}. Del av Servicealliansen.</p><p class="cred">{credit}</p></div></footer>
<script src="../rot.js"></script>
</body></html>
'''

CSS = r"""
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{font-family:var(--f),system-ui,sans-serif;color:var(--ink);background:var(--paper);font-size:18px;line-height:1.55;-webkit-font-smoothing:antialiased}
img{display:block;width:100%;height:100%;object-fit:cover}
.wrap{max-width:1240px;margin:0 auto;padding:0 28px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:28px}
.demo{background:var(--ink);color:var(--paper);font-size:13px;padding:8px 28px;text-align:center}.demo a{color:inherit}
.top{position:sticky;top:0;z-index:20;background:var(--paper);border-bottom:1px solid color-mix(in srgb,var(--ink) 14%,transparent)}
.top .wrap{display:flex;align-items:center;justify-content:space-between;height:64px;gap:16px}
.logo{height:40px;width:auto;object-fit:contain}
.mark{font-weight:800;font-size:21px;letter-spacing:-.02em}
.mode{display:flex;border:1.5px solid var(--ink);border-radius:999px;overflow:hidden}
.mode button{font:inherit;font-size:14px;font-weight:600;background:none;border:0;padding:6px 14px;cursor:pointer;color:var(--ink)}
.mode button[aria-pressed=true]{background:var(--ink);color:var(--paper)}
.call{color:var(--ink);font-weight:600;text-decoration:none;border-bottom:2px solid var(--a)}
.btn{display:inline-block;font:inherit;font-weight:700;font-size:17px;background:var(--a);color:#fff;border:0;padding:17px 28px;border-radius:4px;text-decoration:none;cursor:pointer;transition:transform .15s,filter .15s}
.btn:hover{filter:brightness(1.1);transform:translateY(-1px)}.btn:active{transform:translateY(1px)}
a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid var(--a);outline-offset:3px}
h1{font-weight:800;line-height:.98;letter-spacing:-.035em;font-size:clamp(44px,6.4vw,96px)}
h2{font-weight:800;line-height:1.02;letter-spacing:-.03em;font-size:clamp(32px,4vw,60px);margin-bottom:28px;max-width:18ch}
h3{font-weight:700;font-size:26px;line-height:1.15;letter-spacing:-.015em}
.sub{font-size:19px;max-width:52ch;opacity:.8;margin-top:-12px}
/* hero */
.hero{display:grid;grid-template-columns:1.05fr .95fr;min-height:calc(100svh - 100px)}
.h-txt{background:var(--wall);color:#fff;display:flex;align-items:flex-end;transition:background .5s}
.h-txt .in{padding:64px 56px 56px max(28px,calc((100vw - 1240px)/2 + 28px))}
.lead{font-size:20px;max-width:40ch;margin:26px 0 34px;opacity:.92}
.hero .btn{background:#fff;color:var(--ink)}
.h-img{position:relative;overflow:hidden;min-height:420px}
[data-enter] h1,[data-enter] .lead,[data-enter] .btn{animation:up .9s cubic-bezier(.2,.8,.2,1) both}
[data-enter] .lead{animation-delay:.12s}[data-enter] .btn{animation-delay:.22s}
[data-enter] .h-img img{animation:zoom 1.6s cubic-bezier(.2,.8,.2,1) both}
@keyframes up{from{opacity:0;transform:translateY(28px)}}@keyframes zoom{from{transform:scale(1.08)}}
/* swatches (Emberland) */
.swatches{display:flex;flex-wrap:wrap;gap:8px;margin-top:40px}
.sw{font:inherit;font-size:14px;color:#fff;background:rgba(255,255,255,.12);border:1.5px solid rgba(255,255,255,.35);border-radius:999px;padding:6px 14px 6px 6px;display:flex;align-items:center;gap:8px;cursor:pointer}
.sw i{width:22px;height:22px;border-radius:50%;background:var(--c);border:2px solid #fff}
.sw[aria-pressed=true]{background:#fff;color:var(--ink)}
/* facts */
.facts{border-bottom:1px solid color-mix(in srgb,var(--ink) 14%,transparent)}
.facts ul{list-style:none;display:grid;grid-template-columns:repeat(3,1fr)}
.facts li{padding:30px 24px 30px 0;font-size:20px;font-weight:600;line-height:1.3}
.facts li+li{padding-left:24px;border-left:1px solid color-mix(in srgb,var(--ink) 14%,transparent)}
/* split */
.split{padding:96px 0}
.half{display:flex;flex-direction:column;gap:22px}
.half img{aspect-ratio:4/5;height:auto;border-radius:2px;transition:transform .6s}
.half:hover img{transform:scale(1.02)}
.half{overflow:hidden}
.half p{font-size:18px;max-width:42ch;margin:10px 0 16px;opacity:.85}
.link{color:var(--ink);font-weight:700;text-decoration:none;background:linear-gradient(var(--a),var(--a)) 0 100%/100% 2px no-repeat;padding-bottom:3px;transition:background-size .25s}
.link:hover{background-size:0 2px;background-position:100% 100%}
/* services rows */
.svc{padding:0 0 96px}
.rows{list-style:none;border-top:2px solid var(--ink)}
.rows li{display:grid;grid-template-columns:1fr 1.2fr;align-items:baseline;padding:26px 0;border-bottom:1px solid color-mix(in srgb,var(--ink) 18%,transparent)}
.rows span{font-size:clamp(40px,6vw,88px);font-weight:800;letter-spacing:-.04em;line-height:1}
.rows em{font-style:normal;font-size:20px;opacity:.8}
/* year (MBT) */
.year{background:var(--ink);color:var(--paper);padding:96px 0}
.months{list-style:none;display:grid;grid-template-columns:repeat(12,1fr);gap:4px;margin-top:48px}
.months li{height:200px;background:rgba(255,255,255,.06);display:flex;flex-direction:column;justify-content:space-between;padding:12px 8px;font-size:14px}
.months li.k{background:color-mix(in srgb,var(--a) 70%,#fff 0%)}
.months li.v{background:#fff;color:var(--ink)}
.months b{font-size:14px;line-height:1.2}
/* price (MBT) */
.price{padding:96px 0}
.pp{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));border-top:2px solid var(--ink)}
.pp>div{padding:32px 32px 32px 0}.pp>div+div{padding-left:32px;border-left:1px solid color-mix(in srgb,var(--ink) 18%,transparent)}
.amt{font-size:30px;font-weight:700;color:var(--a);margin:14px 0 6px}
/* steps */
.steps{padding:96px 0;background:color-mix(in srgb,var(--a) 9%,var(--paper))}
.steps ol{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);counter-reset:s;border-top:2px solid var(--ink)}
.steps li{counter-increment:s;padding:22px 20px 0 0;font-size:20px}
.steps li::before{content:counter(s);display:block;font-size:64px;font-weight:800;color:var(--a);line-height:1;margin-bottom:14px;letter-spacing:-.04em}
/* form */
.form{background:var(--ink);color:var(--paper);padding:96px 0}
.form h2{color:#fff}.form p{opacity:.8;max-width:36ch}
form{display:grid;grid-template-columns:1fr 1fr;gap:16px}
form .full{grid-column:1/-1}
label{display:flex;flex-direction:column;gap:6px;font-size:15px;font-weight:600}
input,textarea{font:inherit;font-weight:400;padding:14px;border:0;border-radius:3px;background:#fff;color:var(--ink)}
.form .btn{background:var(--a)}
.ok{background:var(--paper);color:var(--ink);padding:16px;border-radius:3px;font-weight:600}
footer{padding:28px 0;font-size:14px;opacity:.75}footer .cred{margin-top:4px}
/* floor indicator (Alfa) */
.lift{position:fixed;right:22px;bottom:22px;z-index:30;background:#0d0d0d;color:#ff5a3c;font-family:'Archivo';font-weight:800;font-size:38px;width:76px;height:76px;display:flex;align-items:center;justify-content:center;gap:4px;border-radius:6px;box-shadow:0 6px 20px rgba(0,0,0,.3);font-variant-numeric:tabular-nums}
.lift .arrow{font-size:14px}
.t-alfa h1,.t-alfa h2,.t-alfa .rows span{font-stretch:75%;letter-spacing:-.01em}
.t-alfa .steps li::before{content:counter(s) ". etg";font-size:44px}
@media(max-width:900px){.hero,.two,.pp{grid-template-columns:1fr}.h-img{order:-1;min-height:46vh}.h-txt .in{padding:40px 24px}.facts ul{grid-template-columns:1fr}.facts li+li{border-left:0;padding-left:0;border-top:1px solid color-mix(in srgb,var(--ink) 14%,transparent)}.steps ol{grid-template-columns:1fr 1fr;gap:20px}.rows li{grid-template-columns:1fr}.months{grid-template-columns:repeat(6,1fr)}.months li{height:110px}.pp>div+div{border-left:0;padding-left:0}form{grid-template-columns:1fr}.mode button{padding:6px 10px}}
@media(max-width:600px){.h-img{max-height:44vh;min-height:44vh}.top .wrap{height:58px;gap:10px;padding:0 16px}.mark{font-size:17px;white-space:nowrap}.logo{height:30px}.call{display:none}.mode button{font-size:13px;padding:5px 10px}.lift{width:56px;height:56px;font-size:26px;right:12px;bottom:12px}.wrap{padding:0 18px}.split{padding:64px 0}.steps,.form,.year,.price{padding:64px 0}}

.proof{padding:72px 0;background:var(--ink);color:var(--paper)}
.proof ul{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.proof b{display:block;overflow-wrap:anywhere;font-size:clamp(30px,3.6vw,52px);font-weight:800;letter-spacing:-.04em;line-height:1;color:#fff}
.proof span{display:block;margin-top:10px;font-size:16px;opacity:.8;max-width:20ch}
.pn{font-size:13px;opacity:.6;margin-top:28px}
.case{padding:96px 0}
.ba{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:32px}
.ba figure{position:relative;overflow:hidden}.ba img{aspect-ratio:3/2;height:auto}
.ba figcaption{position:absolute;left:14px;top:14px;background:var(--ink);color:#fff;font-weight:700;font-size:14px;padding:5px 12px;border-radius:3px}
.quote{padding:88px 0;margin-bottom:72px;background:color-mix(in srgb,var(--a) 10%,var(--paper))}
.quote blockquote{font-size:clamp(24px,3vw,38px);font-weight:600;line-height:1.25;letter-spacing:-.015em;max-width:30ch}
.quote p{margin-top:20px;font-size:16px;opacity:.75}.quote p+blockquote{margin-top:48px}
.src{padding:48px 0;font-size:15px}.src h3{font-size:18px;margin-bottom:8px}.src ul{margin-top:8px;padding-left:18px}.src a{color:var(--ink)}
@media(max-width:900px){.proof ul{grid-template-columns:1fr 1fr}.ba{grid-template-columns:1fr}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
"""

JS = r"""
document.querySelectorAll('.mode button').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('.mode button').forEach(x=>x.setAttribute('aria-pressed',x===b));
 document.querySelectorAll('[data-jan]').forEach(el=>el.textContent=el.dataset[b.dataset.m]);
}));
if(new URLSearchParams(location.search).get('m')==='mar')document.querySelector('[data-m=mar]').click();
document.querySelectorAll('.sw').forEach(b=>b.addEventListener('click',()=>{
 document.documentElement.style.setProperty('--wall',b.dataset.c);
 document.querySelectorAll('.sw').forEach(x=>x.setAttribute('aria-pressed',x===b));
}));
const fl=document.getElementById('fl');
if(fl){const secs=[...document.querySelectorAll('main section')];
 const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)fl.textContent=secs.indexOf(e.target)+1;}),{rootMargin:'-45% 0px -50% 0px'});
 secs.forEach(s=>io.observe(s));}
const f=document.querySelector('form');if(f&&!document.getElementById('rot-form'))f.addEventListener('submit',e=>{e.preventDefault();f.querySelector('.ok').hidden=false;});
"""

# ---------- banners ----------
BANNERS = {
 "emberland": [("a", "Maling og tapet i januar", "Malermester i Haugesund siden 1936", "emb-mural.webp"),
               ("b", "Lokalet klart før ny leietaker", "Maling, tapet og gulv for næringslokaler", "emb-sparebank.webp"),
               ("c", "Maling, tapet og gulv før våren", "For bolig og hytte", "ph-e7.webp")],
 "alfa":      [("a", "Maling av trappeoppganger i vinter", "Gratis befaring for styret", "ph-s3.webp"),
               ("b", "Fasademaling 2027: befaring nå", "Oppstart rundt påske", "ph-o1.webp")],
 "mbt":       [("a", "Taktekking, membran og blikk", "Gratis befaring for borettslag, sameier og næringsbygg", "mbt-membran.webp"),
               ("b", "Lekkasje? Vi finner årsaken", "Termokamera og røyktest. 40 års erfaring i faget", "mbt-snotak.webp")],
}
SIZES = {"1x1": (1080, 1080), "4x5": (1080, 1350), "9x16": (1080, 1920)}

def banner_html(c, head, sub, img, w, h):
    tall = h > 1500
    pad = 80 if not tall else 96
    band = 0.42 if not tall else 0.34
    return f'''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}">
<style>*{{margin:0;box-sizing:border-box}}body{{width:{w}px;height:{h}px;position:relative;overflow:hidden;font-family:{c["font"]},sans-serif;background:{c["accent"]}}}
.ph{{position:absolute;left:0;right:0;top:0;height:{(1-band)*100}%;background:url({(OUT/"img"/img).as_uri()}) center/cover}}
.band{{position:absolute;left:0;right:0;bottom:0;height:{band*100+0.5}%;background:{c["accent"]};color:#fff;padding:{pad}px;display:flex;flex-direction:column;justify-content:{'center' if not tall else 'flex-start'}}}
h1{{font-size:{int(w*0.088)}px;line-height:.98;letter-spacing:-.035em;font-weight:800;{'font-stretch:75%;letter-spacing:-.01em;' if 'Archivo' in c["font"] else ''}}}
p{{font-size:{int(w*0.033)}px;margin-top:22px;opacity:.9;font-weight:500}}
.m{{position:absolute;right:{pad}px;bottom:{pad}px;font-weight:800;font-size:30px;letter-spacing:-.02em}}
</style></head><body><div class="ph"></div><div class="band"><h1>{E(head)}</h1><p>{E(sub)}</p></div><div class="m" style="color:#fff">{E(c["short"])}</div></body></html>'''

GOOGLE = {
 "emberland": [("Maler i Haugesund | Innvendig maling i vinter | Be om gratis befaring", "Ledig kapasitet innendørs januar til mars. Maling, tapet og gulv på Haugalandet.")],
 "alfa": [("Maling av trappeoppganger | For borettslag og sameier | Gratis befaring for styret", "Vi maler trappeoppganger og fellesarealer i vinter. Gratis befaring for styret."),
          ("Fasademaling 2027 | Planlegg fasaden nå | Oppstart rundt påske", "Få befaring og tilbud nå, så er dere sikret plass før fasadesesongen.")],
 "mbt": [("Taktekking i Buskerud | Membran på flate tak | Gratis befaring og tilbud", "Taktekking, membran og blikkenslagerarbeid for næringsbygg, borettslag og sameier."),
         ("Lekkasje? Vi finner årsaken | Taktekker og blikkenslager | 40 års erfaring i faget", "Lekkasje? Vi finner årsaken med termokamera og røyktest før vi reparerer.")],
}
DOMAIN = {"emberland": "mmfe.no", "alfa": "alfamaler.no", "mbt": "mbt-as.no"}

def showcase():
    blocks = []
    for key, c in ((k, C[k]) for k in PILOT):
        ban = "".join(f'<a class="bn" href="img/{key}-{v}-4x5.webp"><img loading="lazy" src="img/{key}-{v}-4x5.webp" alt="{E(h)}" width="1080" height="1350"></a>' for v, h, s, i in BANNERS[key])
        fmts = " ".join(f'<a href="img/{key}-{v}-9x16.webp">story {v.upper()}</a>' for v, *_ in BANNERS[key])
        g = "".join(f'<div class="g"><small>Sponset, {DOMAIN[key]}</small><b>{E(h)}</b><span>{E(d)}</span></div>' for h, d in GOOGLE[key])
        blocks.append(f'''<section class="co" style="--a:{c["accent"]};--f:{c["font"]}"><div class="wrap">
<div class="head"><h2>{E(c["short"])}</h2><p>{E(c["area"])}</p><div class="go"><a class="btn" href="{key}/">Se landingssiden</a><a class="lnk" href="{key}/?m=mar">Mars-versjonen</a></div></div>
<div class="ban">{ban}</div><p class="fm">Også i 1:1 og 9:16: {fmts}</p>
<div class="gg">{g}</div></div></section>''')
    return f'''<!doctype html>
<html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">
<title>Kampanjeutkast for ROT-selskapene, januar og mars 2027</title>
<link rel="stylesheet" href="{FONTS}">
<style>*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:'Instrument Sans',sans-serif;background:#F1F0EC;color:#16181B;line-height:1.55;font-size:17px}}
.wrap{{max-width:1240px;margin:0 auto;padding:0 28px}}
.top{{padding:88px 0 56px}}.top h1{{font-size:clamp(40px,5.6vw,84px);line-height:1;letter-spacing:-.035em;font-weight:700;max-width:20ch}}.top p{{max-width:58ch;margin-top:24px;font-size:19px;opacity:.8}}.top a{{color:inherit}}
.co{{padding:64px 0;border-top:2px solid #16181B}}.head{{display:grid;grid-template-columns:1fr auto;align-items:end;gap:10px 24px;margin-bottom:28px}}
.head h2{{font-family:var(--f);font-weight:800;font-size:clamp(36px,4.6vw,64px);letter-spacing:-.03em;line-height:1}}.head p{{grid-row:2;opacity:.7}}.go{{grid-row:1/3;grid-column:2;display:flex;gap:18px;align-items:center}}
.btn{{background:var(--a);color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:4px}}.lnk{{color:inherit;font-weight:600}}
.ban{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}.bn img{{width:100%;height:auto;display:block;transition:transform .4s}}.bn{{overflow:hidden}}.bn:hover img{{transform:scale(1.02)}}
.fm{{font-size:14px;margin:12px 0 24px;opacity:.7}}.fm a{{color:inherit}}
.gg{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}}.g{{background:#fff;padding:18px 20px;font-family:Arial,sans-serif;display:flex;flex-direction:column;gap:4px}}.g small{{color:#202124}}.g b{{color:#1a0dab;font-weight:400;font-size:19px}}.g span{{color:#4d5156;font-size:14px}}
.src{{padding-top:56px;font-size:15px}}.src h3{{font-size:20px;margin-bottom:10px}}.src ul{{padding-left:18px;line-height:1.7}}.src a{{color:inherit}}
.end{{padding:48px 0 80px;opacity:.7;font-size:15px}}
@media(max-width:800px){{.ban,.gg{{grid-template-columns:1fr 1fr}}.head{{grid-template-columns:1fr}}.go{{grid-row:auto;grid-column:auto}}}}</style></head><body>
<header class="top"><div class="wrap"><h1>Pilotkampanje for Emberland og Mester Blikk og Tak</h1>
<p>Førsteutkast til januar- og mars-kampanjene, laget ut fra markedsplanene datert 24. november. Under finner dere landingsside, bannere og søkeannonser for hvert selskap. Sidene bygger på samme oppsett, så mars-kampanjen kan settes opp raskt når januar er ferdig. Begge vises med egne bilder, logo og fakta vi har funnet på nett, og kildene står nederst. Ingenting er publisert.</p>
<p><a href="../">Det første eksempelet: eiendomsdrift i Bergen</a></p></div></header>
{"".join(blocks)}
<section class="wrap src"><h3>Kilder</h3><ul>{"".join(f'<li><b>{E(C[k]["name"])}:</b> ' + ", ".join(f'<a href="{u}" rel="noopener">{E(t)}</a>' for t, u in EXTRA[k]["sources"]) + '</li>' for k in PILOT)}</ul><p>Bilder merket som eksempelbilder er fra Unsplash.</p></section>
<p class="end wrap">Maler- og Entreprenøravdelingen i Servicealliansen legges til når planen er klar.</p>
</body></html>'''


# ---- production pages (python3 scripts/demo/servicealliansen-rot.py --prod) -------------------
# Same page as the demo, but the form is the real one: step by step, posting to /api/rot-lead
# (netlify/functions/rot-lead). Written to public/kampanje/<key>/, outside the demo folder, because
# the demo guard forbids network code there. Images and CSS are read from the demo folder.
def _kundetyper():
    # Read from g/_rot/core.mjs so the page and the server offer the same choices.
    out = subprocess.run(["node", "-e", "import('" + (ROOT / "g/_rot/core.mjs").as_uri() + "').then(m=>console.log(JSON.stringify(m.KUNDETYPER)))"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)

PROD_OUT = ROOT / "public/kampanje"
ASSETS = "/demo/servicealliansen-nvuhbu/rot/"

def core_js():
    src = (ROOT / "g/_rot/core.mjs").read_text(encoding="utf-8")
    src = re.sub(r"^export (const|function) ", r"\1 ", src, flags=re.M)
    names = re.findall(r"^(?:const|function) (\w+)", src, flags=re.M)
    return "var ROTCORE=(function(){" + src + "\nreturn {" + ",".join(names) + "};})();"

def prod_form(key, c):
    from html import escape as H
    types = "".join(f'<label class="rf-opt"><input type="radio" name="kundetype" value="{v}" required> {H(t)}</label>' for v, t in _kundetyper()[key])
    antall = '<label>Antall oppganger eller bygg (valgfritt)<input type="text" name="antall" placeholder="For eksempel fire oppganger"></label>' if key == "alfa" else ""
    def err(n): return f'<p class="rf-e" data-err="{n}" hidden></p>'
    return f'''<form id="rot-form" action="/api/rot-lead" method="post" novalidate>
<input type="hidden" name="selskap" value="{key}"><input type="hidden" name="kampanje" value="jan27">
<div class="rf-hp" aria-hidden="true"><label>Nettside<input type="text" name="nettside" tabindex="-1" autocomplete="off"></label></div>
<fieldset class="rf-step full" data-step="type"><legend>Hva slags bygg gjelder det?</legend><div class="rf-opts">{types}</div>{err("kundetype")}</fieldset>
<fieldset class="rf-step full" data-step="job"><legend>Hva gjelder det?</legend><label>Kort beskrivelse<textarea name="beskrivelse" rows="3" required></textarea></label>{antall}{err("beskrivelse")}</fieldset>
<fieldset class="rf-step full" data-step="where"><legend>Hvor er bygget?</legend><label>Adresse eller sted<input type="text" name="adresse" autocomplete="street-address" required></label>{err("adresse")}<label>Firma eller borettslag (valgfritt)<input type="text" name="firma" autocomplete="organization"></label></fieldset>
<fieldset class="rf-step full" data-step="who"><legend>Hvem kan vi ringe?</legend><label>Navn<input type="text" name="navn" autocomplete="name" required></label>{err("navn")}<label>Telefon<input type="tel" name="telefon" autocomplete="tel" required></label>{err("telefon")}<label>E-post<input type="email" name="epost" autocomplete="email" required></label>{err("epost")}</fieldset>
<button class="btn full rf-send" type="submit">Send forespørsel</button>
<p class="rf-status full" role="status" aria-live="polite" hidden></p>
<p class="rf-err full" role="alert" hidden>Forespørselen ble ikke sendt. Svarene dine står fortsatt her, prøv igjen, eller ring oss.</p>
<p class="rf-pv full">Vi bruker opplysningene bare til å svare på forespørselen. <a href="personvern/">Personvern</a></p>
</form>'''

PROD_CSS = """<style>
#rot-form [hidden]{display:none!important}
#rot-form fieldset{border:0;padding:0;margin:0;display:grid;gap:14px}
#rot-form legend{font-size:22px;font-weight:700;margin-bottom:6px;color:#fff}
.rf-opts{display:grid;gap:10px}.rf-opt{display:flex!important;flex-direction:row!important;text-align:left;gap:12px;align-items:center;background:rgba(255,255,255,.08);padding:14px 16px;border-radius:3px;cursor:pointer;font-weight:600}
.rf-opt:has(input:checked){background:var(--a)}
.rf-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.rf-e{color:#FFB4A8;font-weight:600;font-size:15px;margin-top:-6px}
.rf-err{background:#FFE3DE;color:#5A1208;padding:14px 16px;border-radius:3px;font-weight:600}
.rf-status{font-weight:600;font-size:18px}
.rf-pv{font-size:13px;opacity:.7}.rf-pv a{color:inherit}
.rf-prog{grid-column:1/-1;display:grid;grid-template-columns:auto 1fr;gap:8px 16px;align-items:center}
.rf-back{background:none;border:0;color:inherit;font:inherit;text-decoration:underline;cursor:pointer;padding:0}
.rf-count{justify-self:end;font-size:14px;opacity:.75}.rf-back[hidden]+.rf-count{grid-column:1/-1}
.rf-bar{grid-column:1/-1;height:4px;background:rgba(255,255,255,.15)}.rf-bar i{display:block;height:100%;width:25%;background:var(--a);transition:width .25s}
#rot-form.is-steps{grid-template-columns:1fr}
@media(prefers-reduced-motion:reduce){.rf-bar i{transition:none}}
</style>"""

def personvern(key, c):
    from html import escape as H
    n = H(c["name"])
    return f"""<!doctype html><html lang="nb"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Personvern, {H(c["short"])}</title>
<style>body{{font-family:system-ui,sans-serif;max-width:40em;margin:0 auto;padding:48px 20px;line-height:1.6;color:#16181B;background:#F6F4EF}}h1{{font-size:32px;line-height:1.1}}h2{{font-size:19px;margin-top:2em}}a{{color:inherit}}</style></head><body>
<p><a href="../">Tilbake til siden</a></p>
<h1>Personvern</h1>
<p>Gjelder skjemaet på denne kampanjesiden. Sist oppdatert {PV_DATE}.</p>
<h2>Hvem som er ansvarlig</h2>
<p>{n}, org.nr. {H(c["orgnr"])}, er behandlingsansvarlig for opplysningene du sender inn. Elevate Marketing (EngeCo AS, org.nr. 924 490 926) drifter siden og annonsene på vegne av {n} og behandler opplysningene etter avtale med dem.</p>
<h2>Hva vi samler inn</h2>
<p>Det du skriver i skjemaet: navn, telefon, e-post, adresse eller sted, firma eller borettslag og hva forespørselen gjelder. I tillegg hvilken annonse eller lenke du kom fra (for eksempel utm-merking eller annonse-ID), slik at vi ser hvilke annonser som gir henvendelser.</p>
<h2>Hvorfor</h2>
<p>For å kontakte deg om forespørselen, gjøre befaring og gi tilbud. Grunnlaget er at du ber om det (personvernforordningen artikkel 6 nr. 1 bokstav b). Opplysningene brukes ikke til nyhetsbrev eller annen markedsføring uten at du sier ja til det.</p>
<h2>Hvem som får se opplysningene</h2>
<p>{n} og Elevate Marketing. Disse tjenestene brukes til å ta imot og lagre forespørselen: Netlify (drift av siden og lagring), Zapier og Microsoft (e-post med forespørselen), Google (oversikt over forespørsler). Noen av dem kan behandle data utenfor EØS. Det skjer da med EUs standardavtaler eller tilsvarende grunnlag.</p>
<h2>Hvor lenge</h2>
<p>Forespørselen slettes hos Elevate Marketing etter 12 måneder. Blir det et oppdrag, oppbevarer {n} opplysningene så lenge regnskaps- og avtaleforhold krever det.</p>
<h2>Informasjonskapsler</h2>
<p>Siden bruker informasjonskapsler fra Google og Meta for å måle annonsene bare hvis du sier ja til det. Uten samtykke brukes bare det som trengs for at siden og skjemaet skal virke.</p>
<h2>Dine rettigheter</h2>
<p>Du kan be om innsyn, retting eller sletting, og protestere mot behandlingen. Skriv til {H(c["contact_email"]) if c.get("contact_email") else "post@elevatemarketing.no"}. Du kan også klage til Datatilsynet (datatilsynet.no).</p>
</body></html>"""

PV_DATE = "11. desember 2026"

# Ad tracking per company. Empty until the company's own Google Ads and Meta accounts exist:
# fill in the IDs and rebuild with --prod. With no IDs the page loads no tags and shows no banner.
TRACKING = {
    "emberland": {"gads": "", "gads_label": "", "pixel": "", "ga4": "G-0R2FSMFJ2X"},
    "mbt": {"gads": "AW-18640542056", "gads_label": "lo1hCJ7dus4dEOiywLhF", "pixel": "1896680368184428", "ga4": "G-C119PVB1XJ"},
}

def tracking_html(key):
    t = TRACKING.get(key) or {}
    if not (t.get("gads") or t.get("pixel") or t.get("ga4")):
        return ""
    cfg = json.dumps(t)
    return """<div id="ck" hidden style="position:fixed;left:12px;right:12px;bottom:12px;z-index:50;max-width:34em;margin:0 auto;background:#16181B;color:#fff;padding:14px 16px;border-radius:10px;font:15px/1.45 system-ui,sans-serif">
<p style="margin:0 0 10px">Vi bruker informasjonskapsler fra Google og Meta for å måle hvilke annonser som virker. <a href="personvern/" style="color:#fff">Les mer</a></p>
<button type="button" data-ck="yes" style="font:inherit;padding:8px 14px;margin-right:8px;border:0;border-radius:6px;background:#fff;color:#16181B">Godta</button><button type="button" data-ck="no" style="font:inherit;padding:8px 14px;border:1px solid #fff;border-radius:6px;background:none;color:#fff">Bare nødvendige</button></div>
<script>(function(){var T=""" + cfg + """,K="rot_ck",el=document.getElementById("ck");
window.dataLayer=window.dataLayer||[];
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function set(v){try{localStorage.setItem(K,v)}catch(e){}}
function load(){
 if(T.gads||T.ga4){var s=document.createElement("script");s.async=1;s.src="https://www.googletagmanager.com/gtag/js?id="+(T.gads||T.ga4);document.head.appendChild(s);
  window.gtag=function(){dataLayer.push(arguments)};gtag("js",new Date());if(T.gads)gtag("config",T.gads);if(T.ga4)gtag("config",T.ga4);}
 if(T.pixel){!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");fbq("init",T.pixel);fbq("track","PageView");}
 var p=dataLayer.push;dataLayer.push=function(o){if(o&&o.event==="rot_lead"){if(window.gtag&&T.gads_label)gtag("event","conversion",{send_to:T.gads+"/"+T.gads_label});if(window.gtag&&T.ga4)gtag("event","generate_lead",{send_to:T.ga4});if(window.fbq)fbq("track","Lead");}return p.apply(dataLayer,arguments)};
}
var c=get();if(c==="yes")load();else if(c!=="no")el.hidden=false;
el.addEventListener("click",function(e){var v=e.target.getAttribute("data-ck");if(!v)return;set(v);el.hidden=true;if(v==="yes")load();});
})();</script>"""

def prod_page(key, c):
    html = page(key, c)
    html = re.sub(r"<form novalidate>.*?</form>", lambda m: prod_form(key, c), html, flags=re.S)
    html = html.replace('href="../rot.css"', f'href="{ASSETS}rot.css"').replace('../img/', f'{ASSETS}img/')
    html = html.replace("</head>", PROD_CSS + "</head>", 1)
    # Demo chrome does not belong on the live page: the draft notice and the January/March switch.
    html = re.sub(r'<p class="demo">.*?</p>', '', html, flags=re.S)
    html = re.sub(r'<div class="mode" role="group".*?</div>', '', html, flags=re.S)
    form_js = (ROOT / "g/_rot/form.js").read_text(encoding="utf-8")
    cfg = json.dumps({"company": key, "campaign": "jan27"})
    html = html.replace('<script src="../rot.js"></script>',
        f'<script src="{ASSETS}rot.js"></script>\n<script>{core_js()}\nvar ROTCFG={cfg};\n{form_js}</script>')
    html = html.replace("</body>", tracking_html(key) + "</body>", 1)
    return html

def main_prod():
    for key, c in ((k, C[k]) for k in PILOT):
        d = PROD_OUT / key; d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(prod_page(key, c), encoding="utf-8")
        (d / "personvern").mkdir(exist_ok=True)
        (d / "personvern" / "index.html").write_text(personvern(key, c), encoding="utf-8")
    print("prod pages:", ", ".join(PILOT))

def main():
    for key, c in C.items():
        d = OUT / key; d.mkdir(parents=True, exist_ok=True)
        # The demo copy must carry no NOK amounts (scripts/check-demo.mjs); prices stay on the live page.
        html = page(key, c).replace("Fra 3 000 kr eks. mva.", "Pris oppgis ved befaring.")
        (d / "index.html").write_text(html, encoding="utf-8")
    (OUT / "rot.css").write_text(CSS, encoding="utf-8")
    (OUT / "rot.js").write_text(JS, encoding="utf-8")
    (OUT / "index.html").write_text(showcase(), encoding="utf-8")
    tmp = ROOT / "scripts/demo/.rot-banners"; tmp.mkdir(exist_ok=True)
    jobs = []
    for key, c in C.items():
        for v, h, s, img in BANNERS[key]:
            for name, (w, hh) in SIZES.items():
                f = tmp / f"{key}-{v}-{name}.html"
                f.write_text(banner_html(c, h, s, img, w, hh), encoding="utf-8")
                jobs.append({"html": str(f), "out": str(OUT / "img" / f"{key}-{v}-{name}.png"), "w": w, "h": hh})
    (tmp / "jobs.json").write_text(json.dumps(jobs))
    print(len(jobs), "banner jobs")

if __name__ == "__main__":
    main_prod() if "--prod" in sys.argv else main()
