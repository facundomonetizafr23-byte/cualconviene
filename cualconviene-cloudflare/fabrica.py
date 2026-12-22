#!/usr/bin/env python3
"""Uso: python3 fabrica.py   (lee paginas/*.txt y actualiza sitio/)"""
import glob, html, os, re, sys

from fabrica_config import DOMINIO
SIMS = {"deudas": ("deudas-o-invertir", "Pagar deudas o invertir"),
        "casa": ("alquilar-o-comprar", "Alquilar o comprar"),
        "cuotas": ("contado-o-cuotas", "Contado o cuotas")}

def leer(ruta):
    cab, sep, cuerpo = open(ruta, encoding="utf-8").read().partition("\n---\n")
    d = dict(l.split(":", 1) for l in cab.splitlines() if ":" in l)
    d = {k.strip(): v.strip() for k, v in d.items()}
    d["cuerpo"] = cuerpo.strip()
    d["slug"] = os.path.splitext(os.path.basename(ruta))[0]
    return d

def revisar(p, titulos):
    e = []
    if not p.get("titulo"): e.append("falta el título")
    elif p["titulo"] in titulos: e.append("título repetido")
    if not 50 <= len(p.get("descripcion", "")) <= 160: e.append("la descripción debe tener 50 a 160 caracteres")
    if len(p["cuerpo"].split()) < 150: e.append("texto muy corto (menos de 150 palabras)")
    if p.get("simulador") not in SIMS: e.append("simulador debe ser: " + ", ".join(SIMS))
    if not re.fullmatch(r"[a-z0-9-]+", p["slug"]) or p["slug"] in ["index", "acerca", "privacidad"] + [s[0] for s in SIMS.values()]:
        e.append("nombre de archivo no válido o reservado")
    return e

def bloque(t):
    t = html.escape(t.strip())
    return f"<h2>{t[3:]}</h2>" if t.startswith("## ") else f"<p>{t}</p>"

# Si cambiaste DOMINIO, lo reemplaza en las páginas ya creadas
anterior = re.search(r'rel="canonical" href="([^"]+)"', open("sitio/index.html", encoding="utf-8").read()).group(1)
if anterior != DOMINIO:
    for f in glob.glob("sitio/*.html") + ["sitio/robots.txt"]:
        t = open(f, encoding="utf-8").read().replace(anterior, DOMINIO)
        open(f, "w", encoding="utf-8").write(t)

base = open("sitio/index.html", encoding="utf-8").read()
cabeza = base.split("<title>")[0]
header = "<header>" + base.split("<header>")[1].split("</header>")[0] + "</header>"
footer = "<footer>" + base.split("<footer>")[1].split("</footer>")[0] + "</footer>"
hechas, titulos, fallas = [], set(), 0

import json, datetime
def nav_html(actual):
    return "<nav>"+"".join(f'<a href="{s}.html"'+(' aria-current="page"' if s==actual else '')+f'>{n}</a>' for s,n in SIMS.values())+"</nav>"

def selector():
    P = json.load(open("datos/paises.json", encoding="utf-8"))
    hoy = datetime.date.today()
    for n, p in P.items():
        if not p: print("Sin dato:", n); continue
        a, m = map(int, p["periodo"].split("-"))
        if (hoy.year - a) * 12 + hoy.month - m > 2: print("DATO VIEJO:", n, p["periodo"])
    return "<script>const PAISES=" + json.dumps(P, ensure_ascii=False).replace("<", "") + """;
(()=>{const b=document.createElement("div");b.innerHTML='<label for="pais">País (carga la última inflación anual guardada)</label><select id="pais"><option value="">Elegí un país</option>'+Object.keys(PAISES).map(n=>'<option>'+n+'</option>').join("")+'</select><p id="fuente"></p>';
const f=document.getElementById("f");f.before(b);
document.getElementById("pais").onchange=e=>{const p=PAISES[e.target.value]||{},t=document.getElementById("fuente"),i=document.getElementById("i");
if(p.inflacion===undefined){i.value="";f.dispatchEvent(new Event("input"));t.textContent=e.target.value?"No tenemos un dato verificado: escribí la inflación a mano.":"";return}
i.value=p.inflacion;f.dispatchEvent(new Event("input"));
t.innerHTML='Interanual a '+p.periodo.split("-").reverse().join("/")+'. <a href="'+p.fuente+'">Fuente</a>. Usarlo a varios años es solo un supuesto.'};})();</script>"""

