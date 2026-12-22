import glob, html, json, os, re
from fabrica_config import DOMINIO, FAQ
from PIL import Image, ImageDraw, ImageFont

def imagen():
    im = Image.new("RGB", (1200, 630), "#14213d"); d = ImageDraw.Draw(im)
    f = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)
    try:
        d.text((80, 220), "CuálConviene", font=f(110), fill="white")
        d.text((80, 380), "Sacá la cuenta antes de decidir", font=f(46), fill="#93a8ff")
        im.save("sitio/og.png")
    except OSError:
        print("Aviso: no se pudo crear og.png (falta la fuente).")

def aplicar():
    if not os.path.exists("sitio/og.png"): imagen()
    open("sitio/favicon.svg","w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#2443c7"/><path d="M7 17l6 6 12-14" stroke="#fff" stroke-width="4" fill="none"/></svg>')
    titulos, avisos = {}, []
    for f in sorted(glob.glob("sitio/*.html")):
        n = os.path.basename(f)
        if n == "404.html": continue
        h = open(f, encoding="utf-8").read()
        h = re.sub(r"<!--(seo|faq)-->.*?<!--/\1-->", "", h, flags=re.S)
        h = re.sub(r'<meta (property="og:|name="twitter:)[^>]*>', "", h)
        t = re.search(r"<title>(.*?)</title>", h).group(1)
        d = re.search(r'name="description" content="(.*?)"', h).group(1)
        url = DOMINIO + ("" if n == "index.html" else n)
        tags = (f'<link rel="icon" href="favicon.svg"><meta property="og:type" content="website"><meta property="og:locale" content="es_LA">'
                f'<meta property="og:site_name" content="CuálConviene"><meta property="og:title" content="{t}"><meta property="og:description" content="{d}">'
                f'<meta property="og:url" content="{url}"><meta property="og:image" content="{DOMINIO}og.png"><meta name="twitter:card" content="summary_large_image">')
        if n == "index.html":
            ld = {"@context":"https://schema.org","@type":"WebSite","name":"CuálConviene","url":DOMINIO}
        else:
            ld = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
                {"@type":"ListItem","position":1,"name":"Inicio","item":DOMINIO},{"@type":"ListItem","position":2,"name":html.unescape(t),"item":url}]}
        h = h.replace("</head>", f'<!--seo-->{tags}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><!--/seo--></head>')
        if n[:-5] in FAQ:
            faq = "".join(f"<details><summary>{p}</summary><p>{r}</p></details>" for p, r in FAQ[n[:-5]])
            h = h.replace("</main>", f"<!--faq--><section><h2>Preguntas frecuentes</h2>{faq}</section><!--/faq--></main>")
        open(f, "w", encoding="utf-8").write(h)
        if len(html.unescape(t)) > 60: avisos.append(f"{n}: título de más de 60 caracteres")
        if not 50 <= len(html.unescape(d)) <= 160: avisos.append(f"{n}: descripción fuera de 50 a 160 caracteres")
        if h.count("<h1") != 1: avisos.append(f"{n}: debe tener un solo h1")
        if t in titulos: avisos.append(f"{n}: título repetido con {titulos[t]}")
        titulos[t] = n
    open("sitio/404.html","w",encoding="utf-8").write('<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Página no encontrada</title><link rel="stylesheet" href="/style.css"></head><body><main><h1>No encontramos esa página</h1><p><a href="/">Volver a los simuladores</a></p></main></body></html>')
    print("Auditoría SEO:", avisos or "sin avisos")
    limpiar()

def limpiar():
    """Cloudflare Pages sirve las páginas sin .html: enlaces y direcciones deben coincidir."""
    for f in glob.glob("sitio/*.html") + ["sitio/sitemap.xml"]:
        t = open(f, encoding="utf-8").read()
        t = re.sub(re.escape(DOMINIO) + r"([a-z0-9-]+)\.html", lambda m: DOMINIO + m[1], t)
        t = t.replace('href="index.html"', 'href="/"')
        t = re.sub(r'href="([a-z0-9-]+)\.html"', r'href="/\1"', t)
        open(f, "w", encoding="utf-8").write(t)
