"""Lee las tendencias de Google Trends México (últimas 24 horas) y las guarda en datos.json.

Lo ejecuta GitHub Actions cada hora (ver .github/workflows/tendencias.yml).
Si Google no responde o devuelve muy pocas tendencias, no toca datos.json,
así la interfaz conserva la última lectura buena.
"""
import datetime
import email.utils
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

URL = "https://trends.google.com/trending/rss?geo=MX"
ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos.json")
MAX_ACTIVAS = 25
MAX_HUELLAS = 15


def ahora():
    return datetime.datetime.now(datetime.timezone.utc)


def iso(dt):
    return dt.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def compacto(texto):
    """'2000+' -> '2K+', '1,000,000+' -> '1M+'. Si no se entiende, lo deja igual."""
    limpio = re.sub(r"[,\s.]", "", texto or "")
    m = re.match(r"^(\d+)([KkMm]?)\+?$", limpio)
    if not m:
        return texto or "100+"
    n = int(m.group(1)) * {"": 1, "k": 1000, "m": 1000000}[m.group(2).lower()]
    if n >= 1000000:
        return f"{n // 1000000}M+"
    if n >= 1000:
        return f"{n // 1000}K+"
    return f"{n}+"


def hijo(nodo, sufijo):
    """Busca un hijo cuyo nombre termine en `sufijo`, sin importar el namespace."""
    for c in nodo:
        if c.tag.split("}")[-1] == sufijo:
            return (c.text or "").strip()
    return ""


def leer_google():
    req = urllib.request.Request(URL, headers={
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
        "Accept-Language": "es-MX,es;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        raiz = ET.fromstring(r.read())
    t = ahora()
    salida = []
    for it in raiz.iter("item"):
        nombre = hijo(it, "title").lower()
        if not nombre:
            continue
        fecha = hijo(it, "pubDate")
        try:
            inicio = email.utils.parsedate_to_datetime(fecha) if fecha else t
        except (TypeError, ValueError):
            inicio = t
        salida.append({"name": nombre, "vol": compacto(hijo(it, "approx_traffic")),
                       "inc": 0, "started": iso(inicio), "active": True})
    return salida[:MAX_ACTIVAS]


def main():
    try:
        nuevas = leer_google()
    except Exception as e:  # red caída, Google bloqueó, XML raro...
        print(f"No se pudo leer Google Trends: {e}. Se conserva datos.json.")
        return 0
    if len(nuevas) < 3:
        print(f"Solo llegaron {len(nuevas)} tendencias. Se conserva datos.json.")
        return 0

    t = ahora()
    anteriores = []
    if os.path.exists(ARCHIVO):
        try:
            with open(ARCHIVO, encoding="utf-8") as f:
                anteriores = json.load(f).get("items", [])
        except (OSError, ValueError):
            anteriores = []

    # Lo que salió de la lista en las últimas 24 h queda como huella (active: False).
    vigentes = {i["name"] for i in nuevas}
    huellas = []
    for i in anteriores:
        if i.get("name") in vigentes or "started" not in i:
            continue
        try:
            inicio = datetime.datetime.fromisoformat(i["started"].replace("Z", "+00:00"))
        except ValueError:
            continue
        if (t - inicio).total_seconds() <= 24 * 3600:
            huellas.append({**i, "active": False})
    huellas = huellas[:MAX_HUELLAS]

    items = []
    for i in nuevas + huellas:
        inicio = datetime.datetime.fromisoformat(i["started"].replace("Z", "+00:00"))
        horas = max(0.0, (t - inicio).total_seconds() / 3600)
        items.append({**i, "startedH": round(horas, 2)})

    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump({"fetchedAt": iso(t), "source": URL, "items": items}, f, ensure_ascii=False, indent=1)
    print(f"datos.json actualizado: {len(nuevas)} activas, {len(huellas)} huellas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