for ruta in sorted(glob.glob("simuladores/*.sim")):
    meta, _, codigo = open(ruta, encoding="utf-8").read().partition("\n---\n")
    slug = os.path.splitext(os.path.basename(ruta))[0]
    try:
        m = json.loads(meta); assert m["campos"] and "return" in codigo and re.fullmatch(r"[a-z0-9-]+", slug) and slug not in ["index","acerca","privacidad","404"]+[v[0] for v in SIMS.values()]
        t, d = html.escape(m["titulo"]), html.escape(m["descripcion"])
        SIMS[m["id"]] = (slug, m["nombre"])
    except Exception as e:
        print("NO publicado:", ruta, "-> revisá el formato:", repr(e)); continue
    ld = json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":m["nombre"],"url":DOMINIO+slug+".html","applicationCategory":"FinanceApplication"}, ensure_ascii=False)
    datos = json.dumps({"campos": m["campos"]}, ensure_ascii=False)
    open(f"sitio/{slug}.html","w",encoding="utf-8").write(
        f'{cabeza}<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{DOMINIO}{slug}.html">'
        f'<link rel="stylesheet" href="style.css"><script type="application/ld+json">{ld}</script></head><body>{header}<main><h1>{t}</h1><p>{d}</p>'
        f'<div class="sim"><div class="f" id="f"></div><div aria-live="polite"><p id="v"></p><div id="r"></div></div><button id="share">Copiar enlace del resultado</button></div>'
        f'<div class="ad"></div><section><h2>Cómo leer el resultado</h2><p>{html.escape(m["texto"])}</p></section></main>{footer}'
        f'<script>const SIM={datos};function calcular(x){{{codigo}}}</script><script src="motor.js"></script>'+(selector() if slug=="calculadora-de-inflacion" else "")+"</body></html>")

for ruta in sorted(glob.glob("paginas/*.txt")):
    p = leer(ruta)
    errores = revisar(p, titulos)
    if errores:
        fallas += 1
        print("NO publicada:", ruta, "->", "; ".join(errores))
        continue
    titulos.add(p["titulo"])
    t, d = html.escape(p["titulo"]), html.escape(p["descripcion"])
    url = DOMINIO + p["slug"] + ".html"
    sim, nombre = SIMS[p["simulador"]]
    cuerpo = "".join(bloque(b) for b in re.sub(r"(?m)^(## .*)$", r"\n\1\n", p["cuerpo"]).split("\n\n") if b.strip())
    open(f"sitio/{p['slug']}.html", "w", encoding="utf-8").write(
        f'{cabeza}<title>{t}</title><meta name="description" content="{d}"><link rel="canonical" href="{url}">'
        f'<link rel="stylesheet" href="style.css"></head><body>{header}<main><h1>{t}</h1>{cuerpo}'
        f'<p><a href="{sim}.html">Hacé la cuenta: {nombre}</a></p></main>{footer}</body></html>')
    hechas.append((p["slug"], t))

# Portada: todos los simuladores
extra = "".join(f'<li><a href="{a}.html">{n}</a></li>' for a,n in list(SIMS.values())[3:])
base = re.sub(r"<!--sim-->.*<!--/sim-->", "", base, flags=re.S)
if extra:
    base = base.replace("</main>", f"<!--sim--><h2>Más simuladores</h2><ul>{extra}</ul><!--/sim--></main>")

# Índice de artículos y sitemap (se regeneran en cada corrida)
lista = "".join(f'<li><a href="{s}.html">{t}</a></li>' for s, t in hechas)
base = re.sub(r"<!--art-->.*<!--/art-->", "", base, flags=re.S)
if lista:
    base = base.replace("</main>", f"<!--art--><h2>Artículos</h2><ul>{lista}</ul><!--/art--></main>")
open("sitio/index.html", "w", encoding="utf-8").write(base)
for f in glob.glob("sitio/*.html"):
    h = open(f, encoding="utf-8").read()
    h = re.sub(r"<nav>.*?</nav>", lambda _: nav_html(os.path.basename(f)[:-5]), h, count=1, flags=re.S)
    open(f, "w", encoding="utf-8").write(h)
urls = [""] + [os.path.basename(f) for f in sorted(glob.glob("sitio/*.html")) if not f.endswith(("index.html", "404.html"))]
open("sitio/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{DOMINIO}{u}</loc></url>" for u in urls) + "</urlset>")
print(f"Publicadas: {len(hechas)}. Con errores: {fallas}.")

import seo
seo.aplicar()
