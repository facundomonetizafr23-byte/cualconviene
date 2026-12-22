import csv, datetime, io, json, urllib.request
PAISES = {"ARG":"Argentina","BOL":"Bolivia","CHL":"Chile","COL":"Colombia","CRI":"Costa Rica","CUB":"Cuba",
 "DOM":"República Dominicana","ECU":"Ecuador","SLV":"El Salvador","ESP":"España","USA":"Estados Unidos",
 "GTM":"Guatemala","HND":"Honduras","MEX":"México","NIC":"Nicaragua","PAN":"Panamá","PRY":"Paraguay",
 "PER":"Perú","PRI":"Puerto Rico","URY":"Uruguay","VEN":"Venezuela"}

def calcular(texto):
    """Devuelve {país: (interanual, 'AAAA-MM')} a partir del CSV del FMI."""
    series = {}
    for f in csv.DictReader(io.StringIO(texto)):
        if f.get("OBS_VALUE") and "-M" in f.get("TIME_PERIOD", ""):
            a, m = f["TIME_PERIOD"].split("-M")
            series.setdefault(f["COUNTRY"], {})[int(a), int(m)] = float(f["OBS_VALUE"])
    res = {}
    for c, v in series.items():
        a, m = max(v)
        if c in PAISES and v.get((a - 1, m)):
            res[PAISES[c]] = (round((v[a, m] / v[a - 1, m] - 1) * 100, 2), f"{a}-{m:02d}")
    return res

def aplicar(P, nuevos, hoy):
    """Solo reemplaza con meses más nuevos y con no más de 6 meses de atraso."""
    cambios = []
    for n, (valor, periodo) in nuevos.items():
        a, m = map(int, periodo.split("-"))
        if n in P and periodo > P[n].get("periodo", "") and (hoy.year - a) * 12 + hoy.month - m <= 6:
            P[n] = {"inflacion": valor, "periodo": periodo, "fuente": "https://data.imf.org/"}
            cambios.append(n)
    return cambios

if __name__ == "__main__":
    hoy = datetime.date.today()
    url = ("https://api.imf.org/external/sdmx/3.0/data/dataflow/IMF.STA/CPI/+/"
           + "+".join(PAISES) + f".CPI._T.IX.M?c[TIME_PERIOD]=ge:{hoy.year - 2}-01")
    pedido = urllib.request.Request(url, headers={"Accept": "application/vnd.sdmx.data+csv;version=2.0.0"})
    nuevos = calcular(urllib.request.urlopen(pedido, timeout=90).read().decode("utf-8-sig"))
    if not nuevos:
        raise SystemExit("El FMI no devolvió datos legibles: no se cambió nada.")
    P = json.load(open("datos/paises.json", encoding="utf-8"))
    print("Actualizados:", aplicar(P, nuevos, hoy) or "ninguno")
    print("Sin datos en el FMI:", [n for n in P if n not in nuevos])
    json.dump(P, open("datos/paises.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
